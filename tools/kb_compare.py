"""build-compare and compare: the comparison of a deployed semantic model with OBIEE (story 8.5, FR-40,
Architecture AD-33, AD-34).

    python tools/kb.py build-compare --area "<subject area>"
    python tools/kb.py compare <obiee.csv> <model.csv> --keys <n> [--out <result.csv>]

build-compare reads the subject area's reviewed test plan (artifacts/subject-areas/<area-folder>/test-plan.md)
and writes build/compare/: for each test that carries an "OBIEE query:" and a "DAX query:" block, a folder
TEST-<nnn>/ with obiee.sql, model.dax and README.md (how to run each and export the result); for every
other test a README.md with its steps for a person. The queries are written by the test-plan skill and
reviewed with the plan; this tool only collects them, and invents none.

Layer by layer (Story 8.11, FR-44, AD-37): before the measure tests, build-compare writes for each database
table the subject area's views read (from its checked build spec and gold-names.csv) a profile query on the
OBIEE database and one on the gold table, in build/compare/gold/<TABLE>/: one row per column, giving rows,
empty values, distinct values, smallest, largest and, for numbers, sum. Both sides are plain SQL on plain
tables, so the tool writes them. A test of the plan with "OBIEE query:" and "SQL query:" compares a view with
OBIEE (OBIEE runs its own source, joins and filter): obiee.sql and view.sql. The README lists the layers in
order: gold, the views, the semantic model.

compare reads the two exported results, rows matched on their first n columns (the keys, in the same
order on both sides), and reports every row found on one side only and every value that is not exactly
equal (numbers are compared as numbers: 1234.50 equals 1234.5; a thousands separator is not read). Exit 0
when there is no difference, 3 when there is one. The headers of the two files may differ; the number of
columns may not. This module needs no Knowledge Base.
"""
import csv
import decimal
import os
import re
import shutil

import kb_build
import kb_gold
import kb_spec
import kb_store
from kb_store import Stop

PLAN = "test-plan.md"
GOLD_OUT = "gold"
NUMBER = re.compile(r"^(number|whole number|decimal)", re.I)
PROFILE_COLUMNS = "column_name, row_count, empty_count, distinct_count, smallest, largest, total"
OUT = os.path.join("build", "compare")
TEST = re.compile(r"^### (TEST-\d{3})\. (.+)$")

BUILD_HELP = """usage: python tools/kb.py build-compare --area "<subject area>" [--artifacts <folder>]

Writes artifacts/subject-areas/<area-folder>/build/compare/ from the subject area's reviewed test plan:
for each test with an "OBIEE query:" and a "DAX query:" block, TEST-<nnn>/obiee.sql, model.dax and
README.md; for each other test, TEST-<nnn>/README.md with its steps for a person; and README.md, the list.
Then run each pair, export both results as CSV, and compare them:
  python tools/kb.py compare <obiee.csv> <model.csv> --keys <n>
Exit codes: 0 written; 2 no test plan, or one that is not reviewed."""

COMPARE_HELP = """usage: python tools/kb.py compare <obiee.csv> <model.csv> --keys <n> [--out <result.csv>]

Compares two exported results of one test, exactly. The rows are matched on their first <n> columns (the
level of detail), which must be in the same order on both sides; the other columns are the figures.
Numbers are compared as numbers (1234.50 equals 1234.5); export them without thousands separators.
Writes every difference to <result.csv> (default: result.csv beside the model's file).
Exit codes: 0 exactly equal; 3 differences; 2 wrong usage or a file that cannot be read."""


def read_tests(path):
    """(status line, [(number, title, body lines)]) of a test plan."""
    with open(path, encoding="utf-8") as handle:
        lines = handle.read().split("\n")
    tests, current = [], None
    fenced = False
    for line in lines:
        if line.startswith("```"):
            fenced = not fenced
        found = None if fenced else TEST.match(line)
        if found:
            current = (found.group(1), found.group(2).strip(), [])
            tests.append(current)
        elif not fenced and line.startswith("## ") and current is not None:
            current = None
        elif current is not None:
            current[2].append(line)
    return (lines[0].strip() if lines else ""), tests


def block_after(body, label):
    """The indented block after the line that starts with label, dedented; None when there is none."""
    for at, line in enumerate(body):
        if line.startswith(label):
            i = at + 1
            while i < len(body) and not body[i].strip():
                i += 1
            taken = []
            while i < len(body) and (body[i].startswith("    ") or body[i].startswith("\t") or not body[i].strip()):
                taken.append(body[i])
                i += 1
            while taken and not taken[-1].strip():
                taken.pop()
            if not taken:
                return None
            width = min(len(t) - len(t.lstrip()) for t in taken if t.strip())
            return "\n".join(t[width:] for t in taken)
    return None


def line_of(body, label):
    for line in body:
        if line.startswith(label):
            return line[len(label):].strip()
    return ""


def write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def profile_sql(table, columns, numbers, quote):
    """One row per column: rows, empty values, distinct values, smallest, largest, and the sum of a number."""
    parts = []
    for column in columns:
        name = quote(column)
        total = "SUM(%s)" % name if column in numbers else "NULL"
        parts.append("SELECT '%s' AS column_name, COUNT(*) AS row_count, COUNT(*) - COUNT(%s) AS empty_count, "
                     "COUNT(DISTINCT %s) AS distinct_count, CAST(MIN(%s) AS VARCHAR(4000)) AS smallest, "
                     "CAST(MAX(%s) AS VARCHAR(4000)) AS largest, %s AS total FROM %s"
                     % (column.replace("'", "''"), name, name, name, name, total, table))
    return "\nUNION ALL\n".join(parts) + "\nORDER BY column_name;\n"


def gold_profiles(folder, out, rules):
    """Layer 1: for each database table the views of the checked spec read, the two profile queries. Returns
    (tables written, placeholders); ([], []) with a note when there is no spec that passes."""
    design_path, spec_path, check_path = (os.path.join(folder, kb_spec.DESIGN), os.path.join(folder, kb_spec.SPEC),
                                          os.path.join(folder, kb_spec.CHECK))
    if not (os.path.isfile(design_path) and os.path.isfile(spec_path)):
        return None, []
    spec, check = kb_spec.run_check(design_path, spec_path, check_path)
    if check.findings:
        return None, []
    settings, _, _ = kb_build.read_settings(rules)
    dialect = (settings["sql"] or "").lower().replace(" ", "") in ("t-sql", "tsql", "transact-sql")
    gold = kb_gold.read_file(os.path.join(folder, kb_gold.FILE)) or []
    wanted, numbers = [], set()
    for view in spec.get("views") or []:
        tables = [view.get("obiee_table")] + [j.get(side) for j in view.get("joins") or [] for side in ("left_table", "right_table")]
        tables += [c.get("obiee_table") for c in view.get("columns") or []]
        for table in tables:
            if table and table not in wanted:
                wanted.append(table)
        for column in view.get("columns") or []:
            if NUMBER.match(column.get("type") or ""):
                numbers.add((column.get("obiee_table") or view.get("obiee_table"), column.get("obiee_column")))
    written, held = [], []
    for table in wanted:
        rows = [row for row in gold if row["obiee_table"] == table]
        own = [row for row in rows if not row["obiee_column"]]
        columns = [row for row in rows if row["obiee_column"]]
        schema = own[0]["obiee_schema"] if own else ""
        gold_table = own[0]["gold_table"] if own and own[0]["gold_table"] else ""
        if gold_table and "." not in gold_table and settings["gold_schema"]:
            gold_table = settings["gold_schema"] + "." + gold_table
        where = os.path.join(out, GOLD_OUT, table)
        obiee_name = kb_build.sql_name((schema + "." if schema else "") + table, False)
        write_text(os.path.join(where, "profile-obiee.sql"), profile_sql(
            obiee_name, [row["obiee_column"] for row in columns],
            {row["obiee_column"] for row in columns if (table, row["obiee_column"]) in numbers},
            lambda name: kb_build.sql_name(name, False)))
        if not gold_table:
            held.append("%s: gold table missing in gold-names.csv" % table)
            gold_table = "<<gold table missing: %s>>" % table
        named = []
        for row in columns:
            if row["gold_column"]:
                named.append((row["obiee_column"], row["gold_column"]))
            else:
                held.append("%s.%s: gold name missing" % (table, row["obiee_column"]))
        gold_text = profile_sql(kb_build.sql_name(gold_table, dialect) if not gold_table.startswith("<<") else gold_table,
                                [g for _, g in named], {g for o, g in named if (table, o) in numbers},
                                lambda name: kb_build.sql_name(name, dialect))
        # The gold profile names each row by the OBIEE column, so that the two exports match on their first column.
        for obiee_column, gold_column in named:
            gold_text = gold_text.replace("SELECT '%s' AS column_name" % gold_column.replace("'", "''"),
                                          "SELECT '%s' AS column_name" % obiee_column.replace("'", "''"), 1)
        write_text(os.path.join(where, "profile-gold.sql"), gold_text)
        write_text(os.path.join(where, "README.md"), "\n".join([
            "# Gold against OBIEE: %s" % table, "",
            "Layer 1 of the comparison: is the gold table like for like with the table OBIEE reads?", "",
            "1. Run `profile-obiee.sql` on OBIEE's database (adjust the schema prefix `%s` to that database if it "
            "differs) and export the result as CSV to this folder as `obiee.csv`." % (schema or "none"),
            "2. Run `profile-gold.sql` on gold, after the same load, and export it as `gold.csv`. Dates: export both "
            "sides in the same form (YYYY-MM-DD).",
            "3. Compare, the first column being the column's name:", "",
            "       python tools/kb.py compare \"%s\" \"%s\" --keys 1" % (os.path.join(where, "obiee.csv"),
                                                                    os.path.join(where, "gold.csv")), "",
            "Columns of each row: %s." % PROFILE_COLUMNS,
            "Columns with no gold name are left out of `profile-gold.sql` and show as only in OBIEE.", ""]))
        written.append(table)
    return written, held


def command_build_compare(argv):
    argv = list(argv)
    if kb_store.take_flag(argv, "--help") or kb_store.take_flag(argv, "-h"):
        print(BUILD_HELP)
        return 0
    paths = kb_store.Paths.take(argv)
    area = kb_store.take_option(argv, "--area")
    rules = kb_store.take_option(argv, "--rules", kb_build.RULES)
    if argv or not area:
        raise Stop("give the subject area and nothing else: --area \"<subject area>\"")
    folder = paths.area_folder(area)
    plan = os.path.join(folder, PLAN)
    if not os.path.isfile(plan):
        raise Stop("the test plan %s was not found: write it first (test-plan skill)" % plan)
    status, tests = read_tests(plan)
    if not status.startswith("Status: reviewed"):
        raise Stop("%s is not reviewed (its status line: '%s'). Review it first." % (plan, status))
    out = os.path.join(folder, OUT)
    shutil.rmtree(out, ignore_errors=True)
    gold_tables, held = gold_profiles(folder, out, rules)
    paired, views, by_hand = [], [], []
    for number, title, body in tests:
        where = os.path.join(out, number)
        obiee = block_after(body, "OBIEE query:")
        dax = block_after(body, "DAX query:")
        sql = block_after(body, "SQL query:")
        keys = line_of(body, "Keys:")
        head = ["# %s. %s" % (number, title), "",
                "From the reviewed test plan (%s)." % status, "",
                "- Tests: %s" % line_of(body, "Tests:"),
                "- Compares: %s" % line_of(body, "Compares:"),
                "- Level of detail: %s" % line_of(body, "Level of detail:"),
                "- Filters: %s" % line_of(body, "Filters:"),
                "- Equal when: exactly equal", "- Needs: %s" % line_of(body, "Needs:"), ""]
        if obiee and sql and not dax:
            count = keys.split()[0] if keys.split() and keys.split()[0].isdigit() else "<n>"
            write_text(os.path.join(where, "obiee.sql"), obiee + "\n")
            write_text(os.path.join(where, "view.sql"), sql + "\n")
            head += ["## Run it (a view against OBIEE)", "",
                     "1. In OBIEE, run `obiee.sql` (logical SQL: OBIEE runs its own source, joins and filter) and export "
                     "the result as CSV to this folder as `obiee.csv`.",
                     "2. On the reporting views, after the same load of gold, run `view.sql` and export it as `view.csv`.",
                     "3. Compare, every column being part of the key (%s), so that a row on one side only is a row "
                     "a join or a filter keeps or drops differently:" % (keys or "Keys: not given"), "",
                     "       python tools/kb.py compare \"%s\" \"%s\" --keys %s" % (
                         os.path.join(where, "obiee.csv"), os.path.join(where, "view.csv"), count), ""]
            views.append(number)
        elif obiee and dax:
            count = keys.split()[0] if keys.split() and keys.split()[0].isdigit() else "<n>"
            write_text(os.path.join(where, "obiee.sql"), obiee + "\n")
            write_text(os.path.join(where, "model.dax"), dax + "\n")
            head += ["## Run it", "",
                     "1. In OBIEE, run `obiee.sql` (logical SQL against the subject area, as Administration, Issue SQL "
                     "runs it, or as an analysis with the same columns and filters) and export the result as CSV to "
                     "this folder as `obiee.csv`, without thousands separators.",
                     "2. On the deployed model (DAX query view of Power BI Desktop, or DAX Studio), run `model.dax` and "
                     "export the result as CSV to this folder as `model.csv`. Both read the same data: the same load of gold.",
                     "3. Compare, the first %s column(s) being the level of detail (%s):" % (count, keys or "Keys: not given"),
                     "",
                     "       python tools/kb.py compare \"%s\" \"%s\" --keys %s" % (
                         os.path.join(where, "obiee.csv"), os.path.join(where, "model.csv"), count),
                     "",
                     "4. Exit code 0: exactly equal; write the result line of the test. Exit code 3: see `result.csv`.", ""]
            paired.append(number)
        else:
            head += ["## Run it by hand", "",
                     "This test has no pair of queries in the plan (a row count, a key, a security role, or a test "
                     "that needs a person). Follow its lines above, and record the result in the test plan.", ""]
            by_hand.append(number)
        write_text(os.path.join(where, "README.md"), "\n".join(head))
    write_text(os.path.join(out, "README.md"), "\n".join([
        "# Comparing the semantic layer of %s with OBIEE" % area, "",
        "From the reviewed test plan (%s). The semantic layer is signed off only when every test is exactly equal; "
        "the dashboard work comes after that." % status, "",
        "Compare layer by layer, in this order, and go to the next layer only when this one matches: a difference "
        "is then in the layer that shows it.", "",
        "1. Gold against OBIEE's database (`gold/<TABLE>/`, %s): %s" % (
            "%d tables" % len(gold_tables) if gold_tables is not None else "not written: no build spec that passes check-spec",
            ", ".join(gold_tables or []) or "none"),
        "2. The views against OBIEE (%d): %s" % (len(views), ", ".join(views) or "none"),
        "3. The semantic model against OBIEE, with queries (%d): %s" % (len(paired), ", ".join(paired) or "none"),
        "   By hand (%d): %s" % (len(by_hand), ", ".join(by_hand) or "none"),
        ""] + (["Placeholders (%d):" % len(held)] + ["- " + h for h in held] + [""] if held else [])))
    print("compare kit: %s" % out)
    print("layer 1:    %s" % ("%d gold tables profiled%s" % (len(gold_tables), ", %d placeholders" % len(held) if held else "")
                              if gold_tables is not None else "not written: no build spec that passes check-spec"))
    print("layer 2:    %d view tests" % len(views))
    print("tests:      %d with queries to compare, %d by hand" % (len(paired), len(by_hand)))
    return 0


def number(text):
    try:
        return decimal.Decimal(text.strip())
    except (decimal.InvalidOperation, ValueError):
        return None


def same(a, b):
    a, b = a.strip(), b.strip()
    if a == b:
        return True
    x, y = number(a), number(b)
    return x is not None and y is not None and x == y


def read_result(path):
    if not os.path.isfile(path):
        raise Stop("%s was not found" % path)
    with open(path, encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.reader(handle))
    if not rows:
        raise Stop("%s is empty: it needs a header row" % path)
    return rows[0], rows[1:]


def command_compare(argv):
    argv = list(argv)
    if kb_store.take_flag(argv, "--help") or kb_store.take_flag(argv, "-h"):
        print(COMPARE_HELP)
        return 0
    keys = kb_store.take_option(argv, "--keys")
    out = kb_store.take_option(argv, "--out")
    if len(argv) != 2 or keys is None:
        raise Stop("give the two files and --keys: python tools/kb.py compare <obiee.csv> <model.csv> --keys <n>")
    try:
        n = int(keys)
    except ValueError:
        raise Stop("--keys needs a whole number, not '%s'" % keys)
    left_head, left = read_result(argv[0])
    right_head, right = read_result(argv[1])
    if len(left_head) != len(right_head):
        raise Stop("the two files have %d and %d columns: both must have the level of detail first, then the same "
                   "figures in the same order" % (len(left_head), len(right_head)))
    if n < 0 or n > len(left_head):
        raise Stop("--keys %d: the files have %d columns" % (n, len(left_head)))
    differences = []

    def index(rows, side):
        found = {}
        for at, row in enumerate(rows, 2):
            if len(row) != len(left_head):
                raise Stop("%s, row %d: %d cells, the header has %d" % (side, at, len(row), len(left_head)))
            key = tuple(cell.strip() for cell in row[:n])
            if key in found:
                differences.append(("duplicate key", " | ".join(key), side, "", "", "the level of detail occurs twice"))
            found[key] = row
        return found

    obiee, model = index(left, argv[0]), index(right, argv[1])
    for key in sorted(set(obiee) | set(model)):
        shown = " | ".join(key)
        if key not in model:
            differences.append(("only in OBIEE", shown, "", "", "", ""))
            continue
        if key not in obiee:
            differences.append(("only in the model", shown, "", "", "", ""))
            continue
        for at in range(n, len(left_head)):
            if not same(obiee[key][at], model[key][at]):
                differences.append(("not equal", shown, left_head[at], obiee[key][at], model[key][at], ""))
    out = out or os.path.join(os.path.dirname(argv[1]), "result.csv")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, quoting=csv.QUOTE_ALL, lineterminator="\n")
        writer.writerow(["difference", "key", "column", "obiee", "model", "note"])
        writer.writerows(differences)
    print("compared:   %s with %s, matched on the first %d column(s)" % (argv[0], argv[1], n))
    print("rows:       %d in OBIEE, %d in the model, %d on both sides" % (len(obiee), len(model), len(set(obiee) & set(model))))
    print("differences: %d -> %s" % (len(differences), out))
    for row in differences[:20]:
        print("  %s: %s%s" % (row[0], row[1], "" if not row[2] else "; %s: OBIEE %s, model %s" % (row[2], row[3], row[4])))
    if len(differences) > 20:
        print("  ... and %d more in %s" % (len(differences) - 20, out))
    print("result:     %s" % ("exactly equal" if not differences else "NOT equal"))
    return 3 if differences else 0
