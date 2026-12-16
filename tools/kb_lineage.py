"""table-lineage: the table-lineage sheet for the whole estate and for each subject area (story 10.6).

    python tools/kb.py table-lineage --all
    python tools/kb.py table-lineage --area "<subject area>"

One row per chain from a presentation table to the database: subject area, presentation table, logical
table, logical table source, physical alias and the table it stands for, intermediate view, final table (or
the view's SQL). The rows are the predefined query table-lineage, the same as table-lineage.jar gives.

The sheet is derived from the Knowledge Base, so it is a file, written again on every run, never a table of
the database, and kept apart from the Knowledge Base's own CSV files: --all writes
knowledge/full/derived/table-lineage.csv and knowledge/areas/derived/<area-folder>.table-lineage.csv for each
subject area; --area writes that subject area's file only. A row with no subject area is in the estate's sheet
only. This module names no table and no column of the Knowledge Base.
"""
import csv
import os

import kb_areas
import kb_queries
import kb_store
from kb_store import Stop

FILE = "table-lineage.csv"
DERIVED = "derived"
QUERY = "table-lineage"
AREA_ID = "area_id"

HELP = """usage: python tools/kb.py table-lineage (--all | --area "<subject area>") [--knowledge <folder>]

Writes the table-lineage sheet: one row per chain from a presentation table to the database (subject area,
presentation table, logical table, logical table source, physical alias and original, intermediate view,
final table or the view's SQL). It is derived from the Knowledge Base and written again on every run.

  --all                  the whole estate to knowledge/full/derived/table-lineage.csv, and each subject area
                         to knowledge/areas/derived/<area-folder>.table-lineage.csv
  --area <name>          one subject area only, by its name or its row identifier
  --knowledge <folder>   the knowledge folder (default: knowledge)"""


def sheet(db):
    """(header, rows): the sheet's columns and its rows sorted, each row (area id, cells)."""
    names, found = kb_queries.run(db, QUERY)
    at = names.index(AREA_ID)
    header = [n for i, n in enumerate(names) if i != at]
    rows = []
    for values in found:
        cells = tuple("" if v is None else v for i, v in enumerate(values) if i != at)
        rows.append((values[at] or "", cells))
    rows.sort(key=lambda row: row[1])
    return header, rows


def write(path, header, rows):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, quoting=csv.QUOTE_ALL, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def command_table_lineage(argv):
    argv = list(argv)
    if kb_store.take_flag(argv, "--help") or kb_store.take_flag(argv, "-h"):
        print(HELP)
        return 0
    paths = kb_store.Paths.take(argv)
    every = kb_store.take_flag(argv, "--all")
    area = kb_store.take_option(argv, "--area")
    if argv:
        raise Stop("table-lineage takes no other argument: %s. Run: python tools/kb.py table-lineage --help"
                   % " ".join(argv))
    if every == (area is not None):
        raise Stop("give either --all or --area \"<subject area>\"")
    db = kb_store.open_database(paths)
    try:
        areas = kb_areas.subject_areas(db) if every else [kb_areas.find_area(db, area)]
        header, rows = sheet(db)
    finally:
        db.close()

    if every:
        path = os.path.join(paths.knowledge, "full", DERIVED, FILE)
        write(path, header, [cells for _, cells in rows])
        print("estate:  %s (%d rows)" % (path.replace(os.sep, "/"), len(rows)))
    for found in areas:
        area_id, name = found[0], found[1]
        mine = [cells for owner, cells in rows if owner == area_id]
        path = os.path.join(paths.areas, DERIVED, kb_store.folder_name(name) + "." + FILE)
        write(path, header, mine)
        print("area:    %s (%d rows)" % (path.replace(os.sep, "/"), len(mine)))
    return 0
