"""The database: where it is, how it is loaded from the CSV files, and how it is opened.

What this module knows of the Knowledge Base is the manifest, the schema tables and the key column.
Every other table and column name comes from those (Architecture AD-20).
"""
import csv
import hashlib
import os
import sqlite3
import sys

VERSION = "2"

# The only names of the Knowledge Base that the tools hold.
MANIFEST = "manifest"
SCHEMA_TABLES = "schema_tables"
SCHEMA = "schema"
WATCH_OUTS = "schema_watch_outs"

# Tables the loader adds. Their names start with kb_ so that they cannot meet a table of the Knowledge Base.
KB_TABLES = "kb_tables"      # every table of the database with its number of rows
KB_IDS = "kb_ids"            # every row identifier and the table it is a row of
KB_LINKS = "kb_links"        # every link from one row to another: declared links and list entries alike
KB_LOAD = "kb_load"          # what was loaded: the fingerprint and the counts


class Stop(Exception):
    """A wrong command line or a state the command cannot work from: one line, exit code 2."""


def plain_output():
    """UTF-8 on every platform, so that a redirected run on Windows does not fail on a name."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="backslashreplace", newline="\n")
        except (AttributeError, ValueError):
            pass


def log_call(argv, code):
    """A trial aid: when KB_CALL_LOG names a file, every call is appended to it. Never fails a command."""
    path = os.environ.get("KB_CALL_LOG")
    if not path:
        return
    try:
        with open(path, "a", encoding="utf-8", newline="\n") as log:
            log.write("exit %d\t%s\n" % (code, " ".join(a.replace("\n", " ") for a in argv)))
    except OSError:
        pass


def take_option(argv, name, default=None):
    """Removes '--name value' from argv and returns the value, or the default."""
    if name in argv:
        at = argv.index(name)
        if at + 1 >= len(argv):
            raise Stop("%s needs a value" % name)
        value = argv[at + 1]
        del argv[at:at + 2]
        return value
    return default


def take_flag(argv, name):
    if name in argv:
        argv.remove(name)
        return True
    return False


def folder_name(name):
    """The folder name of a subject area, a dashboard or a tab: lower case, every run of other characters one hyphen."""
    out = []
    for c in name.lower():
        if ("a" <= c <= "z") or ("0" <= c <= "9"):
            out.append(c)
        elif out and out[-1] != "-":
            out.append("-")
    return "".join(out).strip("-") or "subject-area"


class Paths:
    def __init__(self, knowledge, artifacts="artifacts"):
        self.knowledge = knowledge
        self.artifacts = artifacts
        self.areas = os.path.join(knowledge, "areas")
        self.csv = os.path.join(knowledge, "full", "csv")
        self.database = os.path.join(knowledge, "full", "kb.sqlite")
        self.schema_md = os.path.join(knowledge, "schema.md")

    @staticmethod
    def take(argv):
        return Paths(take_option(argv, "--knowledge", "knowledge"), take_option(argv, "--artifacts", "artifacts"))

    def area_database(self, area):
        return os.path.join(self.areas, folder_name(area) + ".sqlite")

    def area_folder(self, area):
        return os.path.join(self.artifacts, "subject-areas", folder_name(area))

    def tab_folder(self, tab):
        """<artifacts>/dashboards/<dashboard>/<tab>, from '<dashboard>/<tab>' as given to --tab."""
        parts = [p for p in tab.replace("\\", "/").split("/") if p]
        if len(parts) != 2:
            raise Stop("--tab is given as <dashboard>/<tab>, for example sales-overview/monthly")
        return os.path.join(self.artifacts, "dashboards", folder_name(parts[0]), folder_name(parts[1]))


def read_csv(path):
    """The header and the rows of one CSV file of the Knowledge Base, every cell text."""
    with open(path, "r", encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle)
        try:
            header = next(reader)
        except StopIteration:
            raise Stop("%s is empty: it has no header row" % path)
        rows = []
        for row in reader:
            if len(row) != len(header):
                raise Stop("%s: row %d has %d cells and the header has %d" % (path, len(rows) + 2, len(row), len(header)))
            rows.append(row)
    return header, rows


def table_names(paths):
    """The tables to load, from the manifest (never from the folder), the manifest itself last."""
    manifest = os.path.join(paths.csv, MANIFEST + ".csv")
    if not os.path.isfile(manifest):
        raise Stop("no Knowledge Base at %s: %s is missing. Build it first: "
                   "java -jar build/obi2pbi.jar extract knowledge/input --estate <estate name> --out %s" % (paths.csv, manifest, paths.csv))
    header, rows = read_csv(manifest)
    if header != ["key", "value"]:
        raise Stop("%s: expected the columns key, value" % manifest)
    listed = [value for key, value in rows if key == "tables"]
    if len(listed) != 1 or not listed[0].strip():
        raise Stop("%s has no 'tables' row: it does not say which tables to load" % manifest)
    names = listed[0].split(" ")
    for name in names:
        if not name or name.startswith("kb_") or "__" in name or not all(c.isalnum() or c == "_" for c in name):
            raise Stop("%s lists a table name this tool cannot load: '%s'" % (manifest, name))
    return names + [MANIFEST]


def fingerprint(paths):
    """What the CSV folder holds now: the manifest's content and the size of every table file."""
    names = table_names(paths)
    digest = hashlib.sha256()
    digest.update(("kb.py " + VERSION + "\n").encode("utf-8"))
    with open(os.path.join(paths.csv, MANIFEST + ".csv"), "rb") as handle:
        digest.update(handle.read())
    for name in sorted(names):
        path = os.path.join(paths.csv, name + ".csv")
        if not os.path.isfile(path):
            raise Stop("the manifest lists the table %s and %s is missing" % (name, path))
        digest.update(("\n%s %d" % (name, os.path.getsize(path))).encode("utf-8"))
    return digest.hexdigest()


def quote(name):
    return '"' + name.replace('"', '""') + '"'


def load(paths):
    """Builds the database beside the old one and puts it in its place. Returns (tables, rows, list tables)."""
    names = table_names(paths)
    mark = fingerprint(paths)
    for needed in (SCHEMA_TABLES, SCHEMA):
        if needed not in names:
            raise Stop("the Knowledge Base at %s has no %s table: it was written by an older jar. "
                       "Extract it again." % (paths.csv, needed))
    partial = paths.database + ".loading"
    if os.path.exists(partial):
        os.remove(partial)
    os.makedirs(os.path.dirname(paths.database), exist_ok=True)
    db = sqlite3.connect(partial)
    try:
        counts = []
        data = {}
        for name in names:
            header, rows = read_csv(os.path.join(paths.csv, name + ".csv"))
            data[name] = (header, rows)
            db.execute("CREATE TABLE %s (%s)" % (quote(name), ", ".join(quote(c) + " TEXT" for c in header)))
            db.executemany("INSERT INTO %s VALUES (%s)" % (quote(name), ", ".join("?" * len(header))), rows)
            counts.append((name, len(rows), "table"))

        tables_header, tables_rows = data[SCHEMA_TABLES]
        schema_header, schema_rows = data[SCHEMA]
        for column in ("table", "key_column"):
            if column not in tables_header:
                raise Stop("%s.csv has no column %s" % (SCHEMA_TABLES, column))
        for column in ("table", "column", "references_table", "references_column", "holds_list"):
            if column not in schema_header:
                raise Stop("%s.csv has no column %s: the Knowledge Base was written by an older jar. Extract it "
                           "again." % (SCHEMA, column))
        key_of = {row[tables_header.index("table")]: row[tables_header.index("key_column")] for row in tables_rows}

        # Every row identifier and its table, so that a value can be told to be one, and a list entry
        # can say which table it is a row of.
        db.execute("CREATE TABLE %s (id TEXT, \"table\" TEXT)" % KB_IDS)
        where = {}
        for name in names:
            key = key_of.get(name, "")
            header, rows = data[name]
            if key != "row_id" or key not in header:
                continue
            at = header.index(key)
            seen = set()
            for row in rows:
                if row[at] and row[at] not in seen:
                    seen.add(row[at])
                    where.setdefault(row[at], []).append(name)
            db.execute("CREATE INDEX %s ON %s (%s)" % (quote("ix_" + name + "_" + key), quote(name), quote(key)))
        db.executemany("INSERT INTO %s VALUES (?, ?)" % KB_IDS,
                       [(value, table) for value, tables in where.items() for table in tables])
        db.execute("CREATE INDEX ix_kb_ids ON %s (id)" % KB_IDS)
        counts.append((KB_IDS, sum(len(t) for t in where.values()), "added by load: every row identifier and the table it is a row of"))

        lists = 0
        for row in schema_rows:
            record = dict(zip(schema_header, row))
            table, column = record["table"], record["column"]
            if table not in data or column not in data[table][0]:
                continue
            header, rows = data[table]
            if record["holds_list"] != "true":
                if record["references_table"]:
                    db.execute("CREATE INDEX %s ON %s (%s)" % (quote("ix_" + table + "_" + column), quote(table), quote(column)))
                continue
            key = key_of.get(table, "")
            if key not in header:
                raise Stop("%s.%s holds a list and its table has no key column to name its rows by" % (table, column))
            lists += 1
            name = table + "__" + column
            db.execute("CREATE TABLE %s (%s TEXT, position TEXT, value TEXT, value_table TEXT)" % (quote(name), quote(key)))
            entries = []
            key_at, column_at = header.index(key), header.index(column)
            for data_row in rows:
                if data_row[column_at] == "":
                    continue
                for position, value in enumerate(data_row[column_at].split("\n"), start=1):
                    entries.append((data_row[key_at], str(position), value, " ".join(where.get(value, []))))
            db.executemany("INSERT INTO %s VALUES (?, ?, ?, ?)" % quote(name), entries)
            db.execute("CREATE INDEX %s ON %s (%s)" % (quote("ix_" + name + "_key"), quote(name), quote(key)))
            db.execute("CREATE INDEX %s ON %s (value)" % (quote("ix_" + name + "_value"), quote(name)))
            counts.append((name, len(entries), "added by load: the list in %s.%s, one entry to a row" % (table, column)))

        # Every link from a row to a row, whatever column or list holds it, in one table: what a row points
        # at, and what points at a row, without knowing which of the columns to look in.
        db.execute("CREATE TABLE %s (from_table TEXT, from_id TEXT, from_column TEXT, position TEXT, "
                   "value TEXT, value_table TEXT)" % KB_LINKS)
        links = 0
        for row in schema_rows:
            record = dict(zip(schema_header, row))
            table, column = record["table"], record["column"]
            key = key_of.get(table, "")
            if table not in data or column not in data[table][0] or key != "row_id" or key not in data[table][0]:
                continue
            header, rows = data[table]
            key_at, column_at = header.index(key), header.index(column)
            entries = []
            if record["holds_list"] == "true":
                for data_row in rows:
                    if data_row[column_at] == "":
                        continue
                    for position, value in enumerate(data_row[column_at].split("\n"), start=1):
                        for target in where.get(value, []):
                            entries.append((table, data_row[key_at], column, str(position), value, target))
            elif record["references_table"] and record["references_column"] == "row_id":
                target = record["references_table"]
                for data_row in rows:
                    if data_row[column_at] and target in where.get(data_row[column_at], ()):
                        entries.append((table, data_row[key_at], column, "", data_row[column_at], target))
            db.executemany("INSERT INTO %s VALUES (?, ?, ?, ?, ?, ?)" % KB_LINKS, entries)
            links += len(entries)
        db.execute("CREATE INDEX ix_kb_links_from ON %s (from_id)" % KB_LINKS)
        db.execute("CREATE INDEX ix_kb_links_value ON %s (value)" % KB_LINKS)
        counts.append((KB_LINKS, links, "added by load: every link that resolves, from a column or from a list "
                       "(position is empty for a column), with the table the value is a row of"))

        db.execute("CREATE TABLE %s (\"table\" TEXT, rows INTEGER, kind TEXT)" % KB_TABLES)
        db.executemany("INSERT INTO %s VALUES (?, ?, ?)" % KB_TABLES, counts)
        total = sum(n for name, n, kind in counts if kind == "table")
        db.execute("CREATE TABLE %s (key TEXT, value TEXT)" % KB_LOAD)
        db.executemany("INSERT INTO %s VALUES (?, ?)" % KB_LOAD,
                       [("fingerprint", mark), ("tool_version", VERSION), ("tables", str(len(names))),
                        ("rows", str(total)), ("list_tables", str(lists))])
        db.commit()
    except BaseException:
        db.close()
        if os.path.exists(partial):
            os.remove(partial)
        raise
    db.close()
    os.replace(partial, paths.database)
    return len(names), total, lists


def loaded_fingerprint(paths):
    if not os.path.isfile(paths.database):
        return None
    try:
        db = sqlite3.connect(paths.database)
        try:
            row = db.execute("SELECT value FROM %s WHERE key = 'fingerprint'" % KB_LOAD).fetchone()
        finally:
            db.close()
        return row[0] if row else None
    except sqlite3.Error:
        return None


def open_database(paths):
    """The database, read-only and matching the CSV files: it is loaded again first when it does not."""
    mark = fingerprint(paths)
    if loaded_fingerprint(paths) != mark:
        why = "is missing" if not os.path.isfile(paths.database) else "does not match the CSV files"
        tables, rows, lists = load(paths)
        write_schema_md(paths)
        print("note: the database %s; loaded it again from %s (%d tables, %d rows)."
              % (why, paths.csv, tables, rows))
    uri = "file:" + _uri_path(paths.database) + "?mode=ro"
    return sqlite3.connect(uri, uri=True)


def _uri_path(path):
    from urllib.request import pathname2url
    return pathname2url(os.path.abspath(path))


LAYERS = [("phys", "The database layer", "the tables and columns of the database, as the repository knows them"),
          ("bmm", "The business model", "logical tables and columns, their formulas, and the sources that map them to the database"),
          ("pres", "What users see", "subject areas with their tables and columns"),
          ("var", "Variables", "values the repository sets once or per user session, which formulas and filters use"),
          ("sec", "Security", "who may see what"),
          ("cat", "The Web Catalog", "each dashboard, its pages, and the reports placed on them"),
          ("run", "About the extraction", "what was read, what was not, and the schema itself")]


def write_schema_md(paths):
    """knowledge/schema.md: the schema in readable form, for people. Written from the database.

    It holds no row counts and nothing else of one estate, so it is the same file for every estate.
    """
    db = sqlite3.connect("file:" + _uri_path(paths.database) + "?mode=ro", uri=True)
    try:
        tables = db.execute("SELECT \"table\", layer, description, row_meaning, key_column FROM %s ORDER BY rowid"
                            % SCHEMA_TABLES).fetchall()
        columns = db.execute("SELECT \"table\", \"column\", meaning, references_table, references_column, holds_list, note "
                             "FROM %s ORDER BY \"table\", CAST(position AS INTEGER)" % SCHEMA).fetchall()
        watch = []
        if db.execute("SELECT count(*) FROM sqlite_master WHERE name = ?", (WATCH_OUTS,)).fetchone()[0]:
            watch = db.execute("SELECT * FROM %s" % WATCH_OUTS).fetchall()
    finally:
        db.close()
    layer_of = {name: layer for name, layer, _, _, _ in tables}
    known = [code for code, _, _ in LAYERS]
    layers = LAYERS + [(code, code, "") for code in sorted(set(layer_of.values())) if code not in known]
    layers = [layer for layer in layers if layer[0] in layer_of.values()]
    links = [(t, c, ref, is_list == "true") for t, c, _, ref, _, is_list, _ in columns if ref]
    mixed = ["`%s.%s`" % (t, c) for t, c, _, ref, _, is_list, _ in columns if is_list == "true" and not ref]

    out = ["# The Knowledge Base: its tables, how they are connected, and the watch-outs", "",
           "Written by `python tools/kb.py load` from the Knowledge Base's own schema tables. Do not edit: it is "
           "written again on every load. It is the same for every estate, so it holds no row counts; for those, run "
           "`python tools/kb.py sql \"SELECT [table], rows FROM kb_tables\" --limit 100`.", "",
           "## How to read this page", "",
           "- The Knowledge Base is a set of tables. Each table is one CSV file under `full/csv/` and one table of the "
           "database `full/kb.sqlite`. Every column is text.",
           "- A row is known by its **row identifier** (the column `row_id`). A column that **points at** another table "
           "holds row identifiers of that table. That is a link, and it can be followed in either direction.",
           "- A column marked **list** holds several row identifiers in one cell, one to a line. The database has a "
           "table `<table>__<column>` for each, with one entry to a row: the `row_id` of the row that holds the list, "
           "`position` (from 1), `value`, and `value_table` (the table the entry is a row of).",
           "- The tables are in %d groups, by where their content comes from." % len(layers),
           ""]
    out += ["| Group | Holds | Tables |", "| --- | --- | --- |"]
    for code, title, holds in layers:
        members = [name for name, layer, _, _, _ in tables if layer == code]
        out.append("| [%s](#%s) (`%s`) | %s | %d |" % (title, _anchor(title), code, holds, len(members)))
    out.append("")

    out += ["## How the groups are connected", "",
            "An arrow goes from the group that holds the link to the group it points at. The number is how many "
            "columns make that link.", "", "```mermaid", "flowchart LR"]
    for code, title, _ in layers:
        out.append('    %s["%s<br/>(%s)"]' % (code, title, code))
    between = {}
    for t, c, ref, _ in links:
        pair = (layer_of.get(t, "?"), layer_of.get(ref, "?"))
        if pair[0] != pair[1]:
            between[pair] = between.get(pair, 0) + 1
    for (a, b), n in sorted(between.items()):
        out.append("    %s -->|%d| %s" % (a, n, b))
    out += ["```", ""]

    if watch:
        out += ["## Watch-outs", "",
                "The known traps in reading the Knowledge Base. An agent reads them before its first query. "
                "The watch-outs of one table are repeated under that table.", "",
                "| No. | Applies to | Watch out |", "| --- | --- | --- |"]
        for wid, table, text in watch:
            out.append("| %s | %s | %s |" % (wid, "all tables" if table == "*" else "`%s`" % table, _text(text)))
        out.append("")

    for code, title, holds in layers:
        members = [row for row in tables if row[1] == code]
        names = {row[0] for row in members}
        out += ["## %s" % title, "", "Group `%s`: %s." % (code, holds) if holds else "Group `%s`." % code, ""]
        mine = [(t, c, ref, is_list) for t, c, ref, is_list in links if t in names or ref in names]
        if mine:
            out += ["```mermaid", "flowchart LR"]
            outside = sorted({x for t, c, ref, _ in mine for x in (t, ref) if x not in names})
            for name in sorted(names):
                out.append("    %s[%s]" % (name, name))
            for name in outside:
                out.append("    %s([%s])" % (name, name))
            merged = {}
            for t, c, ref, is_list in mine:
                merged.setdefault((t, ref), []).append(c + (" (list)" if is_list else ""))
            for (t, ref), labels in sorted(merged.items()):
                out.append('    %s -->|"%s"| %s' % (t, "<br/>".join(labels), ref))
            if outside:
                out.append("    classDef outside stroke-dasharray: 4 3")
                out.append("    class %s outside" % ",".join(outside))
            out += ["```", "", "A box is a table of this group. A rounded box with a dashed edge is a table of another "
                    "group. The label on an arrow is the column that holds the link.", ""]
        out += ["| Table | What it holds |", "| --- | --- |"]
        for name, _, description, _, _ in members:
            out.append("| [`%s`](#%s) | %s |" % (name, name, _text(description)))
        out.append("")
        for name, _, description, row_meaning, key in members:
            out += ["### %s" % name, "", _text(description), "",
                    "- **One row is:** %s" % _text(row_meaning),
                    "- **Key:** %s" % ("`%s`" % key if key else "none")]
            into = sorted({"`%s.%s`" % (t, c) for t, c, ref, _ in links if ref == name})
            if into:
                out.append("- **Pointed at by:** %s" % ", ".join(into))
            for wid, table, text in watch:
                if table == name:
                    out.append("- **Watch out (%s):** %s" % (wid, _text(text)))
            out += ["", "| Column | What it holds | Points at |", "| --- | --- | --- |"]
            notes = []
            for t, column, meaning, ref_table, ref_column, holds_list, note in columns:
                if t != name:
                    continue
                target = "[`%s`](#%s)" % (ref_table, ref_table) if ref_table else ""
                if holds_list == "true":
                    target = ("**list** of " + target) if target else "**list**, rows of different tables"
                out.append("| `%s` | %s | %s |" % (column, _text(meaning), target))
                if note:
                    notes.append("- `%s`: %s" % (column, _text(note)))
            out.append("")
            if notes:
                out += ["Notes on the columns:", ""] + notes + [""]
    if mixed:
        out += ["## Lists that are not drawn", "",
                "These list columns can hold rows of several tables in one cell (the things a formula names), so no "
                "single arrow stands for them. In the database, `value_table` of the list table says which table "
                "each entry is a row of.", "", ", ".join(mixed), ""]
    with open(paths.schema_md, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(out))


def _anchor(title):
    return "".join(c if c.isalnum() else "-" for c in title.lower()).strip("-")


def _text(text):
    """Free text from the schema, safe inside Markdown: nothing in it is taken for a tag, a cell edge or emphasis."""
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("|", "\\|")
            .replace("*", "\\*").replace("\n", " "))


LOAD_HELP = """usage: python tools/kb.py load [--knowledge <folder>]

Loads every table that <folder>/full/csv/manifest.csv lists into <folder>/full/kb.sqlite, every column
as text, and writes <folder>/schema.md. For each column the schema marks as holding a list it adds a
table <table>__<column> with one entry to a row. Nothing is written into <folder>/full/csv.

The other commands do this themselves when the database is missing or does not match the CSV files,
so load is needed only to see what it reports.

  --knowledge <folder>   the knowledge folder (default: knowledge)"""


def command_load(argv):
    argv = list(argv)
    if take_flag(argv, "--help") or take_flag(argv, "-h"):
        print(LOAD_HELP)
        return 0
    paths = Paths.take(argv)
    if argv:
        raise Stop("load takes no other argument: %s" % " ".join(argv))
    tables, rows, lists = load(paths)
    write_schema_md(paths)
    print("loaded:   %s" % paths.database)
    print("size:     %d bytes" % os.path.getsize(paths.database))
    print("tables:   %d, with %d rows" % (tables, rows))
    print("lists:    %d list columns, each also as a table <table>__<column>" % lists)
    print("schema:   %s" % paths.schema_md)
    print("next:     python tools/kb.py sql \"SELECT [table], rows FROM kb_tables WHERE kind = 'table' AND rows > 0\"")
    return 0
