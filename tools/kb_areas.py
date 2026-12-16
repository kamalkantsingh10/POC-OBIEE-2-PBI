"""A Slice: the Knowledge Base cut down to one subject area, as a database of its own (Architecture AD-22).

What belongs to a Slice is written down as the predefined queries of kind "scope" (tools/queries/scope-*.sql).
Each gives rows as (table, Row identifier) and may read the working table "scope", which holds what the
queries before it chose. This module only runs them:

    - the queries of one stage run in their order, each adding its rows at once, and the stage is repeated
      until a whole pass adds nothing;
    - stages run in the order of their numbers; stages that share the number before the point (7.1, 7.2, 7.3)
      are repeated together until none of them adds anything;
    - a row a query names that is not a row of that table is left out;
    - then the queries of kind "scope fact" give the facts about the cut, as (key, value).

The result is knowledge/areas/<subject-area>.sqlite: the same tables as the full database with only the rows
chosen, the schema whole, and the table kb_scope that says what each query brought. Nothing here names a
table of the Knowledge Base; to change what a Slice holds, change a query.

What the tabs use (Architecture AD-30) is a second walk of the same scope queries, from another start, kept
in the same database when it is built:

    - the queries of kind "use" (tools/queries/use-*.sql) give the start as (table, Row identifier, why), each
      in the stage its header names; they take the place of the scope queries that take the subject area as
      a parameter, which are the start of the Slice and are left out of this walk;
    - every other scope query runs as it does for the Slice, on what the walk has chosen so far. Those that
      choose rows by their place (tables without Row identifiers) are left out: the result is a list of Row
      identifiers;
    - a row of the result that is not in the Slice stops the build: what the tabs use is part of the Slice;
    - then the queries of kind "use fact" give the facts about it, as (key, value, meaning).

A query of kind "use" or "use fact" whose header line '-- needs-table:' names a table the Knowledge Base does not
hold is not run; the fact "not_run:<query name>" says so. That is how a query is written ahead of a table the
extractor does not write yet: the walk works without it and takes it in once the table is there.

The result is four more tables of the area database: kb_used(table, row_id), kb_used_start(table, row_id,
why) for the rows the use queries gave, kb_used_log (what each query of the walk brought) and
kb_used_facts(key, value, meaning). They are empty, and a fact says why, when no tab uses the subject area.
"""
import hashlib
import os
import sqlite3

import kb_queries
from kb_store import (KB_IDS, KB_LINKS, KB_LOAD, KB_TABLES, MANIFEST, SCHEMA, SCHEMA_TABLES, VERSION, Paths, Stop,
                      _uri_path, fingerprint, folder_name, open_database, quote, take_flag, take_option)

KB_SCOPE = "kb_scope"          # in an area database: what each scope query brought
KB_USED = "kb_used"            # in an area database: the rows of the Slice that a tab uses
KB_USED_START = "kb_used_start"  # the rows the use queries gave, each with why
KB_USED_LOG = "kb_used_log"    # what each query of the second walk brought
KB_USED_FACTS = "kb_used_facts"  # the facts about what the tabs use
SCOPE = "scope"
SCOPE_FACT = "scope fact"
USE = "use"
USE_FACT = "use fact"
BY_ROWID = "by rowid"
AREAS = "areas-list"
WHOLE = (SCHEMA, SCHEMA_TABLES)  # and every other table whose name starts with "schema"

AREAS_HELP = """usage: python tools/kb.py areas [--knowledge <folder>]

Lists every subject area with its folder name (as used under artifacts/subject-areas/), the number of its
presentation columns, how many of those are measures, and whether its database (knowledge/areas/<subject-area>.sqlite) exists and is current. Nothing is written.
"""

SLICE_HELP = """usage: python tools/kb.py slice --area "<name>" [--knowledge <folder>]
       python tools/kb.py slice --all

Cuts the Slice of a subject area: knowledge/areas/<subject-area>.sqlite, the same tables as the full database
with only the rows the subject area needs. You rarely need to run this: every command that takes --area cuts
the Slice itself when it is missing, or older than the full database or than the scope queries.

  --area <name>   the subject area: its name exactly as `areas` lists it, or its Row identifier
  --all           every subject area

What belongs to a Slice is decided by the queries tools/queries/scope-*.sql and by nothing else. The command
prints how many rows each of them brought; the same is kept in the table kb_scope of the area's database.
"""


def stage_of(query):
    """The stages a scope query runs in, each as (number before the point, number after it)."""
    found = []
    for part in query.header.get("stage", "").split(","):
        major, point, minor = part.strip().partition(".")
        if not major.isdigit() or (point and not minor.isdigit()):
            raise Stop("%s: '-- stage:' is a number such as 2 or 7.1, several separated by commas" % query.path)
        found.append((int(major), int(minor) if point else 0))
    return found


def scope_mark():
    """Changes when a query that decides or describes a Slice changes."""
    digest = hashlib.sha256()
    for query in (kb_queries.of_kind(SCOPE) + kb_queries.of_kind(SCOPE_FACT) + kb_queries.of_kind(USE)
                  + kb_queries.of_kind(USE_FACT)):
        with open(query.path, "rb") as handle:
            digest.update(query.name.encode("utf-8") + b"\n" + handle.read())
    return digest.hexdigest()


def subject_areas(db):
    """Every subject area as (row identifier, name, columns, measures)."""
    return [tuple(row[:4]) for row in kb_queries.run(db, AREAS)[1]]


def find_area(db, wanted):
    """The (row identifier, name) of the subject area named: by its exact name or its Row identifier."""
    areas = subject_areas(db)
    found = [a for a in areas if wanted in (a[0], a[1])]
    if len(found) == 1:
        return found[0][0], found[0][1]
    if not areas:
        raise Stop("this Knowledge Base has no subject area: it was built without a repository")
    names = ", ".join('"%s"' % a[1] for a in areas[:30]) + (" ..." if len(areas) > 30 else "")
    if not found:
        raise Stop('no subject area is named "%s". Names are matched exactly, with letter case. There are: %s'
                   % (wanted, names))
    raise Stop('"%s" names %d subject areas; give the Row identifier instead: %s'
               % (wanted, len(found), ", ".join(a[0] for a in found)))


def _walk(db, area_id, queries):
    """Fills the working table scope by running the queries in their stages. A query of kind "use" also gives
    why, kept in the working table used_start. Returns [(stage text, query, rows it added)]."""
    db.execute("DROP TABLE IF EXISTS temp.scope")
    db.execute('CREATE TEMP TABLE scope ("table" TEXT, row_id TEXT, PRIMARY KEY ("table", row_id)) WITHOUT ROWID')
    stages = {}
    for query in sorted(queries, key=lambda q: (q.order, q.name)):
        for stage in stage_of(query):
            stages.setdefault(stage, []).append(query)
    added = {}

    def run_stage(stage):
        total = 0
        while True:
            more = 0
            for query in stages[stage]:
                inner = "FROM (%s) q" % query.sql
                if query.header.get("rows", "") != BY_ROWID:
                    inner += " JOIN %s i ON i.id = q.row_id AND i.\"table\" = q.\"table\"" % KB_IDS
                parameters = {p: area_id for p in query.parameters}
                if query.kind == USE:
                    db.execute("INSERT OR IGNORE INTO used_start SELECT q.\"table\", q.row_id, q.why %s "
                               "ORDER BY 1, 2, 3" % inner, parameters)
                before = db.total_changes
                db.execute("INSERT OR IGNORE INTO scope SELECT q.\"table\", q.row_id %s" % inner, parameters)
                count = db.total_changes - before
                added[(stage, query.name)] = added.get((stage, query.name), 0) + count
                more += count
            total += more
            if not more:
                return total

    for major in sorted({s[0] for s in stages}):
        group = sorted(s for s in stages if s[0] == major)
        while sum(run_stage(stage) for stage in group) and len(group) > 1:
            pass
    log = []
    for stage in sorted(stages):
        for query in stages[stage]:
            text = "%d.%d" % stage if stage[1] else "%d" % stage[0]
            log.append((text, query, added.get((stage, query.name), 0)))
    return log


def choose(db, area_id):
    """Fills the working table scope for one subject area. Returns [(stage text, query, rows it added)]."""
    log = _walk(db, area_id, kb_queries.of_kind(SCOPE))
    db.execute("DROP TABLE IF EXISTS temp.scope_log")
    db.execute("CREATE TEMP TABLE scope_log (stage TEXT, query TEXT, rows INTEGER)")
    db.executemany("INSERT INTO scope_log VALUES (?, ?, ?)", [(s, q.name, n) for s, q, n in log])
    return log


def choose_used(db, area_id):
    """Fills the working tables used and used_start: what the tabs use of one subject area (the second walk).
    Returns [(stage text, query, rows it added)]; nothing when there is no query of kind "use"."""
    for name in ("used", "used_start"):
        db.execute("DROP TABLE IF EXISTS temp.%s" % name)
    db.execute('CREATE TEMP TABLE used_start ("table" TEXT, row_id TEXT, why TEXT, PRIMARY KEY ("table", row_id)) '
               'WITHOUT ROWID')
    start = [q for q in kb_queries.of_kind(USE) if not kb_queries.missing(db, q)]
    log = []
    if start:
        log = _walk(db, area_id, start + [q for q in kb_queries.of_kind(SCOPE)
                                          if not q.parameters and q.header.get("rows", "") != BY_ROWID])
        db.execute('CREATE TEMP TABLE used AS SELECT "table", row_id FROM scope ORDER BY 1, 2')
    else:
        db.execute('CREATE TEMP TABLE used ("table" TEXT, row_id TEXT)')
    return log


def used_facts(db, area_id):
    """The facts about what the tabs use, as (key, value, meaning). Read when both walks are done."""
    found, not_run = [], []
    for query in kb_queries.of_kind(USE) + kb_queries.of_kind(USE_FACT):
        absent = kb_queries.missing(db, query)
        if absent:
            not_run.append(("not_run:" + query.name, ", ".join(absent),
                            "a query of kind '%s' that was not run: the Knowledge Base has no table %s, which it reads. "
                            "What it is for: %s" % (query.kind, " or ".join(absent), query.purpose)))
        elif query.kind == USE_FACT:
            columns, rows = kb_queries.run(db, query, {p: area_id for p in query.parameters})
            found.extend((str(key), "" if value is None else str(value), "" if meaning is None else str(meaning))
                         for key, value, meaning in rows)
    return found + not_run


def facts(db, area_id):
    found = []
    for query in kb_queries.of_kind(SCOPE_FACT):
        columns, rows = kb_queries.run(db, query, {p: area_id for p in query.parameters})
        found.extend((str(key), "" if value is None else str(value)) for key, value in rows)
    return found


def by_rowid_tables():
    return {q.sql.split("'")[1] for q in kb_queries.of_kind(SCOPE) if q.header.get("rows", "") == BY_ROWID}


def build(paths, db, area_id, area_name, mark):
    """Cuts the Slice and writes its database beside the old one, then puts it in its place."""
    used_log = choose_used(db, area_id)
    log = choose(db, area_id)
    outside = db.execute('SELECT u."table", u.row_id FROM used u WHERE NOT EXISTS (SELECT 1 FROM scope s '
                         'WHERE s."table" = u."table" AND s.row_id = u.row_id) ORDER BY 1, 2').fetchall()
    if outside:
        raise Stop("the queries of kind '%s' chose %d row%s that the Slice of \"%s\" does not hold; what the tabs use "
                   "must be part of the Slice. The first: %s in %s"
                   % (USE, len(outside), "" if len(outside) == 1 else "s", area_name, outside[0][1], outside[0][0]))
    about = facts(db, area_id)
    used_about = used_facts(db, area_id)
    target = paths.area_database(area_name)
    partial = target + ".loading"
    os.makedirs(os.path.dirname(target), exist_ok=True)
    if os.path.exists(partial):
        os.remove(partial)
    by_rowid = by_rowid_tables()
    db.commit()
    db.execute("ATTACH DATABASE ? AS area", (partial,))
    try:
        tables = db.execute("SELECT name, sql FROM main.sqlite_master WHERE type = 'table' ORDER BY rowid").fetchall()
        names = [name for name, sql in tables]
        counts = {}
        for name, sql in tables:
            db.execute(sql.replace("CREATE TABLE ", "CREATE TABLE area.", 1))
            base = name.split("__")[0]
            if name in (KB_TABLES, KB_LOAD):
                continue
            if name == MANIFEST:
                given = {key for key, value in about}
                db.execute("INSERT INTO area.%s SELECT * FROM main.%s WHERE key NOT IN (%s)"
                           % (quote(name), quote(name), ", ".join("?" * len(given))), sorted(given))
                db.executemany("INSERT INTO area.%s VALUES (?, ?)" % quote(name), about)
            elif name.startswith(SCHEMA):
                db.execute("INSERT INTO area.%s SELECT * FROM main.%s" % (quote(name), quote(name)))
            elif name == KB_IDS:
                db.execute("INSERT INTO area.%s SELECT i.* FROM main.%s i JOIN scope s ON s.\"table\" = i.\"table\" "
                           "AND s.row_id = i.id ORDER BY i.rowid" % (name, name))
            elif name == KB_LINKS:
                db.execute("INSERT INTO area.%s SELECT l.* FROM main.%s l JOIN scope s ON s.\"table\" = l.from_table "
                           "AND s.row_id = l.from_id ORDER BY l.rowid" % (name, name))
            elif base in by_rowid:
                db.execute("INSERT INTO area.%s SELECT * FROM main.%s WHERE rowid IN (SELECT CAST(row_id AS INTEGER) "
                           "FROM scope WHERE \"table\" = ?) ORDER BY rowid" % (quote(name), quote(name)), (base,))
            else:
                key = db.execute("SELECT name FROM pragma_table_info(?) WHERE cid = 0", (name,)).fetchone()[0]
                if base in names and (name != base or key == "row_id"):
                    db.execute("INSERT INTO area.%s SELECT * FROM main.%s WHERE %s IN (SELECT row_id FROM scope "
                               "WHERE \"table\" = ?) ORDER BY rowid" % (quote(name), quote(name), quote(key)), (base,))
            counts[name] = db.execute("SELECT count(*) FROM area.%s" % quote(name)).fetchone()[0]
        db.execute("CREATE TABLE area.%s (stage TEXT, query TEXT, purpose TEXT, rows INTEGER)" % KB_SCOPE)
        db.executemany("INSERT INTO area.%s VALUES (?, ?, ?, ?)" % KB_SCOPE,
                       [(stage, query.name, query.purpose, n) for stage, query, n in log])
        counts[KB_SCOPE] = len(log)
        db.execute("CREATE TABLE area.%s (\"table\" TEXT, row_id TEXT, PRIMARY KEY (\"table\", row_id)) WITHOUT ROWID" % KB_USED)
        db.execute("INSERT INTO area.%s SELECT \"table\", row_id FROM used ORDER BY 1, 2" % KB_USED)
        db.execute("CREATE TABLE area.%s (\"table\" TEXT, row_id TEXT, why TEXT, PRIMARY KEY (\"table\", row_id)) WITHOUT ROWID"
                   % KB_USED_START)
        db.execute("INSERT INTO area.%s SELECT \"table\", row_id, why FROM used_start ORDER BY 1, 2" % KB_USED_START)
        db.execute("CREATE TABLE area.%s (stage TEXT, query TEXT, purpose TEXT, rows INTEGER)" % KB_USED_LOG)
        db.executemany("INSERT INTO area.%s VALUES (?, ?, ?, ?)" % KB_USED_LOG,
                       [(stage, query.name, query.purpose, n) for stage, query, n in used_log])
        db.execute("CREATE TABLE area.%s (key TEXT, value TEXT, meaning TEXT)" % KB_USED_FACTS)
        db.executemany("INSERT INTO area.%s VALUES (?, ?, ?)" % KB_USED_FACTS, used_about)
        for name in (KB_USED, KB_USED_START, KB_USED_LOG, KB_USED_FACTS):
            counts[name] = db.execute("SELECT count(*) FROM area.%s" % name).fetchone()[0]
        kinds = dict(db.execute("SELECT \"table\", kind FROM main.%s" % KB_TABLES).fetchall())
        kinds[KB_SCOPE] = "added by slice: what each scope query brought into this Slice"
        kinds[KB_USED] = "added by slice: the rows of this Slice that a tab uses (a report placed on a dashboard page)"
        kinds[KB_USED_START] = "added by slice: the rows the use queries gave as the start of what the tabs use, with why"
        kinds[KB_USED_LOG] = "added by slice: what each query brought into what the tabs use"
        kinds[KB_USED_FACTS] = "added by slice: the facts about what the tabs use, and what could not be counted in"
        db.executemany("INSERT INTO area.%s VALUES (?, ?, ?)" % KB_TABLES,
                       [(name, counts[name], kinds.get(name, "table")) for name in counts])
        total = db.execute("SELECT count(*) FROM scope").fetchone()[0]
        db.executemany("INSERT INTO area.%s VALUES (?, ?)" % KB_LOAD,
                       [("fingerprint", mark), ("scope_queries", scope_mark()), ("tool_version", VERSION),
                        ("area", area_name), ("area_id", area_id), ("rows", str(total))])
        for (sql,) in db.execute("SELECT sql FROM main.sqlite_master WHERE type = 'index' AND sql IS NOT NULL").fetchall():
            db.execute(sql.replace("CREATE INDEX ", "CREATE INDEX area.", 1))
        db.commit()
    except BaseException:
        db.rollback()
        db.execute("DETACH DATABASE area")
        if os.path.exists(partial):
            os.remove(partial)
        raise
    db.execute("DETACH DATABASE area")
    os.replace(partial, target)
    return log, total


def used_rows(db):
    """The (table, Row identifier) of every row of an area database that a tab uses, as a set."""
    try:
        return {(table, row_id) for table, row_id in db.execute('SELECT "table", row_id FROM %s' % KB_USED)}
    except sqlite3.Error:
        raise Stop("this subject area database has no table %s: it was cut by an older copy of the tools. "
                   "Cut it again: python tools/kb.py slice --area \"<name>\"" % KB_USED)


def is_current(paths, area_name, mark):
    target = paths.area_database(area_name)
    if not os.path.isfile(target):
        return None
    try:
        db = sqlite3.connect(target)
        try:
            found = dict(db.execute("SELECT key, value FROM %s" % KB_LOAD).fetchall())
        finally:
            db.close()
    except sqlite3.Error:
        return False
    return (found.get("fingerprint") == mark and found.get("scope_queries") == scope_mark()
            and found.get("tool_version") == VERSION)


def open_area(paths, area):
    """The database of one subject area, read-only and current: it is cut again first when it is not."""
    db = open_database(paths)
    try:
        area_id, area_name = find_area(db, area)
        mark = fingerprint(paths)
        state = is_current(paths, area_name, mark)
        if not state:
            log, total = build(paths, db, area_id, area_name, mark)
            print("note: the Slice of \"%s\" %s; cut it again (%d rows) into %s."
                  % (area_name, "was missing" if state is None else "was older than the Knowledge Base or the scope "
                     "queries", total, paths.area_database(area_name)))
    finally:
        db.close()
    return sqlite3.connect("file:" + _uri_path(paths.area_database(area_name)) + "?mode=ro", uri=True)


def command_areas(argv):
    if take_flag(argv, "--help") or take_flag(argv, "-h"):
        print(AREAS_HELP, end="")
        return 0
    paths = Paths.take(argv)
    if argv:
        raise Stop("areas takes no argument: %s" % " ".join(argv))
    db = open_database(paths)
    try:
        areas = subject_areas(db)
        mark = fingerprint(paths)
    finally:
        db.close()
    print("subject areas: %d" % len(areas))
    for number, (row_id, name, columns, measures) in enumerate(areas, start=1):
        state = is_current(paths, name, mark)
        print("%d. %s" % (number, name))
        print("   folder name: %s" % folder_name(name))
        print("   columns: %s, of which measures: %s" % (columns, measures))
        print("   database: %s" % ("not cut yet" if state is None else "current" if state else
                                    "older than the Knowledge Base or the scope queries; it is cut again when next used"))
    if not areas:
        print("note: no subject area. A Knowledge Base built without a repository has none.")
    else:
        print('next: python tools/kb.py units --area "<name>"')
    return 0


def command_slice(argv):
    if take_flag(argv, "--help") or take_flag(argv, "-h"):
        print(SLICE_HELP, end="")
        return 0
    paths = Paths.take(argv)
    wanted = take_option(argv, "--area", None)
    everything = take_flag(argv, "--all")
    if argv:
        raise Stop("slice takes no argument besides its options: %s" % " ".join(argv))
    if (wanted is None) == (not everything):
        raise Stop('say which subject area: --area "<name>", or --all. `python tools/kb.py areas` lists them')
    db = open_database(paths)
    try:
        chosen = [(a[0], a[1]) for a in subject_areas(db)] if everything else [find_area(db, wanted)]
        mark = fingerprint(paths)
        for area_id, area_name in chosen:
            log, total = build(paths, db, area_id, area_name, mark)
            print('slice: "%s" -> %s' % (area_name, paths.area_database(area_name)))
            print("rows:  %d" % total)
            if not everything:
                for stage, query, n in log:
                    print("   stage %-4s %5d  %s" % (stage, n, query.name))
                print("       (rows each scope query brought; kept in the table kb_scope of the area's database)")
    finally:
        db.close()
    return 0
