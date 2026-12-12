"""Tests of the Slice (tools/kb_areas.py): python -m unittest discover -s tools -p "test_kb_areas.py".

Two kinds. The engine is tested on a toy Knowledge Base with toy scope queries, so that what is tested is
how queries are run and not what they say. The real scope queries are tested on the sample estates, when they
are there, against the row counts and digests kept in tools/fixtures/slice-rows.csv, which were taken when
every table of every Slice equalled the jar's: they are the yardstick since Story 7.11 removed the jar's slice
command (and with it the test that compared the two on the hand-made estate).
"""
import contextlib
import csv
import hashlib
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
import kb_areas  # noqa: E402
import kb_queries  # noqa: E402
import kb_store  # noqa: E402
import test_kb as base  # noqa: E402

ROOT = os.path.dirname(HERE)
FIXTURE = os.path.join(HERE, "fixtures", "slice-rows.csv")

TOY = {
    "areas": (["row_id", "name"], [["a1", "North"], ["a2", "South"]]),
    "items": (["row_id", "area_id", "part_ids"], [["i1", "a1", "p1\nmissing"], ["i2", "a1", ""], ["i3", "a2", "p4"]]),
    "parts": (["row_id", "made_of", "text"], [["p1", "p2", "one"], ["p2", "p3", "two\nlines"], ["p3", "", ""],
                                              ["p4", "", ""], ["p5", "p1", ""]]),
    "notes": (["about", "text"], [["i1", "kept"], ["i3", "not kept"], ["p3", "kept too"]]),
}
TOY_KEYS = {"notes": "", "schema_tables": "table", "schema": "", "manifest": "key"}
TOY_LINKS = {("items", "area_id"): ("areas", "false"), ("items", "part_ids"): ("parts", "true"),
             ("parts", "made_of"): ("parts", "false")}
TOY_QUERIES = {
    "areas-list": ("areas", "", 1, "none", "Every area.", "SELECT row_id, name, 2, 1 FROM areas ORDER BY row_id"),
    "scope-a-start": ("scope", "1", 1, ":area the area", "The area.",
                      "SELECT 'areas' AS \"table\", row_id FROM areas WHERE row_id = :area"),
    "scope-b-items": ("scope", "1", 2, "none", "Its items.",
                      "SELECT 'items' AS \"table\", row_id FROM items WHERE area_id IN (SELECT row_id FROM scope WHERE \"table\" = 'areas')"),
    "scope-c-parts": ("scope", "2.1", 1, "none", "The parts of its items, and a row that does not exist.",
                      "SELECT 'parts' AS \"table\", value AS row_id FROM items__part_ids WHERE row_id IN (SELECT row_id FROM scope WHERE \"table\" = 'items') "
                      "UNION ALL SELECT 'parts', 'no such part' UNION ALL SELECT 'parts', '' UNION ALL SELECT 'parts', NULL"),
    "scope-d-close": ("scope", "2.2, 4", 1, "none", "What a chosen row points at.",
                      "SELECT l.value_table AS \"table\", l.value AS row_id FROM kb_links l JOIN scope s ON s.\"table\" = l.from_table AND s.row_id = l.from_id"),
    "scope-e-notes": ("scope", "3", 1, "none", "Notes about a chosen row.",
                      "SELECT 'notes' AS \"table\", n.rowid AS row_id FROM notes n WHERE n.about IN (SELECT row_id FROM scope)"),
    "scope-fact-a": ("scope fact", "", 1, ":area the area", "What was cut.",
                     "SELECT 'subject_area' AS key, name AS value FROM areas WHERE row_id = :area "
                     "UNION ALL SELECT 'closed', sum(rows) FROM scope_log WHERE query = 'scope-d-close' "
                     "UNION ALL SELECT 'rpd_ids', 'overridden'"),
}


def write_queries(folder, queries):
    os.makedirs(folder)
    for name, (kind, stage, order, parameters, purpose, sql) in queries.items():
        lines = ["-- name: " + name, "-- purpose: " + purpose, "-- parameters: " + parameters, "-- kind: " + kind]
        if stage:
            lines.append("-- stage: " + stage)
        lines.append("-- order: %d" % order)
        if name == "scope-e-notes":
            lines.append("-- rows: by rowid")
        with open(os.path.join(folder, name + ".sql"), "w", encoding="utf-8") as handle:
            handle.write("\n".join(lines) + "\n" + sql + "\n")


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = kb.main(list(argv))
    return code, out.getvalue(), err.getvalue()


def column(db, sql):
    return [row[0] for row in db.execute(sql).fetchall()]


class EngineTest(unittest.TestCase):
    """How scope queries are run, on a toy Knowledge Base."""

    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="kb-areas-")
        self.addCleanup(shutil.rmtree, self.work, True)
        self.knowledge = os.path.join(self.work, "knowledge")
        saved = (base.TABLES, base.KEYS, base.LINKS, kb_queries.FOLDER)
        self.addCleanup(lambda: (setattr(base, "TABLES", saved[0]), setattr(base, "KEYS", saved[1]),
                                 setattr(base, "LINKS", saved[2]), setattr(kb_queries, "FOLDER", saved[3])))
        base.TABLES, base.KEYS, base.LINKS = TOY, TOY_KEYS, TOY_LINKS
        base.write_kb(self.knowledge)
        kb_queries.FOLDER = os.path.join(self.work, "queries")
        write_queries(kb_queries.FOLDER, TOY_QUERIES)
        self.paths = kb_store.Paths(self.knowledge)

    def area(self, name="North"):
        with contextlib.redirect_stdout(io.StringIO()):
            db = kb_areas.open_area(self.paths, name)
        self.addCleanup(db.close)
        return db

    def test_the_area_database_holds_the_rows_chosen_and_nothing_else(self):
        db = self.area()
        self.assertEqual(["a1"], column(db, "SELECT row_id FROM areas"))
        self.assertEqual(["i1", "i2"], column(db, "SELECT row_id FROM items"))
        # p1 from the list; p2 and p3 because each is pointed at by the one before: the stages 2.1 and 2.2
        # are repeated together. p5 points at p1 and nothing points at it. p4 belongs to the other area.
        self.assertEqual(["p1", "p2", "p3"], column(db, "SELECT row_id FROM parts"))
        self.assertEqual(["two\nlines"], column(db, "SELECT text FROM parts WHERE row_id = 'p2'"))

    def test_a_row_a_query_names_that_does_not_exist_is_left_out(self):
        db = self.area()
        self.assertEqual([], column(db, "SELECT id FROM kb_ids WHERE id IN ('no such part', 'missing', '')"))
        self.assertEqual(6, db.execute("SELECT count(*) FROM kb_ids").fetchone()[0])

    def test_rows_of_a_table_without_identifiers_are_chosen_by_their_place(self):
        db = self.area()
        self.assertEqual(["kept", "kept too"], column(db, "SELECT text FROM notes"))

    def test_lists_links_schema_and_helper_tables_follow_the_rows(self):
        db = self.area()
        self.assertEqual([("i1", "1", "p1"), ("i1", "2", "missing")],
                         db.execute("SELECT row_id, position, value FROM items__part_ids").fetchall())
        self.assertEqual(0, db.execute("SELECT count(*) FROM kb_links l WHERE NOT EXISTS (SELECT 1 FROM kb_ids i "
                                       "WHERE i.id = l.value AND i.\"table\" = l.value_table)").fetchone()[0])
        self.assertEqual(5, db.execute("SELECT count(*) FROM kb_links").fetchone()[0])
        full = sqlite3.connect(self.paths.database)
        self.addCleanup(full.close)
        for table in ("schema", "schema_tables"):
            self.assertEqual(full.execute("SELECT * FROM %s" % table).fetchall(), db.execute("SELECT * FROM %s" % table).fetchall())
        counts = dict(db.execute("SELECT \"table\", rows FROM kb_tables").fetchall())
        self.assertEqual((1, 2, 3, 2, 2), tuple(counts[t] for t in ("areas", "items", "parts", "notes", "items__part_ids")))
        indexes = column(db, "SELECT name FROM sqlite_master WHERE type = 'index'")
        self.assertEqual(sorted(column(full, "SELECT name FROM sqlite_master WHERE type = 'index'")), sorted(indexes))

    def test_the_facts_are_in_the_manifest_over_those_of_the_knowledge_base(self):
        db = self.area()
        manifest = dict(db.execute("SELECT key, value FROM manifest").fetchall())
        self.assertEqual("North", manifest["subject_area"])
        self.assertEqual("2", manifest["closed"])          # p2 and p3 came in only because a row points at them
        self.assertEqual("overridden", manifest["rpd_ids"])
        self.assertEqual("test", manifest["extractor_version"])
        self.assertEqual(1, db.execute("SELECT count(*) FROM manifest WHERE key = 'rpd_ids'").fetchone()[0])

    def test_what_each_query_brought_is_kept(self):
        db = self.area()
        log = db.execute("SELECT stage, query, rows FROM kb_scope").fetchall()
        self.assertEqual([("1", "scope-a-start", 1), ("1", "scope-b-items", 2), ("2.1", "scope-c-parts", 1),
                          ("2.2", "scope-d-close", 2), ("3", "scope-e-notes", 2), ("4", "scope-d-close", 0)], log)
        self.assertEqual("The area.", db.execute("SELECT purpose FROM kb_scope WHERE query = 'scope-a-start'").fetchone()[0])

    def test_the_other_area_gets_its_own_rows(self):
        db = self.area("a2")                                  # by Row identifier
        self.assertEqual(["i3"], column(db, "SELECT row_id FROM items"))
        self.assertEqual(["p4"], column(db, "SELECT row_id FROM parts"))
        self.assertEqual(["not kept"], column(db, "SELECT text FROM notes"))
        self.assertTrue(os.path.isfile(os.path.join(self.knowledge, "areas", "south.sqlite")))

    def test_nothing_but_the_database_is_written(self):
        self.area()
        self.assertEqual(["north.sqlite"], os.listdir(os.path.join(self.knowledge, "areas")))
        self.assertEqual(["csv", "kb.sqlite"], sorted(os.listdir(os.path.join(self.knowledge, "full"))))

    def test_the_same_cut_twice_is_the_same(self):
        def dump():
            with contextlib.redirect_stdout(io.StringIO()):
                code = kb.main(["slice", "--area", "North", "--knowledge", self.knowledge])
            self.assertEqual(0, code)
            db = sqlite3.connect(self.paths.area_database("North"))
            try:
                return "\n".join(db.iterdump())
            finally:
                db.close()
        self.assertEqual(dump(), dump())

    def test_it_is_cut_again_when_the_knowledge_base_or_a_scope_query_changed_and_says_so(self):
        code, out, err = run("slice", "--area", "North", "--knowledge", self.knowledge)
        self.assertEqual((0, ""), (code, err))
        self.assertIn("rows:  8", out)

        def note():
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                kb_areas.open_area(self.paths, "North").close()
            return out.getvalue()
        self.assertEqual("", note())
        # A scope query changes.
        path = os.path.join(kb_queries.FOLDER, "scope-b-items.sql")
        with open(path, "a", encoding="utf-8") as handle:
            handle.write(" AND row_id <> 'i2'\n")
        self.assertIn('note: the Slice of "North" was older than the Knowledge Base or the scope queries; cut it again (7 rows)', note())
        self.assertEqual("", note())
        # The Knowledge Base changes: one more item in the area.
        folder = os.path.join(self.knowledge, "full", "csv")
        header, rows = kb_store.read_csv(os.path.join(folder, "items.csv"))
        base.write_csv(folder, "items", header, rows + [["i9", "a1", ""]])
        said = note()
        self.assertIn("loaded it again", said)
        self.assertIn("cut it again (8 rows)", said)
        self.assertEqual(1, said.count("cut it again"))

    def test_areas_lists_them_with_the_state_of_each_database(self):
        run("slice", "--area", "North", "--knowledge", self.knowledge)
        code, out, err = run("areas", "--knowledge", self.knowledge)
        self.assertEqual((0, ""), (code, err))
        self.assertIn("subject areas: 2", out)
        self.assertIn("1. North\n   folder name: north\n   columns: 2, of which measures: 1\n   database: current", out)
        self.assertIn("2. South\n   folder name: south\n   columns: 2, of which measures: 1\n   database: not cut yet", out)

    def test_an_area_that_does_not_exist_is_refused_with_the_names(self):
        for argv in (["slice", "--area", "north"], ["slice", "--area", "Nowhere"]):
            code, out, err = run(*(argv + ["--knowledge", self.knowledge]))
            self.assertEqual(2, code)
            self.assertIn('There are: "North", "South"', err)
        code, out, err = run("slice", "--knowledge", self.knowledge)
        self.assertEqual(2, code)
        self.assertIn("--area", err)
        self.assertEqual(False, os.path.isdir(os.path.join(self.knowledge, "areas")))

    def test_slice_all_cuts_every_area(self):
        code, out, err = run("slice", "--all", "--knowledge", self.knowledge)
        self.assertEqual((0, ""), (code, err))
        self.assertEqual(["north.sqlite", "south.sqlite"], sorted(os.listdir(os.path.join(self.knowledge, "areas"))))

    def test_a_query_that_fails_leaves_no_half_written_database(self):
        with open(os.path.join(kb_queries.FOLDER, "scope-b-items.sql"), "a", encoding="utf-8") as handle:
            handle.write(" AND no_such_column = 1\n")
        with self.assertRaises(sqlite3.Error):
            kb_areas.open_area(self.paths, "North")
        self.assertEqual(False, os.path.exists(self.paths.area_database("North")))
        self.assertEqual(False, os.path.exists(self.paths.area_database("North") + ".loading"))

    def test_a_stage_that_is_not_a_number_is_refused(self):
        with open(os.path.join(kb_queries.FOLDER, "scope-a-start.sql"), "r", encoding="utf-8") as handle:
            text = handle.read()
        with open(os.path.join(kb_queries.FOLDER, "scope-a-start.sql"), "w", encoding="utf-8") as handle:
            handle.write(text.replace("-- stage: 1", "-- stage: first"))
        code, out, err = run("slice", "--area", "North", "--knowledge", self.knowledge)
        self.assertEqual(2, code)
        self.assertIn("'-- stage:' is a number", err)


class ScopeQueryFilesTest(unittest.TestCase):
    """The real scope queries, as files."""

    def test_every_scope_query_has_a_stage_and_gives_table_and_row_id(self):
        queries = kb_queries.of_kind(kb_areas.SCOPE)
        self.assertGreater(len(queries), 20)
        for query in queries:
            self.assertTrue(kb_areas.stage_of(query), query.name)
            self.assertTrue(query.purpose.endswith("."), query.name)
            self.assertIn('AS "table"', query.sql, query.name)
            self.assertTrue(set(query.parameters) <= {"area"}, query.name)

    def test_the_queries_use_nothing_newer_than_the_sqlite_of_python_3_8(self):
        for query in kb_queries.all_queries():
            text = query.sql.upper()
            for word in (" MATERIALIZED", "RETURNING", "IIF(", "UNIXEPOCH", "JSON_", "->>"):
                self.assertNotIn(word, text, query.name)


def digest(db, table):
    hasher = hashlib.sha256()
    count = 0
    for row in db.execute("SELECT * FROM %s" % kb_store.quote(table)):
        hasher.update(("\x1f".join(row) + "\x1e").encode("utf-8"))
        count += 1
    return count, hasher.hexdigest()


def slice_digests(knowledge):
    """[(area, table, rows, digest)] for every table with rows of every subject area of one Knowledge Base."""
    paths = kb_store.Paths(knowledge)
    found = []
    with contextlib.redirect_stdout(io.StringIO()):
        full = kb_store.open_database(paths)
        try:
            areas = kb_areas.subject_areas(full)
        finally:
            full.close()
        for row_id, name, columns, measures in areas:
            db = kb_areas.open_area(paths, name)
            try:
                tables = [t for t, kind in db.execute("SELECT \"table\", kind FROM kb_tables ORDER BY \"table\"").fetchall()
                          if kind == "table" and not t.startswith("schema")]
                for table in tables:
                    count, mark = digest(db, table)
                    if count:
                        found.append((name, table, str(count), mark))
            finally:
                db.close()
    return found


class SamplesTest(unittest.TestCase):
    """Every table of every Slice of the sample estates is what it was when it equalled the jar's Slice."""

    def test_the_slices_of_the_samples_are_unchanged(self):
        if not os.path.isfile(FIXTURE):
            self.skipTest("no " + FIXTURE)
        with open(FIXTURE, "r", encoding="utf-8", newline="") as handle:
            wanted = [row for row in csv.reader(handle)][1:]
        checked = 0
        for estate in sorted({row[0] for row in wanted}):
            knowledge = os.path.join(ROOT, "samples", estate, "knowledge")
            if os.path.isdir(os.path.join(HERE, "fixtures", estate)):
                # A hand-made estate kept with the tests: it has dashboards, page filters, prompts and saved
                # filters, which no other estate that is always here has.
                knowledge = os.path.join(HERE, "fixtures", estate, "knowledge")
            if not os.path.isfile(os.path.join(knowledge, "full", "csv", "variable_uses.csv")):
                continue
            work = tempfile.mkdtemp(prefix="kb-areas-sample-")
            self.addCleanup(shutil.rmtree, work, True)
            copy = os.path.join(work, "knowledge")
            shutil.copytree(os.path.join(knowledge, "full", "csv"), os.path.join(copy, "full", "csv"))
            self.assertEqual([tuple(row[1:]) for row in wanted if row[0] == estate], slice_digests(copy), estate)
            checked += 1
        if not checked:
            self.skipTest("the sample estates are not on this machine (samples/<estate>/knowledge/full/csv)")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--write-fixture"]:
        # python tools/test_kb_areas.py --write-fixture <estate>=<knowledge folder> ...
        os.makedirs(os.path.dirname(FIXTURE), exist_ok=True)
        with open(FIXTURE, "w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(["estate", "subject_area", "table", "rows", "sha256"])
            for pair in sys.argv[2:]:
                estate, knowledge = pair.split("=", 1)
                for row in slice_digests(knowledge):
                    writer.writerow((estate,) + row)
        print("wrote " + FIXTURE)
    else:
        unittest.main()
