"""The stocktake: the map of the estate, written from predefined queries only (story 7.1, Architecture AD-23).

    python tools/kb.py stocktake

The document is artifacts/stocktake.md. Everything in it is the result of a query file in tools/queries:

    kind 'stocktake head'      rows of (what, value): the lines at the top, the date of the extract among them
    kind 'stocktake problem'   each row is a reason why the order of work cannot be proposed; printed at the
                               top; any row makes the exit code 3
    kind 'stocktake'           one section each, in the order of '-- order:'. The heading is the header line
                               '-- title:', the first paragraph the purpose, then the rows as a table.

This program knows nothing of what the queries say: adding a section is adding a query file. It reads
these things of a section query, and nothing else:

    a result column named 'cite', or whose name begins with 'cite ', holds a row identifier (or several,
        one to a line) and is printed as citations; its heading is the rest of the name, or 'row';
    '-- note:'    a paragraph printed under the purpose (how a figure was worked out, what it leaves out);
    '-- empty:'   what to say when the query gives no row;
    '-- cap:'     the most rows to print; when there are more, the section says how many of how many it shows;
    '-- needs:'   'no problem': the section is not worked out when a problem query gave a row.

No clock is read: the same Knowledge Base gives the same bytes.
"""
import os
import sqlite3

import kb_citations
import kb_queries
import kb_store
from kb_store import Stop

HEAD_KIND = "stocktake head"
PROBLEM_KIND = "stocktake problem"
SECTION_KIND = "stocktake"
FILE = "stocktake.md"
CITE = "cite"
NEEDS_NO_PROBLEM = "no problem"

HELP = """usage: python tools/kb.py stocktake [--knowledge <folder>] [--artifacts <folder>]

Writes <artifacts>/stocktake.md, the map of the estate: the counts, every dashboard and tab with the
reports placed on it and the subject areas they use, what depends on each subject area, what no report
uses, the reports no dashboard places, and a proposed order of work.

Every section is the result of one predefined query (tools/queries/stocktake-*.sql), named in the section,
so that a person can read it and run it. The file is written whole each time; the same Knowledge Base
gives the same file.

Exit code 0: written. Exit code 3: written, and the order of work could not be proposed (no catalog, or
no report column linked to the repository); the top of the document says why. Exit code 2: wrong usage,
or a query that could not be run."""


def _text(value):
    return "" if value is None else str(value)


def cell(value):
    """A value as the cell of a table: on one line, and nothing in it ends the cell, opens a citation or starts markup."""
    out = []
    for c in " ".join(_text(value).split()):
        out.append({"\\": "\\\\", "|": "\\|", "[": "&#91;", "`": "\\`", "<": "&lt;", "*": "\\*"}.get(c, c))
    return "".join(out)


def cited(value):
    """The citations of a cell that holds row identifiers, one to a line. A bar is escaped for the table;
    the citation reads the same, since a backslash before any character stands for that character."""
    marks = [kb_citations.cite(row_id) for row_id in _text(value).split("\n") if row_id]
    return " ".join(marks).replace("|", "\\|")


def is_cite(name):
    return name == CITE or name.startswith(CITE + " ")


def _run(db, query):
    if query.parameters:
        raise Stop("the query %s takes parameters; a stocktake query takes none" % query.name)
    try:
        return kb_queries.run(db, query)
    except sqlite3.Error as error:
        raise Stop("the query %s could not be run on this database: %s" % (query.name, error))


def _cap(query):
    if "cap" not in query.header:
        return None
    try:
        cap = int(query.header["cap"])
    except ValueError:
        cap = 0
    if cap < 1:
        raise Stop("%s: '-- cap:' must be a whole number above 0" % query.path)
    return cap


def section(db, query, problems):
    """The lines of one section."""
    lines = ["## " + query.header.get("title", query.name), "", query.purpose, ""]
    if query.header.get("note"):
        lines += [query.header["note"], ""]
    lines += ["Query: `%s`." % query.name, ""]
    if problems and query.header.get("needs") == NEEDS_NO_PROBLEM:
        return lines + ["Not worked out: see the top of this document.", ""]
    names, rows = _run(db, query)
    if not rows:
        return lines + [query.header.get("empty", "No rows."), ""]
    cap = _cap(query)
    if cap is not None and len(rows) > cap:
        lines += ["The first %d of %d rows are shown (the cap of this section is %d); the query gives them all."
                  % (cap, len(rows), cap), ""]
        rows = rows[:cap]
    else:
        lines += ["Rows: %d." % len(rows), ""]
    lines.append("| " + " | ".join(cell(n[len(CITE):].strip() or "row") if is_cite(n) else cell(n) for n in names) + " |")
    lines.append("|" + "|".join(" --- " for _ in names) + "|")
    for row in rows:
        lines.append("| " + " | ".join(cited(v) if is_cite(n) else cell(v) for n, v in zip(names, row)) + " |")
    return lines + [""]


def document(db):
    """(text of the stocktake, the problems found, the number of sections)."""
    sections = kb_queries.of_kind(SECTION_KIND)
    if not sections:
        raise Stop("there is no query of kind '%s' in %s" % (SECTION_KIND, kb_queries.FOLDER))
    lines = ["# Stocktake of the estate", ""]
    for query in kb_queries.of_kind(HEAD_KIND):
        for row in _run(db, query)[1]:
            lines.append("- %s: %s" % (cell(row[0]), cell(row[1]) if len(row) > 1 else ""))
    lines += ["", "Written by `python tools/kb.py stocktake` from the predefined queries `stocktake-*` in `tools/queries`: "
              "each section names the query it is the result of. A marker in square brackets is the citation of the row named on its line.", ""]
    problems = []
    for query in kb_queries.of_kind(PROBLEM_KIND):
        problems += [" ".join(_text(row[0]).split()) for row in _run(db, query)[1]]
    for problem in problems:
        lines += ["**The order of work cannot be proposed.** " + cell(problem), ""]
    for query in sections:
        lines += section(db, query, problems)
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines) + "\n", problems, len(sections)


def write_whole(path, text):
    """The file is there complete or not at all: written beside itself, then put in place."""
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    temporary = path + ".tmp"
    with open(temporary, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    os.replace(temporary, path)


def command_stocktake(argv):
    argv = list(argv)
    if "--help" in argv or "-h" in argv:
        print(HELP)
        return 0
    paths = kb_store.Paths.take(argv)
    if argv:
        raise Stop("stocktake takes no argument: '%s'\n\n%s" % (argv[0], HELP))
    db = kb_store.open_database(paths)
    try:
        text, problems, sections = document(db)
    finally:
        db.close()
    path = os.path.join(paths.artifacts, FILE)
    write_whole(path, text)
    print("wrote %s (%d sections, %d lines)" % (path, sections, text.count("\n")))
    for problem in problems:
        print("the order of work cannot be proposed: " + problem)
    return 3 if problems else 0
