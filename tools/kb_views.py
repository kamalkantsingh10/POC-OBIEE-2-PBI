"""The reporting views, written first, one at a time (Story 8.12, FR-45, Architecture AD-38): the check of their files.

One reporting view per OBIEE business table, in a folder of its own, artifacts/shared-views/vw_<name>/ (Story
10.8), each written by a helper of the agent and reviewed by another, four files with one purpose each:

    vw_<name>.md          the description: what it replaces, the mapping of view columns to logical columns, joins
                          and filter in words; no SQL
    vw_<name>.sql         the CREATE VIEW over gold, with its comments, written by the AI with the gold names Data
                          Engineering filled in (a view whose gold names are missing is not written: it is blocked)
    vw_<name>.test.sql    the data test: OBIEE's logical SQL and the view's query, each counting the rows of every
                          combination of the view's columns (COUNT(*)), so that a row lost or repeated shows (Story 10.9)
    open-questions.md     its open questions and their answers

The review log and the check file (vw_<name>.md.review.csv, vw_<name>.md.check.csv) are in the same folder. Views
written before Story 10.8 lay at the top of artifacts/shared-views/, their questions in open-questions/vw_<name>.md:
move_flat moves them, and shared-views runs it.

check-doc reads only what is robust to read: lines that start with a fixed label, the rows of the mapping table,
whether the script creates the view and names each of its columns, two comment lines of the test file, and that
both of its queries count rows (Story 10.9). It never reads the meaning of the SQL: the review does, and the data
test is the gate. When the data matches, the
description gets 'Data confirmed: <date>', and build-model builds a semantic model only on confirmed views. This
module names no table and no column of the Knowledge Base.
"""
import os
import re

FOLDER = "shared-views"
QUESTIONS = "open-questions.md"
OLD_QUESTIONS = "open-questions"   # the folder of the questions files before Story 10.8
CONFIRMED = "Data confirmed:"
NAME = re.compile(r"^vw_[a-z0-9_]+$")
ITEM = re.compile(r"^C\d{2}$")
CITATION = re.compile(r"\s*\[(?:kb|answer):[^\]]*\]")
OBIEE_LINE = "-- OBIEE query"
VIEW_LINE = "-- View query"
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}\b")
COUNT = re.compile(r"count\s*\(\s*\*\s*\)", re.I)


def _query(lines, start, other):
    """The query after the comment line at start, up to the other comment line or the end, comments left out."""
    after = lines[start + 1:other] if other > start else lines[start + 1:]
    return " ".join(line for line in after if not line.startswith("--"))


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


def view_folder(shared_views, name):
    """artifacts/shared-views/vw_<name>: everything about one view."""
    return os.path.join(shared_views, name)


def view_path(shared_views, name):
    """The description of the view name: artifacts/shared-views/vw_<name>/vw_<name>.md."""
    return os.path.join(view_folder(shared_views, name), name + ".md")


def shown(name, file_name=None):
    """The path of a view's file as messages show it: shared-views/vw_<name>/<file>."""
    return "%s/%s/%s" % (FOLDER, name, file_name or name + ".md")


def questions_path(view_path):
    return os.path.join(os.path.dirname(view_path), QUESTIONS)


def is_view(path):
    """Whether path is a view's description: artifacts/shared-views/vw_<name>/vw_<name>.md."""
    folder = os.path.dirname(os.path.abspath(path))
    return (os.path.basename(os.path.dirname(folder)) == FOLDER
            and os.path.basename(path) == os.path.basename(folder) + ".md")


def is_questions(path):
    """Whether path is a view's questions file: artifacts/shared-views/vw_<name>/open-questions.md."""
    folder = os.path.dirname(os.path.abspath(path))
    return os.path.basename(os.path.dirname(folder)) == FOLDER and os.path.basename(path) == QUESTIONS


def view_files(shared_views):
    """The descriptions of the views written in shared_views, sorted by name."""
    if not os.path.isdir(shared_views):
        return []
    return [view_path(shared_views, name) for name in sorted(os.listdir(shared_views))
            if NAME.match(name) and os.path.isfile(view_path(shared_views, name))]


def _flat_view(file_name):
    """The view a file at the top of artifacts/shared-views belongs to in the old layout, or None."""
    name = file_name.split(".", 1)[0]
    return name if NAME.match(name) and "." in file_name else None


def move_flat(shared_views):
    """Moves the views of the old, flat layout into one folder each: vw_<name>.* to vw_<name>/, and
    open-questions/vw_<name>.md to vw_<name>/open-questions.md. Changes no content and overwrites nothing: a view
    one of whose files is already in its new place is not moved, and each such file is a problem. Removes
    open-questions/ when it is left empty. Returns (moved, problems): moved lists (view, number of files)."""
    moves = {}
    if not os.path.isdir(shared_views):
        return [], []
    for file_name in sorted(os.listdir(shared_views)):
        source = os.path.join(shared_views, file_name)
        name = _flat_view(file_name)
        if name and os.path.isfile(source):
            moves.setdefault(name, []).append((source, os.path.join(view_folder(shared_views, name), file_name)))
    old = os.path.join(shared_views, OLD_QUESTIONS)
    if os.path.isdir(old):
        for file_name in sorted(os.listdir(old)):
            source = os.path.join(old, file_name)
            if file_name.endswith(".md") and NAME.match(file_name[:-3]) and os.path.isfile(source):
                name = file_name[:-3]
                moves.setdefault(name, []).append((source, os.path.join(view_folder(shared_views, name), QUESTIONS)))
    moved, problems = [], []
    for name in sorted(moves):
        taken = [target for _, target in moves[name] if os.path.lexists(target)]
        if taken:
            problems += ["%s: not moved, %s is already there" % (os.path.relpath(source, shared_views),
                                                                   os.path.relpath(target, shared_views))
                         for source, target in moves[name] if target in taken]
            continue
        os.makedirs(view_folder(shared_views, name), exist_ok=True)
        for source, target in moves[name]:
            os.rename(source, target)
        moved.append((name, len(moves[name])))
    if os.path.isdir(old) and not os.listdir(old):
        os.rmdir(old)
    return moved, problems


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
    # The test: two comment lines, each followed by its query, and that each query counts rows; nothing else is read.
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
            obiee, query = (_query(test, starts[0], starts[1]), _query(test, starts[1], starts[0]))
            # Story 10.9: both sides count the rows of each combination; DISTINCT would hide a repeated row.
            if not re.search(r"count\s*\(", obiee, re.I):
                problem("%s.test.sql: the OBIEE query selects the columns and a count of rows (COUNT(*)), the rows of "
                        "each combination." % view.name)
            if (not COUNT.search(query) or not re.search(r"group\s+by", query, re.I) or view.name not in query
                    or re.search(r"select\s+distinct", query, re.I)):
                problem("%s.test.sql: the view query is SELECT <columns>, COUNT(*) ... FROM <schema>.%s GROUP BY "
                        "<columns>, without DISTINCT." % (view.name, view.name))
    if not os.path.isfile(view.questions_path):
        problem("The view has no questions file %s (it has '## Open questions' even when there is none)."
                % shown(view.name, QUESTIONS))
    return view
