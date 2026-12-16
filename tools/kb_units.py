"""units, unit: a subject area handed over one small piece of work at a time (Story 6.2).

A unit is not a file. It is printed on demand from the area database by running predefined queries,
and this module holds nothing about what a unit contains:

  - the queries of kind "units" list the units, in writing order;
  - the queries of kind "unit <kind>" make up the printout of a unit of that kind, one block each.

So a kind of unit is added, or changed, by adding or editing query files under tools/queries/. This
module names no kind of unit and no table or column of the Knowledge Base; one printer prints the
result of any query.

What a query of kind "units" returns, one row to a unit:
    unit_id, number, name   the identifier: unit_id alone when number is NULL, otherwise
                            <unit_id>-<number, two digits>-<name as a folder name, 40 characters at most>
    kind                    the kind of unit: its printout is the queries of kind "unit <kind>"
    title                   one line for a person
    subject                 what the unit is about; given to the unit's queries as :subject

What a query of kind "unit <kind>" returns, one row to a printed line. Three column names are read
by the printer and are not printed as values:
    cite        the row identifier this line states; printed last on the line, as a citation
    required    the table the row is in, when a document must cover the row; NULL otherwise
    depth       how far the line is indented under the lines above it (0 when absent)
Every other column is printed as "<column name>: <value>". A NULL is left out; an empty text is
printed as (empty). Header lines of the query file the printer reads:
    -- purpose:   the heading of the block
    -- note:      one line under the heading: how to read the block                       (optional)
    -- empty:     the line printed when the query gives no row; without it the block
                  is left out                                                              (optional)
    -- verbatim:  the columns that hold source text, separated by commas. Such a value is
                  printed character for character: between back quotes on the line, or,
                  when it has a line break or a back quote, between two fence lines        (optional)

With --used (Architecture AD-30, AD-31), for the shared design: the units and their printouts are the same, and
every row stays one the document must cover (the shared design covers the whole subject area). A line that
states a row no tab uses (the table kb_used of the area database) ends with "REQUIRED, not used by any tab", so
that the design can mark the item it writes as used by a tab or not. The list counts both.
"""
import os
import sqlite3

import kb_citations
import kb_queries
import kb_store
from kb_store import Stop

LIST_KIND = "units"
UNIT_KIND = "unit "
PART_LINES = 400
HEAD_LINES = 3
MARK = "REQUIRED"
NOT_USED = "not used by any tab"
INDENT = "  "
READ_BY_PRINTER = ("cite", "required", "depth")
NAME_LENGTH = 40

UNITS_HELP = """usage: python tools/kb.py units --area "<subject area>" [--used] [--knowledge <folder>]

Lists the units of work of one subject area, in the order to write them: position, identifier, kind,
number of parts, the number of rows a document must cover, and the title. Each unit is printed with
  python tools/kb.py unit <unit-id> --area "<subject area>"

  --area <name>          the subject area, by its name or its row identifier
  --used                 for the shared design: also count, per unit, the rows that a tab uses (a report
                         placed on a dashboard page); every row is still to be covered.
                         What the tabs use: python tools/kb.py used --area "<subject area>"
  --knowledge <folder>   the knowledge folder (default: knowledge)"""

UNIT_HELP = """usage: python tools/kb.py unit <unit-id> --area "<subject area>" [--used] [--part <n>]
                              [--knowledge <folder>]

Prints one unit of work: everything the Knowledge Base holds about it, already joined, in blocks. Each
block has the purpose of the query that gave it as its heading. A line that ends with a marker in
square brackets states the row the marker names: copy the marker to cite it. A line that ends with
%s states a row the document must cover.

A unit longer than %d lines comes in parts. Without --part the first part is printed, and its second
line says how many there are.

  --part <n>             which part to print (default: 1)
  --area <name>          the subject area, by its name or its row identifier
  --used                 for the shared design: a line that states a row no tab uses ends with
                         "%s, %s" (it is still to be covered)
  --knowledge <folder>   the knowledge folder (default: knowledge)

The identifiers come from: python tools/kb.py units --area "<subject area>\"""" % (MARK, PART_LINES, MARK, NOT_USED)


class Unit:
    def __init__(self, unit_id, position, kind, title, subject):
        self.id = unit_id
        self.position = position
        self.kind = kind
        self.title = title
        self.subject = subject
        self.parts = None       # filled by units(): how many parts the printout has
        self.required = None    # filled by units(): how many rows a document must cover


class Line:
    """One row of a query result as printed: its lines, and the row it states."""

    def __init__(self, lines, cite, required):
        self.lines = lines
        self.cite = cite
        self.required = required
        self.unused = False


class Block:
    def __init__(self, heading, note, lines):
        self.heading = heading
        self.note = note
        self.lines = lines


def _text(value):
    return value if isinstance(value, str) else str(value)


def _one_line(text):
    return text.replace("\\", "\\\\").replace("\r", "\\r").replace("\n", "\\n")


def _plain(text):
    """A value that is not source text, as the command sql prints one: changed only when it has a line break."""
    return _one_line(text) if ("\n" in text or "\r" in text) else text


def _fence(text):
    longest, run = 2, 0
    for c in text:
        run = run + 1 if c == "`" else 0
        longest = max(longest, run)
    return "`" * (longest + 1)


def _line(names, row, verbatim, fenced):
    """One result row as a Line. With fenced False a value with line breaks is written on the line."""
    record = dict(zip(names, row))
    said, below = [], []
    for name, value in zip(names, row):
        if name in READ_BY_PRINTER or value is None:
            continue
        text = _text(value)
        if text == "":
            shown = "(empty)"
        elif name not in verbatim:
            shown = _plain(text)
        elif "\n" not in text and "\r" not in text and "`" not in text:
            shown = "`%s`" % text
        elif fenced:
            mark = _fence(text)
            below.append([mark] + text.split("\n") + [mark])
            shown = "(exactly as extracted, between fence lines below: block %d)" % len(below)
        else:
            mark = _fence(text)[:-2] or "`"
            while mark in _one_line(text):
                mark += "`"
            shown = "(on one line: a line break is written \\n, a carriage return \\r, a backslash \\\\) %s%s%s" % (
                mark, _one_line(text), mark)
        said.append("%s: %s" % (name, shown))
    try:
        depth = max(0, int(record.get("depth") or 0))
    except (TypeError, ValueError):
        depth = 0
    cite = record.get("cite")
    required = record.get("required")
    text = INDENT * depth + "- " + "; ".join(said)
    if cite is not None and cite != "":
        text += " " + kb_citations.cite(_text(cite))
        if required:
            text += " " + MARK
    else:
        cite, required = None, None
    lines = [text]
    for block in below:
        lines.extend(block)
    return Line(lines, cite, required or None)


def _run(db, query, parameters=None):
    try:
        return kb_queries.run(db, query, parameters)
    except sqlite3.Error as error:
        raise Stop("the query %s could not be run on this database: %s" % (query.name, error))


def _listed(db):
    """The units in writing order, as the queries of kind "units" give them."""
    found = []
    seen = set()
    for query in kb_queries.of_kind(LIST_KIND):
        names, rows = _run(db, query)
        for needed in ("unit_id", "number", "name", "kind", "title", "subject"):
            if needed not in names:
                raise Stop("the query %s must return the column %s" % (query.name, needed))
        for row in rows:
            record = dict(zip(names, row))
            unit_id = _text(record["unit_id"])
            if record["number"] is not None:
                name = kb_store.folder_name(_text(record["name"] or ""))[:NAME_LENGTH]
                if name.endswith("-"):
                    name = name[:-1]
                unit_id = "%s-%02d-%s" % (unit_id, int(record["number"]), name)
            if unit_id in seen:
                raise Stop("the query %s gives the unit %s a second time" % (query.name, unit_id))
            seen.add(unit_id)
            found.append(Unit(unit_id, len(found) + 1, _text(record["kind"]), _text(record["title"]),
                              _text(record["subject"] if record["subject"] is not None else "")))
    return found


def _find(db, unit_id):
    listed = _listed(db)
    for unit in listed:
        if unit.id == unit_id:
            return unit
    near = [u.id for u in listed if u.id.startswith(unit_id) or unit_id.startswith(u.id)]
    raise Stop("there is no unit '%s' in this subject area%s. The command units lists them."
               % (unit_id, (" (did you mean %s?)" % ", ".join(near[:5])) if near else ""))


def _used(db, used):
    """The rows a tab uses, as a set of (table, row identifier), when used is asked for; None otherwise."""
    if not used:
        return None
    try:
        import kb_areas
    except ImportError:
        raise Stop("the subject area databases are not available in this copy of the tools (kb_areas.py is missing)")
    return kb_areas.used_rows(db)


def _unmark(line, used):
    """With the rows a tab uses given: a line that states a required row no tab uses says so; it stays required."""
    if used is not None and line.required and (_text(line.required), _text(line.cite)) not in used:
        line.lines[0] = line.lines[0] + ", " + NOT_USED
        line.unused = True
    return line


def _blocks(db, unit, used=None):
    """The printout of a unit before it is cut into parts: one Block for each query of its kind."""
    queries = kb_queries.of_kind(UNIT_KIND + unit.kind)
    if not queries:
        raise Stop("no predefined query is of kind '%s%s', so the unit %s cannot be printed (%s)"
                   % (UNIT_KIND, unit.kind, unit.id, kb_queries.FOLDER))
    room = PART_LINES - HEAD_LINES - 3
    blocks = []
    for query in queries:
        names, rows = _run(db, query, {"subject": unit.subject, "unit": unit.id})
        verbatim = {name.strip() for name in query.header.get("verbatim", "").split(",") if name.strip()}
        lines = []
        for row in rows:
            line = _line(names, row, verbatim, True)
            if len(line.lines) > room:
                line = _line(names, row, verbatim, False)
            lines.append(_unmark(line, used))
        if not lines:
            if not query.header.get("empty"):
                continue
            lines.append(Line(["- " + query.header["empty"]], None, None))
        blocks.append(Block(query.purpose, query.header.get("note", ""), lines))
    return blocks


def _parts(blocks):
    """The blocks cut into parts: each a list of (text lines, Line or None), no row of a query split."""
    room = PART_LINES - HEAD_LINES
    parts = [[]]

    def size():
        return sum(len(lines) for lines, _ in parts[-1])

    for block in blocks:
        heading = ["", "## " + block.heading] + ([block.note] if block.note else [])
        if parts[-1] and size() + len(heading) + len(block.lines[0].lines) > room:
            parts.append([])
        parts[-1].append((heading, None))
        for line in block.lines:
            if size() + len(line.lines) > room:
                parts.append([(["", "## " + block.heading + " (continued from the part before)"], None)])
            parts[-1].append((line.lines, line))
    return parts


def _required(parts):
    return [[line for _, line in part if line is not None and line.required] for part in parts]


def units(db, used=False):
    """The units in writing order, each with its number of parts and of rows a document must cover.
    With used, also the number of those rows that a tab uses (unit.used)."""
    listed = _listed(db)
    rows = _used(db, used)
    for unit in listed:
        required = _required(_parts(_blocks(db, unit, rows)))
        unit.parts = len(required)
        unit.required = len({(line.required, line.cite) for part in required for line in part})
        unit.used = None if rows is None else len({(line.required, line.cite) for part in required for line in part
                                                   if not line.unused})
    return listed


def required_rows(db, used=False):
    """Every (unit identifier, table, row identifier) a document must cover, in writing order. The same with
    used: a shared design covers the whole subject area (AD-31)."""
    found = []
    rows = _used(db, used)
    for unit in _listed(db):
        seen = set()
        for part in _required(_parts(_blocks(db, unit, rows))):
            for line in part:
                key = (line.required, line.cite)
                if key not in seen:
                    seen.add(key)
                    found.append((unit.id, _text(line.required), _text(line.cite)))
    return found


def unit_text(db, unit_id, part=None, used=False):
    """The printout of one unit, or of one part of it when it is longer than a part may be.
    With used, a row the document must cover is one that a tab uses."""
    unit = _find(db, unit_id)
    parts = _parts(_blocks(db, unit, _used(db, used)))
    required = _required(parts)
    number = 1 if part is None else part
    if number < 1 or number > len(parts):
        raise Stop("the unit %s has %d part%s; there is no part %d"
                   % (unit.id, len(parts), "" if len(parts) == 1 else "s", number))
    total = len({(line.required, line.cite) for each in required for line in each})
    out = ["unit %s (kind %s): %s" % (unit.id, unit.kind, _plain(unit.title))]
    if len(parts) == 1:
        out.append("part 1 of 1: this is the whole unit.")
    elif number < len(parts):
        out.append("part %d of %d: this is NOT the whole unit. For the next part run the same command with --part %d."
                   % (number, len(parts), number + 1))
    else:
        out.append("part %d of %d: this is the last part." % (number, len(parts)))
    cover = "none in this unit." if total == 0 else "%d in this unit%s, each on a line that ends with %s." % (
        total, "" if len(parts) == 1 else ", %d of them in this part" % len(required[number - 1]), MARK)
    out.append("rows the document must cover: %s To cite a row, copy the marker in square brackets at the end of "
               "its line exactly." % cover)
    for lines, _ in parts[number - 1]:
        out.extend(lines)
    return "\n".join(out) + "\n"


def _open(argv):
    """The area database the command line names: by --area, or a database file given directly."""
    paths = kb_store.Paths.take(argv)
    area = kb_store.take_option(argv, "--area")
    database = kb_store.take_option(argv, "--database")
    if database is not None:
        if not os.path.isfile(database):
            raise Stop("there is no database file %s" % database)
        return sqlite3.connect("file:" + kb_store._uri_path(database) + "?mode=ro", uri=True)
    if area is None:
        raise Stop("say which subject area: --area \"<name>\"")
    try:
        import kb_areas
    except ImportError:
        raise Stop("the subject area databases are not available in this copy of the tools (kb_areas.py is missing)")
    return kb_areas.open_area(paths, area)


def command_units(argv):
    argv = list(argv)
    if kb_store.take_flag(argv, "--help") or kb_store.take_flag(argv, "-h"):
        print(UNITS_HELP)
        return 0
    used = kb_store.take_flag(argv, "--used")
    db = _open(argv)
    try:
        if argv:
            raise Stop("units takes no other argument: %s. Run: python tools/kb.py units --help" % " ".join(argv))
        found = units(db, used)
    finally:
        db.close()
    print("units: %d, in the order to write them; rows a document must cover: %d%s"
          % (len(found), sum(unit.required for unit in found),
             "" if not used else "; of them a tab uses: %d" % sum(unit.used for unit in found)))
    print("each line: position. identifier (kind; parts; rows to cover%s) title" % (", of them used by a tab" if used else ""))
    for unit in found:
        print("%d. %s (%s; %d part%s; %d to cover%s) %s" % (unit.position, unit.id, unit.kind, unit.parts,
                                                            "" if unit.parts == 1 else "s", unit.required,
                                                            "" if not used else ", %d used" % unit.used,
                                                            _plain(unit.title)))
    print("to print one: python tools/kb.py unit <identifier> --area \"<subject area>\"%s" % (" --used" if used else ""))
    return 0


def command_unit(argv):
    argv = list(argv)
    if kb_store.take_flag(argv, "--help") or kb_store.take_flag(argv, "-h"):
        print(UNIT_HELP)
        return 0
    part_text = kb_store.take_option(argv, "--part")
    part = None
    if part_text is not None:
        try:
            part = int(part_text)
        except ValueError:
            raise Stop("--part needs a whole number, not '%s'" % part_text)
    used = kb_store.take_flag(argv, "--used")
    db = _open(argv)
    try:
        if len(argv) != 1 or argv[0].startswith("--"):
            raise Stop("unit takes one unit identifier. Run: python tools/kb.py unit --help")
        text = unit_text(db, argv[0], part, used)
    finally:
        db.close()
    print(text, end="")
    return 0
