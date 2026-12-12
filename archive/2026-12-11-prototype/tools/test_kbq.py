"""Tests of tools/kbq.py. Standard library only: python -m unittest discover -s tools -p "test_*.py"

Each test builds a very small Knowledge Base in a temporary folder, so nothing here needs the jar.
"""

import csv
import io
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kbq  # noqa: E402


TABLES = {
    "schema_tables": [["table", "description", "row_meaning"],
                      ["physical_tables", "The database tables.", "One table."]],
    "schema": [["table", "column", "meaning", "references_table", "references_column", "note"],
               ["physical_tables", "row_id", "Row identifier.", "", "", ""],
               ["physical_tables", "name", "The table's name.", "", "", ""],
               ["physical_tables", "source_table_id", "For an alias, the table it stands for.", "physical_tables", "row_id", "One hop."],
               ["physical_columns", "table_id", "The table.", "physical_tables", "row_id", ""],
               ["lts_column_map", "logical_column_id", "The logical column.", "logical_columns", "row_id", ""],
               ["lts_column_map", "physical_column_id", "The first column read.", "physical_columns", "row_id", ""]],
    "physical_tables": [["row_id", "name", "source_table_id"],
                        ["e::phys::S.SALES", "SALES", ""],
                        ["e::phys::S.A1", "Sales Alias", "e::phys::S.SALES"],
                        ["e::phys::S.A2", "Alias of the alias", "e::phys::S.A1"],
                        ["e::phys::S.OTHER", "OTHER", ""]],
    "physical_columns": [["row_id", "table_id", "name"],
                         ["e::phys::S.SALES.AMT", "e::phys::S.SALES", "AMT"],
                         ["e::phys::S.A2.QTY", "e::phys::S.A2", "QTY"],
                         ["e::phys::S.OTHER.X", "e::phys::S.OTHER", "X"]],
    "lts_column_map": [["row_id", "logical_column_id", "physical_column_id", "physical_expr_refs", "physical_expr_text"],
                       ["e::bmm::M.F.src#map0", "e::bmm::M.F.Amount", "e::phys::S.SALES.AMT", "e::phys::S.SALES.AMT", "SALES.AMT"],
                       ["e::bmm::M.F.src#map1", "e::bmm::M.F.Ratio", "e::phys::S.OTHER.X", "e::phys::S.OTHER.X\ne::phys::S.A2.QTY", "OTHER.X / SALES.QTY"],
                       ["e::bmm::M.F.src#map2", "", "e::phys::S.OTHER.X", "e::phys::S.OTHER.X", "OTHER.X"]],
    "logical_columns": [["row_id", "name", "derived_expr_refs"],
                        ["e::bmm::M.F.Amount", "Amount", ""],
                        ["e::bmm::M.F.Ratio", "Ratio", ""],
                        ["e::bmm::M.F.Double", "Double", "e::bmm::M.F.Amount"],
                        ["e::bmm::M.F.Fourfold", "Fourfold", "e::bmm::M.F.Double"]],
    "unparsed": [["rpd_id", "kind", "detail"], ["e", "unread_attribute", "Sales@x"]],
}


def write_kb(folder, tables=TABLES, listed=None):
    names = listed if listed is not None else list(tables)
    rows = {"manifest": [["key", "value"], ["rpd_ids", "e"], ["tables", " ".join(names)]]}
    rows.update(tables)
    for name, content in rows.items():
        with open(os.path.join(folder, name + ".csv"), "w", encoding="utf-8", newline="") as handle:
            csv.writer(handle, quoting=csv.QUOTE_ALL, lineterminator="\n").writerows(content)


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    code = kbq.main(list(argv), out, err)
    return code, out.getvalue(), err.getvalue()


class KbqTest(unittest.TestCase):

    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="kbq-test-")
        write_kb(self.folder)
        self.kb = kbq.KB(self.folder)

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    def test_the_tables_come_from_the_manifest_and_not_from_the_directory(self):
        with open(os.path.join(self.folder, "stray.csv"), "w", encoding="utf-8") as handle:
            handle.write('"a"\n"1"\n')
        names = [t["table"] for t in kbq.KB(self.folder).tables()]
        self.assertNotIn("stray", names)
        self.assertEqual("manifest", names[0])
        info = [t for t in self.kb.tables() if t["table"] == "physical_tables"][0]
        self.assertEqual((4, True, "The database tables."), (info["rows"], info["has_row_id"], info["description"]))
        self.assertFalse([t for t in self.kb.tables() if t["table"] == "unparsed"][0]["has_row_id"])

    def test_describe_gives_meaning_and_the_table_a_column_points_at(self):
        columns = dict((c["column"], c) for c in self.kb.describe("physical_tables"))
        self.assertEqual("physical_tables", columns["source_table_id"]["references_table"])
        self.assertEqual("One hop.", columns["source_table_id"]["note"])
        self.assertEqual("", columns["name"]["references_table"])
        # a table the schema says nothing about still lists its columns
        self.assertEqual(["row_id", "name", "derived_expr_refs"], [c["column"] for c in self.kb.describe("logical_columns")])

    def test_find_searches_names_and_formulas_and_not_identifiers(self):
        found = self.kb.find("sales")
        self.assertEqual(["e::phys::S.SALES", "e::phys::S.A1"], [h[0]["row_id"] for h in found["physical_tables"]])
        self.assertEqual([True, False], [h[2] for h in found["physical_tables"]], "the whole value first")
        self.assertNotIn("physical_columns", found, "the table's name is in its columns' identifiers; they are not found for that")
        self.assertEqual(["e::bmm::M.F.src#map0", "e::bmm::M.F.src#map1"], [h[0]["row_id"] for h in found["lts_column_map"]], "a formula that names it is found")
        self.assertEqual("physical_expr_text", found["lts_column_map"][0][1])
        self.assertEqual(1, len(found["unparsed"]), "a table without Row identifiers is searched too")
        self.assertEqual({}, self.kb.find("no such thing"))
        self.assertEqual(["physical_tables"], list(self.kb.find("sales", table="physical_tables")))

    def test_row_and_what_points_at_it(self):
        row = self.kb.row("e::phys::S.SALES")
        self.assertEqual(("physical_tables", "SALES"), (row[0]["_table"], row[0]["name"]))
        groups = dict(((t, c), [r["row_id"] for r in rows]) for t, c, rows in self.kb.pointing_at("e::phys::S.SALES"))
        self.assertEqual({("physical_tables", "source_table_id"): ["e::phys::S.A1"],
                          ("physical_columns", "table_id"): ["e::phys::S.SALES.AMT"]}, groups)
        listed = self.kb.pointing_at("e::phys::S.A2.QTY")
        self.assertEqual([("lts_column_map", "physical_expr_refs", ["e::bmm::M.F.src#map1"])],
                         [(t, c, [r["row_id"] for r in rows]) for t, c, rows in listed],
                         "a cell that lists several identifiers counts for each of them")
        self.assertEqual([], self.kb.row("e::phys::S.SAL"), "part of an identifier is not the identifier")

    def test_select_filters_exactly_or_by_part_of_a_value(self):
        self.assertEqual(2, len(self.kb.select("physical_tables", where={"source_table_id": ""})), "an empty value can be asked for")
        self.assertEqual(["e::phys::S.A1", "e::phys::S.A2"],
                         [r["row_id"] for r in self.kb.select("physical_tables", contains={"name": "ALIAS"})])
        self.assertEqual(["e::phys::S.A2"], [r["row_id"] for r in self.kb.select(
            "physical_tables", where=[("source_table_id", "e::phys::S.A1")], contains=[("name", "alias")])])
        with self.assertRaises(kbq.KbError) as wrong:
            self.kb.select("physical_tables", where={"nope": "1"})
        self.assertIn("Its columns: row_id, name, source_table_id", str(wrong.exception))
        with self.assertRaises(kbq.KbError) as missing:
            self.kb.select("nope")
        self.assertIn("physical_tables", str(missing.exception))

    def test_follow_takes_one_step_along_a_link_the_caller_names(self):
        step = self.kb.follow(["e::phys::S.SALES"], "physical_columns", "table_id")
        self.assertEqual(["e::phys::S.SALES.AMT"], step["values"])
        self.assertEqual((1, 0, 0), (step["rows_matched"], step["rows_with_empty_out"], step["values_without_a_row"]))
        aliases = self.kb.follow(["e::phys::S.SALES"], "physical_tables", "source_table_id", repeat=True)
        self.assertEqual(["e::phys::S.SALES", "e::phys::S.A1", "e::phys::S.A2"], aliases["values"],
                         "repeated: the alias of the alias is found, and the start stays")
        once = self.kb.follow(["e::phys::S.SALES"], "physical_tables", "source_table_id", keep=True)
        self.assertEqual(["e::phys::S.SALES", "e::phys::S.A1"], once["values"], "kept: one step, and the start stays")
        mapped = self.kb.follow(["e::phys::S.A2.QTY", "e::phys::S.SALES.AMT"], "lts_column_map", "physical_expr_refs", "logical_column_id")
        self.assertEqual(["e::bmm::M.F.Amount", "e::bmm::M.F.Ratio"], mapped["values"],
                         "a column that is only the second of a mapping is found through the list cell")
        empty = self.kb.follow(["e::phys::S.OTHER.X"], "lts_column_map", "physical_column_id", "logical_column_id")
        self.assertEqual((["e::bmm::M.F.Ratio"], 2, 1), (empty["values"], empty["rows_matched"], empty["rows_with_empty_out"]),
                         "a row whose out column is empty is counted, not dropped silently")
        nowhere = self.kb.follow(["e::phys::S.OTHER", "e::phys::S.NOT_THERE"], "physical_columns", "table_id")
        self.assertEqual(1, nowhere["values_without_a_row"], "a value that matched no row is counted")
        back = self.kb.follow(["e::bmm::M.F.Fourfold"], "logical_columns", "row_id", "derived_expr_refs", repeat=True)
        self.assertEqual(["e::bmm::M.F.Fourfold", "e::bmm::M.F.Double", "e::bmm::M.F.Amount"], back["values"],
                         "the same step the other way round: what a column is calculated from, to any depth")

    def test_citations_are_written_and_read_back(self):
        self.assertEqual("[kb:a::b.c]", kbq.cite("a::b.c"))
        self.assertEqual("[kb:a\\]b\\\\c]", kbq.cite("a]b\\c"))
        for given in ("a::b.c", "kb:a::b.c", "[kb:a::b.c]"):
            self.assertEqual("a::b.c", kbq.bare(given))
        self.assertEqual("a]b\\c", kbq.bare(kbq.cite("a]b\\c")))

    def test_the_command_prints_counts_and_citations(self):
        code, out, _ = run(self.folder, "tables")
        self.assertEqual(0, code)
        self.assertIn("physical_tables: 4 rows\n   The database tables. One row: One table.", out)
        self.assertIn("unparsed: 1 row, no Row identifier", out)
        code, out, _ = run(self.folder, "row", "[kb:e::phys::S.A1]")
        self.assertIn("row [kb:e::phys::S.A1] of table physical_tables\n   name: Sales Alias\n   source_table_id: [kb:e::phys::S.SALES]", out)
        self.assertIn("it points at:\n   source_table_id -> physical_tables [kb:e::phys::S.SALES]", out)
        self.assertIn("rows that point at it: 1, in 1 table column\n  physical_tables.source_table_id: 1 row  (For an alias, the table it stands for.)", out)
        code, out, _ = run(self.folder, "select", "physical_tables", "--count-by", "source_table_id", "--limit", "1")
        self.assertIn("rows: 4 of 4\nvalues of source_table_id: 3 different, the 1 most frequent shown (--limit 3 shows all)", out)
        self.assertIn("  2  (empty)", out)
        code, out, _ = run(self.folder, "select", "unparsed")
        self.assertIn("1. row 1 of unparsed (no Row identifier)", out)
        code, out, _ = run(self.folder, "find", "nothing like it")
        self.assertEqual(0, code)
        self.assertIn("is not proof that it does not exist", out)

    def test_the_follow_command_chains_steps_and_says_what_each_found(self):
        code, out, err = run(self.folder, "follow", "--from-table", "physical_tables", "--where", "name=SALES",
                             "--via", "physical_tables.source_table_id*", "--via", "physical_columns.table_id",
                             "--via", "lts_column_map.physical_expr_refs:logical_column_id",
                             "--via", "logical_columns.derived_expr_refs*")
        self.assertEqual(0, code, err)
        self.assertIn("start: 1 value (1 row of physical_tables)", out)
        self.assertIn("1. physical_tables.source_table_id -> row_id repeated until nothing new, start values kept: 2 rows matched, 3 values out", out)
        self.assertIn("2. physical_columns.table_id -> row_id: 2 rows matched, 2 values out (1 of the 3 values going in matched no row)", out)
        self.assertIn("result: 4 values\n  rows of logical_columns: 4\n     [kb:e::bmm::M.F.Amount]", out)
        code, out, _ = run(self.folder, "follow", "--from", "kb:e::phys::S.SALES", "--via", "physical_columns.table_id:name")
        self.assertIn("values that are not the Row identifier of any row: 1\n     AMT", out)

    def test_wrong_usage_ends_with_2_and_says_what_there_is(self):
        for argv in (["tables"], [self.folder], [self.folder, "select", "nope"], [self.folder, "select", "physical_tables", "--where", "novalue"],
                     [self.folder, "select", "physical_tables", "--limit", "0"], [self.folder, "follow", "--from", "x"],
                     [self.folder, "follow", "--from", "x", "--via", "nodot"], [self.folder, "follow", "--from", "x", "--via", "physical_tables.nope"],
                     [os.path.join(self.folder, "missing"), "tables"], [self.folder, "describe"]):
            code, out, err = run(*argv)
            self.assertEqual(2, code, argv)
            self.assertTrue(err.startswith("error: "), argv)
        before = sorted(os.listdir(self.folder))
        run(self.folder, "find", "sales")
        self.assertEqual(before, sorted(os.listdir(self.folder)), "it writes nothing into the Knowledge Base")

    def test_a_listed_table_whose_file_is_missing_is_an_error_when_it_is_asked_for(self):
        os.remove(os.path.join(self.folder, "unparsed.csv"))
        with self.assertRaises(kbq.KbError) as problem:
            kbq.KB(self.folder).table("unparsed")
        self.assertIn("is missing", str(problem.exception))

    def test_a_folder_without_a_schema_still_works(self):
        bare_folder = tempfile.mkdtemp(prefix="kbq-test-")
        try:
            write_kb(bare_folder, {"things": [["row_id", "name", "owner_id"], ["e::x::1", "One", "e::x::2"], ["e::x::2", "Two", ""]]})
            kb = kbq.KB(bare_folder)
            self.assertFalse(kb.has_schema())
            self.assertTrue(kb.is_identifier_column("things", "owner_id"), "named like an identifier")
            self.assertEqual(["e::x::1"], [r["row_id"] for r in kb.pointing_at("e::x::2")[0][2]])
            self.assertIn("does not say what its tables hold", run(bare_folder, "tables")[1])
        finally:
            shutil.rmtree(bare_folder, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
