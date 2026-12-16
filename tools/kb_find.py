"""find: the columns, or the dashboard pages and reports, that a term may mean, ranked.

Plain text matching, no AI. The rows come from the predefined queries tools/queries/find-*.sql; this
module names no table and no column of the Knowledge Base. It compares words and ranks, as the jar's
find-columns and find-pages did:

  - The words of a text: split where a small letter is followed by a capital and at every character
    that is not a letter or a digit; lower case. Small words (of, the, vs ...) are not looked for.
  - Two words are the same when they differ only by a plural ending. A short word is taken as an
    abbreviation of a longer one when it starts with the same letter and its letters occur in the
    longer word in order; that counts for less, and the less the more letters it leaves out.
  - First the things whose whole name is the term, then those with all its words, then those with
    some. Inside a group the higher score first.

A name that matches is not proof of the same meaning, and no match is not proof that the thing does
not exist. The command does not judge; its reader does.
"""
import re
import sqlite3
import unicodedata

import kb_queries
import kb_store
from kb_citations import cite
from kb_store import Stop

DEFAULT_LIMIT = 10
SHOWN_DATABASE_COLUMNS = 4
SHOWN_REPORT_COLUMNS = 3
SHOWN_REPORTS = 8
SHOWN_PAGES = 8

WHOLE_NAME = "whole name"
ALL_WORDS = "all words"
ANY_WORD = "some words"
FORMULA = "formula"
GROUPS = [WHOLE_NAME, ALL_WORDS, ANY_WORD, FORMULA]

# Longer than this, a formula is shown as the part around the text that was looked for.
WHOLE_FORMULA = 160
AROUND = 60

PAGE = "page"
DASHBOARD = "dashboard"
REPORT = "report"
KINDS = [PAGE, DASHBOARD, REPORT]

# Words a term often has that say nothing about a column.
STOP_WORDS = {"a", "an", "and", "at", "by", "for", "from", "in", "is", "of", "on", "or", "per", "the", "to", "vs",
              "versus", "with"}


# ---------------------------------------------------------------------------------------------- words

def _is_word_character(c):
    return unicodedata.category(c)[0] in ("L", "N")


def words(text):
    """The words of a text, lower case: split at small-letter-then-capital and at every other character."""
    if not text:
        return []
    split = []
    for i, c in enumerate(text):
        split.append(c)
        if i + 1 < len(text) and unicodedata.category(c) == "Ll" and unicodedata.category(text[i + 1]) == "Lu":
            split.append(" ")
    found = []
    word = []
    for c in "".join(split).lower():
        if _is_word_character(c):
            word.append(c)
        elif word:
            found.append("".join(word))
            word = []
    if word:
        found.append("".join(word))
    return found


def stem(word):
    """A word without its plural ending: offices to office, categories to category."""
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def stems(some_words):
    return [stem(word) for word in some_words]


def likeness(a, b):
    """1 for the same word (plural endings ignored); 0.25 to 0.75 when the shorter, of at least three
    letters, is an abbreviation of the longer: 0.25 plus half the share of the letters it keeps; else 0."""
    x, y = stem(a), stem(b)
    if x == y:
        return 1.0
    shorter, longer = (x, y) if len(x) <= len(y) else (y, x)
    if (len(shorter) < 3 or len(longer) < 4 or shorter[0] != longer[0]
            or not all(unicodedata.category(c)[0] == "L" for c in shorter)):
        return 0.0
    at = 0
    for c in longer:
        if at < len(shorter) and c == shorter[at]:
            at += 1
    return 0.25 + 0.5 * len(shorter) / len(longer) if at == len(shorter) else 0.0


def best(word, others):
    quality = 0.0
    for other in others:
        quality = max(quality, likeness(word, other))
    return quality


def term_words(term):
    found = [word for word in words(term) if word not in STOP_WORDS]
    return found or words(term)


def score_text(score):
    """A score with at most two decimals, a half rounded up, no trailing zeros (as the jar printed it)."""
    text = repr(float(score))
    if "e" in text or "." not in text:
        text = "%.6f" % score
    whole, _, part = text.partition(".")
    part = (part + "000")[:3]
    hundredths = int(whole) * 100 + int(part[:2]) + (1 if part[2] >= "5" else 0)
    text = "%d.%02d" % (hundredths // 100, hundredths % 100)
    return text.rstrip("0").rstrip(".")


def _trim(text):
    """Without the leading and trailing characters up to the space, control characters included."""
    start, end = 0, len(text)
    while start < end and text[start] <= " ":
        start += 1
    while end > start and text[end - 1] <= " ":
        end -= 1
    return text[start:end]


def function_of(rule):
    """The function a rule applies, for example SUM for SUM("%1"); the rule's text otherwise."""
    trimmed = _trim(rule)
    at = trimmed.find("(")
    head = _trim(trimmed[:at]) if at > 0 else ""
    return head if re.fullmatch(r"[A-Za-z_][A-Za-z_0-9 ]*", head) else trimmed


def strip_quotes(text):
    start, end = 0, len(text)
    while start < end and text[start] == '"':
        start += 1
    while end > start and text[end - 1] == '"':
        end -= 1
    return text[start:end]


def squeeze(text):
    """Lower case, every run of white space one space: how a formula and the text looked for in it are compared."""
    return re.sub(r"[ \t\n\x0b\f\r]+", " ", text.lower()).strip(" ")


def excerpt(text, squeezed):
    """The formula with runs of white space as one space; when it is long, only the match and up to 60
    characters on each side, with ... where text was left out."""
    flat = re.sub(r"[ \t\n\x0b\f\r]+", " ", text).strip(" ")
    if len(flat) <= WHOLE_FORMULA:
        return flat
    at = flat.lower().find(squeezed)
    if at < 0:
        return flat[:WHOLE_FORMULA] + " ..."
    start = max(0, at - AROUND)
    end = min(len(flat), at + len(squeezed) + AROUND)
    return ("... " if start > 0 else "") + flat[start:end] + (" ..." if end < len(flat) else "")


def fetch(db, name, parameters=None):
    """The rows of a predefined query, each a dict by the names the query gives its result columns."""
    try:
        names, rows = kb_queries.run(db, name, parameters)
    except sqlite3.Error as error:
        raise Stop("the query %s could not be run on this Knowledge Base: %s" % (name, error))
    return [dict(zip(names, ("" if value is None else value for value in row))) for row in rows]


# -------------------------------------------------------------------------------------------- columns

class Candidate:
    def __init__(self, row):
        self.row = row
        self.ident = row["ident"]
        self.fields = []          # (weight, words): the column's own names 3, a table's name 2, a formula 1
        self.formulas = []        # (what the formula is, its text), the empty ones left out
        self.formula_match = ""
        self.name_words = []
        self.logical_words = []
        self.container_words = []
        self.default_rule = ""
        self.aggregation = ""
        self.other_rules = []
        self.group = ""
        self.score = 0.0
        self.words_in_name = 0
        self.extra_name_words = 0
        self.words_in_container = 0
        self.words_found = []
        self.words_not_found = []


def group_by(rows, name):
    groups = {}
    for row in rows:
        groups.setdefault(row[name], []).append(row)
    return groups


def column_candidates(db, area):
    rules_of = group_by(fetch(db, "find-column-rules"), "logical_ident")
    mappings_of = group_by(fetch(db, "find-column-mappings"), "logical_ident")
    candidates = []
    for row in fetch(db, "find-columns", {"area": area}):
        c = Candidate(row)
        if row["logical_known"]:
            c.formulas += [("derived formula", row["formula"]),
                           ("derived formula, as a template", row["formula_template"]),
                           ("definition kept on the logical column", row["kept_definition"])]
        for rule in rules_of.get(row["logical_ident"], []):
            c.formulas.append(("aggregation rule " + cite(rule["ident"]), rule["formula"]))
            if rule["is_default"] == "true" and not c.default_rule:
                c.default_rule = rule["ident"]
                c.aggregation = function_of(rule["template"])
            else:
                c.other_rules.append(rule["ident"])
        for mapping in mappings_of.get(row["logical_ident"], []):
            c.formulas.append(("mapping " + cite(mapping["ident"]), mapping["logical_formula"]))
            c.formulas.append(("mapping from the database " + cite(mapping["ident"]), mapping["database_formula"]))
        c.formulas = [(label, text) for label, text in c.formulas if text]
        formula_words = [word for _, text in c.formulas for word in words(text)]
        c.name_words = words(row["label"])
        c.logical_words = words(row["logical_label"])
        c.container_words = words(row["container"])
        c.fields = [(3, c.name_words), (3, c.logical_words), (2, c.container_words),
                    (2, words(row["logical_container"])), (1, formula_words)]
        candidates.append(c)
    return candidates


def search_columns(candidates, looked_for, contains=""):
    """The candidates that fit, ranked. With contains (squeezed text): only those one of whose formulas
    holds it; and when no word is looked for, all of those, in the group formula."""
    found = []
    for c in candidates:
        if contains:
            for label, text in c.formulas:
                if contains in squeeze(text):
                    c.formula_match = label + ": " + excerpt(text, contains)
                    break
            if not c.formula_match:
                continue
            if not looked_for:
                c.group = FORMULA
                found.append(c)
                continue
        for word in looked_for:
            top = 0.0
            in_name = in_container = False
            for weight, field_words in c.fields:
                quality = best(word, field_words)
                if quality * weight > top:
                    top = quality * weight
                if quality > 0 and weight == 3:
                    in_name = True
                if quality > 0 and weight == 2:
                    in_container = True
            if top > 0:
                c.words_found.append(word)
                c.score += top
                c.words_in_name += 1 if in_name else 0
                c.words_in_container += 1 if in_container else 0
            else:
                c.words_not_found.append(word)
        if not c.words_found:
            continue
        for own in c.name_words:
            if not any(likeness(word, own) > 0 for word in looked_for):
                c.extra_name_words += 1
        term = stems(looked_for)
        name = stems(c.name_words)
        if term == name or term == stems(c.logical_words) or term == stems(c.container_words) + name:
            c.group = WHOLE_NAME
        else:
            c.group = ANY_WORD if c.words_not_found else ALL_WORDS
        found.append(c)
    found.sort(key=lambda c: (GROUPS.index(c.group), -c.score, -c.words_in_name, c.extra_name_words,
                              -c.words_in_container, c.ident))
    return found


def match_text(group, words_found, words_not_found, score):
    return "%s: %s%s; score %s" % (group, ", ".join(words_found),
                                   "; not found: " + ", ".join(words_not_found) if words_not_found else "",
                                   score_text(score))


def describe_column(db, number, c, reports_known):
    row = c.row
    print("%d. %s  (%s)" % (number, cite(c.ident), FORMULA if c.group == FORMULA else
                            match_text(c.group, c.words_found, c.words_not_found, c.score)))
    print('   subject area "%s", presentation table "%s", column "%s"' % (row["area"], row["container"], row["label"]))
    if not row["logical_ident"]:
        print("   logical column: none recorded")
    else:
        line = "   logical column %s: %s" % (cite(row["logical_ident"]),
                                             "measure" if row["measure"] == "true" else "not a measure")
        if c.aggregation:
            line += ", default aggregation %s %s" % (c.aggregation, cite(c.default_rule))
        if c.other_rules:
            line += ", and %d other aggregation rule%s" % (len(c.other_rules), "" if len(c.other_rules) == 1 else "s")
        print(line)
    if c.formula_match:
        print("   matched in the " + c.formula_match)
    formula = row["formula"]
    if formula:
        print("   formula: " + _trim(formula.replace("\r\n", " ").replace("\n", " ")))
        names = []
        for line in row["formula_names"].split("\n"):
            if line and line not in names:
                names.append(line)
        if names:
            print("   formula refers to: " + ", ".join(cite(name) for name in names))
    paths = fetch(db, "find-column-database-columns", {"column": c.ident})
    database_columns = sorted({path["database_ident"] for path in paths if path["database_ident"]})
    if not database_columns:
        print("   database columns: none traced to the database"
              + (" (a derived column: computed by its formula)" if formula else ""))
    else:
        more = len(database_columns) - SHOWN_DATABASE_COLUMNS
        print("   database columns: %s%s (%d path%s to the database)"
              % (", ".join(cite(ident) for ident in database_columns[:SHOWN_DATABASE_COLUMNS]),
                 ", and %d more" % more if more > 0 else "", len(paths), "" if len(paths) == 1 else "s"))
    if not reports_known:
        print("   report columns: not known (no catalog in this Knowledge Base)")
        return
    uses = sorted(fetch(db, "find-column-reports", {"column": c.ident}), key=lambda use: use["ident"])
    if not uses:
        print("   report columns: none uses it")
    else:
        print("   report columns: %d use it, for example:" % len(uses))
        for use in uses[:SHOWN_REPORT_COLUMNS]:
            print('     %s%s in report "%s"' % (cite(use["ident"]),
                                              ' heading "%s"' % use["heading"] if use["heading"] else "", use["path"]))


def candidates_line(total, shown, limit):
    return "candidates: %d%s" % (total, ", the first %d shown (--limit %d)" % (shown, limit) if total > shown else "")


def find_columns(db, paths, term, area_given, contains_given, limit):
    areas = fetch(db, "find-areas")
    area = ""
    if area_given:
        for known in areas:
            if area_given in (known["label"], known["ident"]):
                area = known["label"]
        if not area:
            raise Stop("no subject area '%s' in %s. The subject areas: %s"
                       % (area_given, paths.knowledge, ", ".join(sorted(known["label"] for known in areas))))
    looked_for = term_words(term)
    # A term with no letter and no digit in it has no word to look for: nothing fits it, whatever the formulas hold.
    found = [] if term and not looked_for else search_columns(column_candidates(db, area), looked_for, squeeze(contains_given))
    shown = min(limit, len(found))
    print('find %sin %s, %s%s' % ('"%s" ' % term if term else "", paths.knowledge,
                                 'subject area "%s"' % area if area else "all subject areas",
                                 ', formula contains "%s"' % contains_given if contains_given else ""))
    if looked_for:
        print("words looked for: " + ", ".join(looked_for))
    print(candidates_line(len(found), shown, limit))
    if not found:
        print()
        if contains_given and not term:
            print("No presentation column has a formula with this text. This is not proof that no column is "
                  "computed that way: the repository may write it differently. Try a shorter text.")
        else:
            print("No presentation column matches. This is not proof that no column holds it: the repository may "
                  "name it with other words. Try other or fewer words, or an abbreviation the repository may use.")
        return 0
    reports_known = int(fetch(db, "find-column-reports-known")[0]["number"]) > 0
    for number, candidate in enumerate(found[:shown], start=1):
        print()
        describe_column(db, number, candidate, reports_known)
    if not reports_known:
        print()
        print("note: this Knowledge Base has no report columns (no catalog was extracted), so no existing "
              "report can confirm a candidate.")
    return 0


# ---------------------------------------------------------------------------------------------- pages

class Found:
    def __init__(self, kind, row):
        self.kind = kind
        self.ident = row["ident"]
        self.name = row["label"]
        self.path = row["path"]
        self.owner_ident = row.get("owner_ident", "")
        self.owner_name = row.get("owner_label", "")
        self.position = row.get("position", "")
        self.placed = []      # a page: (report identifier or "", the reference as written, the report's subject areas)
        self.pages = []       # a dashboard: its pages; a report: the pages that place it; (identifier, name, position)
        self.areas = []       # a report: its subject areas, as the report names them
        self.name_words = words(self.name)
        self.owner_words = words(self.owner_name)
        self.path_words = words(self.path)
        self.group = ""
        self.score = 0.0
        self.words_found = []
        self.words_not_found = []


def page_objects(db):
    """Every dashboard, page and report, or None when the Knowledge Base has no dashboard and no report."""
    dashboard_rows = fetch(db, "find-pages-dashboard-list")
    report_rows = fetch(db, "find-pages-reports")
    if not dashboard_rows and not report_rows:
        return None
    areas_of = {}
    for row in fetch(db, "find-pages-report-areas"):
        area = strip_quotes(row["area"])
        areas = areas_of.setdefault(row["report_ident"], [])
        if area and area not in areas:
            areas.append(area)
    objects = []
    dashboard_by_id, page_by_id, report_by_id = {}, {}, {}
    for row in dashboard_rows:
        found = Found(DASHBOARD, row)
        dashboard_by_id[found.ident] = found
        objects.append(found)
    for row in fetch(db, "find-pages-pages"):
        found = Found(PAGE, row)
        page_by_id[found.ident] = found
        objects.append(found)
        owner = dashboard_by_id.get(found.owner_ident)
        if owner is not None:
            owner.pages.append((found.ident, found.name, found.position))
    for row in report_rows:
        found = Found(REPORT, row)
        found.areas = list(areas_of.get(found.ident, []))
        report_by_id[found.ident] = found
        objects.append(found)
    for row in fetch(db, "find-pages-placements"):
        page = page_by_id.get(row["page_ident"])
        if page is None:
            continue
        report = report_by_id.get(row["report_ident"])
        if report is not None:
            page.placed.append((report.ident, report.path, areas_of.get(report.ident, [])))
            report.pages.append((page.ident, page.owner_name + " / " + page.name, page.position))
        else:
            page.placed.append(("", row["reference"], []))
    return objects


def search_pages(objects, looked_for):
    found = []
    term = stems(looked_for)
    for o in objects:
        for word in looked_for:
            top = max(3 * best(word, o.name_words), 2 * best(word, o.owner_words), best(word, o.path_words))
            if top > 0:
                o.words_found.append(word)
                o.score += top
            else:
                o.words_not_found.append(word)
        if not o.words_found:
            continue
        name = stems(o.name_words)
        if term == name or (o.owner_words and term == stems(o.owner_words) + name):
            o.group = WHOLE_NAME
        else:
            o.group = ANY_WORD if o.words_not_found else ALL_WORDS
        found.append(o)
    found.sort(key=lambda o: (GROUPS.index(o.group), -o.score, KINDS.index(o.kind), o.ident))
    return found


def describe_page(number, f):
    print("%d. %s %s  (%s)" % (number, f.kind, cite(f.ident), match_text(f.group, f.words_found, f.words_not_found, f.score)))
    if f.kind == PAGE:
        print('   page "%s", position %s of dashboard "%s" %s' % (f.name, f.position, f.owner_name, cite(f.owner_ident)))
        print("   catalog path: " + f.path)
        if not f.placed:
            print("   reports placed on it: none")
            return
        print("   reports placed on it: %d" % len(f.placed))
        for ident, reference, areas in f.placed[:SHOWN_REPORTS]:
            if ident:
                print("     %s subject area %s" % (cite(ident), ", ".join(areas) if areas else "not stated"))
            else:
                print("     not in the catalog: %s (the reference did not resolve)" % reference)
        if len(f.placed) > SHOWN_REPORTS:
            print("     ... and %d more" % (len(f.placed) - SHOWN_REPORTS))
    elif f.kind == DASHBOARD:
        print('   dashboard "%s", catalog path: %s' % (f.name, f.path))
        print("   pages: %d" % len(f.pages))
        for ident, name, position in f.pages[:SHOWN_PAGES]:
            print('     %s. "%s" %s' % (position, name, cite(ident)))
        if len(f.pages) > SHOWN_PAGES:
            print("     ... and %d more" % (len(f.pages) - SHOWN_PAGES))
    else:
        print('   report "%s", catalog path: %s' % (f.name, f.path))
        print("   subject area: " + (", ".join(f.areas) if f.areas else "not stated"))
        print("   placed on " + ("%d page(s):" % len(f.pages) if f.pages else "no dashboard page"))
        for ident, name, _ in f.pages[:SHOWN_PAGES]:
            print('     "%s" %s' % (name, cite(ident)))


def find_pages(db, paths, term, limit):
    print('find --pages "%s" in %s' % (term, paths.knowledge))
    objects = page_objects(db)
    if objects is None:
        print("candidates: 0")
        print()
        print("This Knowledge Base has no dashboard and no report (it was built without a catalog), so no page "
              "can be named. Leave existing_id empty and say so in an open question.")
        return 0
    found = search_pages(objects, term_words(term))
    shown = min(limit, len(found))
    print(candidates_line(len(found), shown, limit))
    if not found:
        print()
        print("No dashboard, page or report matches. This is not proof that none exists: the catalog may name "
              "it with other words. Try other or fewer words.")
        return 0
    for number, f in enumerate(found[:shown], start=1):
        print()
        describe_page(number, f)
    return 0


# -------------------------------------------------------------------------------------------- command

HELP = """usage: python tools/kb.py find "<term>" [--area "<subject area>"] [--limit <n>] [--knowledge <folder>]
       python tools/kb.py find --formula "<text>" [--area "<subject area>"] [--limit <n>] [--knowledge <folder>]
       python tools/kb.py find "<term>" --pages [--limit <n>] [--knowledge <folder>]

Lists what a term may mean, best first. Plain text matching, no AI; it writes nothing.

  "<term>"             the words to look for, for example "net revenue"; several words go in quotes;
                       may be left out when --formula is given
  --formula <text>     only the columns one of whose formulas contains this text, for example "AGO(";
                       letter case and runs of spaces are ignored
  --area <name>        only the columns of this subject area (its exact name, or its row identifier)
  --pages              look for a dashboard, a dashboard page or a report, not for a column
  --limit <n>          show at most n candidates (default 10)
  --knowledge <folder> the knowledge folder (default: knowledge)

Without --pages: the columns users see. The term's words are compared with each column's name, its
logical column's name, the names of their tables, and the logical column's formulas (its own, its
aggregation rules, its mappings from the database). For each candidate: its row identifier as a
citation, subject area, table, column, logical column, measure or not, default aggregation, formula,
the database columns behind it, and up to 3 report columns that use it.

With --pages: the words are compared with the name and the catalog path of every dashboard, dashboard
page and report; a page's dashboard name counts too. For a page: its dashboard, its position (from 0) and
the reports placed on it with their subject areas. For a dashboard: its pages. For a report: its
subject areas and the pages that place it.

Letter case, punctuation and plural endings are ignored, and a short word is taken as an abbreviation
of a longer one (Discnt, discount), which counts for less. Candidates whose whole name is the term
come first, then those with all its words, then those with some; the group, the words found, the
words not found and a score are printed after the citation.

With --formula: only the columns one of whose formulas (the derived formula, as shown and as a
template; the definition kept on the logical column; an aggregation rule; a mapping, either side)
contains the text. Each candidate has a line "matched in the <which formula>: <its text>", runs of
white space as one space; of a formula longer than 160 characters, the match with up to 60 characters
on each side, and ... where text was left out. Without a term the candidates are in row identifier
order under the group "formula"; with a term, the term ranks the columns the formula allows.

A name that matches is not proof of the same meaning, and no candidate is not proof that the thing
does not exist.

Exit codes: 0 searched (also when nothing was found); 2 wrong usage or no Knowledge Base."""


def command_find(argv):
    argv = list(argv)
    if kb_store.take_flag(argv, "--help") or kb_store.take_flag(argv, "-h"):
        print(HELP)
        return 0
    paths = kb_store.Paths.take(argv)
    limit_text = kb_store.take_option(argv, "--limit", str(DEFAULT_LIMIT))
    area = kb_store.take_option(argv, "--area", "")
    contains = kb_store.take_option(argv, "--formula", "")
    pages = kb_store.take_flag(argv, "--pages")
    try:
        limit = int(limit_text) if re.fullmatch(r"[+-]?[0-9]+", limit_text) else 0
    except ValueError:
        limit = 0
    if limit < 1:
        raise Stop("--limit needs a whole number of at least 1, not '%s'" % limit_text)
    unknown = [a for a in argv if a.startswith("--")]
    if unknown:
        raise Stop("unknown option '%s'. Run: python tools/kb.py find --help" % unknown[0])
    if len(argv) > 1:
        raise Stop("more than one term given: '%s' and '%s'. Put a term of several words in quotes." % (argv[0], argv[1]))
    term = argv[0] if argv else ""
    if pages and (area or contains):
        raise Stop("--area and --formula narrow the search for columns; they cannot be given with --pages")
    if not term.strip() and not contains.strip():
        raise Stop("no term given: give the words to look for%s. Run: python tools/kb.py find --help"
                   % ("" if pages else ', or --formula "<text>"'))
    db = kb_store.open_database(paths)
    try:
        if pages:
            return find_pages(db, paths, term, limit)
        return find_columns(db, paths, term, area, contains, limit)
    finally:
        db.close()
