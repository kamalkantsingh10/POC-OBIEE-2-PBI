"""check-spec: the build spec the AI writes from a reviewed shared design, checked against that design (story
8.9, FR-38, FR-39, Architecture AD-35).

    python tools/kb.py check-spec --area "<subject area>" [--partial]

The design (artifacts/subject-areas/<area-folder>/to-be-model.md) is a document for people. Before a build
the agent reads it and writes to-be-model.spec.json beside it (the form: docs/skill-conventions.md, section
15). This command checks the spec against the design and writes every finding to
to-be-model.spec.check.csv:

    spec_form       the spec is not of the form (a key missing, a value of the wrong kind)
    stale           the spec's design_sha256 or design_status is not the design's as it is now
    not_reviewed    the design's status line does not say reviewed
    item_missing    an item of the design (T, T..C.., R, M, H, S) has no entry in the spec
    item_unknown    an entry names an item the design does not have, or names one twice
    not_in_design   a value (a name, type, DAX, format, folder, description, filter) does not stand, word for
                    word with white space aside, in the text of the item it names; or a field's value (its name in
                    the model, hidden, sort by, display folder, summarise) is not the one its row of the field table
                    gives, or the date table's key is not the one its 'Date table:' line names (Story 10.10)
    decided         the spec gives a value where the item leaves it open ("none until Q<n>")
    open_unknown    the spec leaves a value open with a question the item does not name
    reference       a model table, column, home table or level names something the spec does not hold; a
                    view the design points to has no file in artifacts/shared-views/vw_<name>/

A design's view item that says 'View: [view:vw_<name>]' is read together with that view's description,
artifacts/shared-views/vw_<name>/vw_<name>.md (AD-36, Story 10.8): the file's text is the item's text, and its
column rows C01, C02 ... are the item's columns T<nn>.C01, T<nn>.C02 .... Such a view must be reviewed, its
spec entry says "shared": true, and the spec's view_sha256 holds the file's checksum (otherwise not_reviewed,
spec_form, stale). Its data must be confirmed: its file says 'Data confirmed: <date>' (AD-38; otherwise view_not_confirmed).

With --partial (a MEPIC's story builds the model a part at a time, Story 8.14), an item of the design with no
entry in the spec is not item_missing but still to do: it is listed as "to_do" in the check file and does
not fail the check, nor do the findings about it (its view's file, review, data or checksum). Everything in the spec is checked as always. The full check, without --partial, passes
only when every item is in.

Exit codes: 0 the spec passes; 3 findings; 2 no design or no spec, or wrong usage. The check reads the
design only to find its items and their text; it decides nothing. It needs no Knowledge Base.
"""
import csv
import hashlib
import json
import os
import re

import kb_store
import kb_views
from kb_store import Stop

DESIGN = "to-be-model.md"
SPEC = "to-be-model.spec.json"
CHECK = "to-be-model.spec.check.csv"
VERSION = 1

ITEM_HEADING = re.compile(r"^#{2,6} ((?:T|M|H|S)\d{2})\. ")
MODEL_HEADING = re.compile(r"^#{2,6} Model table (.+?)\s*$")
HEADING = re.compile(r"^#{1,6} ")
ROW_ITEM = re.compile(r"^\|\s*((?:T\d{2}\.C\d{2})|(?:R\d{2}))\s*\|")
VIEW_ROW = re.compile(r"^\|\s*C(\d{2})\s*\|")
VIEW_POINTER = re.compile(r"\[view:(vw_[a-z0-9_]+)\]")
SHARED_VIEWS = "shared-views"
QUESTION = re.compile(r"\bQ(\d+)\b")
SHORT_COLUMN = re.compile(r"(?<![\w.])C(\d{2})(?!\w)")
FULL_COLUMN = re.compile(r"\bT\d{2}\.C\d{2}\b")
# The cells of a model table's field table that the build reads (document-structure.md, Story 10.10): spec key -> header.
FIELD_CELLS = (("model_name", "Name in the model"), ("sort_by", "Sort by"), ("display_folder", "Display folder"),
               ("summarize", "Summarise"))
HIDDEN = "Hidden"
SUMMARISE = ("none", "sum", "average", "minimum", "maximum", "count", "distinct count")
EMPTY = ("", "-")

HELP = """usage: python tools/kb.py check-spec --area "<subject area>" [--partial] [--artifacts <folder>]

Checks artifacts/subject-areas/<area-folder>/to-be-model.spec.json, the build spec the agent writes from the
reviewed shared design, against that design: every item has its one entry, every value stands word for word
in its item's text, what the design leaves open stays open, the spec is not older than the design. The
findings go to to-be-model.spec.check.csv. build-model builds only from a spec that passes.

  --partial   a part of the model at a time (one story of a MEPIC): the design's items not in the spec yet
              are listed as still to do (to_do), not as findings
Exit codes: 0 passes; 3 findings; 2 no design, no spec, or wrong usage."""


def norm(text):
    """Text with every run of white space as one space and back quotes removed, for 'stands word for word'."""
    return re.sub(r"\s+", " ", (text or "").replace("`", "")).strip()


class DesignText:
    """What the check needs of a design: its status line, checksum, opening and the text of each item."""

    def __init__(self, path):
        with open(path, "rb") as handle:
            raw = handle.read()
        self.sha256 = hashlib.sha256(raw).hexdigest()
        lines = raw.decode("utf-8").split("\n")
        self.status = lines[0].strip() if lines else ""
        self.items = {}               # identifier -> its text
        self.model_tables = {}        # model table name -> its text
        fenced = []
        inside = False
        for line in lines:
            if line.startswith("```"):
                fenced.append(True)
                inside = not inside
            else:
                fenced.append(inside)
        headings = [i for i, line in enumerate(lines) if not fenced[i] and HEADING.match(line)]
        second = [i for i in headings if lines[i].startswith("## ")]
        self.opening = "\n".join(lines[:second[0] if second else len(lines)])
        for n, at in enumerate(headings):
            after = headings[n + 1] if n + 1 < len(headings) else len(lines)
            body = "\n".join(lines[at:after])
            found = ITEM_HEADING.match(lines[at])
            if found:
                self.items.setdefault(found.group(1), body)
            found = MODEL_HEADING.match(lines[at])
            if found:
                self.model_tables.setdefault(found.group(1), body)
        for i, line in enumerate(lines):
            found = None if fenced[i] else ROW_ITEM.match(line)
            if found:
                self.items.setdefault(found.group(1), line)
        # The views the design points to, read from artifacts/shared-views/ (AD-36).
        self.views = {}               # view name -> (item, sha256, status line), or (item, None, None) when missing
        self.confirmed = {}           # view name -> whether its file says 'Data confirmed:' (AD-38)
        folder = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(path)))), SHARED_VIEWS)
        for ident in sorted(i for i in self.items if re.fullmatch(r"T\d{2}", i)):
            named = VIEW_POINTER.findall(self.items[ident])
            if not named:
                continue
            view_path = kb_views.view_path(folder, named[0])
            if not os.path.isfile(view_path):
                self.views[named[0]] = (ident, None, None)
                continue
            with open(view_path, "rb") as handle:
                view_raw = handle.read()
            view_lines = view_raw.decode("utf-8").split("\n")
            self.views[named[0]] = (ident, hashlib.sha256(view_raw).hexdigest(), view_lines[0].strip())
            self.confirmed[named[0]] = any(line.startswith("Data confirmed:") for line in view_lines)
            self.items[ident] += "\n" + "\n".join(view_lines)
            for line in view_lines:
                found = VIEW_ROW.match(line)
                if found:
                    self.items.setdefault("%s.C%s" % (ident, found.group(1)), line)


class Check:
    def __init__(self):
        self.findings = []            # (kind, item, detail)
        self.to_do = []               # with partial: the design's items not in the spec yet

    def add(self, kind, item, detail):
        self.findings.append((kind, item, detail))


def need(check, entry, key, kinds, where, optional=False):
    """The value of entry[key] when it is of one of the kinds; a spec_form finding otherwise."""
    if not isinstance(entry, dict):
        check.add("spec_form", where, "an entry is not an object")
        return None
    if key not in entry:
        if not optional:
            check.add("spec_form", where, "no key '%s'" % key)
        return None
    value = entry[key]
    if value is None and optional:
        return None
    if not isinstance(value, kinds):
        check.add("spec_form", where, "'%s' is not %s" % (key, " or ".join(k.__name__ for k in kinds)))
        return None
    return value


def stands(check, design_text, item, key, value):
    """A value must stand word for word in the text of its item."""
    if value is None or value == "":
        return
    if norm(value) not in norm(design_text):
        check.add("not_in_design", item, "%s '%s' is not in the text of %s" % (key, value[:80], item))


def together(check, design_text, item, key, ident, value, view_items=()):
    """A column identifier and its value (a display name, a level name) must stand on one line of the item. A
    column of a view of artifacts/shared-views/ (its T item in view_items) may stand there as the view's own C<nn>."""
    if not ident or not value:
        return
    short = ident.split(".", 1)[1] if "." in ident and ident.split(".", 1)[0] in view_items else None
    for line in design_text.split("\n"):
        found = ident in line or (short is not None and re.search(r"(?<![\w.])%s(?!\w)" % re.escape(short), line))
        if found and norm(value) in norm(line):
            return
    check.add("not_in_design", item, "no line of %s holds both %s and %s '%s'" % (item, ident, key, value[:60]))


def agrees(check, design_text, item, label, value):
    """Where the design states 'label: yes|no' for the item, the spec's value must be the same."""
    found = re.search(r"%s:\s*(yes|no)\b" % re.escape(label), design_text, re.IGNORECASE)
    if found and value is not None and found.group(1).lower() != value:
        check.add("not_in_design", item, "%s is '%s' in the design and '%s' in the spec" % (label, found.group(1), value))


def open_value(check, text, item, key, value, question):
    """A value left open must be open in the design with the same question; a value given must not be open there."""
    said = norm(text)
    if value is None:
        if not question:
            check.add("spec_form", item, "'%s' is empty and no question is named in 'open'" % key)
        elif not re.search(r"\b%s\b" % re.escape(question), said):
            check.add("open_unknown", item, "%s is left open with %s, which the item does not name" % (key, question))
    elif re.search(r"DAX[^\n]{0,40}none until Q\d+", text or ""):
        check.add("decided", item, "%s is given, and the item says it waits for an answer ('none until ...')" % key)


def column_of(text, reads):
    """The T column a cell or a line names: in full (T03.C04), or as a view's own C04 under the T item reads."""
    found = FULL_COLUMN.search(text or "")
    if found:
        return found.group(0)
    found = SHORT_COLUMN.search(text or "")
    return "%s.C%s" % (reads, found.group(1)) if found and reads else None


def field_rows(text, reads):
    """The rows of a model table's field tables (the tables whose heading has 'From new column'), by the T column
    each names: {T column: {heading: cell}}."""
    rows, heading = {}, None
    for line in (text or "").split("\n"):
        line = line.strip()
        if not line.startswith("|"):
            heading = None
            continue
        cells = kb_views.cells(line)
        if heading is None:
            heading = cells if "From new column" in cells else []
            continue
        if not heading or all(re.fullmatch(r"[-: ]*", cell) for cell in cells):
            continue
        row = dict(zip(heading, cells))
        ident = column_of(row.get("From new column", ""), reads)
        if ident:
            rows.setdefault(ident, row)
    return rows


def cell_value(cell):
    """A cell as the spec copies it: back quotes, and double quotes around the whole, removed."""
    value = norm(cell)
    if len(value) > 1 and value[0] == value[-1] == '"':
        value = value[1:-1].strip()
    return value


def hidden_of(cell):
    """What a field row's 'Hidden' cell says: True (yes), False (no), the question it waits for ('Q1'), or None."""
    value = cell_value(cell).lower()
    if value.startswith("yes"):
        return True
    if value.startswith("no") and not QUESTION.search(value):
        return False
    found = QUESTION.search(cell_value(cell))
    return found.group(0) if found else None


def check_field(check, text, name, field, row, reads, columns, pointed):
    """One field of a model table: its values against its row of the field table, where the design has that cell;
    elsewhere a value given must stand on one line with its column (Story 10.10)."""
    ident = need(check, field, "column", (str,), name)
    if ident is not None and ident not in columns:
        check.add("reference", name, "a field names the column %s, which the spec does not hold" % ident)
    together(check, text, name, "display name", ident,
             need(check, field, "display_name", (str,), name, optional=True), pointed)
    if not isinstance(field, dict):
        return
    if "shown" not in field:
        check.add("spec_form", name, "the field %s has no key 'shown' (true, false, or null when the design leaves "
                  "it open)" % ident)
    shown = field.get("shown")
    question = field.get("open")
    if shown is not None and not isinstance(shown, bool):
        check.add("spec_form", name, "'shown' of %s is true, false or null" % ident)
        shown = True
    said = hidden_of(row[HIDDEN]) if row is not None and HIDDEN in row else "not said"
    if shown is None and "shown" in field:
        if not question:
            check.add("spec_form", name, "'shown' of %s is null and no question is named in 'open'" % ident)
        elif said == "not said":
            line = next((l for l in text.split("\n") if ident and ident in l), "")
            if not re.search(r"\b%s\b" % re.escape(question), line):
                check.add("open_unknown", name, "%s is left open with %s, which its line does not name" % (ident, question))
        elif said != question:
            check.add("open_unknown" if not isinstance(said, bool) else "not_in_design", name,
                      "%s is left open with %s, and its Hidden cell says '%s'" % (ident, question, row[HIDDEN]))
    elif isinstance(shown, bool) and said != "not said":
        if isinstance(said, str):
            check.add("decided", name, "%s is %s in the spec, and its Hidden cell waits for an answer (%s)"
                      % (ident, "shown" if shown else "hidden", said))
        elif said is None or said == shown:
            check.add("not_in_design", name, "%s is %s in the spec, and its Hidden cell says '%s'"
                      % (ident, "shown" if shown else "hidden", row[HIDDEN]))
    for key, heading in FIELD_CELLS:
        value = need(check, field, key, (str,), name, optional=True)
        if value is None:
            if row is not None and heading in row and cell_value(row[heading]) not in EMPTY:
                check.add("not_in_design", name, "%s of %s is '%s' in its row, and the spec leaves it out"
                          % (heading, ident, cell_value(row[heading])))
            continue
        if key == "summarize" and value.lower() not in SUMMARISE:
            check.add("spec_form", name, "summarize of %s is one of %s, or null" % (ident, ", ".join(SUMMARISE)))
            continue
        if key == "sort_by" and (value not in columns or (reads and not value.startswith(reads + "."))):
            check.add("reference", name, "%s is sorted by %s, which is no column of the view %s" % (ident, value, reads))
        if row is None or heading not in row:
            together(check, text, name, key.replace("_", " "), ident, value, pointed)
            continue
        cell = cell_value(row[heading])
        if key == "sort_by":
            cell = column_of(cell, reads) or cell
        same = cell.lower() == norm(value).lower() if key == "summarize" else cell == norm(value)
        if not same:
            check.add("not_in_design", name, "%s of %s is '%s' in its row and '%s' in the spec" % (heading, ident, cell, value))


def check_date_key(check, text, name, table, date_table, reads, columns):
    """The date table's key: the column its 'Date table:' line names (Story 10.10)."""
    date_key = need(check, table, "date_key", (str,), name, optional=True)
    named = [column_of(line, reads) for line in text.split("\n") if re.search(r"date table", line, re.I)]
    named = [ident for ident in named if ident]
    if date_key is None:
        if date_table and named:
            check.add("not_in_design", name, "the design names %s as the key of the date table, and the spec leaves "
                      "date_key out" % named[0])
        return
    if not date_table:
        check.add("spec_form", name, "date_key is given, and the table is not the date table")
    elif date_key not in named:
        check.add("not_in_design", name, "no 'Date table:' line of %s names %s as its key" % (name, date_key))
    if date_key not in columns or (reads and not date_key.startswith(reads + ".")):
        check.add("reference", name, "the key of the date table %s is no column of the view %s" % (date_key, reads))


def check_spec(design, spec, partial=False):
    check = Check()
    if not design.status.startswith("Status: reviewed"):
        check.add("not_reviewed", "", "the design's status line is '%s'" % design.status)
    if not isinstance(spec, dict):
        check.add("spec_form", "", "the spec is not a JSON object")
        return check
    if spec.get("spec_version") != VERSION:
        check.add("spec_form", "", "spec_version is not %d" % VERSION)
    if spec.get("design_sha256") != design.sha256 or spec.get("design_status") != design.status:
        check.add("stale", "", "the spec was written from another version of the design: write it again")
    shas = spec.get("view_sha256") or {}
    for name, (ident, sha, status) in sorted(design.views.items()):
        if sha is None:
            check.add("reference", ident, "%s points to %s, which has no file %s" % (ident, name, kb_views.shown(name)))
            continue
        if not status.startswith("Status: reviewed"):
            check.add("not_reviewed", ident, "the view %s is not reviewed (its status line: '%s')" % (name, status))
        elif not design.confirmed.get(name):
            check.add("view_not_confirmed", ident, "the data of the view %s is not confirmed: run its tests "
                      "(<view>.test.sql), and when they match its file says 'Data confirmed: <date>'" % name)
        if shas.get(name) != sha:
            check.add("stale", ident, "view_sha256 holds no checksum, or another, for %s: write the spec again" % name)
    pointed = {ident for ident, _, _ in design.views.values()}
    seen = {}

    def item_of(entry, where):
        item = need(check, entry, "item", (str,), where)
        if item is None:
            return None
        if item not in design.items:
            check.add("item_unknown", item, "the design has no item %s" % item)
            return None
        if item in seen:
            check.add("item_unknown", item, "named twice in the spec")
            return None
        seen[item] = True
        return item

    storage = spec.get("storage_mode")
    if storage is not None:
        if storage not in ("import", "directQuery"):
            check.add("spec_form", "opening", "storage_mode is import, directQuery or null")
        elif storage.lower() not in design.opening.lower():
            check.add("not_in_design", "opening", "storage mode %s is not in the design's opening" % storage)
    elif spec.get("storage_mode_open"):
        open_value(check, design.opening, "opening", "storage_mode", None, spec.get("storage_mode_open"))

    columns = {}
    for view in spec.get("views") or []:
        item = item_of(view, "views")
        if item is None:
            continue
        text = design.items[item]
        for key in ("name", "obiee_table"):
            stands(check, text, item, key, need(check, view, key, (str,), item))
        stands(check, text, item, "obiee_schema", need(check, view, "obiee_schema", (str,), item, optional=True))
        stands(check, text, item, "filter", need(check, view, "filter", (str,), item, optional=True))
        agrees(check, text, item, "Used by a tab", view.get("used_by_tab"))
        query = need(check, view, "query", (str,), item, optional=True)
        stands(check, text, item, "query", query)
        shared = need(check, view, "shared", (bool,), item, optional=True) or False
        if shared != (item in pointed):
            check.add("spec_form", item, "'shared' is %s, and the design's item %s point to a view of %s/" % (
                "true" if shared else "false or missing", "does not" if item not in pointed else "does", SHARED_VIEWS))
        for join in need(check, view, "joins", (list,), item, optional=True) or []:
            for key in ("left_table", "left_column", "right_table", "right_column", "kind"):
                stands(check, text, item, "join " + key, need(check, join, key, (str,), item))
        for column in need(check, view, "columns", (list,), item) or []:
            col = item_of(column, item)
            if col is None:
                continue
            if not col.startswith(item + "."):
                check.add("reference", col, "a column of %s is listed under %s" % (col.split(".")[0], item))
            row = design.items[col]
            for key in ("name", "type", "obiee_column"):
                stands(check, row, col, key, need(check, column, key, (str,), col))
            stands(check, row, col, "obiee_table", need(check, column, "obiee_table", (str,), col, optional=True))
            columns[col] = column
    tables = {}
    for table in spec.get("model_tables") or []:
        name = need(check, table, "name", (str,), "model_tables")
        if name is None:
            continue
        text = design.model_tables.get(name)
        if text is None:
            check.add("not_in_design", name, "the design has no heading 'Model table %s'" % name)
            text = ""
        tables[name] = table
        reads = need(check, table, "reads", (str,), name, optional=True)
        if reads is None:
            open_value(check, text, name, "reads", None, table.get("open"))
        else:
            stands(check, text, name, "reads", reads)
            if not any(c.startswith(reads + ".") for c in columns):
                check.add("reference", name, "reads %s, which the spec has no view of" % reads)
        date_table = need(check, table, "date_table", (bool,), name)
        if date_table is not None:
            agrees(check, text, name, "Date table", "yes" if date_table else "no")
        check_date_key(check, text, name, table, date_table, reads, columns)
        rows = field_rows(text, reads)
        for field in need(check, table, "fields", (list,), name, optional=True) or []:
            ident = field.get("column") if isinstance(field, dict) else None
            check_field(check, text, name, field, rows.get(ident), reads, columns, pointed)
    for rel in spec.get("relationships") or []:
        item = item_of(rel, "relationships")
        if item is None:
            continue
        row = design.items[item]
        for key in ("from", "to"):
            value = need(check, rel, key, (str,), item)
            stands(check, row, item, key, value)
            if value is not None and value not in columns:
                check.add("reference", item, "%s names %s, which the spec does not hold" % (key, value))
        cardinality = need(check, rel, "cardinality", (str,), item, optional=True)
        if cardinality is not None and cardinality not in ("many to one", "one to one", "many to many"):
            check.add("spec_form", item, "cardinality is many to one, one to one, many to many or null")
        elif cardinality is not None and cardinality not in norm(row).lower() and "..n" not in row:
            check.add("not_in_design", item, "the cardinality %s is not in the row of %s" % (cardinality, item))
        direction = need(check, rel, "direction", (str,), item, optional=True)
        if direction is not None and direction not in ("single", "both"):
            check.add("spec_form", item, "direction is single, both or null")
        elif direction == "both" and "both" not in norm(row).lower():
            check.add("not_in_design", item, "both directions is not in the row of %s" % item)
    for measure in spec.get("measures") or []:
        item = item_of(measure, "measures")
        if item is None:
            continue
        text = design.items[item]
        for key in ("name", "home_table"):
            stands(check, text, item, key, need(check, measure, key, (str,), item))
        home = measure.get("home_table")
        if isinstance(home, str) and home not in tables:
            check.add("reference", item, "home table %s is no model table of the spec" % home)
        for key in ("format", "display_folder", "description"):
            stands(check, text, item, key, need(check, measure, key, (str,), item, optional=True))
        dax = need(check, measure, "dax", (str,), item, optional=True)
        stands(check, text, item, "dax", dax)
        open_value(check, text, item, "dax", dax, measure.get("open"))
        agrees(check, text, item, "Used by a tab", measure.get("used_by_tab"))
    for hierarchy in spec.get("hierarchies") or []:
        item = item_of(hierarchy, "hierarchies")
        if item is None:
            continue
        text = design.items[item]
        stands(check, text, item, "name", need(check, hierarchy, "name", (str,), item))
        if hierarchy.get("open"):
            open_value(check, text, item, "levels", None, hierarchy.get("open"))
        elif re.search(r"none until Q\d+", text):
            check.add("decided", item, "the levels are given, and the item says it waits for an answer ('none until ...')")
        agrees(check, text, item, "Used by a tab", hierarchy.get("used_by_tab"))
        for level in need(check, hierarchy, "levels", (list,), item) or []:
            ident = need(check, level, "column", (str,), item)
            together(check, text, item, "level", ident, need(check, level, "name", (str,), item), pointed)
            if ident is not None and ident not in columns:
                check.add("reference", item, "a level names %s, which the spec does not hold" % ident)
    for role in spec.get("roles") or []:
        item = item_of(role, "roles")
        if item is None:
            continue
        text = design.items[item]
        stands(check, text, item, "name", need(check, role, "name", (str,), item))
        stands(check, text, item, "obiee_role", need(check, role, "obiee_role", (str,), item, optional=True))
        agrees(check, text, item, "Used by a tab", role.get("used_by_tab"))
        table = need(check, role, "table", (str,), item, optional=True)
        stands(check, text, item, "table", table)
        if table is not None and table not in tables:
            check.add("reference", item, "the role filters %s, which is no model table of the spec" % table)
        flt = need(check, role, "filter", (str,), item, optional=True)
        stands(check, text, item, "filter", flt)
        open_value(check, text, item, "filter", flt, role.get("open"))
    for item in sorted(design.items):
        if item not in seen:
            if partial:
                check.to_do.append(item)
            else:
                check.add("item_missing", item, "the design's item %s has no entry in the spec" % item)
    if partial:
        # A finding about an item that is still to do belongs to the story that adds it (its view's file, review,
        # data confirmation or checksum): it is not this story's. What the spec holds is checked as always.
        later = set(check.to_do)
        check.findings = [f for f in check.findings if f[1] not in later]
    return check


def paths_of(paths, area):
    folder = paths.area_folder(area)
    return os.path.join(folder, DESIGN), os.path.join(folder, SPEC), os.path.join(folder, CHECK)


def load(design_path, spec_path):
    if not os.path.isfile(design_path):
        raise Stop("the shared design %s was not found: design the subject area first (to-be skill)" % design_path)
    if not os.path.isfile(spec_path):
        raise Stop("the build spec %s was not found: the agent writes it from the design (\"Build the semantic layer\")"
                   % spec_path)
    try:
        with open(spec_path, encoding="utf-8") as handle:
            spec = json.load(handle)
    except ValueError as error:
        raise Stop("%s is not JSON: %s" % (spec_path, error))
    return DesignText(design_path), spec


def run_check(design_path, spec_path, check_path, partial=False):
    design, spec = load(design_path, spec_path)
    check = check_spec(design, spec, partial)
    with open(check_path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, quoting=csv.QUOTE_ALL, lineterminator="\n")
        writer.writerow(["finding", "item", "detail"])
        writer.writerows(check.findings)
        writer.writerows(("to_do", item, "still to do: not in the spec yet (--partial)") for item in check.to_do)
    return spec, check


def command_check_spec(argv):
    argv = list(argv)
    if kb_store.take_flag(argv, "--help") or kb_store.take_flag(argv, "-h"):
        print(HELP)
        return 0
    paths = kb_store.Paths.take(argv)
    area = kb_store.take_option(argv, "--area")
    partial = kb_store.take_flag(argv, "--partial")
    if argv or not area:
        raise Stop("give the subject area and nothing else: --area \"<subject area>\" [--partial]")
    design_path, spec_path, check_path = paths_of(paths, area)
    spec, check = run_check(design_path, spec_path, check_path, partial)
    print("spec:       %s" % spec_path)
    print("design:     %s" % design_path)
    print("findings:   %d -> %s" % (len(check.findings), check_path))
    for kind, item, detail in check.findings[:40]:
        print("  %-14s %-8s %s" % (kind, item, detail))
    if len(check.findings) > 40:
        print("  ... and %d more in %s" % (len(check.findings) - 40, check_path))
    if partial:
        print("still to do: %d item(s) of the design not in the spec yet%s" % (
            len(check.to_do), ": " + ", ".join(check.to_do[:30]) + (" ..." if len(check.to_do) > 30 else "") if check.to_do else ""))
    return 3 if check.findings else 0
