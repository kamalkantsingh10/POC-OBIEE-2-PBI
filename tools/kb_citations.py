"""Citations: how a row identifier is written in a document, and the check that each names a row.

The form is the one of docs/skill-conventions.md section 3, and the same as the jar's: [kb:<row id>],
where a ] of the identifier is written \\] and a backslash \\\\ (a line feed \\n, a carriage return \\r).
"""
import sqlite3

import kb_store
from kb_store import Stop

OPEN = "[kb:"


def cite(row_id):
    out = []
    for c in row_id:
        out.append({"\\": "\\\\", "]": "\\]", "\n": "\\n", "\r": "\\r"}.get(c, c))
    return OPEN + "".join(out) + "]"


def find(line):
    """The citations of one line: a list of (row identifier, closed)."""
    found = []
    at = line.find(OPEN)
    while at >= 0:
        i = at + len(OPEN)
        value = []
        closed = False
        while i < len(line):
            c = line[i]
            if c == "\\" and i + 1 < len(line):
                value.append({"n": "\n", "r": "\r"}.get(line[i + 1], line[i + 1]))
                i += 2
                continue
            if c == "]":
                closed = True
                i += 1
                break
            value.append(c)
            i += 1
        found.append(("".join(value), closed))
        at = line.find(OPEN, i) if closed else -1
    return found


def citations(text):
    """Every citation outside fenced blocks: a list of (line number, row identifier, closed)."""
    found = []
    fence = None
    for number, line in enumerate(text.split("\n"), start=1):
        stripped = line.lstrip(" ")
        if len(line) - len(stripped) <= 3 and (stripped.startswith("```") or stripped.startswith("~~~")):
            mark = stripped[:3]
            if fence is None:
                fence = mark
            elif fence == mark:
                fence = None
            continue
        if fence is None:
            for row_id, closed in find(line.rstrip("\r")):
                found.append((number, row_id, closed))
    return found


HELP = """usage: python tools/kb.py check-citations <document.md> [--knowledge <folder>]

Checks that every citation in the document names a row of the Knowledge Base. A citation is the marker
in square brackets that sql prints for a row identifier. Text inside fenced blocks is not read.

It checks that the rows exist. It does not check that the statements about them are true.

Exit code 0: every citation names a row. Exit code 3: a citation names no row, one is not closed on
its line, or the document has no citation at all. Exit code 2: the document cannot be read."""


def command_check_citations(argv):
    argv = list(argv)
    if kb_store.take_flag(argv, "--help") or kb_store.take_flag(argv, "-h"):
        print(HELP)
        return 0
    paths = kb_store.Paths.take(argv)
    if len(argv) != 1:
        raise Stop("check-citations takes one document. Run: python tools/kb.py check-citations --help")
    try:
        with open(argv[0], "r", encoding="utf-8") as handle:
            text = handle.read()
    except (OSError, UnicodeDecodeError) as error:
        raise Stop("cannot read %s: %s" % (argv[0], getattr(error, "strerror", None) or error))
    found = citations(text)
    db = kb_store.open_database(paths)
    try:
        wanted = sorted({row_id for _, row_id, closed in found if closed})
        known = set()
        for start in range(0, len(wanted), 400):
            part = wanted[start:start + 400]
            known.update(r[0] for r in db.execute(
                "SELECT DISTINCT id FROM %s WHERE id IN (%s)" % (kb_store.KB_IDS, ", ".join("?" * len(part))), part))
    finally:
        db.close()
    problems = []
    for number, row_id, closed in found:
        if not closed:
            problems.append("line %d: a citation is opened and not closed on its line: %s%s" % (number, OPEN, row_id[:80]))
        elif row_id not in known:
            problems.append("line %d: names no row of the Knowledge Base: %s" % (number, cite(row_id)))
    print("document:  %s" % argv[0])
    print("citations: %d, naming %d different rows" % (len(found), len({r for _, r, c in found if c})))
    print("not found: %d" % len(problems))
    for problem in problems:
        print("  " + problem)
    if not found:
        print("problem: the document has no citation. Every fact in a report cites the row it rests on.")
        return 3
    if problems:
        print("Copy each citation from the output of sql, character for character; or remove the statement.")
        return 3
    print("Every citation names a row. Whether each statement is true of its row is not checked here.")
    return 0
