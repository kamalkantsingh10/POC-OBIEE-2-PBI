"""The reporting views, written first, one at a time (Story 8.12, FR-45, Architecture AD-38): the check of their files.

One reporting view per OBIEE business table, in artifacts/shared-views/, each written by a helper of the agent and
reviewed by another, four files with one purpose each:

    vw_<name>.md                   the description: what it replaces, the mapping of view columns to logical
                                   columns, joins and filter in words; no SQL
    vw_<name>.sql                  the CREATE VIEW over gold, with its comments, written by the AI with the gold
                                   names Data Engineering filled in (a view whose gold names are missing is not
                                   written: it is blocked)
    vw_<name>.test.sql             the data test: OBIEE's logical SQL and SELECT DISTINCT on the view
    open-questions/vw_<name>.md    its open questions and their answers

check-doc reads only what is robust to read: lines that start with a fixed label, the rows of the mapping table,
whether the script creates the view and names each of its columns, and two comment lines of the test file. It
never reads the meaning of the SQL: the review does, and the data test is the gate. When the data matches, the
description gets 'Data confirmed: <date>', and build-model builds a semantic model only on confirmed views. This
module names no table and no column of the Knowledge Base.
"""
import os
import re

FOLDER = "shared-views"
QUESTIONS = "open-questions"
CONFIRMED = "Data confirmed:"
NAME = re.compile(r"^vw_[a-z0-9_]+$")
ITEM = re.compile(r"^C\d{2}$")
CITATION = re.compile(r"\s*\[(?:kb|answer):[^\]]*\]")
OBIEE_LINE = "-- OBIEE query"
VIEW_LINE = "-- View query"
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}\b")


class View:
    """What the check reads of one view's files. problems lists what is not in the form (malformed_view)."""

    def __init__(self, path):
        self.path = path
        self.name = os.path.basename(path)[:-3]
        self.status = ""
        self.columns = []          # dicts: item, name, logical
        self.confirmed = ""        # the 'Data confirmed:' line, or ""
        self.problems = []

    @property
    def sql_path(self):
        return self.path[:-3] + ".sql"

    @property
    def test_path(self):
        return self.path[:-3] + ".test.sql"

    @property
    def questions_path(self):
        return questions_path(self.path)


def questions_path(view_path):
    return os.path.join(os.path.dirname(view_path), QUESTIONS, os.path.basename(view_path))


def plain(text):
    return CITATION.sub("", text or "").strip()


def cells(line):
    if not line.startswith("|"):
        return None
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip())[1:-1]]


def _read(path):
    with open(path, "rb") as handle:
        return handle.read().decode("utf-8").replace("\r\n", "\n")


def read_view(path):
    """The view of path (its description), with its script, its test and its questions, as
    obiee-to-be/references/write-a-view.md lays them out."""
    view = View(path)
    lines = _read(path).split("\n")
    view.status = lines[0].strip() if lines else ""
    problem = view.problems.append
    if not NAME.match(view.name):
        problem("A view's files are named vw_<name> in lower case, digits and _, not '%s'." % view.name)
    if not any(re.match(r"^#\s+%s\s*$" % re.escape(view.name), line) for line in lines):
        problem("The description has no heading '# %s'." % view.name)
    if not any(line.startswith("Replaces:") and "[kb:" in line for line in lines):
        problem("The description has no line 'Replaces:' naming the business table with its marker.")
    view.confirmed = next((line for line in lines if line.startswith(CONFIRMED)), "")
    if view.confirmed and not DATE.match(view.confirmed[len(CONFIRMED):].strip()):
        problem("'%s' is followed by the date the data matched, as YYYY-MM-DD." % CONFIRMED)
    # The mapping table: its cells 'Column' and 'Logical column' are found by its heading.
    at, names = {}, set()
    for line in lines:
        row = cells(line)
        if not row:
            continue
        if row[0] == "Item":
            at = {cell: i for i, cell in enumerate(row)}
            if "Column" not in at or "Logical column" not in at:
                problem("The mapping table's heading has the cells 'Column' and 'Logical column'.")
                at = {}
            continue
        if not at or not ITEM.match(row[0]) or len(row) < len(at):
            continue
        column = {"item": row[0], "name": row[at["Column"]].strip("`"), "logical": plain(row[at["Logical column"]])}
        if not column["logical"]:
            problem("%s: the logical column is empty." % row[0])
        if column["name"].lower() in names:
            problem("The column %s is in the view twice." % column["name"])
        names.add(column["name"].lower())
        view.columns.append(column)
    if not view.columns:
        problem("The description has no mapping table (| Item | Column | Logical column | ... |, then | C01 | ...).")
    # The script: that it creates the view, names each column, and holds no placeholder.
    if not os.path.isfile(view.sql_path):
        problem("The view has no script %s.sql (the CREATE VIEW, written with the description)." % view.name)
    else:
        sql = _read(view.sql_path)
        code = "\n".join(line.split("--", 1)[0] for line in sql.split("\n"))
        if not re.search(r"create\s+(or\s+(replace|alter)\s+)?view\s+[^\s(]*\b%s\b" % re.escape(view.name), code, re.I):
            problem("%s.sql does not create the view %s (CREATE VIEW <schema>.%s AS ...)." % (view.name, view.name,
                                                                                             view.name))
        if "<<" in code or "missing" in code.lower():
            problem("%s.sql holds a placeholder: a view whose gold names are missing is not written (it is blocked)."
                    % view.name)
        for column in view.columns:
            if not re.search(r"(?<![\w.])[\"\[`]?%s[\"\]`]?(?!\w)" % re.escape(column["name"]), code, re.I):
                problem("%s.sql does not name the column %s %s of the mapping table." % (view.name, column["item"],
                                                                                         column["name"]))
    # The test: two comment lines, each followed by its query; nothing else of it is read.
    if not os.path.isfile(view.test_path):
        problem("The view has no test %s.test.sql (OBIEE's query and the view's)." % view.name)
    else:
        test = _read(view.test_path).split("\n")
        starts = [next((i for i, line in enumerate(test) if line.startswith(label)), None)
                  for label in (OBIEE_LINE, VIEW_LINE)]
        if None in starts:
            problem("%s.test.sql has a line starting '%s' and one starting '%s', each followed by its query."
                    % (view.name, OBIEE_LINE, VIEW_LINE))
        else:
            after = test[starts[1] + 1:] if starts[1] > starts[0] else test[starts[1] + 1:starts[0]]
            query = " ".join(line for line in after if not line.startswith("--"))
            if not re.search(r"select\s+distinct", query, re.I) or view.name not in query:
                problem("%s.test.sql: the view query is SELECT DISTINCT ... FROM <schema>.%s." % (view.name, view.name))
    if not os.path.isfile(view.questions_path):
        problem("The view has no questions file %s/%s/%s.md (it has '## Open questions' even when there is none)."
                % (FOLDER, QUESTIONS, view.name))
    return view
