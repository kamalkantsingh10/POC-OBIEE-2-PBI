"""gold-names: the list of a subject area's database tables and columns that Data Engineering fills in with
the names they have in the gold layer (story 8.2, FR-35, Architecture AD-31).

    python tools/kb.py gold-names --area "<subject area>"
    python tools/kb.py gold-names --all

Writes artifacts/subject-areas/<area-folder>/gold-names.csv, one row per database table (its obiee_column
empty) and one per column of it, in the order of the predefined query gold-names-1-columns. Data
Engineering fills in gold_table on the table's row and gold_column on each column's row; a column's row
may leave gold_table empty, and then has its table's.

Run again, it keeps every gold name filled in, adds the rows that are new, and keeps a row that is no
longer in the subject area with used_by_tab "gone", so that nothing typed is lost. A gold name filled in
for the same table or column in another subject area's file is copied into an empty cell; two different
names for the same one are a conflict, reported and never chosen between (exit 3). The same files always
give the same bytes. This module names no table and no column of the Knowledge Base.
"""
import csv
import os

import kb_areas
import kb_queries
import kb_store
from kb_store import Stop

FILE = "gold-names.csv"
HEADER = ["obiee_schema", "obiee_table", "obiee_column", "used_by_tab", "gold_table", "gold_column"]
GOLD = ("gold_table", "gold_column")
GONE = "gone"
QUERY_KIND = "gold-names"

HELP = """usage: python tools/kb.py gold-names (--area "<subject area>" | --all) [--knowledge <folder>]
                                    [--artifacts <folder>]

Writes artifacts/subject-areas/<area-folder>/gold-names.csv: every database table of the subject area
and every column of it, with whether a tab uses it, for Data Engineering to fill in with the gold table
and gold column. Columns: %s.
A table's row has an empty obiee_column; fill gold_table there. Fill gold_column on each column's row
(its gold_table may stay empty: it is the table's).

Run again at any time: gold names filled in are kept, new rows are added, rows no longer in the subject
area are kept with used_by_tab "gone". A gold name given in another subject area's file for the same
table or column is copied into an empty cell; two different names are a conflict (exit 3).

  --area <name>          one subject area, by its name or its row identifier
  --all                  every subject area
  --knowledge <folder>   the knowledge folder (default: knowledge)
  --artifacts <folder>   the artifacts folder (default: artifacts)""" % ", ".join(HEADER)


def key_of(row):
    return (row["obiee_schema"], row["obiee_table"], row["obiee_column"])


def read_file(path):
    """The rows of a gold-names.csv, each a dict of the header's columns; [] when there is no file."""
    if not os.path.isfile(path):
        return []
    header, rows = kb_store.read_csv(path)
    missing = [name for name in HEADER if name not in header]
    if missing:
        raise Stop("%s has no column %s: its header must be %s" % (path, ", ".join(missing), ",".join(HEADER)))
    found = []
    for row in rows:
        found.append({name: row[header.index(name)].strip() for name in HEADER})
    return found


def write_file(path, rows):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, quoting=csv.QUOTE_ALL, lineterminator="\n")
        writer.writerow(HEADER)
        for row in rows:
            writer.writerow([row[name] for name in HEADER])


def rows_of_area(db):
    """The rows the subject area has now, in the query's order, gold names empty."""
    queries = kb_queries.of_kind(QUERY_KIND)
    if not queries:
        raise Stop("no predefined query is of kind '%s' (%s)" % (QUERY_KIND, kb_queries.FOLDER))
    rows = []
    for query in queries:
        names, found = kb_queries.run(db, query)
        for values in found:
            cells = dict(zip(names, values))
            rows.append({"obiee_schema": cells["obiee_schema"] or "", "obiee_table": cells["obiee_table"] or "",
                         "obiee_column": cells["obiee_column"] or "", "used_by_tab": cells["used_by_tab"],
                         "gold_table": "", "gold_column": ""})
    return rows


def merge(now, before):
    """The rows to write: those of now with the gold names of before, then the rows of before that are gone."""
    kept = {key_of(row): row for row in before}
    merged = []
    for row in now:
        old = kept.pop(key_of(row), None)
        if old is not None:
            for name in GOLD:
                row[name] = old[name]
        merged.append(row)
    for key in sorted(kept):
        row = kept[key]
        row["used_by_tab"] = GONE
        merged.append(row)
    return merged


def pool_of(artifacts, leave_out):
    """Every gold name filled in in the other subject areas' files: key -> {(gold_table, gold_column): [folders]}."""
    pool = {}
    root = os.path.join(artifacts, "subject-areas")
    if not os.path.isdir(root):
        return pool
    for folder in sorted(os.listdir(root)):
        if folder == leave_out:
            continue
        for row in read_file(os.path.join(root, folder, FILE)):
            value = (row["gold_table"], row["gold_column"])
            if any(value):
                pool.setdefault(key_of(row), {}).setdefault(value, []).append(folder)
    return pool


def fill_from(rows, pool):
    """Fill empty gold names from the pool. Returns (copied, conflicts): conflicts as text lines."""
    copied, conflicts = 0, []
    for row in rows:
        key = key_of(row)
        others = pool.get(key, {})
        own = (row["gold_table"], row["gold_column"])
        where = "%s.%s" % (row["obiee_table"], row["obiee_column"]) if row["obiee_column"] else row["obiee_table"]
        if any(own):
            different = sorted(value for value in others if value != own)
            for value in different:
                conflicts.append("%s (%s): here %s, in %s %s" % (where, row["obiee_schema"], shown(own),
                                                                 ", ".join(others[value]), shown(value)))
            continue
        if len(others) == 1:
            value = next(iter(others))
            row["gold_table"], row["gold_column"] = value
            copied += 1
        elif len(others) > 1:
            conflicts.append("%s (%s): the other subject areas give %s" % (
                where, row["obiee_schema"], "; ".join("%s in %s" % (shown(v), ", ".join(others[v]))
                                                     for v in sorted(others))))
    return copied, conflicts


def shown(value):
    table, column = value
    return "%s%s" % (table or "(table not given)", "." + column if column else "")


def missing(row):
    """True when the row still needs a gold name: a table without gold_table, a column without gold_column."""
    if row["used_by_tab"] == GONE:
        return False
    return not row["gold_column"] if row["obiee_column"] else not row["gold_table"]


def write_area(paths, area_id):
    db = kb_areas.open_area(paths, area_id)
    try:
        now = rows_of_area(db)
        _, area_name = kb_areas.find_area(db, area_id)
    finally:
        db.close()
    folder = kb_store.folder_name(area_name)
    path = os.path.join(paths.area_folder(area_name), FILE)
    rows = merge(now, read_file(path))
    copied, conflicts = fill_from(rows, pool_of(paths.artifacts, folder))
    write_file(path, rows)
    live = [row for row in rows if row["used_by_tab"] != GONE]
    tables = sum(1 for row in live if not row["obiee_column"])
    print("%s: %d tables, %d columns (%d of them used by a tab); gold names missing: %d; copied from other subject "
          "areas: %d; gone: %d" % (path, tables, len(live) - tables, sum(1 for row in live if row["obiee_column"] and row["used_by_tab"] == "yes"),
                                   sum(1 for row in rows if missing(row)), copied, len(rows) - len(live)))
    for line in conflicts:
        print("  conflict: %s" % line)
    return conflicts


def command_gold_names(argv):
    argv = list(argv)
    if kb_store.take_flag(argv, "--help") or kb_store.take_flag(argv, "-h"):
        print(HELP)
        return 0
    paths = kb_store.Paths.take(argv)
    every = kb_store.take_flag(argv, "--all")
    area = kb_store.take_option(argv, "--area")
    if argv:
        raise Stop("gold-names takes no other argument: %s. Run: python tools/kb.py gold-names --help" % " ".join(argv))
    if every == (area is not None):
        raise Stop("give either --area \"<subject area>\" or --all")
    if every:
        db = kb_store.open_database(paths)
        try:
            areas = [row[0] for row in kb_areas.subject_areas(db)]
        finally:
            db.close()
    else:
        db = kb_store.open_database(paths)
        try:
            areas = [kb_areas.find_area(db, area)[0]]
        finally:
            db.close()
    conflicts = []
    for area_id in areas:
        conflicts += write_area(paths, area_id)
    if conflicts:
        print("conflicts: %d. Settle each with Data Engineering, correct the files, and run gold-names again."
              % len(conflicts))
        return 3
    return 0
