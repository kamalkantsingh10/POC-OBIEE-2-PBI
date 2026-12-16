"""status: where every subject area and every tab stands (story 7.7, FR-30, Architecture AD-24, AD-27).

    python tools/kb.py status

Writes artifacts/status.csv: one row per subject area and one per tab (a dashboard page) of the Knowledge
Base, so that work not started is listed too, and one row per folder under artifacts/subject-areas/ or
artifacts/dashboards/<dashboard>/ that matches nothing of the Knowledge Base. Every value is worked out
from the files that exist and their status lines; nothing in the table is edited by hand, and the same
files give the same bytes (no clock is read).

What it needs of the Knowledge Base it asks through predefined queries: stocktake-20-subject-areas,
stocktake-60-order and stocktake-62-tabs-freed (the order of work), tabmatches-pages (the tabs, whose folders
are found as tab-matches finds them) and status-10-tab-subject-areas. This module names no table and no
column of the Knowledge Base.
"""
import os
import re
import sqlite3

import kb_assemble
import kb_matches
import kb_queries
import kb_stocktake
import kb_store
import kb_tabmatches
from kb_doccheck import REVIEWED as REVIEWED_LINE
from kb_doccheck import STATUS_DRAFT
from kb_store import Stop

FILE = "status.csv"
MEPIC_FILE = "mepic.md"       # in a subject area's folder, or in a dashboard's (Story 8.14)
STORY_FOLDER = "mepic"        # beside it: one story file per story started

AREAS_FOLDER = "subject-areas"
TABS_FOLDER = "dashboards"

# The documents whose status lines are read.
AS_IS = "as-is.md"
MODEL = "to-be-model.md"
TEST_PLAN = "test-plan.md"
TAB_DESIGN = "to-be-tab.md"
TRACE_STATUS = "trace-status.md"
TRACE_QUESTIONS = "trace-questions.md"
AREA_DOCUMENTS = [AS_IS, MODEL, TEST_PLAN]                 # the open questions of a subject area are summed over these
TAB_DOCUMENTS = [TRACE_QUESTIONS, TAB_DESIGN, TEST_PLAN]   # and of a tab over these

SUBJECT_AREA = "subject area"
TAB = "tab"

# The states of a document, from its line 1.
NONE = "none"
DRAFT = "draft"
REVIEWED = "reviewed"
CHANGED = "changed since review"
UNKNOWN = "unknown"
DOCUMENT_STATES = [NONE, DRAFT, REVIEWED, CHANGED, UNKNOWN]
_REST = "[^\n\r\x85  ]*"
CHANGED_LINE = re.compile("Status: changed since review([^A-Za-z0-9]" + _REST + ")?")

# The states of a tab's matches and decisions.
FROM_REPORTS = "from reports"
FROM_FSD = "from an FSD"
MATCH_STATES = [NONE, FROM_REPORTS, FROM_FSD]
SOME = "some"
ALL = "all"
DECISION_STATES = [NONE, SOME, ALL, UNKNOWN]

COLUMNS = ["kind", "name", "folder", "order_step", "as_is", "design", "test_plan", "build", "open_questions", "open_findings",
           "tabs", "tabs_designed", "matches", "match_review", "decisions", "items_decided", "unresolved_fields",
           "subject_areas", "waits_for", "mepic", "next_step", "agent", "menu_item", "notes"]

# ---------------------------------------------------------------------- the next step, and whom to ask

# Our agents (Architecture AD-39): copies of BMad's analyst, architect, product manager and developer.
ANALYST = "Kattappa"
ARCHITECT = "Sivagami"
PRODUCT_MANAGER = "Bhallaladeva"
DEVELOPER = "Baahubali"
TEAM = "the team"           # building is not a step of the assistant: the MEPIC's stories say who

# The one table of next steps: key -> (the step in words, our agent, the item of its menu, stories 7.8 and 8.13).
# The steps are named as the obiee-migration skill (and our agents' menus) name them: "Take stock of the estate", "Describe a subject area",
# "Review a document", "Trace a tab", "Record decisions on a tab's matches", "Design a subject area", "Design a
# tab", "Write a test plan for a subject area or a tab", "Create dummy data for a subject area", "Write a MEPIC with its stories", "Show where
# everything stands", "Take in answers to open questions, and closings of findings". The obiee-migration's
# numbers change, so no number is named here.
STEPS = {
    "describe": ("describe the subject area", ANALYST, "Describe a subject area"),
    "review as-is": ("review the as-is document", ANALYST, "Review a document"),
    "design area": ("design the subject area", ARCHITECT, "Design a subject area"),
    "review design": ("review the shared design", ARCHITECT, "Review a document"),
    "review changed design": ("review the shared design again: it changed since its review", ARCHITECT, "Review a document"),
    "area test plan": ("write the subject area's test plan", ARCHITECT, "Write a test plan for a subject area or a tab"),
    "review area test plan": ("review the subject area's test plan", ARCHITECT, "Review a document"),
    "area mepic": ("put the subject area in a MEPIC", PRODUCT_MANAGER, "Write a MEPIC with its stories"),
    "area build": ("build the semantic layer from the reviewed design, story by story", DEVELOPER, "Do a MEPIC story"),
    "area partly built": ("go on with the MEPIC's stories: items of the design are still to do (build/to-do.csv)",
                          DEVELOPER, "Do a MEPIC story"),
    "area settle build": ("settle the placeholders and findings of the build (build/placeholders.csv, build/model-check.csv), "
                          "then build again", DEVELOPER, "Build the semantic layer"),
    "area done": ("deploy the semantic layer (build/DEPLOY.md), compare it with OBIEE, exactly equal, and sign it off; "
                  "only then build its dashboard reports", TEAM, ""),
    "area unused": ("none: no tab uses this subject area, so there is nothing to design", "", ""),
    "trace fsd": ("trace the tab from its FSD", PRODUCT_MANAGER, "Trace a tab"),
    "trace or take": ("trace the tab or take its matches from its reports", PRODUCT_MANAGER, "Trace a tab"),
    "review matches": ("review the matches of the FSD", PRODUCT_MANAGER, "Review a document"),
    "decide": ("record decisions on the matches", PRODUCT_MANAGER, "Record decisions on a tab's matches"),
    "wait design": ("wait for the shared design of: %s", ARCHITECT, "Design a subject area"),
    "wait review": ("wait for the review of the shared design of: %s", ARCHITECT, "Review a document"),
    "design tab": ("design the tab", PRODUCT_MANAGER, "Design a tab"),
    "review tab design": ("review the tab's design", PRODUCT_MANAGER, "Review a document"),
    "resolve": ("resolve the tab's unresolved fields, then design the tab again", PRODUCT_MANAGER, "Design a tab"),
    "tab test plan": ("write the tab's test plan", ARCHITECT, "Write a test plan for a subject area or a tab"),
    "review tab test plan": ("review the tab's test plan", ARCHITECT, "Review a document"),
    "tab mepic": ("put the tab in a MEPIC", PRODUCT_MANAGER, "Write a MEPIC with its stories"),
    "tab done": ("build the report, run its test plan and sign it off (the documents are all reviewed)", TEAM, ""),
    "not known": ("not in the Knowledge Base: rename or remove the folder, or extract the Knowledge Base again", "", ""),
}

HELP = """usage: python tools/kb.py status [--knowledge <folder>] [--artifacts <folder>]

Writes <artifacts>/status.csv, where every subject area and every tab stands, and prints a summary: the
states counted, and the next five steps in the stocktake's proposed order of work (by name where there is
none). The table is worked out again on every run from the files and their status lines; nobody edits it.

Rows: one per subject area and one per tab (dashboard page) of the Knowledge Base, work not started
included; then one per folder under <artifacts>/subject-areas/ or <artifacts>/dashboards/<dashboard>/ that
matches no subject area or tab (next_step says "not in the Knowledge Base"). Columns:

  kind               subject area | tab
  name               the subject area; for a tab "<dashboard> / <page>"; empty for a folder of nothing
  folder             the folder under <artifacts>: "subject-areas/<area>" or "dashboards/<dashboard>/<tab>"
  order_step         the step of the stocktake's proposed order (a subject area's step; the step that frees a tab)
  as_is              subject area: as-is.md none | draft | reviewed
  design             subject area: to-be-model.md none | draft | reviewed | changed since review
                     tab: to-be-tab.md none | draft | reviewed
  test_plan          test-plan.md none | draft | reviewed
  open_questions     open questions summed over the documents (subject area: as-is.md, to-be-model.md,
                     test-plan.md; tab: trace-questions.md, to-be-tab.md, test-plan.md)
  open_findings      subject area: the open findings (F<n>) of as-is.md
  tabs               subject area: the tabs that depend on it (empty when the Knowledge Base has no catalog)
  tabs_designed      subject area: how many of those have a to-be-tab.md (any status)
  matches            tab: none | from reports (source.md of tab-matches) | from an FSD (fsd.md or fsd.docx,
                     and trace-status.md)
  match_review       tab with an FSD: line 1 of trace-status.md, none | draft | reviewed
  decisions          tab: none | some | all items that need data (fsd_items.csv) have a verdict in decisions.csv
  items_decided      tab: "<decided> of <items>"
  unresolved_fields  tab: the entries under the heading "Unresolved fields" of to-be-tab.md
  subject_areas      tab: the subject areas it depends on, separated by "; "
  waits_for          tab: those of them whose shared design is not reviewed
  mepic              its MEPIC's stories: "stories done: <done> of <stories>"; empty when it has no MEPIC
  next_step          the next step in words
  agent, menu_item   our agent to ask (Kattappa, Sivagami, Bhallaladeva, Baahubali) and the item of its menu
  notes              what could not be read

A state "unknown" means line 1 is not a status line ("Status: draft, not reviewed", "Status: reviewed
<yyyy-mm-dd> ...", "Status: changed since review ..."); the note quotes it.

A MEPIC is development only, and sits in the folder of what it builds (Story 8.14):
  a subject area's is artifacts/subject-areas/<area>/mepic.md; a dashboard's is
  artifacts/dashboards/<dashboard>/mepic.md, whose lines "Tab: <page name>" name the tabs (screens) it builds.
  Its stories are its headings "### Story <number>: <title>"; a story is done when its story file, in the folder
  mepic/ beside it, has the line "State: done ...". A dashboard's MEPIC that names a tab the dashboard does not
  have is a problem; a tab it does not name has no MEPIC yet.

Exit code 0: written. 3: written, and a status line could not be read, a folder matches nothing of the
Knowledge Base, or a dashboard's MEPIC names a tab the dashboard does not have.
2: wrong usage or no Knowledge Base."""


# ---------------------------------------------------------------------- reading documents

def read_text(path):
    with open(path, "rb") as handle:
        return kb_assemble.decode(handle.read())


def first_line(text):
    lines = kb_assemble.lines_of(text)
    return lines[0] if lines else ""


def state_of_line(line):
    """The state a status line gives (docs/skill-conventions.md section 2, AD-30), or UNKNOWN."""
    if line.rstrip() == STATUS_DRAFT:
        return DRAFT
    if REVIEWED_LINE.fullmatch(line):
        return REVIEWED
    if CHANGED_LINE.fullmatch(line):
        return CHANGED
    return UNKNOWN


def open_entries(text, series=kb_assemble.QUESTIONS):
    """The open questions (or with FINDINGS the open findings) of a document, read as assemble-doc reads them:
    the numbered entries of the open section that are not also in the closed one."""
    lines = kb_assemble.lines_of(text)
    span = kb_assemble.section_span(lines, series.open_title)
    if span is None:
        return 0
    closed = set(kb_assemble.answered_section(text, series)[1])
    numbers = set(number for number, _, _ in kb_assemble.question_blocks(lines, span[0] + 1, span[1], series)
                  if number is not None)
    return len(numbers - closed)


# How a tab's design lists its unresolved fields (AD-30). The exact form of to-be-tab.md is being written; when
# it is fixed, change these three lines and the function below.
UNRESOLVED_TITLE = "Unresolved fields"
HEADING = re.compile(r"(#{1,6})[ \t]+(.*?)[ \t:]*$")
LIST_ITEM = re.compile(r"([-*+]|[0-9]+[.)])[ \t]+\S")


def unresolved_fields(text):
    """The number of entries under the heading 'Unresolved fields' (any level, letter case aside): the headings one
    level below it, or, when it has none, the list items that start a line. 0 when there is no such heading."""
    level = None
    headings = items = 0
    for line in kb_assemble.lines_of(text):
        heading = HEADING.fullmatch(line)
        if heading:
            depth = len(heading.group(1))
            if level is None:
                if kb_assemble.same_ignoring_case(heading.group(2), UNRESOLVED_TITLE):
                    level = depth
            elif depth <= level:
                break
            elif depth == level + 1:
                headings += 1
        elif level is not None and LIST_ITEM.match(line):
            items += 1
    return headings or items


class Folder:
    """What the files of one folder say. Problems (an unreadable status line or file) go to notes."""

    def __init__(self, path, shown):
        self.path = path
        self.shown = shown            # the folder as written in the table: relative to artifacts, with '/'
        self.notes = []
        self.unreadable = False

    def has(self, name):
        return os.path.isfile(os.path.join(self.path, name))

    def text(self, name):
        try:
            return read_text(os.path.join(self.path, name))
        except OSError as error:
            self.notes.append("%s cannot be read: %s" % (name, error.strerror or error))
            self.unreadable = True
            return ""

    def state(self, name):
        """NONE, DRAFT, REVIEWED, CHANGED or UNKNOWN, from line 1 of a document of this folder."""
        if not self.has(name):
            return NONE
        line = first_line(self.text(name))
        state = state_of_line(line)
        if state == UNKNOWN:
            self.unreadable = True
            self.notes.append("line 1 of %s is not a status line: '%s'" % (name, line[:80]))
        return state

    def open_count(self, names, series=kb_assemble.QUESTIONS):
        return sum(open_entries(self.text(name), series) for name in names if self.has(name))

    def decisions(self):
        """(none | some | all | unknown, '<decided> of <items>')."""
        if not self.has(kb_matches.ITEMS_FILE):
            return NONE, ""
        ignored = []
        try:
            items = kb_matches.read_file(self.path, kb_matches.ITEMS_FILE, kb_matches.ITEMS_COLUMNS, ignored)
            verdicts = (kb_matches.read_file(self.path, kb_matches.DECISIONS_FILE, kb_matches.DECISIONS_COLUMNS, ignored)
                        if self.has(kb_matches.DECISIONS_FILE) else None)
        except Stop as stop:
            self.notes.append(str(stop))
            self.unreadable = True
            return UNKNOWN, ""
        needed = []
        for row in items.rows:
            item = items.get(row, "item_id")
            if items.get(row, "kind") != kb_matches.REPLACES and item not in needed:
                needed.append(item)
        decided = set()
        if verdicts is not None:
            decided = set(verdicts.get(row, "item_id") for row in verdicts.rows
                          if verdicts.get(row, "decision") in kb_matches.DECISION_VALUES) & set(needed)
        state = NONE if not decided else ALL if len(decided) == len(needed) else SOME
        return state, "%d of %d" % (len(decided), len(needed))


# ---------------------------------------------------------------------- the MEPICs

STORY_HEADING = re.compile(r"### Story " + _REST)
TAB_LINE = re.compile(r"Tab:[ \t]*(.*?)[ \t]*")
DONE_LINE = re.compile(r"State:[ \t]*done\b.*")


class Mepic:
    """One MEPIC file, read by the rule in HELP: its stories, how many are done, and the tabs it names."""

    def __init__(self, folder):
        self.path = os.path.join(folder, MEPIC_FILE)
        self.exists = os.path.isfile(self.path)
        self.stories = 0
        self.done = 0
        self.tabs = []            # (the tab as written, its line number)
        self.problems = []
        if not self.exists:
            return
        try:
            text = read_text(self.path)
        except OSError as error:
            self.problems.append("%s cannot be read: %s" % (self.path, error.strerror or error))
            return
        for number, line in enumerate(kb_assemble.lines_of(text), start=1):
            if STORY_HEADING.fullmatch(line):
                self.stories += 1
            tab = TAB_LINE.fullmatch(line)
            if tab and tab.group(1):
                self.tabs.append((tab.group(1), number))
        stories = os.path.join(folder, STORY_FOLDER)
        for name in sorted(os.listdir(stories)) if os.path.isdir(stories) else []:
            if not name.endswith(".md"):
                continue
            try:
                lines = kb_assemble.lines_of(read_text(os.path.join(stories, name)))
            except OSError:
                continue
            if any(DONE_LINE.fullmatch(line) for line in lines[:20]):
                self.done += 1

    def summary(self):
        return "stories done: %d of %d" % (self.done, self.stories) if self.exists else ""


# ---------------------------------------------------------------------- the Knowledge Base

def ask(db, name):
    """The rows of one predefined query, each as a dictionary by the names the query gives its columns."""
    try:
        names, rows = kb_queries.run(db, name)
    except sqlite3.Error as error:
        raise Stop("the query %s could not be run on this database: %s" % (name, error))
    return [dict(zip(names, row)) for row in rows]


class Estate:
    """The subject areas, the tabs, what depends on what, and the order of work."""

    def __init__(self, db):
        self.areas = [(row["cite"], row["subject area"]) for row in ask(db, "stocktake-20-subject-areas")]
        self.area_step = dict((row["cite"], row["step"]) for row in ask(db, "stocktake-60-order"))
        self.tab_step = dict((row["cite"], row["step"]) for row in ask(db, "stocktake-62-tabs-freed"))
        self.pages = kb_tabmatches.ask(db, "pages")
        self.tab_areas = {}
        self.area_tabs = {}
        for row in ask(db, "status-10-tab-subject-areas"):
            self.tab_areas.setdefault(row["tab"], []).append(row["area"])
            self.area_tabs.setdefault(row["area"], []).append(row["tab"])

    def has_catalog(self):
        return bool(self.pages)


# ---------------------------------------------------------------------- the rows

def _relative(*parts):
    return "/".join(parts)


def _step_text(step):
    return "" if step is None else str(step)


BUILT = "built"
OPEN = "placeholders"
PARTIAL = "partly built"
BUILD_STATES = [NONE, PARTIAL, OPEN, BUILT]


def build_state(folder):
    """none: no build/; partly built: build-model --partial left design items still to do (build/to-do.csv,
    Story 8.14); placeholders: build-model left placeholders or findings; built: nothing open (AD-33)."""
    rows = 0
    for name in ("placeholders.csv", "model-check.csv"):
        path = os.path.join(folder.path, "build", name)
        if not os.path.isfile(path):
            return NONE
        with open(path, encoding="utf-8") as handle:
            rows += max(0, sum(1 for line in handle if line.strip()) - 1)
    to_do = os.path.join(folder.path, "build", "to-do.csv")
    if os.path.isfile(to_do):
        with open(to_do, encoding="utf-8") as handle:
            if sum(1 for line in handle if line.strip()) > 1:
                return PARTIAL
    return OPEN if rows else BUILT


def area_files(folder, row):
    """The columns of a subject area that its folder gives."""
    row.update(as_is=folder.state(AS_IS), design=folder.state(MODEL), test_plan=folder.state(TEST_PLAN),
               build=build_state(folder),
               open_questions=str(folder.open_count(AREA_DOCUMENTS)),
               open_findings=str(folder.open_count([AS_IS], kb_assemble.FINDINGS)))
    return row


def tab_files(folder, row):
    """The columns of a tab that its folder gives; has_fsd is true when the folder holds an FSD."""
    has_fsd = any(folder.has(name) for name in kb_tabmatches.FSD_FILES)
    if has_fsd:
        row["matches"] = FROM_FSD if folder.has(TRACE_STATUS) else NONE
        row["match_review"] = folder.state(TRACE_STATUS)
    else:
        row["matches"] = FROM_REPORTS if folder.has(kb_tabmatches.SOURCE_FILE) else NONE
    row["decisions"], row["items_decided"] = folder.decisions() if row["matches"] != NONE else (NONE, "")
    row["design"], row["test_plan"] = folder.state(TAB_DESIGN), folder.state(TEST_PLAN)
    row["unresolved_fields"] = str(unresolved_fields(folder.text(TAB_DESIGN))) if folder.has(TAB_DESIGN) else ""
    row["open_questions"] = str(folder.open_count(TAB_DOCUMENTS))
    return has_fsd


def area_row(estate, ident, name, folder, tab_design_exists, mepic):
    row = dict((column, "") for column in COLUMNS)
    row.update(kind=SUBJECT_AREA, name=name, folder=folder.shown, order_step=_step_text(estate.area_step.get(ident)))
    area_files(folder, row)
    as_is, design, plan = row["as_is"], row["design"], row["test_plan"]
    tabs = estate.area_tabs.get(ident, [])
    if estate.has_catalog():
        row["tabs"] = str(len(tabs))
        row["tabs_designed"] = str(sum(1 for tab in tabs if tab_design_exists.get(tab)))
    row["mepic"] = mepic
    if estate.has_catalog() and not tabs:
        key = "area unused"
    elif as_is == NONE:
        key = "describe"
    elif as_is != REVIEWED:
        key = "review as-is"
    elif design == NONE:
        key = "design area"
    elif design == CHANGED:
        key = "review changed design"
    elif design != REVIEWED:
        key = "review design"
    elif plan == NONE:
        key = "area test plan"
    elif plan != REVIEWED:
        key = "review area test plan"
    elif not mepic:
        key = "area mepic"
    elif row["build"] == NONE:
        key = "area build"
    elif row["build"] == PARTIAL:
        key = "area partly built"
    elif row["build"] == OPEN:
        key = "area settle build"
    else:
        key = "area done"
    return row, key, ""


def tab_row(estate, page, folder, area_design, area_name, mepic):
    row = dict((column, "") for column in COLUMNS)
    row.update(kind=TAB, name="%s / %s" % (page["owner_label"], page["label"]), folder=folder.shown,
               order_step=_step_text(estate.tab_step.get(page["ident"])))
    has_fsd = tab_files(folder, row)
    matches, decisions, design, plan = row["matches"], row["decisions"], row["design"], row["test_plan"]
    unresolved = int(row["unresolved_fields"] or "0")
    areas = estate.tab_areas.get(page["ident"], [])
    waiting = [ident for ident in areas if area_design.get(ident) != REVIEWED]
    row.update(subject_areas="; ".join(area_name[ident] for ident in areas),
               waits_for="; ".join(area_name[ident] for ident in waiting), mepic=mepic)
    detail = ""
    if matches == NONE:
        key = "trace fsd" if has_fsd else "trace or take"
    elif matches == FROM_FSD and row["match_review"] != REVIEWED:
        key = "review matches"
    elif decisions != ALL:
        key = "decide"
    elif design == NONE and waiting:
        key = "wait design" if any(area_design.get(ident) == NONE for ident in waiting) else "wait review"
        detail = row["waits_for"]
    elif design == NONE:
        key = "design tab"
    elif design != REVIEWED:
        key = "review tab design"
    elif unresolved:
        key = "resolve"
    elif plan == NONE:
        key = "tab test plan"
    elif plan != REVIEWED:
        key = "review tab test plan"
    elif not mepic:
        key = "tab mepic"
    else:
        key = "tab done"
    return row, key, detail


def _finish(row, key, detail):
    words, agent, item = STEPS[key]
    row.update(next_step=words % detail if "%s" in words else words, agent=agent, menu_item=item)
    return row


def _subfolders(path):
    try:
        return sorted(name for name in os.listdir(path) if os.path.isdir(os.path.join(path, name)))
    except OSError:
        return []


class Status:
    def __init__(self):
        self.rows = []            # dictionaries by COLUMNS, in the order of the table
        self.steps = []           # (sort key, row) of the rows with a step to take
        self.problems = []        # each a sentence; any makes the exit code 3
        self.areas = 0
        self.tabs = 0
        self.not_known = 0


def work_out(db, paths):
    estate = Estate(db)
    result = Status()
    areas_root = os.path.join(paths.artifacts, AREAS_FOLDER)
    tabs_root = os.path.join(paths.artifacts, TABS_FOLDER)

    area_folder = dict((ident, kb_store.folder_name(name)) for ident, name in estate.areas)
    area_name = dict(estate.areas)
    tab_folder = dict((page["ident"], kb_tabmatches.tab_of(page)) for page in estate.pages)
    # Each dashboard's MEPIC, and the tabs it names (compared through folder names).
    mepic_tabs = {}
    for dashboard in _subfolders(tabs_root):
        mepic = Mepic(os.path.join(tabs_root, dashboard))
        result.problems += mepic.problems
        for name, number in mepic.tabs:
            key = dashboard + "/" + kb_store.folder_name(name)
            if key in set(tab_folder.values()):
                mepic_tabs[key] = mepic.summary()
            else:
                result.problems.append("%s names the tab '%s' (line %d), which the dashboard does not have" % (
                    _relative(TABS_FOLDER, dashboard, MEPIC_FILE), name, number))
    area_count, tab_count = {}, {}
    for key in area_folder.values():
        area_count[key] = area_count.get(key, 0) + 1
    for key in tab_folder.values():
        tab_count[key] = tab_count.get(key, 0) + 1

    def folder_of_area(ident):
        return Folder(os.path.join(areas_root, area_folder[ident]), _relative(AREAS_FOLDER, area_folder[ident]))

    def folder_of_tab(ident):
        return Folder(os.path.join(tabs_root, *tab_folder[ident].split("/")), _relative(TABS_FOLDER, tab_folder[ident]))

    area_design = {}
    for ident, _ in estate.areas:
        folder = Folder(os.path.join(areas_root, area_folder[ident]), "")
        area_design[ident] = folder.state(MODEL) if folder.has(MODEL) else NONE
    tab_design_exists = dict((page["ident"], os.path.isfile(os.path.join(tabs_root, *(tab_folder[page["ident"]].split("/")
                                                                                        + [TAB_DESIGN]))))
                             for page in estate.pages)

    def add(row, key, detail, folder, step, kind_order, extra=None):
        row = _finish(row, key, detail)
        notes = list(folder.notes) + (extra or [])
        row["notes"] = "; ".join(notes)
        if folder.unreadable:
            result.problems += ["%s: %s" % (folder.shown, note) for note in folder.notes]
        result.rows.append(row)
        if row["agent"] and key != "not known":
            # Building comes after every step of the assistant, so it is listed last.
            rank = 2 if row["agent"] == TEAM else (0 if step is not None else 1)
            result.steps.append(((rank, step if step is not None else 0, kind_order, row["name"], row["folder"]), row))

    used_area_keys = set()
    for ident, name in sorted(estate.areas, key=lambda pair: (pair[1], pair[0])):
        folder = folder_of_area(ident)
        mepic = Mepic(os.path.join(areas_root, area_folder[ident]))
        result.problems += mepic.problems
        used_area_keys.add(area_folder[ident])
        extra = []
        if area_count[area_folder[ident]] > 1:
            extra.append("%d subject areas give the folder name %s" % (area_count[area_folder[ident]], area_folder[ident]))
        row, key, detail = area_row(estate, ident, name, folder, tab_design_exists, mepic.summary())
        add(row, key, detail, folder, estate.area_step.get(ident), 0, extra)
        result.areas += 1

    for page in estate.pages:
        ident = page["ident"]
        folder = folder_of_tab(ident)
        mepic = mepic_tabs.get(tab_folder[ident], "")
        extra = []
        if tab_count[tab_folder[ident]] > 1:
            extra.append("%d dashboard pages give the folder name %s" % (tab_count[tab_folder[ident]], tab_folder[ident]))
        row, key, detail = tab_row(estate, page, folder, area_design, area_name, mepic)
        add(row, key, detail, folder, estate.tab_step.get(ident), 1, extra)
        result.tabs += 1

    # Folders that match nothing of the Knowledge Base.
    known_tabs = set(tab_folder.values())
    strays = [(SUBJECT_AREA, Folder(os.path.join(areas_root, name), _relative(AREAS_FOLDER, name)))
              for name in _subfolders(areas_root) if name not in used_area_keys]
    for dashboard in _subfolders(tabs_root):
        for name in _subfolders(os.path.join(tabs_root, dashboard)):
            if name == STORY_FOLDER and os.path.isfile(os.path.join(tabs_root, dashboard, MEPIC_FILE)):
                continue          # the story files of the dashboard's MEPIC
            if dashboard + "/" + name not in known_tabs:
                strays.append((TAB, Folder(os.path.join(tabs_root, dashboard, name), _relative(TABS_FOLDER, dashboard, name))))
    for kind, folder in strays:
        row = dict((column, "") for column in COLUMNS)
        row.update(kind=kind, folder=folder.shown)
        if kind == SUBJECT_AREA:
            area_files(folder, row)
        else:
            tab_files(folder, row)
        add(row, "not known", "", folder, None, 2)
        result.problems.append("%s matches no %s of the Knowledge Base" % (folder.shown, kind))
        result.not_known += 1

    result.steps.sort(key=lambda pair: pair[0])
    return result


def render(result):
    return kb_matches.render_csv(COLUMNS, [[row[column] for column in COLUMNS] for row in result.rows])


# ---------------------------------------------------------------------- the summary

def _counted(rows, column, states):
    counts = {}
    for row in rows:
        counts[row[column]] = counts.get(row[column], 0) + 1
    said = ["%s %d" % (state, counts[state]) for state in states if counts.get(state)]
    said += ["%s %d" % (state, counts[state]) for state in sorted(counts) if state not in states]
    return ", ".join(said) or "-"


def summary(result, path):
    areas = [row for row in result.rows if row["kind"] == SUBJECT_AREA and row["name"]]
    tabs = [row for row in result.rows if row["kind"] == TAB and row["name"]]
    lines = ["wrote %s: %d subject areas, %d tabs, %d folder%s not in the Knowledge Base"
             % (path, result.areas, result.tabs, result.not_known, "" if result.not_known == 1 else "s")]
    lines.append("subject areas  as-is: %s | design: %s | test plan: %s | semantic layer: %s"
                 % (_counted(areas, "as_is", DOCUMENT_STATES), _counted(areas, "design", DOCUMENT_STATES),
                    _counted(areas, "test_plan", DOCUMENT_STATES), _counted(areas, "build", BUILD_STATES)))
    if tabs:
        lines.append("tabs           matches: %s | decisions: %s | design: %s | test plan: %s"
                     % (_counted(tabs, "matches", MATCH_STATES), _counted(tabs, "decisions", DECISION_STATES),
                        _counted(tabs, "design", DOCUMENT_STATES), _counted(tabs, "test_plan", DOCUMENT_STATES)))
    else:
        lines.append("tabs           none: the Knowledge Base has no dashboard page (no catalog)")
    lines.append("next steps (in the stocktake's order of work, then by name):")
    for number, (_, row) in enumerate(result.steps[:5], start=1):
        who = ("ask %s: %s" % (row["agent"], row["menu_item"]) if row["menu_item"]
               else "%s, by the stories of its MEPIC" % row["agent"])
        lines.append('  %d. %s "%s": %s (%s)' % (number, row["kind"], row["name"], row["next_step"], who))
    if not result.steps:
        lines.append("  none")
    elif len(result.steps) > 5:
        lines.append("  ... and %d more in the table" % (len(result.steps) - 5))
    for problem in result.problems:
        lines.append("problem: " + problem)
    return lines


# ---------------------------------------------------------------------- the command

def command_status(argv):
    argv = list(argv)
    if kb_store.take_flag(argv, "--help") or kb_store.take_flag(argv, "-h"):
        print(HELP)
        return 0
    paths = kb_store.Paths.take(argv)
    for argument in argv:
        if argument.startswith("--"):
            raise Stop("unknown option '%s'. Run: python tools/kb.py status --help" % argument)
        raise Stop("status takes no argument: '%s'. Run: python tools/kb.py status --help" % argument)
    db = kb_store.open_database(paths)
    try:
        result = work_out(db, paths)
    finally:
        db.close()
    path = os.path.join(paths.artifacts, FILE)
    kb_stocktake.write_whole(path, render(result))
    for line in summary(result, path):
        print(line)
    return 3 if result.problems else 0
