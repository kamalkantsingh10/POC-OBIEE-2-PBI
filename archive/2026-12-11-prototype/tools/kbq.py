#!/usr/bin/env python3
"""Small query functions over a Knowledge Base, for an agent to call as often as it needs.

Standard library only. Works with Python 3.8 or later. Reads a Knowledge Base (or a Slice) folder written by
the jar; never writes into it.

Each function gives a small piece of information. None of them knows a table or a column by name: what a
column means and which table it points at come from the Knowledge Base's own `schema` table, and the caller
chooses every link to follow. Every row is given with its Row identifier, and `cite()` writes it the way a
document cites it.

As a command:

    python tools/kbq.py <kb-folder> tables
    python tools/kbq.py <kb-folder> describe <table>
    python tools/kbq.py <kb-folder> find "<text>" [--table <table>] [--limit <n>]
    python tools/kbq.py <kb-folder> row "<citation or row identifier>" [--limit <n>] [--full]
    python tools/kbq.py <kb-folder> select <table> [--where <column>=<value>]... [--contains <column>=<text>]...
                                    [--columns <a,b>] [--count-by <column>] [--limit <n>] [--full]
    python tools/kbq.py <kb-folder> follow [--from "<citation>"]... [--from-table <table> [--where ...] [--contains ...]]
                                    --via <table>.<match column>[:<out column>][*|+] ... [--limit <n>]

As a library, in a short script of your own (run it from the project folder):

    import sys; sys.path.insert(0, "tools")
    from kbq import KB, cite
    kb = KB("kb/sampleapp")
    for row in kb.select("physical_tables", contains={"name": "revenue"}):
        print(cite(row["row_id"]), row["name"])

Exit codes of the command: 0 looked up (also when nothing was found); 2 wrong usage, or no such Knowledge Base,
table or column.
"""

import argparse
import csv
import os
import sys

ROW_ID = "row_id"
ABOUT_THE_KB = ("manifest", "schema", "schema_tables")
SHOWN_CHARACTERS = 300
DEFAULT_LIMIT = 10


class KbError(Exception):
    """The Knowledge Base, a table or a column is not there, or the request cannot be understood."""


def cite(row_id):
    """The citation of a row, as a document must write it: [kb:<row identifier>], with ] and \\ escaped."""
    escaped = row_id.replace("\\", "\\\\").replace("]", "\\]").replace("\n", "\\n").replace("\r", "\\r")
    return "[kb:" + escaped + "]"


def bare(given):
    """The Row identifier from what was typed: bare, with kb: before it, or as it is cited, in brackets."""
    text = given.strip()
    if text.startswith("[kb:") and text.endswith("]"):
        inner = text[4:-1]
        out, i = [], 0
        while i < len(inner):
            c = inner[i]
            if c == "\\" and i + 1 < len(inner):
                nxt = inner[i + 1]
                out.append("\n" if nxt == "n" else "\r" if nxt == "r" else nxt)
                i += 2
            else:
                out.append(c)
                i += 1
        return "".join(out)
    if text.startswith("kb:"):
        return text[3:]
    return given


def _lines(cell):
    return cell.split("\n") if "\n" in cell else [cell]


class Table(object):
    """One table read back: its name, its header and its rows, every cell a string exactly as written."""

    def __init__(self, name, header, rows):
        self.name = name
        self.header = header
        self.rows = rows
        self._index = dict((column, i) for i, column in enumerate(header))

    def has(self, column):
        return column in self._index

    def get(self, row, column):
        i = self._index.get(column)
        return "" if i is None else row[i]

    def record(self, row):
        return dict(zip(self.header, row))


class KB(object):
    """A Knowledge Base or Slice folder. The list of tables comes from manifest.csv, not from the directory."""

    def __init__(self, folder):
        self.folder = folder
        if not os.path.isdir(folder):
            raise KbError("the Knowledge Base folder %s was not found." % folder)
        manifest = os.path.join(folder, "manifest.csv")
        if not os.path.isfile(manifest):
            raise KbError("%s has no manifest.csv, so it is not a Knowledge Base or a Slice written by the jar." % folder)
        self.manifest = {}
        header, rows = self._read(manifest)
        if "key" not in header or "value" not in header:
            raise KbError("%s has no 'key' and 'value' columns." % manifest)
        k, v = header.index("key"), header.index("value")
        for row in rows:
            self.manifest[row[k]] = row[v]
        self.names = ["manifest"] + [n for n in self.manifest.get("tables", "").split(" ") if n and n != "manifest"]
        self._tables = {"manifest": Table("manifest", header, rows)}
        self._schema = None

    @staticmethod
    def _read(path):
        csv.field_size_limit(min(sys.maxsize, 2 ** 31 - 1))
        with open(path, "r", encoding="utf-8", newline="") as handle:
            reader = csv.reader(handle)
            header = next(reader, [])
            rows = [row + [""] * (len(header) - len(row)) for row in reader]
        return header, rows

    @property
    def estate(self):
        return self.manifest.get("rpd_ids", "")

    def has(self, name):
        return name in self.names

    def table(self, name):
        """The named table. Raises KbError, naming the tables there are, when the manifest does not list it."""
        if name not in self._tables:
            if name not in self.names:
                raise KbError("no table '%s' in %s. Its tables: %s" % (name, self.folder, ", ".join(self.names)))
            path = os.path.join(self.folder, name + ".csv")
            if not os.path.isfile(path):
                raise KbError("manifest.csv lists table '%s' but %s is missing. Write the folder again." % (name, path))
            header, rows = self._read(path)
            self._tables[name] = Table(name, header, rows)
        return self._tables[name]

    def _column(self, table, column):
        if not table.has(column):
            raise KbError("no column '%s' in table %s. Its columns: %s" % (column, table.name, ", ".join(table.header)))

    # ---- what the Knowledge Base says about itself

    def _load_schema(self):
        if self._schema is None:
            tables, columns = {}, {}
            if self.has("schema_tables"):
                t = self.table("schema_tables")
                for row in t.rows:
                    tables[t.get(row, "table")] = (t.get(row, "description"), t.get(row, "row_meaning"))
            if self.has("schema"):
                t = self.table("schema")
                for row in t.rows:
                    columns.setdefault(t.get(row, "table"), {})[t.get(row, "column")] = {
                        "column": t.get(row, "column"), "meaning": t.get(row, "meaning"),
                        "references_table": t.get(row, "references_table"),
                        "references_column": t.get(row, "references_column"), "note": t.get(row, "note")}
            self._schema = (tables, columns)
        return self._schema

    def has_schema(self):
        return bool(self._load_schema()[1])

    def tables(self):
        """Every table: name, number of rows, whether its rows can be cited, description, what one row is."""
        described = self._load_schema()[0]
        result = []
        for name in self.names:
            table = self.table(name)
            description, row_meaning = described.get(name, ("", ""))
            result.append({"table": name, "rows": len(table.rows), "has_row_id": table.has(ROW_ID),
                           "description": description, "row_meaning": row_meaning})
        return result

    def describe(self, name):
        """The table's columns in file order: meaning, the table and column each points at, and the schema's note."""
        table = self.table(name)
        described = self._load_schema()[1].get(name, {})
        empty = {"meaning": "", "references_table": "", "references_column": "", "note": ""}
        return [dict(described.get(column, empty), column=column) for column in table.header]

    def is_identifier_column(self, name, column):
        """True for the Row identifier and for a column that points at another table (by the schema, or by its name)."""
        if column == ROW_ID:
            return True
        info = self._load_schema()[1].get(name, {}).get(column)
        if info is not None:
            return bool(info["references_table"])
        return column.endswith("_id") or column.endswith("_ids")

    # ---- the query functions

    def find(self, text, table=None):
        """Rows that hold the text in a cell of their own, letter case ignored, per table: {table: [(row, column, whole)]}.

        Row identifiers and columns that point at another table are not searched, nor a cell that begins like the
        row's own identifier (a list of identifiers): an identifier repeats the names of everything above its row.
        Rows whose whole cell is the text come first.
        """
        wanted = text.lower()
        found = {}
        for name in self.names:
            if name in ABOUT_THE_KB or (table is not None and table != name):
                continue
            t = self.table(name)
            searched = [c for c in t.header if not self.is_identifier_column(name, c)]
            hits = []
            for number, row in enumerate(t.rows, 1):
                own = t.get(row, ROW_ID)
                prefix = own[:own.index("::") + 2] if "::" in own[1:] else None
                best, whole = None, False
                for column in searched:
                    cell = t.get(row, column)
                    if prefix and cell.startswith(prefix):
                        continue
                    low = cell.lower()
                    if low == wanted:
                        best, whole = column, True
                        break
                    if best is None and wanted in low:
                        best = column
                if best is not None:
                    hits.append((dict(t.record(row), _table=name, _number=number), best, whole))
            if hits:
                hits.sort(key=lambda h: not h[2])
                found[name] = hits
        if table is not None:
            self.table(table)
        return found

    def row(self, row_id):
        """The rows with this Row identifier (one, unless two tables share it), each as a dict with _table and _number."""
        found = []
        for name in self.names:
            if name in ABOUT_THE_KB:
                continue
            t = self.table(name)
            if not t.has(ROW_ID):
                continue
            for number, row in enumerate(t.rows, 1):
                if t.get(row, ROW_ID) == row_id:
                    found.append(dict(t.record(row), _table=name, _number=number))
        return found

    def pointing_at(self, row_id):
        """The rows that point at this Row identifier: [(table, column, [rows])]. Every cell is compared, also a cell that lists several identifiers, one to a line."""
        found = []
        for name in self.names:
            if name in ABOUT_THE_KB:
                continue
            t = self.table(name)
            for column in t.header:
                if column == ROW_ID:
                    continue
                hits = [dict(t.record(row), _table=name, _number=number) for number, row in enumerate(t.rows, 1)
                        if row_id in _lines(t.get(row, column))]
                if hits:
                    found.append((name, column, hits))
        return found

    def select(self, name, where=None, contains=None):
        """The rows of one table that pass every condition, in file order, as dicts with _table and _number.

        where: {column: value} or [(column, value)], the cell is exactly the value. contains: the cell contains the text, letter case ignored.
        """
        t = self.table(name)
        exact = list(where.items()) if isinstance(where, dict) else list(where or [])
        partial = list(contains.items()) if isinstance(contains, dict) else list(contains or [])
        for column, _ in exact + partial:
            self._column(t, column)
        found = []
        for number, row in enumerate(t.rows, 1):
            if all(t.get(row, c) == v for c, v in exact) and all(v.lower() in t.get(row, c).lower() for c, v in partial):
                found.append(dict(t.record(row), _table=name, _number=number))
        return found

    def follow(self, start, table, match, out=ROW_ID, repeat=False, keep=False):
        """One step along a link you chose. Returns a dict: values, rows_matched, rows_with_empty_out, values_without_a_row.

        Takes the rows of `table` whose `match` column holds one of the `start` values, and gives the values of their
        `out` column. A cell that lists several values, one to a line, counts for each. With repeat=True the step is
        taken again from what it found until nothing new turns up, and the start values stay in the result (an alias
        of an alias, a column calculated from a calculated column). With keep=True the start values stay after one step.
        """
        t = self.table(table)
        self._column(t, match)
        self._column(t, out)
        held = list(dict.fromkeys(start))
        held_set = set(held)
        frontier = set(held)
        seen_in, found, counted, empty_out = set(), {}, set(), 0
        while True:
            fresh = set()
            for number, row in enumerate(t.rows):
                matched = [line for line in _lines(t.get(row, match)) if line in frontier]
                if not matched:
                    continue
                seen_in.update(matched)
                if number not in counted:
                    counted.add(number)
                    if t.get(row, out) == "":
                        empty_out += 1
                for line in _lines(t.get(row, out)):
                    if line and line not in found:
                        found[line] = True
                        if line not in held_set:
                            fresh.add(line)
            if not repeat or not fresh:
                break
            frontier = fresh
        values = list(held) if (repeat or keep) else []
        values += [v for v in found if not ((repeat or keep) and v in held_set)]
        return {"values": values, "values_in": len(held), "rows_matched": len(counted), "rows_with_empty_out": empty_out,
                "values_without_a_row": len([v for v in held if v not in seen_in])}

    def row_tables(self):
        """For every Row identifier, the table that holds it."""
        result = {}
        for name in self.names:
            if name in ABOUT_THE_KB:
                continue
            t = self.table(name)
            if t.has(ROW_ID):
                for row in t.rows:
                    result.setdefault(t.get(row, ROW_ID), name)
        return result


# ---- the command: prints what the functions return

def _shown(value, full):
    one_line = value.replace("\\", "\\\\").replace("\r", "\\r").replace("\n", "\\n")
    if full or len(one_line) <= SHOWN_CHARACTERS:
        return one_line
    return "%s ... (%d characters; --full prints all)" % (one_line[:SHOWN_CHARACTERS], len(one_line))


def _label(row):
    row_id = row.get(ROW_ID, "")
    return cite(row_id) if row_id else "row %d of %s (no Row identifier)" % (row["_number"], row["_table"])


def _plural(n, word):
    return "%d %s%s" % (n, word, "" if n == 1 else "s")


def _print_cells(kb, row, only, full, out):
    empty = []
    for column, value in row.items():
        if column.startswith("_") or column == ROW_ID or (only is not None and column not in only):
            continue
        if value == "":
            empty.append(column)
        elif kb.is_identifier_column(row["_table"], column) and "\n" not in value:
            out.write("   %s: %s\n" % (column, cite(value)))
        else:
            out.write("   %s: %s\n" % (column, _shown(value, full)))
    if empty:
        out.write("   empty: %s\n" % ", ".join(empty))


def _conditions(pairs, option):
    result = []
    for pair in pairs or []:
        if "=" not in pair or pair.index("=") < 1:
            raise KbError("%s needs <column>=<value>, not '%s'" % (option, pair))
        column, value = pair.split("=", 1)
        result.append((column.strip(), value))
    return result


def cmd_tables(kb, args, out):
    tables = kb.tables()
    out.write("kbq tables in %s (estate %s)\n" % (kb.folder, kb.estate or "not stated"))
    out.write("tables: %d, rows: %d\n" % (len(tables), sum(t["rows"] for t in tables)))
    if not kb.has_schema():
        out.write("This folder does not say what its tables hold (it has no schema table).\n")
    out.write("\n")
    for t in tables:
        out.write("%s: %s%s\n" % (t["table"], _plural(t["rows"], "row"), "" if t["has_row_id"] else ", no Row identifier"))
        if t["description"]:
            out.write("   %s%s\n" % (t["description"], " One row: " + t["row_meaning"] if t["row_meaning"] else ""))
    out.write("\nNext: describe <table> for a table's columns, find \"<text>\" to search by name.\n")


def cmd_describe(kb, args, out):
    columns = kb.describe(args.table)
    info = [t for t in kb.tables() if t["table"] == args.table][0]
    out.write("kbq describe %s in %s\n" % (args.table, kb.folder))
    out.write("rows: %d%s\n" % (info["rows"], "" if info["has_row_id"] else " (no Row identifier: state its rows without a citation)"))
    if info["description"]:
        out.write("%s%s\n" % (info["description"], " One row: " + info["row_meaning"] if info["row_meaning"] else ""))
    out.write("\ncolumns: %d\n" % len(columns))
    for c in columns:
        link = "  -> %s.%s" % (c["references_table"], c["references_column"]) if c["references_table"] else ""
        out.write("  %s%s\n" % (c["column"], link))
        if c["meaning"]:
            out.write("     %s\n" % c["meaning"])
        if c["note"]:
            out.write("     note: %s\n" % c["note"])


def cmd_find(kb, args, out):
    if not args.text.strip():
        raise KbError("find needs some text")
    found = kb.find(args.text, args.table)
    rows = sum(len(h) for h in found.values())
    out.write("kbq find \"%s\"%s in %s\n" % (args.text, " --table " + args.table if args.table else "", kb.folder))
    out.write("found: %s in %s\n" % (_plural(rows, "row"), _plural(len(found), "table")))
    if not found:
        out.write("\nNo row holds this text in a cell of its own. Try fewer characters or another spelling. "
                  "Nothing found here is not proof that it does not exist: say what was searched.\n")
        return
    for name, hits in found.items():
        whole = len([h for h in hits if h[2]])
        out.write("\n%s: %s%s\n" % (name, _plural(len(hits), "row"), ", %d where the whole value is the text" % whole if whole else ""))
        for row, column, _ in hits[:args.limit]:
            out.write("  %s  %s: %s\n" % (_label(row), column, _shown(row[column], args.full)))
        if len(hits) > args.limit:
            out.write("  ... and %d more (find \"%s\" --table %s --limit %d)\n" % (len(hits) - args.limit, args.text, name, len(hits)))
    out.write("\nNext: row \"<citation>\" shows a row in full and what points at it.\n")


def cmd_row(kb, args, out):
    row_id = bare(args.row_id)
    hits = kb.row(row_id)
    out.write("kbq row %s in %s\n" % (row_id, kb.folder))
    if not hits:
        out.write("found: 0 rows\n\nNo row has this Row identifier. Copy it character for character from an earlier "
                  "result, or search by name with find.\n")
        return
    for row in hits:
        out.write("\nrow %s of table %s\n" % (_label(row), row["_table"]))
        _print_cells(kb, row, None, args.full, out)
        points = ["   %s -> %s %s" % (c["column"], c["references_table"], cite(row[c["column"]]))
                  for c in kb.describe(row["_table"]) if c["references_table"] and row[c["column"]] and "\n" not in row[c["column"]]]
        out.write("\nit points at:%s\n" % (" no other row" if not points else ""))
        for line in points:
            out.write(line + "\n")
    groups = kb.pointing_at(row_id)
    total = sum(len(g[2]) for g in groups)
    out.write("\n")
    if not groups:
        out.write("rows that point at it: none\n")
        return
    out.write("rows that point at it: %d, in %s\n" % (total, _plural(len(groups), "table column")))
    meanings = {}
    for name, column, rows in groups:
        if name not in meanings:
            meanings[name] = dict((c["column"], c["meaning"]) for c in kb.describe(name))
        meaning = meanings[name].get(column, "")
        out.write("  %s.%s: %s%s\n" % (name, column, _plural(len(rows), "row"), "  (%s)" % meaning if meaning else ""))
        for row in rows[:args.limit]:
            out.write("     %s\n" % _label(row))
        if len(rows) > args.limit:
            out.write("     ... and %d more (select %s --where \"%s=%s\")\n" % (len(rows) - args.limit, name, column, row_id))


def cmd_select(kb, args, out):
    where = _conditions(args.where, "--where")
    contains = _conditions(args.contains, "--contains")
    table = kb.table(args.table)
    columns = [c.strip() for c in args.columns.split(",") if c.strip()] if args.columns else None
    for column in (columns or []) + ([args.count_by] if args.count_by else []):
        kb._column(table, column)
    hits = kb.select(args.table, where, contains)
    asked = "kbq select " + args.table + "".join(" --where %s=%s" % c for c in where) + "".join(" --contains %s=%s" % c for c in contains)
    out.write("%s in %s\n" % (asked, kb.folder))
    out.write("rows: %d of %d%s\n" % (len(hits), len(table.rows), " match" if where or contains else ""))
    if not hits:
        return
    if args.count_by:
        counts = {}
        for row in hits:
            counts[row[args.count_by]] = counts.get(row[args.count_by], 0) + 1
        ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
        is_id = kb.is_identifier_column(args.table, args.count_by)
        out.write("values of %s: %d different%s\n\n" % (args.count_by, len(ordered),
                  ", the %d most frequent shown (--limit %d shows all)" % (args.limit, len(ordered)) if len(ordered) > args.limit else ""))
        for value, count in ordered[:args.limit]:
            out.write("  %d  %s\n" % (count, "(empty)" if value == "" else cite(value) if is_id and "\n" not in value else _shown(value, args.full)))
        return
    if len(hits) > args.limit:
        out.write("the first %d shown (--limit %d shows all)\n" % (args.limit, len(hits)))
    for position, row in enumerate(hits[:args.limit], 1):
        out.write("\n%d. %s\n" % (position, _label(row)))
        _print_cells(kb, row, columns, args.full, out)


def _parse_via(text):
    spec = text.strip()
    repeat, keep = spec.endswith("*"), spec.endswith("+")
    if repeat or keep:
        spec = spec[:-1]
    out_column = ROW_ID
    if ":" in spec:
        spec, out_column = spec.split(":", 1)
    if "." not in spec:
        raise KbError("--via needs <table>.<match column>[:<out column>], not '%s'" % text)
    table, match = spec.split(".", 1)
    return table.strip(), match.strip(), out_column.strip(), repeat, keep


def cmd_follow(kb, args, out):
    if not args.via:
        raise KbError("follow needs at least one --via <table>.<match column>[:<out column>]")
    start = [bare(v) for v in (args.start or [])]
    origin = "%s given" % _plural(len(start), "value")
    if args.from_table:
        rows = kb.select(args.from_table, _conditions(args.where, "--where"), _conditions(args.contains, "--contains"))
        if not kb.table(args.from_table).has(ROW_ID):
            raise KbError("table %s has no Row identifier, so its rows cannot start a follow." % args.from_table)
        start += [row[ROW_ID] for row in rows]
        origin = "%s of %s" % (_plural(len(rows), "row"), args.from_table) + (", and " + origin if args.start else "")
    elif args.where or args.contains:
        raise KbError("--where and --contains go with --from-table <table>")
    if not start:
        out.write("kbq follow in %s\nstart: 0 values (%s). Nothing to follow.\n" % (kb.folder, origin))
        return
    hops = [_parse_via(v) for v in args.via]
    out.write("kbq follow in %s\n" % kb.folder)
    out.write("start: %s (%s)\n" % (_plural(len(list(dict.fromkeys(start))), "value"), origin))
    held = start
    for number, (table, match, out_column, repeat, keep) in enumerate(hops, 1):
        result = kb.follow(held, table, match, out_column, repeat, keep)
        notes = []
        if result["values_without_a_row"]:
            notes.append("%d of the %d values going in matched no row" % (result["values_without_a_row"], result["values_in"]))
        if result["rows_with_empty_out"]:
            notes.append("%d of the rows have an empty %s" % (result["rows_with_empty_out"], out_column))
        how = " repeated until nothing new, start values kept" if repeat else " start values kept" if keep else ""
        out.write("%d. %s.%s -> %s%s: %s matched, %s out%s\n" % (
            number, table, match, out_column, how, _plural(result["rows_matched"], "row"),
            _plural(len(result["values"]), "value"), " (%s)" % "; ".join(notes) if notes else ""))
        held = result["values"]
    tables = kb.row_tables()
    by_table, plain = {}, []
    for value in held:
        if value in tables:
            by_table.setdefault(tables[value], []).append(value)
        else:
            plain.append(value)
    out.write("\nresult: %s\n" % _plural(len(held), "value"))
    for name, ids in by_table.items():
        out.write("  rows of %s: %d\n" % (name, len(ids)))
        for row_id in ids[:args.limit]:
            out.write("     %s\n" % cite(row_id))
        if len(ids) > args.limit:
            out.write("     ... and %d more (--limit %d shows all)\n" % (len(ids) - args.limit, len(ids)))
    if plain:
        out.write("  values that are not the Row identifier of any row: %d\n" % len(plain))
        for value in plain[:args.limit]:
            out.write("     %s\n" % _shown(value, False))
        if len(plain) > args.limit:
            out.write("     ... and %d more (--limit %d shows all)\n" % (len(plain) - args.limit, len(plain)))


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise KbError(message)


def _parser():
    parser = _Parser(prog="kbq.py", description="Small query functions over a Knowledge Base.", add_help=True)
    parser.add_argument("kb", help="a Knowledge Base written by the jar's extract, or a Slice folder")
    commands = parser.add_subparsers(dest="command")

    def common(p, full=True):
        p.add_argument("--limit", type=int, default=DEFAULT_LIMIT, help="show at most n (default %d)" % DEFAULT_LIMIT)
        if full:
            p.add_argument("--full", action="store_true", help="print long values whole")
        return p

    commands.add_parser("tables", help="the tables: what each holds and how many rows")
    p = commands.add_parser("describe", help="a table's columns: meaning, and the table each points at")
    p.add_argument("table")
    p = common(commands.add_parser("find", help="rows that hold a text in a name, a description, a formula or SQL"))
    p.add_argument("text")
    p.add_argument("--table")
    p = common(commands.add_parser("row", help="one row in full, what it points at, what points at it"))
    p.add_argument("row_id")
    p = common(commands.add_parser("select", help="the rows of one table that pass the conditions"))
    p.add_argument("table")
    p.add_argument("--where", action="append")
    p.add_argument("--contains", action="append")
    p.add_argument("--columns")
    p.add_argument("--count-by", dest="count_by")
    p = common(commands.add_parser("follow", help="from a set of rows along links you name, to the set at the other end"), full=False)
    p.add_argument("--from", dest="start", action="append")
    p.add_argument("--from-table", dest="from_table")
    p.add_argument("--where", action="append")
    p.add_argument("--contains", action="append")
    p.add_argument("--via", action="append")
    return parser


COMMANDS = {"tables": cmd_tables, "describe": cmd_describe, "find": cmd_find, "row": cmd_row, "select": cmd_select,
            "follow": cmd_follow}


def main(argv=None, out=None, err=None):
    out = out or sys.stdout
    err = err or sys.stderr
    try:
        args = _parser().parse_args(argv)
        if not args.command:
            raise KbError("no command given: tables, describe, find, row, select or follow")
        if getattr(args, "limit", 1) < 1:
            raise KbError("--limit needs a whole number of at least 1")
        COMMANDS[args.command](KB(args.kb), args, out)
        return 0
    except KbError as problem:
        err.write("error: %s\n" % problem)
        return 2


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", newline="\n")
    sys.exit(main())
