"""used: what the tabs use of one subject area, and what they leave out (Architecture AD-30).

    python tools/kb.py used --area "<subject area>"

What a tab uses is worked out when the area database is cut (tools/kb_areas.py: the second walk, from the
queries of kind "use") and kept in it. This command only prints: every block is the result of one query
of kind "used" (tools/queries/used-*.sql) on the area database, in the order of '-- order:'. It knows
nothing of what the queries say; adding a block is adding a query file. It reads these header lines:

    -- purpose:   the heading of the block
    -- note:      one paragraph under the heading                                           (optional)
    -- empty:     the line printed when the query gives no row                              (optional)
    -- cap:       the most rows to print; the block always says how many there are          (optional)
    -- form:      'facts': the query gives (what, value) and a row is printed "- what: value" (optional)
    -- folder:    two result columns, separated by a comma, that hold the names of a dashboard and a
                  tab; the line then gives the tab's folder, <dashboard-folder>/<tab-folder>    (optional)
    -- verbatim:  as for a unit: the columns printed character for character               (optional)

Every other row is printed as a line of a unit is: "- <column>: <value>; ..." and the citation of the
result column 'cite' last.
"""
import sqlite3

import kb_areas
import kb_queries
import kb_store
import kb_units
from kb_store import Stop

KIND = "used"
FACTS = "facts"

HELP = """usage: python tools/kb.py used --area "<subject area>" [--knowledge <folder>]

Prints what the tabs use of one subject area: the figures, the tabs (dashboard pages) and the reports
placed on them that the count starts from, the rows used against the rows of the Slice table by table,
and what a shared design must list as left out: the reports no dashboard page places, and the
presentation tables and columns that no tab uses. A long list is cut at the number its block states;
the number of rows is always given whole.

The same rows decide what `units --used` and `unit <id> --used` mark as REQUIRED. Nothing is written.

  --area <name>          the subject area, by its name or its row identifier
  --knowledge <folder>   the knowledge folder (default: knowledge)"""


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


def _folder(query, names):
    """The positions of the two columns that name a dashboard and a tab, or None."""
    if "folder" not in query.header:
        return None
    wanted = [name.strip() for name in query.header["folder"].split(",")]
    if len(wanted) != 2 or any(name not in names for name in wanted):
        raise Stop("%s: '-- folder:' names two columns of the result, separated by a comma" % query.path)
    return names.index(wanted[0]), names.index(wanted[1])


def block(db, query):
    """The lines of one block."""
    if query.parameters:
        raise Stop("the query %s takes parameters; a query of kind '%s' takes none" % (query.name, KIND))
    lines = ["", "## " + query.purpose]
    if query.header.get("note"):
        lines.append(query.header["note"])
    try:
        names, rows = kb_queries.run(db, query)
    except sqlite3.Error as error:
        raise Stop("the query %s could not be run on this database: %s" % (query.name, error))
    if not rows:
        return lines + ["- " + query.header.get("empty", "No rows.")]
    cap = _cap(query)
    if cap is not None and len(rows) > cap:
        lines.append("rows: %d. The first %d are printed (the cap of this block is %d); the query %s gives them all."
                     % (len(rows), cap, cap, query.name))
        rows = rows[:cap]
    else:
        lines.append("rows: %d" % len(rows))
    if query.header.get("form") == FACTS:
        return lines + ["- %s: %s" % (kb_units._plain(kb_units._text(row[0])), kb_units._plain(kb_units._text(row[1])))
                        for row in rows]
    verbatim = {name.strip() for name in query.header.get("verbatim", "").split(",") if name.strip()}
    folder = _folder(query, names)
    for row in rows:
        shown, values = list(names), list(row)
        if folder is not None:
            place = shown.index("cite") if "cite" in shown else len(shown)
            shown.insert(place, "folder")
            values.insert(place, kb_store.folder_name(kb_units._text(row[folder[0]])) + "/"
                          + kb_store.folder_name(kb_units._text(row[folder[1]])))
        line = kb_units._line(shown, values, verbatim, False)
        lines.extend(line.lines)
    return lines


def text(db):
    """What the command prints for one area database."""
    queries = kb_queries.of_kind(KIND)
    if not queries:
        raise Stop("there is no query of kind '%s' in %s" % (KIND, kb_queries.FOLDER))
    kb_areas.used_rows(db)      # stops when the database was cut before it held what the tabs use
    area = db.execute("SELECT value FROM %s WHERE key = 'area'" % kb_store.KB_LOAD).fetchone()
    lines = ["used: what the tabs use of the subject area \"%s\"" % kb_units._plain(area[0] if area else ""),
             "Each block is the result of one predefined query of kind '%s'. A marker in square brackets is the "
             "citation of the row its line states." % KIND]
    for query in queries:
        lines += block(db, query)
    return "\n".join(lines) + "\n"


def command_used(argv):
    argv = list(argv)
    if kb_store.take_flag(argv, "--help") or kb_store.take_flag(argv, "-h"):
        print(HELP)
        return 0
    db = kb_units._open(argv)
    try:
        if argv:
            raise Stop("used takes no other argument: %s. Run: python tools/kb.py used --help" % " ".join(argv))
        out = text(db)
    finally:
        db.close()
    print(out, end="")
    return 0
