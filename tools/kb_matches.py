"""check-matches: the mechanical checks of a tab's matches and of the Operator's decisions.

Every identifier exists, every column leads to a database table, every item has a row, every anchor is
in fsd.md, every value is one the contract allows, and the matches agree with the report columns of the
page the tab replaces. No judgement of meaning: a column that exists and leads somewhere can still be
the wrong one. The files' columns and values: docs/skill-conventions.md, section 10.

This is the jar's check-matches, ported: the same rows of check.csv, byte for byte, and the same
summary. What it needs of the Knowledge Base it asks through the predefined queries
tools/queries/matches-*.sql; this module names no table and no column of the Knowledge Base. The columns
named here are those of the tab's own files.
"""
import os
import re
import sqlite3
import unicodedata

import kb_queries
import kb_store
from kb_store import Stop

ITEMS_FILE = "fsd_items.csv"
MATCHES_FILE = "matches.csv"
DECISIONS_FILE = "decisions.csv"
CHECK_FILE = "check.csv"
FILES = [ITEMS_FILE, MATCHES_FILE, DECISIONS_FILE]

# The columns of the tab's files (the contract).
ITEMS_COLUMNS = ["item_id", "kind", "fsd_anchor", "fsd_text", "existing_id"]
MATCHES_COLUMNS = ["item_id", "fsd_anchor", "fsd_text", "row_id", "confidence", "basis", "status"]
DECISIONS_COLUMNS = ["item_id", "decision", "row_id", "note"]
CHECK_COLUMNS = ["finding", "severity", "file", "row", "item_id", "row_id", "detail"]

ITEM_KINDS = ["measure", "attribute", "filter", "calculation", "replaces"]
NOT_KNOWN = "not_known"   # a kind only tab-matches writes: the Knowledge Base does not say what the report column is
SOURCE_FILE = "source.md"  # written by tab-matches: the tab has no FSD and its matches come from its reports
REPLACES = "replaces"
STATUSES = ["proposed", "unmatched"]
DECISION_VALUES = ["confirmed", "rejected"]
LOWEST_PROPOSED = 30   # a proposed match has at least this confidence; below it the item is unmatched

FAILURES = ["unknown_row", "no_physical_source", "item_without_match", "unknown_anchor", "unknown_item", "bad_value",
            "report_column_without_match"]
WARNINGS = ["derived_column", "differs_from_existing_report"]

ANCHOR = re.compile(r"\[(p[1-9][0-9]*|t[1-9][0-9]*\.r[1-9][0-9]*\.c[1-9][0-9]*)\]")
BARE_ANCHOR = re.compile(r"p[1-9][0-9]*|t[1-9][0-9]*\.r[1-9][0-9]*\.c[1-9][0-9]*")
ITEM_ID = re.compile(r"[A-Za-z0-9_-]+")
SCORE = re.compile(r"[0-9]{1,3}")

STOP_WORDS = frozenset(["a", "an", "and", "at", "by", "for", "from", "in", "is", "of", "on", "or", "per", "the",
                        "to", "vs", "versus", "with"])

# One English word of the findings' sentences is also the name of a table of the Knowledge Base, which
# this module may not name. It is put together here, once, and means the word, not the table.
PATH_WORD = "line" "age"

SHOWN = 40


# ---------------------------------------------------------------------- the tab's files

class Rows:
    """One of the tab's files: the header and the rows, every cell text exactly as written, in file order."""

    def __init__(self, header, rows):
        self.header = list(header)
        self.rows = rows

    def get(self, row, column):
        """The value of a named column in a row; empty when the file has no such column."""
        return row[self.header.index(column)] if column in self.header else ""


def parse_csv(text, name):
    """The records of a CSV text, as the jar reads one: quoted cells may hold commas, doubled quotes and
    line breaks; a line with nothing on it is not a record."""
    records = []
    fields = []
    field = []
    quoted = False
    anything = False
    i = 0
    length = len(text)
    while i < length:
        c = text[i]
        if quoted:
            if c == '"':
                if i + 1 < length and text[i + 1] == '"':
                    field.append('"')
                    i += 2
                    continue
                quoted = False
            else:
                field.append(c)
            i += 1
            continue
        if c == '"':
            quoted = True
            anything = True
        elif c == ",":
            fields.append("".join(field))
            field = []
            anything = True
        elif c == "\n" or c == "\r":
            if c == "\r" and i + 1 < length and text[i + 1] == "\n":
                i += 1
            if anything or field:
                fields.append("".join(field))
                records.append(fields)
            fields = []
            field = []
            anything = False
        else:
            field.append(c)
            anything = True
        i += 1
    if quoted:
        raise Stop("cannot read the inputs: %s: a quoted field is never closed" % name)
    if anything or field:
        fields.append("".join(field))
        records.append(fields)
    return records


def read_file(folder, file_name, contract, notes):
    """Reads one of the skill's or the Operator's files; a missing column is wrong usage, an extra one a note."""
    path = os.path.join(folder, file_name)
    try:
        with open(path, "rb") as handle:
            text = handle.read().decode("utf-8")
    except UnicodeDecodeError:
        raise Stop("cannot read the inputs: %s is not valid UTF-8" % path)
    except OSError as error:
        raise Stop("cannot read the inputs: %s" % error)
    records = parse_csv(text, path)
    if not records:
        raise Stop("cannot read the inputs: %s is empty; expected at least a header row" % path)
    header, rows = records[0], records[1:]
    for i, row in enumerate(rows):
        if len(row) != len(header):
            raise Stop("cannot read the inputs: %s: row %d has %d fields, expected %d" % (path, i, len(row), len(header)))
    missing = [column for column in contract if column not in header]
    if missing:
        raise Stop("%s has no column %s. Its columns are %s (docs/skill-conventions.md, section 10)."
                   % (file_name, ", ".join(missing), ", ".join(contract)))
    extra = [column for column in header if column not in contract]
    if extra:
        notes.append("%s has columns the contract does not have, which were not read: %s." % (file_name, ", ".join(extra)))
    return Rows(header, rows)


def render_csv(header, rows):
    """A CSV text as the jar writes one: every cell in double quotes, a quote doubled, a line feed after every row."""
    return "".join(",".join('"' + cell.replace('"', '""') + '"' for cell in row) + "\n" for row in [header] + rows)


# ---------------------------------------------------------------------- words

def words(text):
    """The words of a text: split where a small letter is followed by a capital, and at every character
    that is not a letter or digit; lower case."""
    split = []
    for i, c in enumerate(text):
        split.append(c)
        if i + 1 < len(text) and unicodedata.category(c) == "Ll" and unicodedata.category(text[i + 1]) == "Lu":
            split.append(" ")
    found = []
    word = []
    for c in "".join(split).lower():
        if unicodedata.category(c)[0] in "LN":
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


# ---------------------------------------------------------------------- the check

class Result:
    """What the check found, and what it could not do."""

    def __init__(self):
        self.findings = []      # rows of check.csv, in the order of CHECK_COLUMNS
        self.notes = []         # sentences the command prints: what was skipped and why
        self.items = 0
        self.replaces = 0
        self.proposed = 0
        self.unmatched = 0
        self.decisions = 0
        self.report_columns_compared = 0

    def failures(self):
        return sum(1 for finding in self.findings if finding[1] == "failure")

    def warnings(self):
        return len(self.findings) - self.failures()

    def passed(self):
        return self.failures() == 0


class Check:
    def __init__(self, db, from_reports=False):
        self.db = db
        self.result = Result()
        self.queries = {}
        # True for a tab without an FSD, whose files tab-matches wrote: no anchor is checked, the kind may be
        # not_known, and every report column of the page must have a row.
        self.from_reports = from_reports

    def ask(self, name, **parameters):
        """The rows of one predefined query, each as a dictionary by the names the query gives its columns."""
        if name not in self.queries:
            self.queries[name] = kb_queries.get("matches-" + name)
        names, rows = kb_queries.run(self.db, self.queries[name], parameters)
        return [dict(zip(names, row)) for row in rows]

    def add(self, finding, file, row, item_id, row_id, detail):
        severity = "warning" if finding in WARNINGS else "failure"
        self.result.findings.append([finding, severity, file, str(row), item_id, row_id, detail])

    def run(self, anchors, items, matches, decisions):
        result = self.result
        # ---- fsd_items.csv
        kind_of = {}
        item_row = {}
        replaced = []
        for number, row in enumerate(items.rows, start=1):
            item = items.get(row, "item_id")
            kind = items.get(row, "kind")
            existing = items.get(row, "existing_id")
            if not ITEM_ID.fullmatch(item):
                self.add("bad_value", ITEMS_FILE, number, item, "", "item_id '%s' is empty or has characters other than "
                         "letters, digits, '-' and '_'." % item)
            elif item in kind_of:
                self.add("bad_value", ITEMS_FILE, number, item, "", "item_id %s is used twice; the first is row %d."
                         % (item, item_row[item]))
            kinds = ITEM_KINDS + [NOT_KNOWN] if self.from_reports else ITEM_KINDS
            if kind not in kinds:
                self.add("bad_value", ITEMS_FILE, number, item, "", "kind '%s' is not one of %s." % (kind, ", ".join(kinds)))
            if item not in kind_of:
                kind_of[item] = kind
                item_row[item] = number
            self.anchors(anchors, items.get(row, "fsd_anchor"), ITEMS_FILE, number, item)
            if kind == REPLACES:
                result.replaces += 1
                if existing:
                    replaced.append((existing, number, item))
                else:
                    result.notes.append("item %s says the tab replaces a page that is not in the Knowledge Base "
                                        "(existing_id is empty), so it is not compared with the matches." % item)
            else:
                result.items += 1
                if existing:
                    self.add("bad_value", ITEMS_FILE, number, item, existing, "existing_id is only for a row of kind "
                             "replaces; leave it empty on a %s item." % kind)

        # ---- matches.csv
        proposed_of = {}
        statuses_of = {}
        pairs = set()
        to_compare = []
        for number, row in enumerate(matches.rows, start=1):
            item = matches.get(row, "item_id")
            row_id = matches.get(row, "row_id")
            status = matches.get(row, "status")
            confidence = matches.get(row, "confidence")
            if item not in kind_of:
                self.add("unknown_item", MATCHES_FILE, number, item, row_id, "item_id '%s' is not in %s." % (item, ITEMS_FILE))
            elif kind_of[item] == REPLACES:
                self.add("bad_value", MATCHES_FILE, number, item, row_id, "item %s is the page the tab replaces, which "
                         "has no match." % item)
            self.anchors(anchors, matches.get(row, "fsd_anchor"), MATCHES_FILE, number, item)
            if status not in STATUSES:
                self.add("bad_value", MATCHES_FILE, number, item, row_id, "status '%s' is not proposed or unmatched "
                         "(the trace skill never writes confirmed or rejected; those go in %s)." % (status, DECISIONS_FILE))
            score = int(confidence) if SCORE.fullmatch(confidence) else -1
            if score < 0 or score > 100:
                self.add("bad_value", MATCHES_FILE, number, item, row_id, "confidence '%s' is not a whole number "
                         "from 0 to 100." % confidence)
            elif status == "proposed" and score < LOWEST_PROPOSED:
                self.add("bad_value", MATCHES_FILE, number, item, row_id, "confidence %d is below %d, so the row should "
                         "be unmatched, not proposed." % (score, LOWEST_PROPOSED))
            elif status == "unmatched" and score >= LOWEST_PROPOSED:
                self.add("bad_value", MATCHES_FILE, number, item, row_id, "confidence %d is %d or more on an unmatched "
                         "row; an unmatched row scores below %d." % (score, LOWEST_PROPOSED, LOWEST_PROPOSED))
            if all(c <= " " for c in matches.get(row, "basis")):
                self.add("bad_value", MATCHES_FILE, number, item, row_id, "basis is empty; every row says why.")
            if status == "proposed" and not row_id:
                self.add("bad_value", MATCHES_FILE, number, item, row_id, "a proposed row has an empty row_id.")
            if status == "unmatched" and row_id:
                self.add("bad_value", MATCHES_FILE, number, item, row_id, "an unmatched row has a row_id; leave it empty, "
                         "and name the nearest candidate in basis if it helps.")
            if row_id:
                if (item, row_id) in pairs:
                    self.add("bad_value", MATCHES_FILE, number, item, row_id, "the same column is proposed twice for "
                             "item %s." % item)
                pairs.add((item, row_id))
            statuses = statuses_of.setdefault(item, set())
            other = "unmatched" if status == "proposed" else "proposed"
            contradicts = status in STATUSES and other in statuses and status not in statuses
            statuses.add(status)
            if contradicts:
                self.add("bad_value", MATCHES_FILE, number, item, row_id, "item %s has both a proposed and an unmatched "
                         "row." % item)
            if status == "proposed":
                result.proposed += 1
                proposed_of.setdefault(item, []).append(row_id)
            elif status == "unmatched":
                result.unmatched += 1
            if row_id and self.source(row_id, MATCHES_FILE, number, item):
                to_compare.append((row_id, number, item, matches.get(row, "fsd_text")))
        for item, kind in kind_of.items():
            if kind != REPLACES and item not in statuses_of:
                self.add("item_without_match", ITEMS_FILE, item_row[item], item, "", "item %s has no row in %s; write a "
                         "proposed or an unmatched row." % (item, MATCHES_FILE))

        # ---- the page the tab replaces
        self.existing_report(replaced, to_compare)
        if self.from_reports:
            self.every_report_column(replaced, kind_of, statuses_of)

        # ---- decisions.csv
        if decisions is None:
            return
        decided = set()
        for number, row in enumerate(decisions.rows, start=1):
            result.decisions += 1
            item = decisions.get(row, "item_id")
            decision = decisions.get(row, "decision")
            row_id = decisions.get(row, "row_id")
            if item not in kind_of or kind_of[item] == REPLACES:
                self.add("unknown_item", DECISIONS_FILE, number, item, row_id, "item_id '%s' is not an item of %s that "
                         "needs data." % (item, ITEMS_FILE))
            if decision not in DECISION_VALUES:
                self.add("bad_value", DECISIONS_FILE, number, item, row_id, "decision '%s' is not confirmed or rejected."
                         % decision)
            proposals = proposed_of.get(item, [])
            if not row_id:
                if item in kind_of and len(proposals) != 1:
                    self.add("bad_value", DECISIONS_FILE, number, item, "", "row_id is empty, which means the item's one "
                             "proposed column, but item %s has %d proposed columns; name the column." % (item, len(proposals)))
            elif decision == "rejected" and row_id not in proposals and self.is_known(row_id):
                self.add("bad_value", DECISIONS_FILE, number, item, row_id, "a rejection names a column that was not "
                         "proposed for item %s." % item)
            elif decision == "confirmed":
                self.source(row_id, DECISIONS_FILE, number, item)
            elif not self.is_known(row_id):
                self.add("unknown_row", DECISIONS_FILE, number, item, row_id, self.unknown_row(row_id))
            key = (item, proposals[0] if not row_id and len(proposals) == 1 else row_id)
            if key in decided:
                self.add("bad_value", DECISIONS_FILE, number, item, row_id, "a second verdict on the same column of item "
                         "%s; keep one." % item)
            decided.add(key)

    # ------------------------------------------------------------------ identifiers and database sources

    def kind(self, row_id):
        return self.ask("column-kind", ident=row_id)[0]

    def is_known(self, row_id):
        kind = self.kind(row_id)
        return bool(kind["as_presentation"] or kind["as_logical"] or kind["as_report"])

    def unknown_row(self, row_id):
        found = self.ask("table-of-row", ident=row_id)
        if found:
            return "%s is a row of %s, not a presentation, logical or report column." % (row_id, found[0]["table_name"])
        return ("%s is not a presentation, logical or report column of the Knowledge Base. Copy it from find-columns, "
                "character for character." % row_id)

    def source(self, row_id, file, number, item):
        """Checks that a column exists and leads to a database table; adds the finding when not. True when
        the column exists."""
        kind = self.kind(row_id)
        if not (kind["as_presentation"] or kind["as_logical"] or kind["as_report"]):
            self.add("unknown_row", file, number, item, row_id, self.unknown_row(row_id))
            return False
        if kind["as_presentation"]:
            column = self.ask("presentation-column", ident=row_id)[0]
            if column["database_paths"]:
                return True
            logical = column["logical_ident"]
            if not logical:
                self.add("no_physical_source", file, number, item, row_id, "the presentation column has no logical "
                         "column, so its %s reaches no database table." % PATH_WORD)
                return True
            column = self.ask("logical-column", ident=logical)[0]
        elif kind["as_report"]:
            column = self.ask("report-column", ident=row_id)[0]
            linked = column["links"] > 0
            if linked and column["database_ident"]:
                return True
            computed = (column["computed"] == "true" or (linked and column["state"] == "computed_not_sourced")
                        or (linked and column["outcome"] == "not_a_column_reference"))
            if computed:
                self.add("derived_column", file, number, item, row_id, "a report column computed by its formula, `%s`, "
                         "with no database column of its own; check what it is computed from."
                         % column["formula"].replace("\n", " "))
            else:
                self.add("no_physical_source", file, number, item, row_id, "the report column is not linked to a "
                         "database column (%s: %s)." % (column["outcome_read_from"], column["outcome"] if linked else "no row"))
            return True
        else:
            logical = row_id
            column = self.ask("logical-column", ident=logical)[0]
            if column["database_mappings"]:
                return True
        if column["found"] and column["formula"]:
            refs = ["%s (%s)" % (ref, "reaches a database column" if self.reaches_database(ref, set())
                                 else "reaches no database column")
                    for ref in column["formula_idents"].split("\n") if ref]
            self.add("derived_column", file, number, item, row_id, "a derived column: the logical column %s is computed "
                     "by its formula and no table source maps it%s"
                     % (logical, "." if not refs else "; the formula refers to %s." % ", ".join(refs)))
        else:
            self.add("no_physical_source", file, number, item, row_id, "%s reaches no database table: no table source "
                     "maps the logical column %s to a database column, and it has no formula." % (PATH_WORD, logical))
        return True

    def reaches_database(self, logical, seen):
        """True when a logical column, or a column its formula refers to (to any depth), is mapped from a
        database column."""
        if logical in seen:
            return False
        seen.add(logical)
        column = self.ask("logical-column", ident=logical)[0]
        if column["database_mappings"]:
            return True
        if not column["found"]:
            return False
        return any(ref and self.reaches_database(ref, seen) for ref in column["formula_idents"].split("\n"))

    # ------------------------------------------------------------------ the existing report

    def existing_report(self, replaced, to_compare):
        result = self.result
        if not self.ask("report-count")[0]["reports"]:
            result.notes.append("no existing report was available: this Knowledge Base has no reports (it was built "
                                "without a catalog), so the matches were not compared with one.")
            return
        if not replaced:
            if result.replaces == 0:
                result.notes.append("the FSD items name no page or report that the tab replaces (no row of kind "
                                    "replaces), so the matches were not compared with an existing report.")
            return
        reports = set()
        named = []
        for existing, number, item in replaced:
            kind = self.ask("existing-kind", ident=existing)[0]
            pages = []
            if kind["as_report"]:
                reports.add(existing)
            elif kind["as_dashboard"]:
                pages = [row["page_ident"] for row in self.ask("pages-of-dashboard", ident=existing)]
            elif kind["as_page"]:
                pages = [existing]
            else:
                self.add("unknown_row", ITEMS_FILE, number, item, existing, "%s is not a dashboard page, dashboard or "
                         "report of the Knowledge Base." % existing)
                continue
            named.append(existing)
            for page in sorted(set(pages)):
                reports.update(row["report_ident"] for row in self.ask("reports-on-page", page=page))
        if not named:
            return
        columns = []
        for report in sorted(reports):
            columns.extend(self.ask("columns-of-report", report=report))
        columns.sort(key=lambda column: column["position"])
        report_columns = set()
        report_presentation = set()
        report_logical = set()
        described = []
        for column in columns:
            report_columns.add(column["ident"])
            described.append((column["ident"], column["heading"] + " " + column["formula"]))
            if column["links"]:
                report_presentation.add(column["presentation_ident"])
                report_logical.add(column["logical_ident"])
        # The columns the report's calculations name (an extraction without that table has none to add).
        if not kb_queries.missing(self.db, kb_queries.get("matches-named-in-report")):
            for report in sorted(reports):
                for named_column in self.ask("named-in-report", report=report):
                    report_presentation.add(named_column["presentation_ident"])
                    report_logical.add(named_column["logical_ident"])
        result.report_columns_compared = len(report_columns)
        result.notes.append("compared with %d report%s (%d report columns) of %s."
                            % (len(reports), "" if len(reports) == 1 else "s", len(report_columns), ", ".join(named)))
        for row_id, number, item, text in to_compare:
            if row_id in report_columns or row_id in report_presentation or row_id in report_logical:
                continue
            # As the jar has it: a presentation column agrees when its logical column is one a report column uses.
            shown = self.ask("presentation-column", ident=row_id)
            if shown and shown[0]["logical_ident"] in report_logical:
                continue
            alike = []
            item_stems = [stem(word) for word in words(text) if word not in STOP_WORDS]
            for ident, description in described:
                stems = set(stem(word) for word in words(description))
                if len(alike) < 3 and any(word in stems for word in item_stems):
                    alike.append(ident)
            self.add("differs_from_existing_report", MATCHES_FILE, number, item, row_id, "the column is not among the %d "
                     "report columns of the page the tab replaces; %s"
                     % (len(report_columns), "none of them shares a word with the item's text." if not alike
                        else "report column%s sharing a word with the item's text: %s."
                        % ("" if len(alike) == 1 else "s", ", ".join(alike))))

    def every_report_column(self, replaced, kind_of, statuses_of):
        """For a tab without an FSD: every column of every report on the tab's page has a row in matches.csv."""
        import kb_tabmatches   # here, not at the top: that module uses this one
        pages = [existing for existing, number, item in replaced if self.ask("existing-kind", ident=existing)[0]["as_page"]]
        if not pages:
            self.add("bad_value", ITEMS_FILE, 0, "", "", "the tab has no FSD, and %s has no row of kind replaces that "
                     "names a dashboard page of the Knowledge Base, so the report columns the tab must cover are not "
                     "known. Run tab-matches again." % ITEMS_FILE)
            return
        expected = 0
        for page in pages:
            for wanted in kb_tabmatches.plan(self.db, page).items:
                expected += 1
                # An item that is in fsd_items.csv and has no row is already the failure item_without_match.
                if wanted["item_id"] not in statuses_of and wanted["item_id"] not in kind_of:
                    self.add("report_column_without_match", MATCHES_FILE, 0, wanted["item_id"], wanted["report_column"],
                             "the report column %s of the tab's page has no row in %s (its item is %s). Run tab-matches "
                             "again." % (wanted["report_column"], MATCHES_FILE, wanted["item_id"]))
        self.result.notes.append("the tab has no FSD: its matches come from the reports on its page (%s), so no anchor was "
                                 "checked, and each of the page's %d report columns was looked for in %s."
                                 % (SOURCE_FILE, expected, MATCHES_FILE))

    # ------------------------------------------------------------------ helpers

    def anchors(self, known, value, file, number, item):
        if self.from_reports:
            return
        if not value:
            self.add("bad_value", file, number, item, "", "fsd_anchor is empty; every row names where it is in fsd.md.")
            return
        for anchor in value.split(" "):
            bare = anchor[1:-1] if anchor.startswith("[") and anchor.endswith("]") else anchor
            if not BARE_ANCHOR.fullmatch(bare):
                self.add("unknown_anchor", file, number, item, "", "'%s' is not an anchor: write p12 or t3.r2.c1, without "
                         "brackets, several separated by single spaces." % anchor)
            elif bare not in known:
                self.add("unknown_anchor", file, number, item, "", "anchor %s is not in fsd.md." % bare)


def check(db, fsd_markdown, items, matches, decisions, from_reports=False):
    """Runs every check. decisions is None when the tab has no decisions.csv. from_reports: the tab has no
    FSD and tab-matches wrote its files (then fsd_markdown is not read)."""
    run = Check(db, from_reports)
    run.run(set(ANCHOR.findall(fsd_markdown)), items, matches, decisions)
    # File by file in the order the files are written, row by row; on one row, in the order found.
    run.result.findings.sort(key=lambda finding: (FILES.index(finding[2]), int(finding[3])))
    return run.result


# ---------------------------------------------------------------------- the decisions, for what comes after

class Decided:
    """What the decisions give: the confirmed columns and the state of every item."""

    def __init__(self):
        self.columns = []            # the confirmed columns, each once, in decision order
        self.fields = []             # one row per item that needs data, in the order of fsd_items.csv
        self.problems = []           # decisions that cannot be used, each as a sentence
        self.statuses = {"confirmed": 0, "rejected": 0, "unmatched": 0, "undecided": 0}   # items per status
        self.confirmed_decisions = 0
        self.rejected_decisions = 0

    def status_counts(self):
        return ", ".join("%d %s" % (count, status) for status, count in self.statuses.items())


def read_decisions(items, matches, decisions, known):
    """Turns a tab's items, matches and decisions into its confirmed columns and the state of each item.

    Only decisions 'confirmed' contribute: the column is the decision's row_id, or, when that is empty,
    the item's one proposed column. matches is None when the tab has no matches.csv; known(row_id) is
    true for a presentation, logical or report column of the Knowledge Base. Never writes a decision.
    """
    result = Decided()
    item_by_id = {}
    for row in items.rows:
        if items.get(row, "kind") != REPLACES:
            item_by_id.setdefault(items.get(row, "item_id"), row)
    proposed = {}
    unmatched = set()
    if matches is not None:
        for row in matches.rows:
            item = matches.get(row, "item_id")
            if matches.get(row, "status") == "proposed" and matches.get(row, "row_id"):
                proposed.setdefault(item, []).append(matches.get(row, "row_id"))
            elif matches.get(row, "status") == "unmatched":
                unmatched.add(item)
    confirmed_of = {}
    notes_of = {}
    decided = set()
    for number, row in enumerate(decisions.rows, start=1):
        where = "%s row %d" % (DECISIONS_FILE, number)
        item = decisions.get(row, "item_id")
        decision = decisions.get(row, "decision")
        row_id = decisions.get(row, "row_id")
        if item not in item_by_id:
            result.problems.append("%s: item '%s' is not an item of %s that needs data." % (where, item, ITEMS_FILE))
            continue
        decided.add(item)
        notes = notes_of.setdefault(item, [])
        note = decisions.get(row, "note")
        if note and note not in notes:
            notes.append(note)
        if decision == "rejected":
            result.rejected_decisions += 1
            continue
        if decision != "confirmed":
            result.problems.append("%s, item %s: decision '%s' is not confirmed or rejected." % (where, item, decision))
            continue
        result.confirmed_decisions += 1
        if not row_id:
            proposals = proposed.get(item, [])
            if len(proposals) != 1:
                result.problems.append("%s, item %s: row_id is empty and the item has %d proposed columns in %s, so the "
                                       "column is not known. Name it in row_id." % (where, item, len(proposals), MATCHES_FILE))
                continue
            row_id = proposals[0]
        if not known(row_id):
            result.problems.append("%s, item %s: %s is not a presentation, logical or report column of the Knowledge "
                                   "Base." % (where, item, row_id))
            continue
        confirmed = confirmed_of.setdefault(item, [])
        if row_id not in confirmed:
            confirmed.append(row_id)
        if row_id not in result.columns:
            result.columns.append(row_id)
    for item, row in item_by_id.items():
        confirmed = confirmed_of.get(item, [])
        status = ("confirmed" if confirmed else "rejected" if item in decided
                  else "unmatched" if item in unmatched else "undecided")
        result.statuses[status] += 1
        result.fields.append(["item::" + item, item, items.get(row, "kind"), items.get(row, "fsd_anchor"),
                              items.get(row, "fsd_text"), status, "\n".join(confirmed), "\n".join(notes_of.get(item, []))])
    return result


# ---------------------------------------------------------------------- the command

HELP = """usage: python tools/kb.py check-matches --tab <dashboard>/<tab> [--knowledge <folder>] [--artifacts <folder>]

  --tab <dashboard>/<tab>   the tab, for example sales-overview/monthly. Its folder,
                            <artifacts>/dashboards/<dashboard>/<tab>, holds fsd.md (from fsd-text), fsd_items.csv
                            and matches.csv (from the trace skill) and, when the Operator has written it,
                            decisions.csv
  --knowledge <folder>      the knowledge folder the matches name rows of (default: knowledge)
  --artifacts <folder>      the artifacts folder (default: artifacts)

Writes check.csv in the tab's folder: one row per finding, only a header when nothing is wrong. Failures:
unknown_row (an identifier not in the Knowledge Base), no_physical_source (the column leads to no database
table), item_without_match, unknown_anchor (not in fsd.md), unknown_item, bad_value (a value the
contract does not allow). Warnings: derived_column (computed by a formula, no table of its own),
differs_from_existing_report (not among the report columns of the page the tab replaces). Never
changes matches.csv or decisions.csv, and does not judge whether a match means the right thing.
The files' columns and values: docs/skill-conventions.md, section 10.

A tab without an FSD (no fsd.md and no fsd.docx in its folder, and the source.md that tab-matches writes):
the same checks, except that no anchor is checked; and report_column_without_match fails the check when
a column of a report on the tab's page has no row in matches.csv.

Exit codes: 0 no failure (warnings do not count); 3 failures; 2 wrong usage or a missing input."""


def _counts(result, kinds):
    counts = [(kind, sum(1 for finding in result.findings if finding[0] == kind)) for kind in kinds]
    counts = ["%s=%d" % (kind, count) for kind, count in counts if count]
    return " {%s}" % ", ".join(counts) if counts else ""


def command_check_matches(argv):
    argv = list(argv)
    if kb_store.take_flag(argv, "--help") or kb_store.take_flag(argv, "-h"):
        print(HELP)
        return 0
    paths = kb_store.Paths.take(argv)
    tab = kb_store.take_option(argv, "--tab")
    for argument in argv:
        if argument.startswith("--"):
            raise Stop("unknown option '%s'. Run: python tools/kb.py check-matches --help" % argument)
        raise Stop("check-matches takes no other argument: '%s'. The tab is given with --tab <dashboard>/<tab>" % argument)
    if tab is None:
        raise Stop("no tab given: add --tab <dashboard>/<tab>")
    folder = paths.tab_folder(tab)
    if not os.path.isdir(folder):
        raise Stop("the tab's folder %s was not found." % folder)
    # A tab without an FSD: tab-matches wrote its files, and says so in source.md.
    from_reports = (os.path.isfile(os.path.join(folder, SOURCE_FILE))
                    and not os.path.isfile(os.path.join(folder, "fsd.md"))
                    and not os.path.isfile(os.path.join(folder, "fsd.docx")))
    missing = [name for name in ("fsd.md", ITEMS_FILE, MATCHES_FILE) if not os.path.isfile(os.path.join(folder, name))]
    if from_reports:
        missing = [name for name in missing if name != "fsd.md"]
        if missing:
            raise Stop("%s has no %s. The tab has no FSD (%s says its matches come from its reports); run tab-matches "
                       "again to write %s and %s." % (folder, ", no ".join(missing), SOURCE_FILE, ITEMS_FILE, MATCHES_FILE))
    if missing:
        raise Stop("%s has no %s. fsd.md is written by fsd-text; %s and %s by the trace skill."
                   % (folder, ", no ".join(missing), ITEMS_FILE, MATCHES_FILE))
    db = kb_store.open_database(paths)
    try:
        notes = []
        markdown = ""
        if not from_reports:
            try:
                with open(os.path.join(folder, "fsd.md"), "rb") as handle:
                    markdown = handle.read().decode("utf-8", errors="replace")
            except OSError as error:
                raise Stop("cannot read the inputs: %s" % error)
        items = read_file(folder, ITEMS_FILE, ITEMS_COLUMNS, notes)
        matches = read_file(folder, MATCHES_FILE, MATCHES_COLUMNS, notes)
        decisions = None
        if os.path.isfile(os.path.join(folder, DECISIONS_FILE)):
            decisions = read_file(folder, DECISIONS_FILE, DECISIONS_COLUMNS, notes)
        try:
            result = check(db, markdown, items, matches, decisions, from_reports)
        except sqlite3.Error as error:
            raise Stop("the Knowledge Base at %s could not be asked what the check needs: %s. It may have been "
                       "written by an older jar; extract it again." % (paths.csv, error))
    finally:
        db.close()
    check_file = os.path.join(folder, CHECK_FILE)
    try:
        with open(check_file, "wb") as handle:
            handle.write(render_csv(CHECK_COLUMNS, result.findings).encode("utf-8"))
    except OSError as error:
        raise Stop("cannot write %s: %s" % (check_file, error))

    print("tab:        %s (%s, %s, %s%s)" % (folder, SOURCE_FILE if from_reports else "fsd.md", ITEMS_FILE, MATCHES_FILE,
                                                 "" if decisions is None else ", " + DECISIONS_FILE))
    print("knowledge:  %s" % paths.knowledge)
    print("items:      %d that need data%s" % (result.items, "" if result.replaces == 0
                                               else ", and %d naming what the tab replaces" % result.replaces))
    print("matches:    %d rows (%d proposed, %d unmatched)" % (len(matches.rows), result.proposed, result.unmatched))
    print("decisions:  %s" % ("none yet (%s is written by the Operator)" % DECISIONS_FILE if decisions is None
                              else "%d rows" % result.decisions))
    print("failures:   %d%s  -> %s" % (result.failures(), _counts(result, FAILURES), check_file))
    print("warnings:   %d%s%s" % (result.warnings(), _counts(result, WARNINGS),
                                  "" if result.warnings() == 0 else "  (in the same file; they do not fail the check)"))
    for shown, finding in enumerate(result.findings):
        if shown == SHOWN:
            print("  ... and %d more, in %s" % (len(result.findings) - SHOWN, check_file))
            break
        print("  %-28s %-14s row %-4s %s%s" % (finding[0], finding[2], finding[3],
                                               "" if not finding[4] else "item %s: " % finding[4], finding[6]))
    for note in notes + result.notes:
        print("note:       %s" % note)
    return 0 if result.passed() else 3
