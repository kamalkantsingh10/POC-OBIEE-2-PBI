"""tab-matches: the matches of a tab that is migrated as it is, taken from the reports placed on it.

For such a tab the existing report is the specification (FR-28): no FSD is needed. The command finds
the dashboard page the tab stands for, and writes into the tab's folder

    fsd_items.csv   one item per report column, and one row of kind replaces that names the page
    matches.csv     one row per report column: the presentation column it uses, proposed with
                    confidence 100, or unmatched with the reason the Knowledge Base gives
    source.md       says that the matches come from the reports, and from which

in the columns of docs/skill-conventions.md, section 10. Nothing is guessed and no formula is taken
apart: a report column the extractor did not link is unmatched, with its formula quoted. The command
never writes decisions.csv, which is the Operator's, and refuses a tab that has an FSD, whose matches
the trace skill writes. The same Knowledge Base gives the same bytes.

What it needs of the Knowledge Base it asks through the predefined queries tools/queries/tabmatches-*.sql;
this module names no table and no column of the Knowledge Base.
"""
import os
import sqlite3

import kb_matches
import kb_queries
import kb_store
from kb_citations import cite
from kb_store import Stop

SOURCE_FILE = "source.md"
FSD_FILES = ["fsd.md", "fsd.docx"]
PAGE_ITEM = "page"            # the item_id of the row of kind replaces
LINKED_CONFIDENCE = "100"     # the report itself uses the column: nothing is inferred from a name
UNLINKED_CONFIDENCE = "0"
NAMED_CONFIDENCE = "90"      # the report's own formula names the column; the calculation over it is rebuilt
SOURCE_LINE = "Matches: from the reports placed on the tab (no FSD); written by python tools/kb.py tab-matches"


def ask(db, name, **parameters):
    """The rows of one predefined query, each as a dictionary by the names the query gives its columns."""
    try:
        names, rows = kb_queries.run(db, "tabmatches-" + name, parameters)
    except sqlite3.Error as error:
        raise Stop("the Knowledge Base could not be asked what tab-matches needs (%s): %s. It may have been "
                   "written by an older jar; extract it again." % (name, error))
    return [dict(zip(names, ("" if value is None else value for value in row))) for row in rows]


# ---------------------------------------------------------------------- the page a tab stands for

def tab_of(page):
    """<dashboard>/<tab>, the folder names of a page's dashboard and of the page."""
    return kb_store.folder_name(page["owner_label"]) + "/" + kb_store.folder_name(page["label"])


def describe_page(page):
    return '"%s" / "%s" %s' % (page["owner_label"], page["label"], cite(page["ident"]))


def split_tab(tab):
    parts = [part for part in tab.replace("\\", "/").split("/") if part]
    if len(parts) != 2:
        raise Stop("--tab is given as <dashboard>/<tab>, for example sales-overview/monthly")
    return kb_store.folder_name(parts[0]), kb_store.folder_name(parts[1])


def find_page(db, tab, knowledge):
    """The one dashboard page whose dashboard and name give the tab's folder names."""
    dashboard, name = split_tab(tab)
    wanted = dashboard + "/" + name
    pages = ask(db, "pages")
    found = [page for page in pages if tab_of(page) == wanted]
    if len(found) == 1:
        return found[0]
    if found:
        raise Stop("%d dashboard pages give the folder name %s, so the tab does not say which is meant: %s. "
                   "One folder cannot hold both; tell the owner of the project."
                   % (len(found), wanted, "; ".join(describe_page(page) for page in found)))
    if not pages:
        raise Stop("the Knowledge Base at %s has no dashboard page (it was built without a catalog), so no tab "
                   "can take its matches from a report." % knowledge)
    same = sorted(set(tab_of(page) for page in pages if tab_of(page).startswith(dashboard + "/")))
    if same:
        raise Stop("no dashboard page gives the folder name %s. The tabs of %s: %s" % (wanted, dashboard, ", ".join(same)))
    every = sorted(set(tab_of(page) for page in pages))
    raise Stop("no dashboard page gives the folder name %s. %s: %s%s"
               % (wanted, "The tabs" if len(every) <= 20 else "The first 20 of %d tabs" % len(every), ", ".join(every[:20]),
                  "" if len(every) <= 20 else ". Every tab: python tools/kb.py tab-matches --list"))


# ---------------------------------------------------------------------- what a page gives

class Plan:
    """What the reports of one page give: the rows to write, and what was left out and why."""

    def __init__(self):
        self.reports = []         # (row identifier, name, catalog path, columns), each report once, in page order
        self.not_found = []       # (reference as written, how it resolved): a report that is not in the Knowledge Base
        self.prompts = 0          # dashboard prompts on the page
        self.items = []           # one dictionary per report column, in the order of the page and of each report

    def proposed(self):
        return sum(1 for item in self.items if item["status"] == "proposed")


def _number(text, ordinal):
    return text if text.isdigit() and text.isascii() else str(ordinal)


def _has_name(text):
    return any(("a" <= c <= "z") or ("0" <= c <= "9") for c in text.lower())


def plan(db, page_ident):
    """The items and matches of the page with this row identifier. The same page gives the same plan."""
    result = Plan()
    reports = []
    for placed in ask(db, "placements", page=page_ident):
        if placed["what"] == "report":
            if placed["report_ident"] not in [report["report_ident"] for report in reports]:
                reports.append(placed)
        elif placed["what"] == "report not found":
            result.not_found.append((placed["reference"], placed["outcome"] or "not recorded"))
        elif placed["what"] == "dashboard prompt":
            result.prompts += 1

    # The first part of an item's identifier: the report's name as a folder name; its catalog path when two
    # reports of the page have names that give the same one, or the name has no letter and no digit.
    by_name = {}
    for report in reports:
        by_name.setdefault(kb_store.folder_name(report["report_label"]), []).append(report)
    prefix = {}
    for report in reports:
        name = kb_store.folder_name(report["report_label"])
        if len(by_name[name]) > 1 or not _has_name(report["report_label"]):
            name = kb_store.folder_name(report["report_path"])
        prefix[report["report_ident"]] = name
    for name in sorted(set(prefix.values())):
        same = [ident for ident in prefix if prefix[ident] == name]
        if len(same) > 1:
            raise Stop("the reports %s are placed on one page and their names and catalog paths give the same item "
                       "name, %s, so their columns cannot be told apart in matches.csv; tell the owner of the project."
                       % (" and ".join(same), name))

    used = {}
    for report in reports:
        columns = ask(db, "columns", report=report["report_ident"])
        result.reports.append((report["report_ident"], report["report_label"], report["report_path"], len(columns)))
        for ordinal, column in enumerate(columns):
            item_id = "%s-c%s-%s" % (prefix[report["report_ident"]], _number(column["block"], 0),
                                     _number(column["position"], ordinal))
            if item_id in used:
                raise Stop("the report columns %s and %s both give the item name %s; the Knowledge Base holds two "
                           "columns at one position of one report. Extract it again." % (used[item_id], column["ident"], item_id))
            used[item_id] = column["ident"]
            item = _item(item_id, report, column)
            if item["status"] == "unmatched" and item["kind"] == "calculation":
                item["named"] = named_columns(db, column["ident"])
                if item["named"]:
                    item["status"] = "proposed"
            result.items.append(item)
    return result


def named_columns(db, column_ident):
    """The presentation columns a calculation names, as the extractor linked them; none when the Knowledge Base
    has no table of such uses (an older extraction)."""
    if kb_queries.missing(db, kb_queries.get("tabmatches-named")):
        return []
    return ask(db, "named", column=column_ident)


def _item(item_id, report, column):
    formula = column["formula"]
    has_formula = any(c > " " for c in formula)
    quoted = "`%s`" % formula
    linked = bool(column["linked"])
    if column["heading"]:
        text, text_is = column["heading"], ""
    elif linked and column["column_label"]:
        text, text_is = column["column_label"], "the report gives no caption of its own, so the text is the column's name"
    elif has_formula:
        text, text_is = formula, "the report gives no caption of its own, so the text is the formula"
    else:
        text, text_is = "(no caption and no formula)", ""
    where = 'report column %s of report "%s"' % (column["ident"], report["report_path"])
    if linked:
        parts = ["existing report: %s uses this column" % where,
                 "its formula is %s, and %s" % (quoted, column["how"]) if has_formula else column["how"]]
        if column["caution"]:
            parts.append(column["caution"])
    else:
        parts = ["existing report: %s is not linked to the repository" % where,
                 "%s (%s: %s)" % (column["reason"], column["outcome_read_from"], column["outcome"])]
        if has_formula:
            parts.append("its formula is %s" % quoted)
    if text_is:
        parts.append(text_is)
    return {"item_id": item_id, "kind": column["kind"], "text": text, "report_column": column["ident"],
            "row_id": column["column_ident"] if linked else "",
            "confidence": LINKED_CONFIDENCE if linked else UNLINKED_CONFIDENCE,
            "basis": "; ".join(parts) + ".", "status": "proposed" if linked else "unmatched",
            "outcome": "linked" if linked else column["outcome"], "where": where, "formula": quoted if has_formula else ""}


# ---------------------------------------------------------------------- the files

def items_csv(page, result):
    rows = [[PAGE_ITEM, kb_matches.REPLACES, "", "%s / %s" % (page["owner_label"], page["label"]), page["ident"]]]
    rows += [[item["item_id"], item["kind"], "", item["text"], ""] for item in result.items]
    return kb_matches.render_csv(kb_matches.ITEMS_COLUMNS, rows)


def matches_csv(result):
    rows = []
    for item in result.items:
        if not item.get("named"):
            rows.append([item["item_id"], "", item["text"], item["row_id"], item["confidence"], item["basis"], item["status"]])
            continue
        count = len(item["named"])
        for named in item["named"]:
            times = str(named["times"])
            basis = ("existing report: %s is a calculation, its formula is %s; it is computed from %d column%s the formula "
                     "names, of which this is one, %s (named %s time%s, linked by the extractor as written); the "
                     "calculation itself is rebuilt in the design"
                     % (item["where"], item["formula"], count, "" if count == 1 else "s", cite(named["column_ident"]),
                        times, "" if times == "1" else "s"))
            rows.append([item["item_id"], "", item["text"], named["column_ident"], NAMED_CONFIDENCE, basis + ".", "proposed"])
    return kb_matches.render_csv(kb_matches.MATCHES_COLUMNS, rows)


def outcome_counts(result):
    """Why the unmatched rows are unmatched: (the value the Knowledge Base records, how many rows), most first."""
    counts = {}
    for item in result.items:
        if item["status"] == "unmatched":
            counts[item["outcome"]] = counts.get(item["outcome"], 0) + 1
    return sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))


def source_md(tab, page, knowledge, result):
    lines = [SOURCE_LINE, "",
             "Tab: %s" % tab,
             "Dashboard page: %s" % describe_page(page),
             "Knowledge Base: %s" % knowledge.replace("\\", "/"),
             "Reports: %d" % len(result.reports)]
    for ident, label, path, columns in result.reports:
        lines.append('- "%s" %s, %d column%s' % (label, cite(ident), columns, "" if columns == 1 else "s"))
    lines.append("Report columns: %d (%d proposed, %d unmatched)"
                 % (len(result.items), result.proposed(), len(result.items) - result.proposed()))
    for outcome, count in outcome_counts(result):
        lines.append("- unmatched, %s: %d" % (outcome, count))
    if result.not_found:
        lines.append("Reports the page places that are not in the Knowledge Base, whose columns are therefore not in "
                     "matches.csv: %d" % len(result.not_found))
        for reference, outcome in result.not_found:
            lines.append("- %s (%s)" % (reference.replace("\n", " "), outcome))
    if result.prompts:
        lines.append("Dashboard prompts on the page: %d (a prompt restricts the reports; it is not a column and has no row)"
                     % result.prompts)
    return "\n".join(lines) + "\n"


def write_file(path, text):
    """Writes through a temporary file beside it; a file that already holds these bytes is left alone."""
    data = text.encode("utf-8")
    try:
        if os.path.isfile(path):
            with open(path, "rb") as handle:
                if handle.read() == data:
                    return False
        partial = path + ".writing"
        with open(partial, "wb") as handle:
            handle.write(data)
        os.replace(partial, path)
    except OSError as error:
        raise Stop("cannot write %s: %s" % (path, error.strerror or error))
    return True


# ---------------------------------------------------------------------- the command

HELP = """usage: python tools/kb.py tab-matches --tab <dashboard>/<tab> [--knowledge <folder>] [--artifacts <folder>]
       python tools/kb.py tab-matches --list [--knowledge <folder>] [--artifacts <folder>]

For a tab that is migrated as it is: writes its matches from the reports placed on it. No FSD is needed.

  --tab <dashboard>/<tab>   the tab, by the folder names of the dashboard's name and of the page's name
                            (lower case, every run of other characters one hyphen): the page "Page One" of
                            the dashboard "Sales Overview" is sales-overview/page-one
  --list                    list every tab the Knowledge Base has, with its dashboard and page, the number
                            of reports on it, and whether its folder has an FSD or matches from reports
  --knowledge <folder>      the knowledge folder (default: knowledge)
  --artifacts <folder>      the artifacts folder (default: artifacts)

Writes, in <artifacts>/dashboards/<dashboard>/<tab>/:
  fsd_items.csv   one item per column of every report on the page (item_id <report>-c<block>-<position>,
                  for example every-outcome-c0-3), and the row "page" of kind replaces, which names the page
  matches.csv     one row per item. A report column the extractor linked to a presentation column is
                  proposed with that column and confidence 100; any other is unmatched, with confidence 0
                  and the reason the Knowledge Base records. fsd_anchor is empty; fsd_text is the caption
                  the report shows (the column's name, or else the formula, when it gives none); basis
                  names the report column and quotes its formula
  source.md       says that the matches come from the reports, and lists them

Nothing is guessed. A report column that is a calculation gets one proposed row (confidence 90) per
presentation column its formula names, as the extractor linked them; with none linked it is unmatched, with
its formula in basis. A report placed twice is taken once. decisions.csv is the Operator's and is never
written or changed. The same Knowledge Base gives the same bytes. Then run check-matches --tab.

It refuses a tab whose folder has fsd.md or fsd.docx: the trace skill writes that tab's matches.

Exit codes: 0 written; 3 the page places no report of the Knowledge Base, nothing written; 2 wrong usage,
no such page, two pages with the same folder names, or a tab that has an FSD."""


def tab_state(folder):
    if any(os.path.isfile(os.path.join(folder, name)) for name in FSD_FILES):
        return "has an FSD"
    if os.path.isfile(os.path.join(folder, SOURCE_FILE)):
        return "matches from reports"
    return "nothing written"


def list_tabs(db, paths):
    pages = ask(db, "pages")
    print("tabs: %d dashboard pages in %s" % (len(pages), paths.knowledge))
    if not pages:
        print("note: this Knowledge Base has no dashboard page (it was built without a catalog).")
        return 0
    count = {}
    for page in pages:
        count[tab_of(page)] = count.get(tab_of(page), 0) + 1
    for page in pages:
        tab = tab_of(page)
        print("%s  %s  reports: %s  (%s)%s" % (tab, describe_page(page), page["reports"], tab_state(paths.tab_folder(tab)),
                                              "" if count[tab] == 1 else "  PROBLEM: %d pages give this folder name" % count[tab]))
    return 0


def command_tab_matches(argv):
    argv = list(argv)
    if kb_store.take_flag(argv, "--help") or kb_store.take_flag(argv, "-h"):
        print(HELP)
        return 0
    paths = kb_store.Paths.take(argv)
    tab = kb_store.take_option(argv, "--tab")
    listing = kb_store.take_flag(argv, "--list")
    for argument in argv:
        if argument.startswith("--"):
            raise Stop("unknown option '%s'. Run: python tools/kb.py tab-matches --help" % argument)
        raise Stop("tab-matches takes no other argument: '%s'. The tab is given with --tab <dashboard>/<tab>" % argument)
    if listing:
        if tab is not None:
            raise Stop("give --tab or --list, not both")
        db = kb_store.open_database(paths)
        try:
            return list_tabs(db, paths)
        finally:
            db.close()
    if tab is None:
        raise Stop("no tab given: add --tab <dashboard>/<tab>, or --list to see the tabs")
    tab = "/".join(split_tab(tab))
    folder = paths.tab_folder(tab)
    for name in FSD_FILES:
        if os.path.isfile(os.path.join(folder, name)):
            raise Stop("%s has %s: this tab has an FSD, and the trace skill writes this tab's matches. tab-matches "
                       "writes them only for a tab that is migrated as it is." % (folder, name))
    if not os.path.isfile(os.path.join(folder, SOURCE_FILE)):
        theirs = [name for name in (kb_matches.ITEMS_FILE, kb_matches.MATCHES_FILE) if os.path.isfile(os.path.join(folder, name))]
        if theirs:
            raise Stop("%s has %s and no %s, so tab-matches did not write %s and will not replace %s. Move the "
                       "file%s away first." % (folder, " and ".join(theirs), SOURCE_FILE, "them" if len(theirs) > 1 else "it",
                                               "them" if len(theirs) > 1 else "it", "s" if len(theirs) > 1 else ""))
    db = kb_store.open_database(paths)
    try:
        page = find_page(db, tab, paths.knowledge)
        result = plan(db, page["ident"])
    finally:
        db.close()
    print("tab:        %s" % folder)
    print("page:       %s, position %s" % (describe_page(page), page["position"]))
    print("knowledge:  %s" % paths.knowledge)
    if not result.reports:
        print("reports:    none of the Knowledge Base is placed on this page%s%s"
              % ("" if not result.prompts else "; it places %d dashboard prompt%s" % (result.prompts, "" if result.prompts == 1 else "s"),
                 "" if not result.not_found else "; %d reference%s to a report did not lead to one"
                 % (len(result.not_found), "" if len(result.not_found) == 1 else "s")))
        for reference, outcome in result.not_found:
            print("note:       the page places %s, which is not in the Knowledge Base (%s)." % (reference.replace("\n", " "), outcome))
        print("Nothing was written: with no report there is no column to match. If the tab is to be built all the "
              "same, it needs an FSD and the trace skill.")
        return 3
    try:
        os.makedirs(folder, exist_ok=True)
    except OSError as error:
        raise Stop("cannot make the folder %s: %s" % (folder, error.strerror or error))
    written = [write_file(os.path.join(folder, kb_matches.ITEMS_FILE), items_csv(page, result)),
               write_file(os.path.join(folder, kb_matches.MATCHES_FILE), matches_csv(result)),
               write_file(os.path.join(folder, SOURCE_FILE), source_md(tab, page, paths.knowledge, result))]
    print("reports:    %d: %s" % (len(result.reports), ", ".join('"%s" (%d column%s)' % (label, columns, "" if columns == 1 else "s")
                                                                 for _, label, _, columns in result.reports)))
    print("matches:    %d rows (%d proposed, %d unmatched)  -> %s"
          % (len(result.items), result.proposed(), len(result.items) - result.proposed(),
             os.path.join(folder, kb_matches.MATCHES_FILE)))
    for outcome, count in outcome_counts(result):
        print("  unmatched, %s: %d" % (outcome, count))
    print("also:       %s (the items) and %s%s" % (kb_matches.ITEMS_FILE, SOURCE_FILE,
                                                  "" if any(written) else "; all three already held exactly this"))
    for reference, outcome in result.not_found:
        print("note:       the page places %s, which is not in the Knowledge Base (%s); its columns are not in the matches."
              % (reference.replace("\n", " "), outcome))
    if result.prompts:
        print("note:       the page has %d dashboard prompt%s; a prompt restricts the reports and has no row."
              % (result.prompts, "" if result.prompts == 1 else "s"))
    decisions = os.path.join(folder, kb_matches.DECISIONS_FILE)
    print("decisions:  %s" % ("%s is there and was not touched" % decisions if os.path.isfile(decisions)
                              else "none yet (%s is the Operator's; no program writes it)" % kb_matches.DECISIONS_FILE))
    print("next:       python tools/kb.py check-matches --tab %s" % tab)
    return 0
