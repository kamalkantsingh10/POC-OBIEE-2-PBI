"""Tests of tools/kb_units.py. Run: python -m unittest discover -s tools -p "test_kb_units.py"

A small Knowledge Base and a folder of query files are written by hand into a temporary folder, and the
printer is tested on them; the units of the hand-made catalog estate are held to digests kept with the
tests. (Until Story 7.11 the units of the sample estates were also compared with the Slices the jar made
of them; they were equal, and that comparison was deleted with the jar's slice command.)
"""
import ast
import contextlib
import csv
import io
import os
import re
import hashlib
import shutil
import sqlite3
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kb_areas  # noqa: E402
import kb_citations  # noqa: E402
import kb_queries  # noqa: E402
import kb_store  # noqa: E402
import kb_units  # noqa: E402
import test_kb  # noqa: E402

ROOT = os.path.dirname(HERE)
# The hand-made estate with dashboards, pages, reports and saved filters: kept with the tests, so always there.
CATALOG_ESTATE = "catalog-estate"
FIXTURES = os.path.join(HERE, "fixtures", CATALOG_ESTATE)
FIXTURE = os.path.join(FIXTURES, "units.csv")
FIXTURE_COLUMNS = ["subject_area", "unit_id", "kind", "title", "required_rows", "parts", "sha256"]
REAL_QUERIES = kb_queries.FOLDER

# What an area database does not hold, though a Slice made by the jar did (before Story 7.11).
ONLY_IN_A_JAR_SLICE = ["units", "required_rows", "tab_fields"]
MANIFEST_KEYS_ONLY_IN_A_JAR_SLICE = ["units", "max_packet_lines", "tables", "slicer_version", "sliced_at", "knowledge_base"]

LIST = """-- name: units-1-test
-- purpose: The units of the test.
-- parameters: none
-- kind: units
-- order: 1
SELECT 'first' AS unit_id, NULL AS number, NULL AS name, 'plain' AS kind, 'The first unit' AS title, NULL AS subject
UNION ALL
SELECT 'tab', row_number() OVER (ORDER BY row_id), name, 'thing', 'Table "' || name || '"', row_id FROM physical_tables
ORDER BY 2
"""
LIST_2 = """-- name: units-2-test
-- purpose: The long unit, and one with a long name.
-- parameters: none
-- kind: units
-- order: 2
SELECT 'long' AS unit_id, NULL AS number, NULL AS name, 'long' AS kind, 'A long unit' AS title, '' AS subject
UNION ALL
SELECT 'n', 7, 'A name: with MANY words, and more than forty characters in it', 'plain', 'Long name', ''
"""
PLAIN = """-- name: unit-plain-01-all
-- purpose: Every table, with what it is an alias of.
-- parameters: none
-- kind: unit plain
-- order: 1
-- note: A note on how to read the block.
-- verbatim: note
SELECT t.name AS "table", nullif(t.source_table_id, '') IS NOT NULL AS "an alias", NULL AS "never printed",
       '' AS "blank", t.note_text AS "note", t.row_id AS cite,
       CASE WHEN t.source_table_id = '' THEN 'physical_tables' END AS required
FROM physical_tables t ORDER BY t.row_id
"""
THING_1 = """-- name: unit-thing-01-table
-- purpose: The table.
-- parameters: :subject the row identifier of the table
-- kind: unit thing
-- order: 1
SELECT name AS "table", row_id AS cite, 'physical_tables' AS required FROM physical_tables WHERE row_id = :subject
"""
THING_2 = """-- name: unit-thing-02-columns
-- purpose: Its columns, and under each what is mapped from it.
-- parameters: :subject the row identifier of the table
-- kind: unit thing
-- order: 2
-- empty: The table has no column.
SELECT depth, "column", "mapped by", cite, required FROM (
  SELECT c.row_id AS k, 0 AS s, 0 AS depth, c.name AS "column", NULL AS "mapped by", c.row_id AS cite, 'physical_columns' AS required
  FROM physical_columns c WHERE c.table_id = :subject
  UNION ALL
  SELECT c.row_id, 1, 1, NULL, l.name, m.row_id, NULL
  FROM physical_columns c JOIN lts_column_map m ON m.physical_column_id = c.row_id
  JOIN logical_columns l ON l.row_id = m.logical_column_id
  WHERE c.table_id = :subject)
ORDER BY k, s
"""
THING_3 = """-- name: unit-thing-03-keys
-- purpose: Its keys.
-- parameters: :subject the row identifier of the table
-- kind: unit thing
-- order: 3
SELECT replace(columns, char(10), ' + ') AS "key of", row_id AS cite FROM physical_keys WHERE table_id = :subject
"""
LONG_1 = """-- name: unit-long-01-rows
-- purpose: A thousand rows, each third one with a text of three lines.
-- parameters: none
-- kind: unit long
-- order: 1
-- verbatim: text
WITH RECURSIVE n(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM n WHERE i < 1000)
SELECT i AS "row", CASE WHEN i % 3 = 0 THEN 'a ' || i || char(10) || ' b `` c' || char(10) || 'd  ' END AS "text",
       CASE WHEN i % 2 = 0 THEN 'e::phys::S.F' END AS cite,
       CASE WHEN i % 4 = 0 THEN 'physical_tables' END AS required
FROM n
"""
LONG_2 = """-- name: unit-long-02-huge
-- purpose: One value longer than a part.
-- parameters: none
-- kind: unit long
-- order: 2
-- verbatim: text
WITH RECURSIVE n(i, t) AS (SELECT 1, 'line 1' UNION ALL SELECT i + 1, t || char(10) || 'line \\ ' || (i + 1) FROM n WHERE i < 450)
SELECT 'huge' AS "row", t AS "text", 'e::phys::S.D' AS cite, 'physical_tables' AS required FROM n WHERE i = 450
"""
QUERIES = {"units-1-test": LIST, "units-2-test": LIST_2, "unit-plain-01-all": PLAIN, "unit-thing-01-table": THING_1,
           "unit-thing-02-columns": THING_2, "unit-thing-03-keys": THING_3, "unit-long-01-rows": LONG_1,
           "unit-long-02-huge": LONG_2,
           # A query of another command in the same folder is never run.
           "find-other": "-- name: find-other\n-- purpose: Not a unit.\n-- parameters: none\n-- kind: find\nSELECT no_such FROM nowhere\n"}


def call(command, *argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = command(list(argv))
        except kb_store.Stop as stop:
            print("error: %s" % stop, file=sys.stderr)
            code = 2
    return code, out.getvalue(), err.getvalue()


class UnitsCase(unittest.TestCase):
    """A hand-made Knowledge Base, and hand-made query files in the place of tools/queries."""

    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="kbunits-")
        self.addCleanup(shutil.rmtree, self.work, True)
        knowledge = os.path.join(self.work, "knowledge")
        test_kb.write_kb(knowledge)
        kb_store.load(kb_store.Paths(knowledge))
        self.database = os.path.join(knowledge, "full", "kb.sqlite")
        self.queries = os.path.join(self.work, "queries")
        os.makedirs(self.queries)
        for name, text in QUERIES.items():
            self.write_query(name, text)
        kb_queries.FOLDER = self.queries
        self.addCleanup(setattr, kb_queries, "FOLDER", REAL_QUERIES)
        self.db = sqlite3.connect(self.database)
        self.addCleanup(self.db.close)

    def write_query(self, name, text):
        with open(os.path.join(self.queries, name + ".sql"), "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)

    def whole(self, unit_id):
        unit = [u for u in kb_units.units(self.db) if u.id == unit_id][0]
        return [kb_units.unit_text(self.db, unit_id, n) for n in range(1, unit.parts + 1)]


class ListTest(UnitsCase):
    def test_the_units_come_in_the_order_of_the_queries_with_parts_and_rows_to_cover(self):
        found = [(u.position, u.id, u.kind, u.title, u.parts, u.required) for u in kb_units.units(self.db)]
        self.assertEqual([(1, "first", "plain", "The first unit", 1, 3),
                          (2, "tab-01-d", "thing", 'Table "D"', 1, 2),
                          (3, "tab-02-f", "thing", 'Table "F"', 1, 3),
                          (4, "tab-03-f-alias", "thing", 'Table "F_ALIAS"', 1, 2),
                          (5, "tab-04-odd-name-x", "thing", 'Table "ODD]NAME\\X"', 1, 1)],
                         found[:5])
        self.assertEqual(("long", "long"), found[5][1:3])
        self.assertGreater(found[5][4], 2)
        self.assertEqual("n-07-a-name-with-many-words-and-more-than-for", found[6][1], "40 characters of the name at most")

    def test_a_unit_given_twice_stops_with_the_reason(self):
        self.write_query("units-3-again", LIST.replace("units-1-test", "units-3-again").replace("-- order: 1", "-- order: 3"))
        with self.assertRaises(kb_store.Stop) as stop:
            kb_units.units(self.db)
        self.assertIn("a second time", str(stop.exception))

    def test_a_kind_of_unit_is_added_by_adding_query_files_and_nothing_else(self):
        self.write_query("units-9-new", "-- name: units-9-new\n-- purpose: A new kind.\n-- parameters: none\n-- kind: units\n"
                         "-- order: 9\nSELECT 'vars' AS unit_id, NULL AS number, NULL AS name, 'brand_new' AS kind, "
                         "'New' AS title, '' AS subject\n")
        with self.assertRaises(kb_store.Stop) as stop:
            kb_units.unit_text(self.db, "vars")
        self.assertIn("no predefined query is of kind 'unit brand_new'", str(stop.exception))
        self.write_query("unit-brand-new-01", "-- name: unit-brand-new-01\n-- purpose: What is new.\n-- parameters: none\n"
                         "-- kind: unit brand_new\nSELECT name AS \"variable\", row_id AS cite, 'variables' AS required FROM variables\n")
        text = kb_units.unit_text(self.db, "vars")
        self.assertIn("\n## What is new.\n- variable: V [kb:e::var::V] REQUIRED\n", text)
        self.assertIn(("vars", "variables", "e::var::V"), kb_units.required_rows(self.db))


class PrinterTest(UnitsCase):
    def test_a_block_is_under_the_purpose_of_its_query_and_every_row_has_its_citation(self):
        text = kb_units.unit_text(self.db, "first")
        lines = text.split("\n")
        self.assertEqual("unit first (kind plain): The first unit", lines[0])
        self.assertEqual("part 1 of 1: this is the whole unit.", lines[1])
        self.assertTrue(lines[2].startswith("rows the document must cover: 3 in this unit, each on a line that ends with REQUIRED. To cite a row, copy"))
        self.assertEqual(["", "## Every table, with what it is an alias of.", "A note on how to read the block."], lines[3:6])
        # A long value is not cut; a NULL is left out; an empty text is said; a row that is not required is not marked.
        self.assertEqual("- table: D; an alias: 0; blank: (empty); note: `%s` [kb:e::phys::S.D] REQUIRED" % ("x" * 400), lines[6])
        self.assertIn("- table: F_ALIAS; an alias: 1; blank: (empty); note: (empty) [kb:e::phys::S.F_ALIAS]", lines)
        self.assertIn("- table: ODD]NAME\\X; an alias: 0; blank: (empty); note: (empty) [kb:e::phys::S.ODD\\]NAME\\\\X] REQUIRED", lines)
        self.assertNotIn("never printed", text)
        self.assertEqual("", lines[-1])
        self.assertTrue(text.endswith("REQUIRED\n"))

    def test_source_text_with_a_line_break_is_printed_whole_between_fence_lines(self):
        lines = kb_units.unit_text(self.db, "first").split("\n")
        at = lines.index("- table: F; an alias: 0; blank: (empty); note: (exactly as extracted, between fence lines below: block 1) "
                         "[kb:e::phys::S.F] REQUIRED")
        self.assertEqual(["```", "line one", "line two", "```"], lines[at + 1:at + 5])
        # What a citation check reads is the rows, not the text between the fence lines.
        cited = [row for _, row, closed in kb_citations.citations("\n".join(lines)) if closed]
        self.assertEqual(["e::phys::S.D", "e::phys::S.F", "e::phys::S.F_ALIAS", test_kb.ODD], cited)

    def test_a_fence_is_longer_than_any_run_of_back_quotes_in_the_text(self):
        text = kb_units.unit_text(self.db, "long")
        self.assertIn("\n- row: 3; text: (exactly as extracted, between fence lines below: block 1)\n```\na 3\n b `` c\nd  \n```\n", text)
        self.assertEqual("````", kb_units._fence("a ``` b"))
        self.assertEqual("```", kb_units._fence("a ` b"))

    def test_rows_are_indented_by_their_depth_and_an_empty_block_says_so_or_is_left_out(self):
        text = kb_units.unit_text(self.db, "tab-02-f")
        self.assertIn("\n## The table.\n- table: F [kb:e::phys::S.F] REQUIRED\n", text)
        self.assertIn("\n## Its columns, and under each what is mapped from it.\n"
                      "- column: AMOUNT [kb:e::phys::S.F.AMOUNT] REQUIRED\n"
                      "  - mapped by: Amount [kb:e::bmm::M.T.src#map0]\n"
                      "- column: UNITS [kb:e::phys::S.F.UNITS] REQUIRED\n", text)
        self.assertIn("\n## Its keys.\n- key of: e::phys::S.F.AMOUNT + e::phys::S.F.UNITS [kb:e::phys::S.F.KEY]\n", text)
        odd = kb_units.unit_text(self.db, "tab-04-odd-name-x")
        self.assertIn("\n## Its columns, and under each what is mapped from it.\n- The table has no column.\n", odd)
        self.assertNotIn("Its keys", odd, "a block with no row and no line for that is left out")
        self.assertTrue(odd.split("\n")[2].startswith("rows the document must cover: 1 in this unit, each"))

    def test_the_required_rows_are_the_marked_lines(self):
        rows = kb_units.required_rows(self.db)
        self.assertEqual([("first", "physical_tables", "e::phys::S.D"), ("first", "physical_tables", "e::phys::S.F"),
                          ("first", "physical_tables", test_kb.ODD),
                          ("tab-01-d", "physical_tables", "e::phys::S.D"), ("tab-01-d", "physical_columns", "e::phys::S.D.ID")],
                         rows[:5])
        by_unit = {}
        for unit, table, row in rows:
            by_unit.setdefault(unit, set()).add(row)
        for unit in kb_units.units(self.db):
            self.assertEqual(unit.required, len(by_unit.get(unit.id, ())), unit.id)
            marked = set()
            for part in range(1, unit.parts + 1):
                for line in kb_units.unit_text(self.db, unit.id, part).split("\n"):
                    if line.endswith(" " + kb_units.MARK) and line.lstrip(" ").startswith("- "):
                        marked.add(kb_citations.find(line)[-1][0])
            self.assertEqual(by_unit.get(unit.id, set()), marked, unit.id)

    def test_the_same_unit_twice_is_the_same_text_whatever_order_the_folder_lists_its_files_in(self):
        first = [kb_units.unit_text(self.db, u.id) for u in kb_units.units(self.db)]
        listdir = os.listdir
        os.listdir = lambda path: sorted(listdir(path), reverse=True)
        try:
            again = [kb_units.unit_text(self.db, u.id) for u in kb_units.units(self.db)]
        finally:
            os.listdir = listdir
        self.assertEqual(first, again)
        self.assertEqual(kb_units.required_rows(self.db), kb_units.required_rows(self.db))


class PartsTest(UnitsCase):
    def test_a_long_unit_comes_in_parts_of_400_lines_at_most_with_no_row_split_or_lost(self):
        parts = self.whole("long")
        self.assertGreater(len(parts), 3)
        rows = []
        for number, text in enumerate(parts, start=1):
            lines = text.split("\n")[:-1]
            self.assertLessEqual(len(lines), 400, "part %d" % number)
            self.assertEqual("unit long (kind long): A long unit", lines[0])
            self.assertTrue(lines[1].startswith("part %d of %d: " % (number, len(parts))), lines[1])
            self.assertIn("in this unit, ", lines[2])
            self.assertEqual("", lines[3])
            self.assertTrue(lines[4].startswith("## "), "a part begins under a heading")
            if number > 1 and "One value" not in lines[4]:
                self.assertTrue(lines[4].endswith("(continued from the part before)"))
            # No row is split: every fence that opens in a part closes in it, right after its row.
            inside = False
            for at, line in enumerate(lines):
                if line == "```" or line == "````":
                    if not inside:
                        self.assertIn("between fence lines below", lines[at - 1])
                    inside = not inside
                elif not inside and line.startswith("- row: "):
                    rows.append(line.split(";")[0].split(" [")[0])
            self.assertFalse(inside, "part %d ends inside a value" % number)
        self.assertEqual(["- row: %d" % i for i in range(1, 1001)] + ["- row: huge"], rows, "every row once, in order")
        self.assertGreater(min(len(text.split("\n")) for text in parts[:-2]), 390, "the parts are filled")
        cover = [int(re.search(r"(\d+) of them in this part", text.split("\n")[2]).group(1)) for text in parts]
        self.assertEqual(2, kb_units.units(self.db)[5].required)
        self.assertEqual(sum(1 for text in parts for line in text.split("\n") if line.endswith(" REQUIRED")), sum(cover))

    def test_without_part_the_first_part_is_printed_and_says_how_to_get_the_next(self):
        parts = self.whole("long")
        first = kb_units.unit_text(self.db, "long")
        self.assertEqual(parts[0], first)
        self.assertEqual("part 1 of %d: this is NOT the whole unit. For the next part run the same command with --part 2."
                         % len(parts), first.split("\n")[1])
        self.assertEqual("part %d of %d: this is the last part." % (len(parts), len(parts)), parts[-1].split("\n")[1])
        for wrong in (0, len(parts) + 1):
            with self.assertRaises(kb_store.Stop) as stop:
                kb_units.unit_text(self.db, "long", wrong)
            self.assertIn("has %d parts; there is no part %d" % (len(parts), wrong), str(stop.exception))

    def test_a_value_longer_than_a_part_is_printed_on_one_line_with_its_line_breaks_written_out(self):
        last = self.whole("long")[-1]
        line = [x for x in last.split("\n") if x.startswith("- row: huge")][0]
        self.assertIn("text: (on one line: a line break is written \\n, a carriage return \\r, a backslash \\\\) "
                      "`line 1\\nline \\\\ 2\\nline \\\\ 3\\n", line)
        self.assertTrue(line.endswith("line \\\\ 450` [kb:e::phys::S.D] REQUIRED"))


class CommandTest(UnitsCase):
    def test_units_lists_them(self):
        code, out, err = call(kb_units.command_units, "--database", self.database)
        self.assertEqual((0, ""), (code, err))
        lines = out.split("\n")
        self.assertTrue(lines[0].startswith("units: 7, in the order to write them; rows a document must cover: "))
        self.assertEqual("1. first (plain; 1 part; 3 to cover) The first unit", lines[2])
        self.assertEqual('3. tab-02-f (thing; 1 part; 3 to cover) Table "F"', lines[4])
        self.assertRegex(lines[7], r"^6\. long \(long; \d+ parts; 2 to cover\) A long unit$")

    def test_unit_prints_one_and_part_chooses(self):
        code, out, err = call(kb_units.command_unit, "tab-02-f", "--database", self.database)
        self.assertEqual((0, ""), (code, err))
        self.assertEqual(kb_units.unit_text(self.db, "tab-02-f"), out)
        code, out, err = call(kb_units.command_unit, "--part", "2", "long", "--database", self.database)
        self.assertEqual(kb_units.unit_text(self.db, "long", 2), out)

    def test_usage_errors_are_one_line_and_exit_2(self):
        for command, argv, said in [
                (kb_units.command_unit, ["nope", "--database", self.database], "there is no unit 'nope'"),
                (kb_units.command_unit, ["tab", "--database", self.database], "did you mean tab-01-d"),
                (kb_units.command_unit, ["long", "--part", "99", "--database", self.database], "there is no part 99"),
                (kb_units.command_unit, ["long", "--part", "two", "--database", self.database], "--part needs a whole number"),
                (kb_units.command_unit, ["--database", self.database], "unit takes one unit identifier"),
                (kb_units.command_unit, ["first"], "say which subject area"),
                (kb_units.command_units, ["extra", "--database", self.database], "units takes no other argument"),
                (kb_units.command_units, ["--database", os.path.join(self.work, "none.sqlite")], "there is no database file")]:
            code, out, err = call(command, *argv)
            self.assertEqual((2, ""), (code, out), argv)
            self.assertIn(said, err, argv)
            self.assertEqual(1, len(err.strip().split("\n")), argv)
        for command in (kb_units.command_units, kb_units.command_unit):
            code, out, err = call(command, "--help")
            self.assertEqual((0, ""), (code, err))
            self.assertIn("--area", out)
            self.assertNotIn("--database", out, "the option for tests is not in the help")

    def test_a_query_that_cannot_run_is_one_line_and_not_a_traceback(self):
        self.write_query("unit-plain-02-broken", "-- name: unit-plain-02-broken\n-- purpose: Broken.\n-- parameters: none\n"
                         "-- kind: unit plain\n-- order: 2\nSELECT a FROM no_such_table\n")
        code, out, err = call(kb_units.command_unit, "first", "--database", self.database)
        self.assertEqual(2, code)
        self.assertIn("the query unit-plain-02-broken could not be run on this database: no such table", err)


class SourceTest(unittest.TestCase):
    """Criterion: no formatting code per kind of unit; what a unit holds is decided by the query files."""

    def setUp(self):
        with open(os.path.join(HERE, "kb_units.py"), encoding="utf-8") as handle:
            self.source = handle.read()
        self.queries = [q for q in kb_queries.all_queries() if q.name.startswith("unit-") or q.name.startswith("units-")]

    def kinds(self):
        """The kinds of unit: from the headers of the unit queries and from what the listing queries select."""
        kinds = {q.kind[len("unit "):] for q in self.queries if q.kind.startswith("unit ")}
        for query in self.queries:
            if query.kind == "units":
                kinds.update(re.findall(r"'([a-z_]+)' AS kind", query.sql))
                kinds.update(re.findall(r"SELECT \d+, '[a-z-]+', '([a-z_]+)', '", query.sql))
        return kinds

    def test_the_module_names_no_kind_of_unit(self):
        kinds = self.kinds()
        self.assertGreaterEqual(len(kinds), 10)
        for expected in ("overview", "logical_table", "physical_table", "joins", "hierarchies", "variables", "security",
                         "reports", "saved_filters", "gaps"):
            self.assertIn(expected, kinds)
        for kind in kinds:
            for word in {kind, kind.replace("_", " "), kind.replace("_", "-")}:
                self.assertIsNone(re.search(r"(?<![A-Za-z_])%s(?![A-Za-z_])" % re.escape(word), self.source, re.IGNORECASE),
                                  "kb_units.py names the kind %s" % kind)

    def test_the_module_names_no_table_or_column_of_the_knowledge_base(self):
        for word in test_kb.KNOWLEDGE_BASE_TABLES + test_kb.COLUMNS_NOT_TO_NAME:
            self.assertIsNone(re.search(r"(?<![A-Za-z_])%s(?![A-Za-z_])" % word, self.source), "kb_units.py names %s" % word)

    def test_the_module_takes_no_decision_on_the_kind_of_a_unit(self):
        tree = ast.parse(self.source, feature_version=(3, 8))
        for node in ast.walk(tree):
            deciding = []
            if isinstance(node, (ast.Compare, ast.Subscript, ast.Dict, ast.BoolOp)):
                deciding = [node]
            elif isinstance(node, (ast.If, ast.IfExp, ast.While)):
                deciding = [node.test]
            for part in deciding:
                inside = [n for n in ast.walk(part) if isinstance(n, ast.Attribute) and n.attr == "kind"]
                self.assertEqual([], inside, "line %d decides on the kind of a unit" % node.lineno)
        # The kind is kept, used to find the queries, and printed (in a message and in the two printouts): nowhere else.
        self.assertEqual(5, len(re.findall(r"\.kind\b", self.source)))

    def test_every_unit_query_has_a_known_kind_and_runs_on_sqlite_3_28(self):
        self.assertGreater(len(self.queries), 30)
        for query in self.queries:
            self.assertTrue(query.kind == "units" or query.kind.startswith("unit "), query.name)
            self.assertEqual(query.name.startswith("units-"), query.kind == "units", query.name)
            if query.kind != "units":
                self.assertTrue(query.name.startswith("unit-" + query.kind[len("unit "):].replace("_", "-") + "-"), query.name)
                self.assertIn(query.parameters, ([], ["subject"]), query.name)
            code = re.sub(r"'(?:[^']|'')*'", "''", query.sql)
            code = re.sub(r'"[^"]*"', '""', code)
            for word in ("MATERIALIZED", "RETURNING", "IIF", "UNIXEPOCH", "JSON", "->>", "HAVING", "FILTER", "NULLS", "RIGHT", "FULL",
                         "STRICT", "GENERATED", "EXCLUDE", "GROUPS"):
                self.assertIsNone(re.search(r"(?<![A-Za-z_])%s(?![A-Za-z_])" % re.escape(word), code, re.IGNORECASE),
                                  "%s uses %s" % (query.name, word))
            self.assertLessEqual(code.upper().count("WITH RECURSIVE"), 1, query.name)
            # No query looks for variable names inside a text: the extractor wrote them as rows.
            self.assertNotIn("VALUEOF", "\n".join(line for line in query.sql.split("\n") if not line.startswith("--")).upper(), query.name)
            # What an area database does not hold is not read.
            for table in ONLY_IN_A_JAR_SLICE:
                self.assertIsNone(re.search(r"(?:FROM|JOIN)\s+\"?%s\b" % table, code, re.IGNORECASE), "%s reads %s" % (query.name, table))
            for key in MANIFEST_KEYS_ONLY_IN_A_JAR_SLICE:
                self.assertNotIn("key = '%s'" % key, query.sql, query.name)


def open_copy(work, estate, csv_folder, area):
    """The area database as the commands open it, on a copy of the Knowledge Base (nothing is written beside the original)."""
    knowledge = os.path.join(work, estate, "knowledge")
    if not os.path.isdir(knowledge):
        shutil.copytree(csv_folder, os.path.join(knowledge, "full", "csv"))
    with contextlib.redirect_stdout(io.StringIO()):
        return kb_areas.open_area(kb_store.Paths(knowledge), area)


def unit_digests(work, estate, csv_folder):
    """One row per unit of every subject area of an estate: what the unit is, and the digest of its whole printout."""
    with open(os.path.join(csv_folder, "presentation_subject_areas.csv"), encoding="utf-8", newline="") as handle:
        names = sorted(row["name"] for row in csv.DictReader(handle))
    rows = []
    for name in names:
        db = open_copy(work, estate, csv_folder, name)
        try:
            for unit in kb_units.units(db):
                text = "".join(kb_units.unit_text(db, unit.id, n) for n in range(1, unit.parts + 1))
                rows.append([name, unit.id, unit.kind, unit.title, str(unit.required), str(unit.parts),
                             hashlib.sha256(text.encode("utf-8")).hexdigest()])
        finally:
            db.close()
    return rows


class FixtureTest(unittest.TestCase):
    """The units of the hand-made catalog estate against the digests kept with the tests: needs no jar.

    After a change that is meant to alter a unit: python tools/test_kb_units.py --write-fixture, and read the difference."""

    def test_the_units_of_the_catalog_estate_are_the_ones_kept_with_the_tests(self):
        work = tempfile.mkdtemp(prefix="kbunits-fixture-")
        self.addCleanup(shutil.rmtree, work, True)
        with open(FIXTURE, encoding="utf-8", newline="") as handle:
            kept = list(csv.reader(handle))
        self.assertEqual(FIXTURE_COLUMNS, kept[0])
        mine = unit_digests(work, CATALOG_ESTATE, os.path.join(FIXTURES, "knowledge", "full", "csv"))
        self.assertGreater(len(mine), 5)
        self.assertEqual([row[:-1] for row in kept[1:]], [row[:-1] for row in mine], "the list of units changed")
        self.assertEqual([row[1] for row in kept[1:] if row not in mine], [], "the printout of these units changed")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--write-fixture"]:
        # python tools/test_kb_units.py --write-fixture
        scratch = tempfile.mkdtemp(prefix="kbunits-fixture-")
        try:
            with open(FIXTURE, "w", encoding="utf-8", newline="") as out:
                writer = csv.writer(out, lineterminator="\n")
                writer.writerow(FIXTURE_COLUMNS)
                writer.writerows(unit_digests(scratch, CATALOG_ESTATE, os.path.join(FIXTURES, "knowledge", "full", "csv")))
        finally:
            shutil.rmtree(scratch, True)
        print("wrote " + FIXTURE)
    else:
        unittest.main()
