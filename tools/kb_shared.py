"""shared-views: the reporting views the subject areas of one estate share (Story 8.10, FR-43, Architecture AD-36).

    python tools/kb.py shared-views [--knowledge <folder>] [--artifacts <folder>]

One reporting view is written per business table (an OBIEE logical table), once, in artifacts/shared-views/,
and read by every subject area that has that business table. Database tables are not listed: gold holds them
like for like, through the lakehouse shortcuts, and they are not designed. This command lists the business
table units of every subject area (kb_units.py), groups them by the row they are about, and writes
artifacts/shared-views/shared-views.csv, most shared first:

    view                    the view's name: vw_ and the business table's name in snake case
    replaces, subject       the OBIEE business table it replaces, and that table's row (a citation)
    areas, area_names       how many subject areas have it, and which (separated by "; ")
    view_file, view_status  the view of artifacts/shared-views/ (its folder vw_<name>/) whose description's
                            'Replaces:' line cites the subject, and its status line; empty when the view is not
                            written yet

It prints the counts, the most shared, and the subject areas ordered by how many shared views they read: migrating
those first, one subject area at a time, writes the most-read views early, so that later subject areas mostly
point to views already written.

Views written before Story 10.8 lay at the top of artifacts/shared-views/. The command first moves each into its
folder (kb_views.move_flat: vw_<name>.* to vw_<name>/, open-questions/vw_<name>.md to vw_<name>/open-questions.md),
prints one line per view moved, changes no content and overwrites nothing.
Exit codes: 0 written; 3 a view could not be moved (a file is already in its new place); 2 no Knowledge Base or
wrong usage.
"""
import csv
import os
import re

import kb_areas
import kb_assemble
import kb_store
import kb_units
import kb_views
from kb_store import Stop

VIEWS = "shared-views"
FILE = "shared-views.csv"
# The kind of unit that becomes a reporting view: a business table (the units queries, units-2-logical-tables.sql).
VIEW_KIND = "logical_table"
COLUMNS = ["view", "replaces", "subject", "areas", "area_names", "view_file", "view_status"]
SHOWN = 15

HELP = """usage: python tools/kb.py shared-views [--knowledge <folder>] [--artifacts <folder>]

Lists every reporting view of the estate (vw_<name>, one per OBIEE business table), the subject areas that
read it, most shared first, and whether its file in artifacts/shared-views/ is written. Writes
artifacts/shared-views/shared-views.csv and prints the subject areas ordered by how many shared views they
read: the suggested order, one subject area at a time. Cuts the database of each subject area that is not
current (this takes a while the first time). Views still in the old, flat layout (Story 10.8) are first moved into
a folder each, artifacts/shared-views/vw_<name>/, without changing their content or overwriting any file.
Exit codes: 0 written; 3 a view could not be moved; 2 no Knowledge Base or wrong usage."""


def view_name(title):
    """vw_ and the business table's name in snake case: the name between double quotes in the unit's title."""
    found = re.search(r'"(.*)"', title)
    name = found.group(1) if found else title
    return "vw_" + (re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_") or "unnamed")


def views_by_subject(artifacts):
    """Row identifier cited on a view file's 'Replaces:' line -> (view name, status line)."""
    found = {}
    for path in kb_views.view_files(os.path.join(artifacts, VIEWS)):
        name = os.path.basename(path)
        with open(path, "rb") as handle:
            lines = kb_assemble.decode(handle.read()).split("\n")
        status = lines[0].strip() if lines else ""
        for line in lines:
            if line.startswith("Replaces:"):
                for row_id in re.findall(r"\[kb:([^\]]+)\]", line):
                    found.setdefault(row_id, (name[:-3], status))
    return found


def command_shared_views(argv):
    argv = list(argv)
    if kb_store.take_flag(argv, "--help") or kb_store.take_flag(argv, "-h"):
        print(HELP)
        return 0
    paths = kb_store.Paths.take(argv)
    if argv:
        raise Stop("shared-views takes no other argument: %s. Run: python tools/kb.py shared-views --help"
                   % " ".join(argv))
    moved, problems = kb_views.move_flat(os.path.join(paths.artifacts, VIEWS))
    for name, count in moved:
        print("moved: %s -> %s/%s/ (%d files)" % (name, VIEWS, name, count))
    for problem in problems:
        print("problem: %s" % problem)
    db = kb_store.open_database(paths)
    try:
        areas = [name for _, name, _, _ in kb_areas.subject_areas(db)]
    finally:
        db.close()
    if not areas:
        raise Stop("the Knowledge Base has no subject area (it was built without a repository).")
    tables = {}            # subject -> [title, [area names]]
    held = {}              # area name -> the subjects of its business tables
    for area in areas:
        db = kb_areas.open_area(paths, area)
        try:
            listed = kb_units._listed(db)
        finally:
            db.close()
        held[area] = []
        for unit in listed:
            if unit.kind != VIEW_KIND or not unit.subject:
                continue
            entry = tables.setdefault(unit.subject, [unit.title, []])
            if area not in entry[1]:
                entry[1].append(area)
            held[area].append(unit.subject)
    files = views_by_subject(paths.artifacts)
    rows = []
    for subject, (title, names) in tables.items():
        view_file, status = files.get(subject, ("", ""))
        rows.append([view_name(title), kb_units._plain(title), "[kb:%s]" % subject, str(len(names)),
                     "; ".join(sorted(names)), view_file, status])
    rows.sort(key=lambda row: (-int(row[3]), row[0], row[2]))
    clashes = sorted({row[0] for row in rows if sum(1 for other in rows if other[0] == row[0]) > 1})
    folder = os.path.join(paths.artifacts, VIEWS)
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, FILE)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, quoting=csv.QUOTE_ALL, lineterminator="\n")
        writer.writerow(COLUMNS)
        writer.writerows(rows)

    print("subject areas: %d; reporting views (one per OBIEE business table): %d -> %s" % (len(areas), len(rows), path))
    print("  read by more than one subject area: %d; view written: %d; reviewed: %d" % (
        sum(1 for row in rows if int(row[3]) > 1), sum(1 for row in rows if row[5]),
        sum(1 for row in rows if row[6].startswith("Status: reviewed"))))
    if clashes:
        print("  the same view name for two business tables (the design adds the business model to the name): %s"
              % ", ".join(clashes))
    print("most shared:")
    for row in [row for row in rows if int(row[3]) > 1][:SHOWN]:
        print("  %3s areas  %-36s %s" % (row[3], row[0], "written" if row[5] else "not written yet"))
    count = {subject: len(names) for subject, (_, names) in tables.items()}
    order = sorted(areas, key=lambda area: (-sum(1 for subject in held[area] if count[subject] > 1), area))
    print("subject areas by shared views (suggested order: one subject area at a time):")
    for area in order:
        mine = held[area]
        print("  %-40s %d of %d views shared" % (area, sum(1 for subject in mine if count[subject] > 1), len(mine)))
    if problems:
        print("not moved: %d file(s) already in their new place; nothing was overwritten. Compare the two copies, "
              "keep one, and run shared-views again." % len(problems))
        return 3
    return 0
