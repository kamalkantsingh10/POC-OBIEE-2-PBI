"""Tests of tools/kb.py. Run: python -m unittest discover -s tools -p "test_*.py"

A small Knowledge Base is written by hand into a temporary folder, in the shape the jar writes, so the
tests need no jar and no sample estate. One test uses samples/sampleapp when it is there.
"""
import ast
import contextlib
import csv
import io
import os
import shutil
import sqlite3
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kb  # noqa: E402
import kb_citations  # noqa: E402
import kb_store  # noqa: E402

ODD = "e::phys::S.ODD]NAME\\X"   # a row identifier with a ] and a backslash in it

TABLES = {
    "physical_tables": (["row_id", "name", "source_table_id", "note_text"], [
        ["e::phys::S.F", "F", "", "line one\nline two"],
        ["e::phys::S.F_ALIAS", "F_ALIAS", "e::phys::S.F", ""],
        ["e::phys::S.D", "D", "", "x" * 400],
        [ODD, "ODD]NAME\\X", "", ""],
    ]),
    "physical_columns": (["row_id", "table_id", "name"], [
        ["e::phys::S.F.AMOUNT", "e::phys::S.F", "AMOUNT"],
        ["e::phys::S.F.UNITS", "e::phys::S.F", "UNITS"],
        ["e::phys::S.F_ALIAS.AMOUNT", "e::phys::S.F_ALIAS", "AMOUNT"],
        ["e::phys::S.D.ID", "e::phys::S.D", "ID"],
    ]),
    "logical_columns": (["row_id", "name", "derived_expr_refs"], [
        ["e::bmm::M.T.Amount", "Amount", ""],
        ["e::bmm::M.T.Units", "Units", ""],
        ["e::bmm::M.T.Price", "Price", "e::bmm::M.T.Amount\ne::bmm::M.T.Units"],
        ["e::bmm::M.T.Price x2", "Price x2", "e::bmm::M.T.Price\n\ne::var::V"],
        ["e::bmm::M.T.Other", "Other", ""],
    ]),
    "lts_column_map": (["row_id", "logical_column_id", "physical_column_id", "physical_expr_refs"], [
        ["e::bmm::M.T.src#map0", "e::bmm::M.T.Amount", "e::phys::S.F.AMOUNT", "e::phys::S.F.AMOUNT"],
        ["e::bmm::M.T.src#map1", "e::bmm::M.T.Units", "e::phys::S.D.ID", "e::phys::S.D.ID\ne::phys::S.F.UNITS"],
        ["e::bmm::M.T.src#map2", "e::bmm::M.T.Other", "e::phys::S.D.ID", "e::phys::S.D.ID"],
    ]),
    "physical_keys": (["row_id", "table_id", "columns"], [
        ["e::phys::S.F.KEY", "e::phys::S.F", "e::phys::S.F.AMOUNT\ne::phys::S.F.UNITS"],
    ]),
    "variables": (["row_id", "name"], [["e::var::V", "V"]]),
    "errors": (["rpd_id", "kind", "detail"], []),
    "schema_watch_outs": (["watch_out_id", "applies_to_table", "watch_out"], [
        ["W01", "*", "An empty link did not resolve."],
        ["W02", "physical_tables", "A table can be an alias."],
    ]),
}
KEYS = {"errors": "", "schema_watch_outs": "watch_out_id", "schema_tables": "table", "schema": "", "manifest": "key"}
LINKS = {
    ("physical_tables", "source_table_id"): ("physical_tables", "false"),
    ("physical_columns", "table_id"): ("physical_tables", "false"),
    ("logical_columns", "derived_expr_refs"): ("", "true"),
    ("lts_column_map", "logical_column_id"): ("logical_columns", "false"),
    ("lts_column_map", "physical_column_id"): ("physical_columns", "false"),
    ("lts_column_map", "physical_expr_refs"): ("", "true"),
    ("physical_keys", "table_id"): ("physical_tables", "false"),
    ("physical_keys", "columns"): ("physical_columns", "true"),
}
SCHEMA_TABLES_HEADER = ["table", "description", "row_meaning", "key_column", "layer"]
SCHEMA_HEADER = ["table", "position", "column", "meaning", "is_key", "references_table", "references_column", "holds_list", "note"]


def write_csv(folder, name, header, rows):
    with open(os.path.join(folder, name + ".csv"), "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, quoting=csv.QUOTE_ALL, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def write_kb(knowledge):
    folder = os.path.join(knowledge, "full", "csv")
    os.makedirs(folder)
    tables = dict(TABLES)
    tables["schema_tables"] = (SCHEMA_TABLES_HEADER, [])
    tables["schema"] = (SCHEMA_HEADER, [])
    tables["manifest"] = (["key", "value"], [])
    names = sorted(n for n in tables if n != "manifest")
    schema_tables, schema = [], []
    for name in names + ["manifest"]:
        header = tables[name][0]
        schema_tables.append([name, "What %s holds, in a sentence." % name, "One row of %s." % name,
                              KEYS.get(name, "row_id"), "run"])
        for position, column in enumerate(header, start=1):
            target, is_list = LINKS.get((name, column), ("", "false"))
            schema.append([name, str(position), column, "The meaning of %s." % column,
                           "true" if column == KEYS.get(name, "row_id") else "false",
                           target, "row_id" if target else "", is_list, "A note | with a bar." if is_list == "true" else ""])
    tables["schema_tables"] = (SCHEMA_TABLES_HEADER, schema_tables)
    tables["schema"] = (SCHEMA_HEADER, schema)
    tables["manifest"] = (["key", "value"], [["extractor_version", "test"], ["rpd_ids", "e"], ["tables", " ".join(names)]])
    for name, (header, rows) in tables.items():
        write_csv(folder, name, header, rows)
    return folder


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = kb.main(list(argv))
    return code, out.getvalue(), err.getvalue()


class KbCase(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="kbtest-")
        self.addCleanup(shutil.rmtree, self.work, True)
        self.knowledge = os.path.join(self.work, "knowledge")
        self.csv = write_kb(self.knowledge)
        self.database = os.path.join(self.knowledge, "full", "kb.sqlite")

    def kb(self, *argv):
        return run(*(list(argv) + ["--knowledge", self.knowledge]))

    def sql(self, statement, *more):
        return self.kb("sql", statement, *more)

    def query(self, statement):
        db = sqlite3.connect(self.database)
        try:
            return db.execute(statement).fetchall()
        finally:
            db.close()


class LoadTest(KbCase):
    def test_load_puts_every_listed_table_in_the_database_as_text(self):
        before = sorted(os.listdir(self.csv))
        code, out, err = self.kb("load")
        self.assertEqual((0, ""), (code, err))
        self.assertIn("tables:   11, with", out)
        self.assertIn("kb.sqlite", out)
        self.assertIn("size:", out)
        self.assertEqual(before, sorted(os.listdir(self.csv)), "nothing is written into the csv folder")
        self.assertEqual(sorted(os.listdir(os.path.join(self.knowledge, "full"))), ["csv", "kb.sqlite"])
        for name, (header, rows) in TABLES.items():
            self.assertEqual(len(rows), self.query('SELECT count(*) FROM "%s"' % name)[0][0], name)
            self.assertEqual(header, [r[1] for r in self.query('PRAGMA table_info("%s")' % name)], name)
            self.assertEqual({"TEXT"}, {r[2] for r in self.query('PRAGMA table_info("%s")' % name)}, name)
        self.assertEqual([("line one\nline two",)], self.query("SELECT note_text FROM physical_tables WHERE name = 'F'"))
        self.assertEqual(3, self.query("SELECT count(*) FROM manifest")[0][0], "the manifest is loaded too")

    def test_a_table_the_manifest_does_not_list_is_not_loaded(self):
        write_csv(self.csv, "stray", ["a"], [["1"]])
        self.assertEqual(0, self.kb("load")[0])
        self.assertEqual([], self.query("SELECT name FROM sqlite_master WHERE name = 'stray'"))

    def test_each_list_column_becomes_a_table_with_one_entry_to_a_row(self):
        self.kb("load")
        self.assertEqual(
            [("e::bmm::M.T.Price", "1", "e::bmm::M.T.Amount", "logical_columns"),
             ("e::bmm::M.T.Price", "2", "e::bmm::M.T.Units", "logical_columns"),
             ("e::bmm::M.T.Price x2", "1", "e::bmm::M.T.Price", "logical_columns"),
             ("e::bmm::M.T.Price x2", "2", "", ""),
             ("e::bmm::M.T.Price x2", "3", "e::var::V", "variables")],
            self.query("SELECT row_id, position, value, value_table FROM logical_columns__derived_expr_refs ORDER BY 1, 2"))
        self.assertEqual(4, self.query("SELECT count(*) FROM lts_column_map__physical_expr_refs")[0][0])
        self.assertEqual(2, self.query("SELECT count(*) FROM physical_keys__columns")[0][0])
        lists = self.query("SELECT [table] FROM kb_tables WHERE kind LIKE 'added by load: the list%' ORDER BY 1")
        self.assertEqual([("logical_columns__derived_expr_refs",), ("lts_column_map__physical_expr_refs",),
                          ("physical_keys__columns",)], lists)
        self.assertEqual([(5,)], self.query("SELECT rows FROM kb_tables WHERE [table] = 'logical_columns'"))

    def test_the_question_that_needs_the_lists_is_answered_only_through_them(self):
        # What is mapped from table F: by the first column only, and by the whole list.
        self.kb("load")
        first = self.query("SELECT count(*) FROM lts_column_map m JOIN physical_columns c ON c.row_id = m.physical_column_id "
                           "WHERE c.table_id = 'e::phys::S.F'")[0][0]
        whole = self.query("SELECT count(DISTINCT r.row_id) FROM lts_column_map__physical_expr_refs r "
                           "JOIN physical_columns c ON c.row_id = r.value WHERE c.table_id = 'e::phys::S.F'")[0][0]
        self.assertEqual((1, 2), (first, whole))

    def test_schema_md_is_written_for_people(self):
        self.kb("load")
        with open(os.path.join(self.knowledge, "schema.md"), encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("### physical_tables", text)
        self.assertNotIn("Rows", text, "the page is the same for every estate")
        self.assertIn("- **Watch out (W02):** A table can be an alias.", text)
        self.assertIn("| W01 | all tables | An empty link did not resolve. |", text)
        self.assertIn("| `source_table_id` | The meaning of source_table_id. | [`physical_tables`](#physical_tables) |", text)
        self.assertIn("**list** of [`physical_columns`](#physical_columns)", text)
        self.assertIn("**list**, rows of different tables", text)
        self.assertIn("- `columns`: A note \\| with a bar.", text)
        self.assertIn("- **Pointed at by:** `lts_column_map.physical_column_id`, `physical_keys.columns`", text)
        # The diagrams: one of the groups, one per group, an arrow per link with the column as its label.
        self.assertEqual(text.count("```mermaid"), 2)
        self.assertIn('    physical_columns -->|"table_id"| physical_tables', text)
        self.assertIn('    physical_keys -->|"table_id"| physical_tables', text)
        self.assertIn('    physical_keys -->|"columns (list)"| physical_columns', text)
        self.assertIn("## Lists that are not drawn", text)
        self.assertIn("`logical_columns.derived_expr_refs`", text)

    def test_schema_md_keeps_text_that_markdown_would_swallow(self):
        path = os.path.join(self.csv, "schema_watch_outs.csv")
        header, rows = kb_store.read_csv(path)
        write_csv(self.csv, "schema_watch_outs", header, rows + [["W03", "*", "The form is <estate>::<layer> and a*b."]])
        self.kb("load")
        with open(os.path.join(self.knowledge, "schema.md"), encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn("The form is &lt;estate&gt;::&lt;layer&gt; and a\\*b.", text)

    def test_a_command_loads_first_when_the_database_is_missing_or_stale(self):
        code, out, _ = self.sql("SELECT count(*) FROM physical_tables")
        self.assertEqual(0, code)
        self.assertIn("note: the database is missing; loaded it again", out)
        self.assertIn("1. 4", out)
        code, out, _ = self.sql("SELECT count(*) FROM physical_tables")
        self.assertNotIn("loaded it again", out, "a database that matches is not loaded again")
        header, rows = TABLES["physical_tables"]
        write_csv(self.csv, "physical_tables", header, rows + [["e::phys::S.NEW", "NEW", "", ""]])
        code, out, _ = self.sql("SELECT count(*) FROM physical_tables")
        self.assertIn("note: the database does not match the CSV files; loaded it again", out)
        self.assertIn("1. 5", out)
        # A changed manifest is noticed as well, even when no file changed its size.
        path = os.path.join(self.csv, "manifest.csv")
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(text.replace('"test"', '"TEST"'))
        self.assertIn("loaded it again", self.sql("SELECT 1")[1])

    def test_a_load_that_fails_leaves_the_old_database_whole(self):
        self.kb("load")
        with open(self.database, "rb") as handle:
            before = handle.read()
        with open(os.path.join(self.csv, "variables.csv"), "a", encoding="utf-8") as handle:
            handle.write('"one cell too","many","here"\n')
        code, out, err = self.kb("load")
        self.assertEqual(2, code)
        self.assertIn("variables.csv: row 3 has 3 cells and the header has 2", err)
        self.assertNotIn("Traceback", err)
        with open(self.database, "rb") as handle:
            self.assertEqual(before, handle.read())
        self.assertEqual(["csv", "kb.sqlite"], sorted(os.listdir(os.path.join(self.knowledge, "full"))))
        # And no command answers from the database that no longer matches.
        code, out, err = self.sql("SELECT count(*) FROM physical_tables")
        self.assertEqual((2, ""), (code, out))

    def test_no_knowledge_base_is_one_line_and_exit_2(self):
        code, out, err = run("sql", "SELECT 1", "--knowledge", os.path.join(self.work, "nowhere"))
        self.assertEqual(2, code)
        self.assertIn("no Knowledge Base at", err)
        self.assertEqual(1, len(err.strip().split("\n")))
        os.remove(os.path.join(self.csv, "variables.csv"))
        code, out, err = self.kb("load")
        self.assertEqual(2, code)
        self.assertIn("the manifest lists the table variables", err)

    def test_an_older_knowledge_base_without_list_markers_is_refused_with_the_reason(self):
        path = os.path.join(self.csv, "schema.csv")
        header, rows = kb_store.read_csv(path)
        at = header.index("holds_list")
        write_csv(self.csv, "schema", header[:at] + header[at + 1:], [r[:at] + r[at + 1:] for r in rows])
        code, out, err = self.kb("load")
        self.assertEqual(2, code)
        self.assertIn("written by an older jar", err)


class SqlTest(KbCase):
    def test_it_prints_the_query_the_count_and_the_rows_up_to_the_limit(self):
        code, out, err = self.sql("SELECT  row_id,\n name FROM physical_columns ORDER BY row_id", "--limit", "2")
        self.assertEqual((0, ""), (code, err))
        lines = out.split("\n")
        self.assertTrue(lines[0].startswith("note: the database is missing"))
        self.assertEqual("query: SELECT row_id, name FROM physical_columns ORDER BY row_id", lines[1])
        self.assertEqual("rows:  4 (showing 2; 2 more: use --limit 4, or narrow the query)", lines[2])
        self.assertEqual(["1.", "   row_id: [kb:e::phys::S.D.ID]", "   name: ID", "2.",
                          "   row_id: [kb:e::phys::S.F.AMOUNT]", "   name: AMOUNT", ""], lines[3:])

    def test_the_limit_is_ten_unless_given_and_the_count_is_of_all_rows(self):
        self.kb("load")
        code, out, _ = self.sql("WITH RECURSIVE n(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM n WHERE i < 25) SELECT i FROM n")
        self.assertIn("rows:  25 (showing 10; 15 more", out)
        self.assertIn("\n10. 10\n", out)
        self.assertNotIn("11. 11", out)
        self.assertIn("rows:  25\n", self.sql("WITH RECURSIVE n(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM n WHERE i < 25) SELECT i FROM n", "--limit", "25")[1])

    def test_values_row_identifiers_long_text_line_breaks_and_empty(self):
        self.kb("load")
        out = self.sql("SELECT row_id, name, source_table_id, note_text FROM physical_tables ORDER BY name")[1]
        self.assertIn("   row_id: [kb:e::phys::S.D]\n", out)
        self.assertIn("   source_table_id: [kb:e::phys::S.F]\n", out, "a link is a citation too")
        self.assertIn("   source_table_id: (empty)\n", out)
        self.assertIn("   note_text: line one\\nline two\n", out)
        self.assertIn("x" * 300 + " ... (400 characters in all; --full shows them)", out)
        self.assertIn("   row_id: [kb:e::phys::S.ODD\\]NAME\\\\X]\n", out, "a ] and a backslash are escaped in a citation")
        self.assertIn("   name: ODD]NAME\\X\n", out, "and left alone in a value that is not an identifier")
        full = self.sql("SELECT note_text FROM physical_tables WHERE name = 'D'", "--full")[1]
        self.assertIn("1. " + "x" * 400 + "\n", full)
        self.assertIn("1. (null)", self.sql("SELECT NULL")[1])

    def test_only_one_select_is_accepted_and_nothing_is_changed(self):
        self.kb("load")
        with open(self.database, "rb") as handle:
            before = handle.read()
        for statement in ["INSERT INTO manifest VALUES ('a', 'b')", "DROP TABLE physical_tables", "DELETE FROM manifest",
                          "UPDATE manifest SET value = 'x'", "ATTACH 'other.db' AS other", "PRAGMA table_info(manifest)",
                          "SELECT 1; SELECT 2", "SELECT 1; DROP TABLE manifest", "CREATE TABLE x (a)", "VACUUM",
                          "WITH a AS (SELECT 1) INSERT INTO manifest SELECT 'a', 'b'", "EXPLAIN SELECT 1",
                          "SELECT load_extension('x')", "/* note */ DELETE FROM manifest", "-- note\nDROP TABLE manifest"]:
            code, out, err = self.sql(statement)
            self.assertEqual(2, code, statement)
            self.assertIn("refused", err, statement)
            self.assertEqual("", out, statement)
            self.assertNotIn("Traceback", err)
        with open(self.database, "rb") as handle:
            self.assertEqual(before, handle.read())
        self.assertFalse(os.path.exists(os.path.join(self.work, "other.db")))
        for statement in ["select 1", "  SELECT 1 ;", "/* why */ SELECT 1", "-- why\nSELECT 1", "WITH a AS (SELECT 1 AS x) SELECT x FROM a",
                          "SELECT ';' AS semicolon_in_text"]:
            self.assertEqual(0, self.sql(statement)[0], statement)

    def test_an_unknown_table_or_column_gives_the_message_and_what_to_run(self):
        self.kb("load")
        code, out, err = self.sql("SELECT * FROM no_such")
        self.assertEqual(2, code)
        self.assertIn("error: no such table: no_such", err)
        self.assertIn("SELECT [table], rows FROM kb_tables", err)
        code, out, err = self.sql("SELECT no_such_column FROM physical_tables")
        self.assertEqual(2, code)
        self.assertIn("no such column: no_such_column", err)
        self.assertIn("FROM schema WHERE [table] = '<table>'", err)
        code, out, err = self.sql("SELECT table FROM schema")
        self.assertEqual(2, code)
        self.assertIn("[table] and [column]", err)
        self.assertNotIn("Traceback", err)

    def test_no_rows_is_exit_0_and_says_it_proves_nothing(self):
        self.kb("load")
        code, out, err = self.sql("SELECT name FROM physical_tables WHERE name = 'f'")
        self.assertEqual((0, ""), (code, err))
        self.assertIn("rows:  0\n", out)
        self.assertIn("not proof that the thing does not exist", out)
        self.assertNotIn("holds a citation", out)
        out = self.sql("SELECT name FROM physical_tables WHERE row_id = '[kb:e::phys::S.F]'")[1]
        self.assertIn("rows:  0\n", out)
        self.assertIn("without the square brackets", out, "the commonest reason for no rows is said")

    def test_usage_errors(self):
        self.assertEqual(2, self.sql("")[0])
        self.assertIn("whole number", self.sql("SELECT 1", "--limit", "many")[2])
        self.assertIn("unknown option --wide", self.sql("SELECT 1", "--wide")[2])
        self.assertEqual(2, run()[0])
        self.assertIn("no command 'lookup'", run("lookup")[2])
        code, out, err = run("sql", "--help")
        self.assertEqual(0, code)
        self.assertIn("[table] and [column]", out)
        self.assertIn("check-citations", run("--help")[1])

    def test_the_query_can_come_from_a_file_or_in_several_words(self):
        self.kb("load")
        path = os.path.join(self.work, "q.sql")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("SELECT count(*)\nFROM physical_columns\nWHERE name = 'AMOUNT';\n")
        self.assertIn("1. 2", self.kb("sql", "--file", path)[1])
        self.assertIn("1. 2", self.kb("sql", "SELECT", "count(*)", "FROM", "physical_columns", "WHERE", "name = 'AMOUNT'")[1])
        self.assertEqual(2, self.kb("sql", "--file", os.path.join(self.work, "none.sql"))[0])

    def test_calls_are_logged_when_asked(self):
        log = os.path.join(self.work, "calls.log")
        os.environ["KB_CALL_LOG"] = log
        try:
            self.sql("SELECT 1")
            self.sql("DROP TABLE manifest")
        finally:
            del os.environ["KB_CALL_LOG"]
        with open(log, encoding="utf-8") as handle:
            lines = handle.read().split("\n")
        self.assertTrue(lines[0].startswith("exit 0\tsql SELECT 1"))
        self.assertTrue(lines[1].startswith("exit 2\tsql DROP TABLE manifest"))


class CitationTest(KbCase):
    def document(self, text):
        path = os.path.join(self.work, "report.md")
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
        return path

    def test_citations_that_name_rows_pass(self):
        path = self.document("Status: draft\n\nF is a table [kb:e::phys::S.F] with an alias [kb:e::phys::S.F_ALIAS] "
                             "[kb:e::phys::S.F].\nThe odd one [kb:e::phys::S.ODD\\]NAME\\\\X] too.\n")
        code, out, err = self.kb("check-citations", path)
        self.assertEqual((0, ""), (code, err))
        self.assertIn("citations: 4, naming 3 different rows", out)
        self.assertIn("not found: 0", out)
        self.assertIn("Whether each statement is true of its row is not checked", out)

    def test_what_the_query_tool_prints_is_what_the_check_reads(self):
        self.kb("load")
        printed = self.sql("SELECT row_id FROM physical_tables")[1]
        cited = [line.split(". ", 1)[1] for line in printed.split("\n") if line[:1].isdigit()]
        self.assertEqual(4, len(cited))
        self.assertEqual(0, self.kb("check-citations", self.document("Rows: " + " ".join(cited) + "\n"))[0])
        self.assertEqual([(ODD, True)], kb_citations.find(kb_citations.cite(ODD)))
        self.assertEqual([("a\nb", True), ("c", True)], kb_citations.find("x [kb:a\\nb] y [kb:c]"))

    def test_a_citation_that_names_no_row_is_listed_with_its_line(self):
        path = self.document("One [kb:e::phys::S.F].\n\nTwo [kb:e::phys::S.NOPE] and [kb:e::phys::s.f].\n")
        code, out, err = self.kb("check-citations", path)
        self.assertEqual(3, code)
        self.assertIn("citations: 3, naming 3 different rows", out)
        self.assertIn("not found: 2", out)
        self.assertIn("  line 3: names no row of the Knowledge Base: [kb:e::phys::S.NOPE]", out)
        self.assertIn("  line 3: names no row of the Knowledge Base: [kb:e::phys::s.f]", out, "letter case counts")

    def test_a_citation_not_closed_on_its_line_is_a_problem(self):
        code, out, _ = self.kb("check-citations", self.document("One [kb:e::phys::S.F\nand more].\n"))
        self.assertEqual(3, code)
        self.assertIn("line 1: a citation is opened and not closed on its line", out)

    def test_a_document_with_no_citation_is_a_problem(self):
        code, out, _ = self.kb("check-citations", self.document("Nothing is cited here.\n"))
        self.assertEqual(3, code)
        self.assertIn("citations: 0", out)
        self.assertIn("has no citation", out)

    def test_fenced_blocks_are_not_read(self):
        text = ("Fact [kb:e::phys::S.F].\n\n```sql\nSELECT '[kb:not::a::row]'\n```\n\n~~~\n[kb:nor::this]\n```\nstill fenced [kb:x]\n~~~\n"
                "After [kb:e::phys::S.D].\n")
        code, out, _ = self.kb("check-citations", self.document(text))
        self.assertEqual(0, code)
        self.assertIn("citations: 2, naming 2 different rows", out)

    def test_usage(self):
        self.assertEqual(2, self.kb("check-citations")[0])
        code, out, err = self.kb("check-citations", os.path.join(self.work, "none.md"))
        self.assertEqual(2, code)
        self.assertIn("cannot read", err)
        self.assertEqual(0, run("check-citations", "--help")[0])


# The tables of the Knowledge Base as the jar writes it on 2026-12-11. The tools may name none of them.
KNOWLEDGE_BASE_TABLES = """aggregation_rules analyses analysis_columns analysis_criteria analysis_filters analysis_prompts
analysis_views bmm_joins catalog_versions coverage coverage_summary dashboard_contents dashboard_pages dashboards errors
init_blocks lineage logical_columns logical_dimensions logical_keys logical_level_keys logical_levels logical_table_sources
logical_tables lts_column_map lts_joins lts_tables physical_columns physical_joins physical_keys physical_table_definitions
physical_tables presentation_columns presentation_hierarchies presentation_level_columns presentation_levels
presentation_subject_areas presentation_tables report_lineage saved_filters security_rls unparsed variable_uses
variables""".split()
COLUMNS_NOT_TO_NAME = ["source_table_id", "table_id", "logical_column_id", "physical_column_id", "derived_expr_refs",
                       "physical_expr_refs", "presentation_column_id", "subject_area_id", "rpd_id", "resolution"]
STANDARD_LIBRARY = {"os", "sys", "csv", "sqlite3", "hashlib", "time", "urllib", "re", "json", "io", "datetime", "collections",
                    "itertools", "functools", "argparse", "pathlib", "shutil", "tempfile", "textwrap", "unicodedata",
                    "bisect", "decimal", "random"}


class SourceTest(unittest.TestCase):
    def sources(self):
        return sorted(f for f in os.listdir(HERE) if f.endswith(".py") and not f.startswith("test_"))

    def test_the_tools_use_only_the_standard_library_and_python_3_8_syntax(self):
        own = {name[:-3] for name in self.sources()}
        self.assertIn("kb", own)
        for name in self.sources():
            with open(os.path.join(HERE, name), encoding="utf-8") as handle:
                tree = ast.parse(handle.read(), filename=name, feature_version=(3, 8))
            for node in ast.walk(tree):
                modules = []
                if isinstance(node, ast.Import):
                    modules = [alias.name for alias in node.names]
                elif isinstance(node, ast.ImportFrom):
                    self.assertEqual(0, node.level, name)
                    modules = [node.module]
                for module in modules:
                    self.assertIn(module.split(".")[0], STANDARD_LIBRARY | own, "%s imports %s" % (name, module))

    def test_the_tools_name_no_table_or_column_of_the_knowledge_base(self):
        import re
        for name in self.sources():
            with open(os.path.join(HERE, name), encoding="utf-8") as handle:
                text = handle.read()
            # A folder of the artifacts is not a table: artifacts/dashboards/<dashboard>/<tab> (AD-24).
            text = re.sub(r'[/"]dashboards[/"]', "", text)
            # The command and file table-lineage (story 10.6) is a name, not the table lineage.
            text = text.replace("table-lineage", "")
            # The help text of sql may tell the reader about errors and unparsed, as the watch-outs do.
            for word in KNOWLEDGE_BASE_TABLES + COLUMNS_NOT_TO_NAME:
                if word in ("errors", "unparsed"):
                    continue
                self.assertIsNone(re.search(r"(?<![A-Za-z_])%s(?![A-Za-z_])" % word, text), "%s names %s" % (name, word))


SAMPLE = os.path.join(os.path.dirname(HERE), "samples", "sampleapp", "knowledge")


@unittest.skipUnless(os.path.isfile(os.path.join(SAMPLE, "full", "csv", "manifest.csv")), "needs samples/sampleapp/knowledge/full/csv")
class SampleTest(unittest.TestCase):
    def test_the_presentation_columns_that_depend_on_the_revenue_table_are_14(self):
        # Story 5.2: written as joins over the tables and the list tables; calculated columns included.
        statement = """
            WITH RECURSIVE
             t(id) AS (SELECT row_id FROM physical_tables WHERE name = 'SAMP_REVENUE_F'
                       UNION SELECT p.row_id FROM physical_tables p JOIN t ON p.source_table_id = t.id),
             c(id) AS (SELECT row_id FROM physical_columns WHERE table_id IN (SELECT id FROM t)),
             m(id) AS (SELECT DISTINCT row_id FROM lts_column_map__physical_expr_refs WHERE value IN (SELECT id FROM c)),
             l(id) AS (SELECT value FROM lts_column_map__logical_expr_refs WHERE row_id IN (SELECT id FROM m) AND value <> ''
                       UNION SELECT d.row_id FROM logical_columns__derived_expr_refs d JOIN l ON d.value = l.id)
            SELECT count(*) FROM presentation_columns WHERE logical_column_id IN (SELECT id FROM l)"""
        code, out, err = run("sql", statement, "--knowledge", SAMPLE)
        self.assertEqual((0, ""), (code, err))
        self.assertIn("\n1. 14\n", out)
        # Without the calculated columns the answer is short by one: the reason the lists are tables.
        code, out, err = run("sql", "SELECT count(DISTINCT p.row_id) FROM presentation_columns p JOIN lts_column_map m "
                             "ON m.logical_column_id = p.logical_column_id JOIN physical_columns c ON c.row_id = m.physical_column_id "
                             "JOIN physical_tables t ON t.row_id = c.table_id WHERE t.name = 'SAMP_REVENUE_F'", "--knowledge", SAMPLE)
        self.assertIn("\n1. 13\n", out)


if __name__ == "__main__":
    unittest.main()
