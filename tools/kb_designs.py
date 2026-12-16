"""check-doc for the designs and the test plans (docs/skill-conventions.md section 14; Architecture AD-25,
AD-26, AD-30).

The kind of document is its file name: to-be-model.md (the shared design of a subject area, in the area's
folder), to-be-tab.md (the design of one tab, in the tab's folder artifacts/dashboards/<dashboard>/<tab>/) and
test-plan.md (beside either). Every kind is checked by kb_doccheck.check, as an as-is document is: the status
line, citations, questions, answers, findings, and for a shared design what must be covered. This module
adds what is particular to each kind, through the hook of that function, so that a document marked reviewed
fails on these findings too.

    to-be-model.md   items (14.1): duplicate_item, malformed_item; what must be covered: the rows the tabs use
    to-be-tab.md     field_not_covered, match_not_cited, item_in_tab_design, unknown_model_item
    test-plan.md     malformed_test, item_not_tested, unknown_test, unknown_model_item

A shared design's items are read by one function, model_items, both when the design itself is checked and
when another document cites one of its items as [model:<area-folder>#<identifier>].

This module names no table and no column of the Knowledge Base.
"""
import os
import re

import kb_areas
import kb_assemble
import kb_doccheck
import kb_matches
import kb_store
from kb_assemble import ANSWERED_QUESTIONS, FINDINGS, OPEN_QUESTIONS, is_blank, same_ignoring_case
from kb_doccheck import find_citations, strip
from kb_store import Stop

MODEL = "to-be-model"
TAB = "to-be-tab"
PLAN = "test-plan"
SUBJECT_AREAS = "subject-areas"
TABS_FOLDER = "dashboards"

# 14.1. Two digits; past 99, three or more without a leading zero (M100), so that no two identifiers read alike.
NUMBER = "(?:[0-9]{2}|[1-9][0-9]{2,})"
ITEM_ID = "T%s\\.C%s|[TRMHS]%s" % (NUMBER, NUMBER, NUMBER)
ITEM = re.compile(ITEM_ID)
ITEM_HEADING = re.compile("(%s)\\. [^ \t]" % ITEM_ID)
LOOKS_LIKE_ITEM = re.compile("[TRMHS][0-9]")    # a heading or first cell that begins so is meant as an item
HEADING = re.compile("(#{1,6}) (.*)")
ADDED_FOR = "Added for:"
USED_BY_TAB = "Used by a tab:"      # every heading item of a shared design (AD-31): yes or no
DAX_LINE = "DAX"                    # a measure or security rule carries its DAX under a line that starts so (AD-32)
NEEDS_USED = ("T", "M", "H", "S")
NEEDS_DAX = ("M", "S")
TAB_NAME = re.compile("[^/]+/[^/]+")
KIND_NAMES = (("T", "tables"), ("C", "columns"), ("R", "relationships"), ("M", "measures"), ("H", "hierarchies"),
              ("S", "security rules"))
TESTED_KINDS = ("T", "R", "M", "H", "S")     # what a subject area's test plan must name (a column: by its table)
# The sections whose '### ' headings are questions or findings, never items, fields or tests.
NOT_ITEMS = (OPEN_QUESTIONS, ANSWERED_QUESTIONS, FINDINGS.open_title, FINDINGS.closed_title)

# 14.3
FIELDS = "Fields"
FILTERS = "Filters and prompts"
UNRESOLVED = "Unresolved fields"
FIELD_HEADING = re.compile("### ([A-Za-z0-9_-]+)\\. [^ \t]" + "[^\n\r]*")
UNRESOLVED_LINE = re.compile("[-*] ([A-Za-z0-9_-]+):(.*)")
P_ITEM = re.compile("P" + NUMBER)
MATCH = "Match:"
FROM = "From:"

# 14.4
TEST_HEADING = re.compile("### TEST-([0-9]{3,})\\. [^ \t][^\n\r]*")
TEST_LINES = ("Tests:", "Compares:", "Level of detail:", "Filters:", "Equal when:", "Needs:", "Dummy data:", "Result:")
DUMMY_DATA = re.compile("can be tried|cannot be tried \\(.*[^ ].*\\)")
TEST_ID = re.compile("TEST-[0-9]{3,}")

MODEL_OPEN = "[model:"
TEST_OPEN = "[test:"



# ---------------------------------------------------------------------- reading a document's lines

def lines_of(text):
    """The lines as kb_doccheck.check numbers them: split at line feeds, a carriage return at the end taken off."""
    return [line[:-1] if line.endswith("\r") else line for line in text.split("\n")]


def fenced(lines):
    """For every line, the number of the fenced block it is in (a fence line included), from 1; 0 outside one."""
    inside = [0] * len(lines)
    char, length, block = "", 0, 0
    for i, line in enumerate(lines):
        rest = line.lstrip(" ")
        first = rest[:1]
        run = 0
        if first in ("`", "~"):
            while run < len(rest) and rest[run] == first:
                run += 1
        if char:
            inside[i] = block
            if first == char and run >= length and is_blank(rest[run:]):
                char = ""
        elif run >= 3 and (first == "~" or "`" not in rest[run:]):
            block += 1
            inside[i] = block
            char, length = first, run
    return inside


def cells(line):
    """The cells of a markdown table row, each stripped; None when the line is not a table row. A '|' written
    '\\|' is part of its cell."""
    text = line.strip()
    if not text.startswith("|"):
        return None
    found, cell, i = [], [], 1
    while i < len(text):
        c = text[i]
        if c == "\\" and i + 1 < len(text) and text[i + 1] == "|":
            cell.append("|")
            i += 2
            continue
        if c == "|":
            found.append(strip("".join(cell)))
            cell = []
        else:
            cell.append(c)
        i += 1
    if strip("".join(cell)):
        found.append(strip("".join(cell)))
    return found


def is_separator(row):
    return bool(row) and all(re.fullmatch(":?-+:?", cell) for cell in row)


class Section:
    """Walks a document's lines outside fenced blocks, knowing the level-2 section each line is in."""

    def __init__(self, lines):
        self.lines = lines
        self.fenced = fenced(lines)
        self.titles = []
        title = ""
        for i, line in enumerate(lines):
            if not self.fenced[i] and (line.startswith("## ") or line.startswith("# ")):
                title = kb_assemble.section_title(line)
            self.titles.append(title)

    def heading(self, i):
        """(level, text) of the heading at line i (from 0), or None."""
        if self.fenced[i]:
            return None
        found = HEADING.fullmatch(self.lines[i])
        return (len(found.group(1)), found.group(2)) if found else None

    def body(self, i):
        """The lines under the heading at i, up to the next heading outside a fenced block: (first, after)."""
        j = i + 1
        while j < len(self.lines) and self.heading(j) is None:
            j += 1
        return i + 1, j

    def is_in(self, i, title):
        return same_ignoring_case(self.titles[i], title)

    def skipped(self, i):
        return any(self.is_in(i, title) for title in NOT_ITEMS)


def bracketed(line, opener):
    """Every [opener...] on one line: (its content, column from 1); content None when it is not closed."""
    found = []
    at = line.find(opener)
    while at >= 0:
        close = line.find("]", at + len(opener))
        if close < 0:
            found.append((None, at + 1))
            break
        found.append((line[at + len(opener):close], at + 1))
        at = line.find(opener, close + 1)
    return found


def split_citation(content, pattern=None):
    """'<area-folder>#<identifier>' as (folder, identifier), or None when it is not of that form."""
    if content is None or content.count("#") != 1:
        return None
    folder, ident = content.split("#")
    if not folder or not ident or folder != kb_store.folder_name(folder):
        return None
    if pattern is not None and not pattern.fullmatch(ident):
        return None
    return folder, ident


# ---------------------------------------------------------------------- 14.1: the items of a shared design

class Item:
    def __init__(self, ident, line, how):
        self.ident = ident
        self.line = line                # from 1
        self.how = how                  # 'heading' or 'row'
        self.kind = "C" if ".C" in ident else ident[0]
        self.added_for = None
        self.formula = None             # a measure's first fenced block, as one spaced text
        self.cites = frozenset()        # the rows its lines cite
        self.used = None                # 'yes' or 'no' from its 'Used by a tab:' line; None when it has none
        self.dax = False                # a line under the heading starts with 'DAX'


class Model:
    """What model_items reads in a document: the items, and what is wrong with them."""

    def __init__(self):
        self.items = []                 # every item, in document order, repeats included
        self.first = {}                 # identifier to its first item
        self.malformed = []             # (line, detail)
        self.duplicates = []            # (line, detail)

    def counts(self):
        return [(name, sum(1 for item in self.first.values() if item.kind == kind)) for kind, name in KIND_NAMES]

    def added(self):
        """Tab to the identifiers added for it, in document order."""
        found = {}
        for item in self.first.values():
            if item.added_for is not None:
                found.setdefault(item.added_for, []).append(item.ident)
        return found


def model_items(text):
    """The items of a shared design (section 14.1): a heading that begins '<identifier>. ', or a table row whose
    first cell is exactly the identifier. A heading or first cell that begins with T, R, M, H or S and a digit
    and is not of these forms is malformed; so is a column whose table is no item, and an 'Added for:' that does
    not name <dashboard>/<tab>. The sections of questions and findings hold no item; fenced blocks are skipped."""
    lines = lines_of(text)
    walk = Section(lines)
    model = Model()
    for i, line in enumerate(lines):
        if walk.fenced[i] or walk.skipped(i):
            continue
        heading = walk.heading(i)
        if heading is not None:
            level, title = heading
            if level < 2 or not LOOKS_LIKE_ITEM.match(title):
                continue
            found = ITEM_HEADING.match(title)
            if not found:
                model.malformed.append((i + 1, "The heading '%s' begins like an item and is not '<identifier>. <name>', "
                                               "with an identifier such as T01, T01.C03, R01, M01, H01 or S01 (two "
                                               "digits)." % line[:80]))
                continue
            item = Item(found.group(1), i + 1, "heading")
            first, after = walk.body(i)
            cites = set()
            for j in range(first, after):
                if lines[j].startswith(ADDED_FOR) and item.added_for is None:
                    item.added_for = strip(lines[j][len(ADDED_FOR):])
                if lines[j].startswith(USED_BY_TAB) and item.used is None:
                    item.used = strip(lines[j][len(USED_BY_TAB):]).lower()
                if lines[j].startswith(DAX_LINE) and not walk.fenced[j]:
                    item.dax = True
                if not walk.fenced[j] and re.search(r"\bT\d{2}\.C\d{2}\b", lines[j]):
                    item.columns = True
                if "none until Q" in lines[j]:
                    item.waits = True
                cites.update(row_id for row_id, _, _ in find_citations(lines[j]) if row_id is not None)
                if walk.fenced[j] and item.formula is None:
                    # The first fenced block under the heading, without its two fence lines.
                    block = [lines[k] for k in range(j, after) if walk.fenced[k] == walk.fenced[j]]
                    item.formula = kb_assemble.one_spaced(" ".join(block[1:-1]))
            item.cites = frozenset(cites)
            model.items.append(item)
            continue
        row = cells(line)
        if not row or is_separator(row) or not LOOKS_LIKE_ITEM.match(row[0]):
            continue
        if not ITEM.fullmatch(row[0]):
            model.malformed.append((i + 1, "The first cell '%s' of this table row begins like an item and is not an "
                                           "identifier such as T01.C03 or R01 (two digits)." % row[0][:40]))
            continue
        item = Item(row[0], i + 1, "row")
        if len(row) > 1 and row[-1].startswith(ADDED_FOR):
            item.added_for = strip(row[-1][len(ADDED_FOR):])
        item.cites = frozenset(row_id for row_id, _, _ in find_citations(line) if row_id is not None)
        model.items.append(item)

    same_measure = {}
    for item in model.items:
        if item.ident in model.first:
            model.duplicates.append((item.line, "The identifier %s is used a second time; it is first used at line %d. "
                                                "An identifier is used once in a document."
                                     % (item.ident, model.first[item.ident].line)))
            continue
        model.first[item.ident] = item
        if item.added_for is not None and not TAB_NAME.fullmatch(item.added_for):
            model.malformed.append((item.line, "%s: 'Added for:' must name the tab as <dashboard>/<tab>, not '%s'."
                                    % (item.ident, item.added_for)))
        if item.kind == "M" and item.formula:
            key = (item.formula, item.cites)
            if key in same_measure:
                model.duplicates.append((item.line, "The measure %s has the same OBIEE formula, citing the same rows, as "
                                                    "%s (line %d). A measure is defined once."
                                         % (item.ident, same_measure[key].ident, same_measure[key].line)))
            else:
                same_measure[key] = item
    for item in model.first.values():
        if item.kind == "C" and item.ident.split(".")[0] not in model.first:
            model.malformed.append((item.line, "The column %s belongs to the table %s, which is no item of the document."
                                    % (item.ident, item.ident.split(".")[0])))
    model.malformed.sort()
    return model


# ---------------------------------------------------------------------- 14.3: a tab's design

class Field:
    def __init__(self, ident, line):
        self.ident = ident
        self.line = line
        self.matches = set()            # the rows cited on its Match: lines
        self.has_from = False           # whether a From: line cites an item of a shared design


class TabDesign:
    def __init__(self):
        self.fields = {}                # item id to its Field, the first entry under 'Fields'
        self.unresolved = {}            # item id to (line, reason)
        self.filters = []               # the P items: (identifier, line)


def tab_fields(text):
    """The fields, the unresolved fields and the P items of a tab's design (section 14.3)."""
    lines = lines_of(text)
    walk = Section(lines)
    design = TabDesign()
    for i, line in enumerate(lines):
        if walk.fenced[i]:
            continue
        if walk.is_in(i, FIELDS):
            heading = FIELD_HEADING.fullmatch(line)
            if heading and heading.group(1) not in design.fields:
                field = Field(heading.group(1), i + 1)
                first, after = walk.body(i)
                for j in range(first, after):
                    if lines[j].startswith(MATCH):
                        field.matches.update(r for r, _, _ in find_citations(lines[j]) if r is not None)
                    elif lines[j].startswith(FROM) and any(c is not None for c, _ in bracketed(lines[j], MODEL_OPEN)):
                        field.has_from = True
                design.fields[field.ident] = field
        elif walk.is_in(i, UNRESOLVED):
            entry = UNRESOLVED_LINE.fullmatch(line)
            if entry and entry.group(1) not in design.unresolved:
                design.unresolved[entry.group(1)] = (i + 1, strip(entry.group(2)))
        elif walk.is_in(i, FILTERS):
            row = cells(line)
            if row and P_ITEM.fullmatch(row[0]):
                design.filters.append((row[0], i + 1))
    return design


# ---------------------------------------------------------------------- 14.4: a test plan

class Test:
    def __init__(self, number, line):
        self.number = number
        self.line = line
        self.tests = ""                 # the text after 'Tests:'


class Plan:
    def __init__(self):
        self.tests = []                 # the tests whose heading is right, in document order
        self.malformed = []             # (line, detail)

    def numbers(self):
        return {"TEST-" + test.number for test in self.tests}


def plan_tests(text):
    """The tests of a test plan (section 14.4): '### TEST-<nnn>. <what>' and its eight lines, in order."""
    lines = lines_of(text)
    walk = Section(lines)
    plan = Plan()
    seen = {}
    for i, line in enumerate(lines):
        heading = walk.heading(i)
        if heading is None or heading[0] < 2 or walk.skipped(i) or not heading[1].startswith("TEST"):
            continue
        found = TEST_HEADING.fullmatch(line)
        if not found:
            plan.malformed.append((i + 1, "The heading '%s' must read '### TEST-<nnn>. <what is tested>'." % line[:80]))
            continue
        test = Test(found.group(1), i + 1)
        first, after = walk.body(i)
        body = lines[first:after]
        wrong = []
        if test.number in seen:
            wrong.append("the number TEST-%s is used twice (first at line %d)" % (test.number, seen[test.number]))
        seen.setdefault(test.number, i + 1)
        at = []
        for label in TEST_LINES:
            where = [b for b, text in enumerate(body) if text.startswith(label)]
            at.append(where[0] if where else None)
            if not where:
                wrong.append("no line starting '%s'" % label)
        present = [(position, label) for position, label in zip(at, TEST_LINES) if position is not None]
        if [label for _, label in sorted(present)] != [label for _, label in present]:
            wrong.append("its lines are not in the order %s" % ", ".join("'%s'" % label for label in TEST_LINES))
        if at[0] is not None:
            test.tests = strip(body[at[0]][len(TEST_LINES[0]):])
            if not test.tests:
                wrong.append("'Tests:' names nothing")
        if at[6] is not None and not DUMMY_DATA.fullmatch(strip(body[at[6]][len(TEST_LINES[6]):])):
            wrong.append("'Dummy data:' is 'can be tried' or 'cannot be tried (<why>)'")
        if at[7] is not None and not is_blank(" ".join([body[at[7]][len(TEST_LINES[7]):]] + body[at[7] + 1:])):
            wrong.append("'Result:' has text after it; it stays empty in phase 1")
        if wrong:
            plan.malformed.append((i + 1, "TEST-%s: %s." % (test.number, "; ".join(wrong))))
        plan.tests.append(test)
    return plan


# ---------------------------------------------------------------------- what other documents are read for

class Elsewhere:
    """The shared designs and test plans that [model:...] and [test:...] name, read once each."""

    def __init__(self, artifacts):
        self.artifacts = artifacts
        self.models = {}
        self.plans = {}

    def path(self, folder, name):
        return os.path.join(self.artifacts, SUBJECT_AREAS, folder, name + ".md")

    def _read(self, path):
        try:
            with open(path, "rb") as handle:
                return kb_assemble.decode(handle.read())
        except OSError as error:
            raise Stop("cannot read the inputs: %s" % error)

    def model(self, folder):
        """The items of the shared design of that area folder, or None when it has none."""
        if folder not in self.models:
            path = self.path(folder, MODEL)
            self.models[folder] = model_items(self._read(path)) if os.path.isfile(path) else None
        return self.models[folder]

    def plan(self, folder):
        if folder not in self.plans:
            path = self.path(folder, PLAN)
            self.plans[folder] = plan_tests(self._read(path)) if os.path.isfile(path) else None
        return self.plans[folder]


def check_model_citations(lines, result, elsewhere, counts):
    """unknown_model_item: every [model:<area-folder>#<identifier>] names an item of that area's shared design."""
    for i, line in enumerate(lines):
        for content, column in bracketed(line, MODEL_OPEN):
            counts["model"] += 1
            cited = split_citation(content)
            if cited is None:
                result.add("unknown_model_item", "", "", i + 1, "'%s' at column %d is not of the form "
                           "[model:<area-folder>#<identifier>]%s." % (
                               (MODEL_OPEN + content + "]") if content is not None else MODEL_OPEN, column,
                               "" if content is not None else ": it has no closing ']' on its line"))
                continue
            folder, ident = cited
            model = elsewhere.model(folder)
            counts["designs"].add(folder)
            if model is None:
                result.add("unknown_model_item", "", "", i + 1, "[model:%s#%s] names the subject area %s, which has no "
                           "shared design: %s was not found." % (folder, ident, folder, elsewhere.path(folder, MODEL)))
            elif ident not in model.first:
                result.add("unknown_model_item", "", "", i + 1, "[model:%s#%s]: the shared design %s holds no item %s."
                           % (folder, ident, elsewhere.path(folder, MODEL), ident))


def check_test_citations(lines, result, elsewhere, counts):
    """unknown_test: every [test:<area-folder>#TEST-<nnn>] names a test of that area's test plan."""
    for i, line in enumerate(lines):
        for content, column in bracketed(line, TEST_OPEN):
            counts["test"] += 1
            cited = split_citation(content, TEST_ID)
            if cited is None:
                result.add("unknown_test", "", "", i + 1, "'%s' at column %d is not of the form "
                           "[test:<area-folder>#TEST-<nnn>]." % ((TEST_OPEN + content + "]") if content is not None
                                                                 else TEST_OPEN, column))
                continue
            folder, ident = cited
            plan = elsewhere.plan(folder)
            if plan is None:
                result.add("unknown_test", "", "", i + 1, "[test:%s#%s]: the subject area %s has no test plan: %s was "
                           "not found." % (folder, ident, folder, elsewhere.path(folder, PLAN)))
            elif ident not in plan.numbers():
                result.add("unknown_test", "", "", i + 1, "[test:%s#%s]: the test plan %s has no test %s."
                           % (folder, ident, elsewhere.path(folder, PLAN), ident))


# ---------------------------------------------------------------------- the three checks

VIEW = "view"
VIEW_HEADING = re.compile(r"^#{2,6}\s+(T\d{2})\.\s+(vw_\S+)\s*$")
VIEW_COLUMN = re.compile(r"^C\d{2}$")
COLUMN_OF = re.compile(r"\b(T\d{2})\.C(\d{2})\b")


def view_columns(text):
    """The column names of a view file, in order: the rows whose first cell is C01, C02 ..."""
    names = []
    for line in lines_of(text):
        row = cells(line)
        if row and VIEW_COLUMN.match(row[0]):
            names.append(row[1] if len(row) > 1 else "")
    return names


def view_check(document):
    """A view of artifacts/shared-views/vw_<name>/ (AD-36, AD-38, Story 10.8): the form kb_views.read_view reads
    (malformed_view)."""
    import kb_views
    view = kb_views.read_view(document)

    def more(lines, result):
        for problem in view.problems:
            result.add("malformed_view", "", "", 0, problem)
    return more


def view_reference_check(text, document, result):
    """unknown_view: a [view:<name>] names no view of artifacts/shared-views (its file vw_<name>/vw_<name>.md);
    unknown_view_column: T<nn>.C<nn> of a view item names a column the view does not have; view_not_shared: a vw_
    item that points to no view."""
    import kb_views
    folder = kb_doccheck.views_folder(document)
    lines = lines_of(text)
    columns, of_item = {}, {}
    for number, line in enumerate(lines):
        for name in kb_doccheck.VIEW_NAME.findall(line):
            path = kb_views.view_path(folder, name)
            if name not in columns:
                columns[name] = view_columns(_read(path)) if os.path.isfile(path) else None
            if columns[name] is None:
                result.add("unknown_view", "", "", number + 1, "[view:%s] names no file %s: the view is written "
                           "there once, for every subject area (document-structure.md, the view)."
                           % (name, kb_views.shown(name)))
    for number, line in enumerate(lines):
        found = VIEW_HEADING.match(line)
        if not found:
            continue
        below = []
        for line2 in lines[number + 1:]:
            if line2.startswith("#"):
                break
            below.append(line2)
        named = kb_doccheck.VIEW_NAME.findall("\n".join(below))
        if not named:
            result.add("view_not_shared", "", "", number + 1, "%s. %s does not point to its view: a view is written "
                       "once in %s, and the item says 'View: [view:%s]'."
                       % (found.group(1), found.group(2), kb_views.shown(found.group(2)), found.group(2)))
        else:
            of_item[found.group(1)] = named[0]
    for number, line in enumerate(lines):
        for ident, column in COLUMN_OF.findall(line):
            name = of_item.get(ident)
            if name is None or columns.get(name) is None:
                continue
            if int(column) < 1 or int(column) > len(columns[name]):
                result.add("unknown_view_column", "", "", number + 1, "%s.C%s: the view %s has %d columns."
                           % (ident, column, name, len(columns[name])))


def model_check(model, document=None, elsewhere=None, counts=None):
    def more(lines, result):
        if document is not None:
            view_reference_check("\n".join(lines), document, result)
        if elsewhere is not None:
            check_model_citations(lines, result, elsewhere, counts)
        for line, detail in model.malformed:
            result.add("malformed_item", "", "", line, detail)
        for line, detail in model.duplicates:
            result.add("duplicate_item", "", "", line, detail)
        for number, line in enumerate(lines):
            if re.match(r"^Reads:\s*T\d{2}\s*(,|and\b)", line):
                result.add("reads_more_than_one", "", "", number + 1, "A model table reads one view, its own: '%s'. A "
                           "source that joins tables is combined in the business table's view, with its joins "
                           "(document-structure.md, the view)." % line.strip()[:60])
        for item in model.first.values():
            if item.how != "heading":
                if item.kind in ("M", "H", "S"):
                    result.add("item_not_a_heading", "", "", item.line, "%s is defined in a table row. A measure, a "
                               "hierarchy and a security rule each have their heading '#### %s. <name>' and their lines "
                               "under it (document-structure.md); a table may list them too, after the headings."
                               % (item.ident, item.ident))
                continue
            if item.kind == "H" and not getattr(item, "columns", False) and not getattr(item, "waits", False):
                result.add("hierarchy_without_levels", "", "", item.line, "%s names no new column (T..C..) for its levels: "
                           "its level table gives, for each level, the column of the new table it reads ('From new "
                           "column'), or the hierarchy says 'none until Q<n> is answered'." % item.ident)
            if item.kind in NEEDS_USED and item.used not in ("yes", "no"):
                result.add("item_without_used_mark", "", "", item.line, "%s has no line '%s yes' or '%s no'. A shared "
                           "design covers the whole subject area and says of every item whether a tab uses it "
                           "(the printout's lines that end 'not used by any tab')." % (item.ident, USED_BY_TAB, USED_BY_TAB))
            if item.kind in NEEDS_DAX and not item.dax:
                result.add("item_without_dax", "", "", item.line, "%s has no DAX: a measure carries its DAX expression, "
                           "a security rule its DAX row filter, under a line that starts 'DAX' (an indented block, a "
                           "proposal to be signed)." % item.ident)
    return more


def tab_check(design, items, decided, elsewhere, counts):
    """items: the item ids that need data, in the order of fsd_items.csv; decided: item id to its confirmed columns."""
    def more(lines, result):
        own = set(items)
        for item in model_items("\n".join(lines)).items:
            if item.ident not in own:
                result.add("item_in_tab_design", "", "", item.line, "%s is an item of a shared design (a %s). A tab's "
                           "design defines no table, relationship, measure, hierarchy or security rule: add it to the "
                           "shared design, with 'Added for: <dashboard>/<tab>', and cite it as [model:<area-folder>#%s]."
                           % (item.ident, dict(KIND_NAMES)[item.kind][:-1], item.ident))
        for item in items:
            field = design.fields.get(item)
            unresolved = design.unresolved.get(item)
            if field is None and unresolved is None:
                result.add("field_not_covered", "", "", 0, "The item %s of %s needs data and is neither under '## %s' "
                           "nor under '## %s'." % (item, kb_matches.ITEMS_FILE, FIELDS, UNRESOLVED))
            elif field is None and not unresolved[1]:
                result.add("field_not_covered", "", "", unresolved[0], "%s is listed under '## %s' without a reason: "
                           "'- %s: <the reason>'." % (item, UNRESOLVED, item))
            if field is not None:
                if not field.has_from:
                    result.add("field_not_covered", "", "", field.line, "The field %s has no 'From:' line citing the "
                               "item of a shared design that supplies it, [model:<area-folder>#<identifier>]. A field "
                               "no shared design supplies stands under '## %s', with the reason." % (item, UNRESOLVED))
                for column in decided.get(item, []):
                    counts["confirmed"] += 1
                    if column in field.matches:
                        counts["cited"] += 1
                    else:
                        result.add("match_not_cited", column, "", field.line, "The column confirmed for %s in %s is not "
                                   "on a 'Match:' line of the field." % (item, kb_matches.DECISIONS_FILE))
        check_model_citations(lines, result, elsewhere, counts)
    return more


def plan_check(plan, area_folder, design_model, design_tab, elsewhere, counts):
    """A subject area's plan (design_model given) or a tab's (design_tab given)."""
    def more(lines, result):
        for line, detail in plan.malformed:
            result.add("malformed_test", "", "", line, detail)
        named = set()
        for test in plan.tests:
            if design_model is not None:
                for content, _ in bracketed(test.tests, MODEL_OPEN):
                    cited = split_citation(content)
                    if cited is not None and cited[0] == area_folder:
                        named.add(cited[1])
            else:
                named.update(strip(token) for token in test.tests.split(",") if strip(token))
        if design_model is not None:
            wanted = [(item.ident, item.line) for item in design_model.first.values() if item.kind in TESTED_KINDS]
            where = MODEL + ".md"
        else:
            wanted = ([(field.ident, field.line) for field in design_tab.fields.values()]
                      + [(ident, line) for ident, line in design_tab.filters])
            where = TAB + ".md"
        counts["to_test"] = len(wanted)
        for ident, line in wanted:
            if ident in named:
                counts["tested"] += 1
            else:
                result.add("item_not_tested", "", "", 0, "%s (%s line %d) is named on the 'Tests:' line of no test%s."
                           % (ident, where, line, " (a column is covered by a test of its table)"
                              if design_model is not None else ""))
        check_model_citations(lines, result, elsewhere, counts)
        check_test_citations(lines, result, elsewhere, counts)
    return more


# ---------------------------------------------------------------------- the command

def artifacts_of(document, paths):
    """The artifacts folder a document stands in: <artifacts>/subject-areas/<area>/ or
    <artifacts>/dashboards/<dashboard>/<tab>/; otherwise the one --artifacts names."""
    folder = os.path.dirname(os.path.abspath(document))
    up = os.path.dirname(folder)
    if os.path.basename(up) == SUBJECT_AREAS:
        return os.path.dirname(up)
    if os.path.basename(os.path.dirname(up)) == TABS_FOLDER:
        return os.path.dirname(os.path.dirname(up))
    return paths.artifacts


def tab_name(document):
    folder = os.path.dirname(os.path.abspath(document))
    return "%s/%s" % (os.path.basename(os.path.dirname(folder)), os.path.basename(folder))


def _read(path):
    try:
        with open(path, "rb") as handle:
            return kb_assemble.decode(handle.read())
    except OSError as error:
        raise Stop("cannot read the inputs: %s" % error)


def _area(paths, document, text, area):
    db = kb_store.open_database(paths)
    try:
        return kb_doccheck.find_area(db, document, text, area)
    finally:
        db.close()


def _full_known(paths):
    db = kb_store.open_database(paths)
    try:
        return kb_doccheck.known_rows(db)
    finally:
        db.close()


def _tab_inputs(folder, known):
    """The items that need data and the columns confirmed for each, from the tab's csv files (section 10)."""
    notes = []
    if not os.path.isfile(os.path.join(folder, kb_matches.ITEMS_FILE)):
        raise Stop("the tab's folder %s has no %s, which the design is checked against." % (folder, kb_matches.ITEMS_FILE))
    items = kb_matches.read_file(folder, kb_matches.ITEMS_FILE, kb_matches.ITEMS_COLUMNS, notes)
    matches = None
    if os.path.isfile(os.path.join(folder, kb_matches.MATCHES_FILE)):
        matches = kb_matches.read_file(folder, kb_matches.MATCHES_FILE, kb_matches.MATCHES_COLUMNS, notes)
    if os.path.isfile(os.path.join(folder, kb_matches.DECISIONS_FILE)):
        decisions = kb_matches.read_file(folder, kb_matches.DECISIONS_FILE, kb_matches.DECISIONS_COLUMNS, notes)
    else:
        decisions = kb_matches.Rows(kb_matches.DECISIONS_COLUMNS, [])
        notes.append("%s has no %s: no item has a confirmed column." % (folder, kb_matches.DECISIONS_FILE))
    decided = kb_matches.read_decisions(items, matches, decisions, lambda row_id: row_id in known)
    notes.extend(decided.problems)
    ids = [field[1] for field in decided.fields]
    confirmed = {field[1]: [c for c in field[6].split("\n") if c] for field in decided.fields}
    return ids, confirmed, decided, notes


def plan_kind(document, text):
    """Which design a test plan tests: the row '| Design | ... |' of its opening table, else the one beside it."""
    folder = os.path.dirname(document)
    for line in text.split("\n")[:80]:
        row = cells(line.rstrip("\r"))
        if row and len(row) >= 2 and row[0] == "Design":
            for kind in (MODEL, TAB):
                if row[1] == kind + ".md":
                    return kind
            raise Stop("the row '| Design | %s |' of %s names neither %s.md nor %s.md." % (row[1], document, MODEL, TAB))
    beside = [kind for kind in (MODEL, TAB) if os.path.isfile(os.path.join(folder, kind + ".md"))]
    if len(beside) == 1:
        return beside[0]
    raise Stop("cannot tell which design %s tests: its opening table has no row '| Design | %s.md |' or "
               "'| Design | %s.md |', and %s." % (document, MODEL, TAB, "both are beside it" if beside
                                                  else "neither is beside it"))


def check_design(paths, document, kind, area, required_file, only_unit):
    """check-doc for to-be-model.md, to-be-tab.md and test-plan.md. Returns the exit code."""
    if only_unit is not None:
        if kind != MODEL:
            raise Stop("--unit is for an as-is document or a shared design (%s.md), not for %s." % (MODEL, kind + ".md"))
        if required_file is not None:
            raise Stop("--unit and --required cannot be given together.")
        return kb_doccheck._check_unit(paths, document, only_unit, area, used=True)
    if required_file is not None and kind != MODEL:
        raise Stop("--required is for an as-is document or a shared design, not for %s.md." % kind)
    if not os.path.isfile(document):
        raise Stop("the document %s was not found." % document)
    text, unit_of_line, parts_differ = kb_doccheck.read_document(document)
    review_log = os.path.isfile(document + ".review.csv")
    check_file = document + ".check.csv"
    folder = os.path.dirname(document)
    elsewhere = Elsewhere(artifacts_of(document, paths))
    counts = {"model": 0, "test": 0, "designs": set(), "confirmed": 0, "cited": 0, "to_test": 0, "tested": 0}
    notes = []
    head = []
    unit_texts = None
    if kind == PLAN:
        kind_of_plan = plan_kind(document, text)
    if kind == MODEL or (kind == PLAN and kind_of_plan == MODEL):
        required = kb_doccheck.read_required(required_file) if required_file is not None else []
        area_id, area_name, how = _area(paths, document, text, area)
        db = kb_areas.open_area(paths, area_id)
        try:
            known = kb_doccheck.known_rows(db)
            if kind == MODEL:
                if required_file is None:
                    required = kb_doccheck.area_used_rows(db)
                unit_texts = kb_doccheck.area_unit_texts(db)
        finally:
            db.close()
        head.append("area:       %s (%s)" % (area_name, how))
    else:
        if area is not None:
            raise Stop("--area is not for %s: a tab's documents are found by their folder, "
                       "artifacts/dashboards/<dashboard>/<tab>/." % os.path.basename(document))
        required = []
        known = _full_known(paths)
        if kind != VIEW:
            head.append("tab:        %s (%s)" % (tab_name(document), folder or "."))

    if kind == MODEL:
        model = model_items(text)
        result = kb_doccheck.check(text, required, known, review_log, unit_of_line, unit_texts, changed=True,
                                   described_elsewhere=kb_doccheck.view_citations(document, text),
                                   more=model_check(model, document, elsewhere, counts))
        kb_doccheck.progress_gaps(document, list(unit_texts or []), result)
        head.insert(0, "kind:       shared design (%s.md): covers the whole subject area" % MODEL)
        head.append("required:   %d rows of the subject area" % result.rows_required)
        head.append("used:       %d items marked used by a tab, %d not" % (
            sum(1 for item in model.first.values() if item.used == "yes"),
            sum(1 for item in model.first.values() if item.used == "no")))
        head.append("covered:    %d rows (%d only listed as not described)" % (result.rows_covered, result.rows_not_described))
        added = model.added()
        head.append("items:      %d (%s)" % (len(model.first), ", ".join("%s %d" % pair for pair in model.counts())))
        head.append("added for tabs: %d%s" % (sum(len(v) for v in added.values()), "" if not added else " (%s)" % "; ".join(
            "%s: %s" % (tab, ", ".join(idents)) for tab, idents in added.items())))
    elif kind == VIEW:
        # The view's questions are in a file of their own (AD-38), checked with the view as one text.
        import kb_views
        questions = kb_views.questions_path(document)
        if os.path.isfile(questions):
            text = text + "\n" + _read(questions)
            head.append("questions:  %s (checked with the view; its lines are numbered after the view's)" % questions)
        result = kb_doccheck.check(text, required, known, review_log, unit_of_line, None, where="the Knowledge Base",
                                   more=view_check(document))
        head.insert(0, "kind:       reporting view (%s/%s/), shared by the subject areas that read it"
                    % (kb_doccheck.SHARED_VIEWS, os.path.basename(document)[:-3]))
        head.append("columns:    %d" % len(view_columns(text)))
    elif kind == TAB:
        items, confirmed, decided, notes = _tab_inputs(folder, known)
        design = tab_fields(text)
        result = kb_doccheck.check(text, required, known, review_log, unit_of_line, None, where="the Knowledge Base",
                                   more=tab_check(design, items, confirmed, elsewhere, counts))
        covered = sum(1 for item in items if item in design.fields)
        unresolved = sum(1 for item in items if item not in design.fields and item in design.unresolved)
        head.insert(0, "kind:       tab design (%s.md): checked against %s and the shared designs it cites"
                    % (TAB, ", ".join(name for name in kb_matches.FILES if os.path.isfile(os.path.join(folder, name)))))
        head.append("fields:     %d items need data: %d under '%s', %d unresolved, %d neither (%s)"
                    % (len(items), covered, FIELDS, unresolved, len(items) - covered - unresolved, decided.status_counts()))
        head.append("matches:    %d confirmed columns of the fields, %d cited on a 'Match:' line"
                    % (counts["confirmed"], counts["cited"]))
        head.append("filters:    %d P items" % len(design.filters))
        head.append("model:      %d [model:...] checked, naming %d shared design%s%s" % (
            counts["model"], len(counts["designs"]), "" if len(counts["designs"]) == 1 else "s",
            " (%s)" % ", ".join(sorted(counts["designs"])) if counts["designs"] else ""))
    else:
        plan = plan_tests(text)
        beside = os.path.join(folder, kind_of_plan + ".md")
        if not os.path.isfile(beside):
            raise Stop("the design %s that %s tests was not found beside it." % (beside, document))
        if kind_of_plan == MODEL:
            more = plan_check(plan, kb_store.folder_name(area_name), model_items(_read(beside)), None, elsewhere, counts)
            where = kb_doccheck.SLICE
        else:
            more = plan_check(plan, None, None, tab_fields(_read(beside)), elsewhere, counts)
            where = "the Knowledge Base"
        result = kb_doccheck.check(text, required, known, review_log, unit_of_line, None, where=where, more=more)
        head.insert(0, "kind:       test plan of the %s (%s.md beside it)"
                    % ("shared design" if kind_of_plan == MODEL else "tab's design", kind_of_plan))
        head.append("tests:      %d (%d malformed)" % (len(plan.tests), len(plan.malformed)))
        head.append("tested:     %d of %d %s named by a test" % (
            counts["tested"], counts["to_test"], "items of the design (T, R, M, H, S)" if kind_of_plan == MODEL
            else "fields and P items of the design"))
        head.append("model:      %d [model:...] checked, %d [test:...] checked" % (counts["model"], counts["test"]))
    kb_doccheck.write_check_file(check_file, result)
    kb_doccheck.report(document, result, head + kb_doccheck.common_head(result), check_file, unit_of_line, parts_differ,
                       unit_texts, strangers=False)
    for note in notes:
        print("note:       %s" % note)
    return 0 if result.passed() else 3
