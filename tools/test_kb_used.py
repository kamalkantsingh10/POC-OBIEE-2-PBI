"""Tests of what the tabs use (Architecture AD-30): the second walk in tools/kb_areas.py, the queries of kind
"use", `units --used`, `unit --used` and the command `used`.

    python -m unittest discover -s tools -p "test_kb_used.py"

Two Knowledge Bases, both made in a temporary folder. The first is the hand-made estate kept with the tests
(tools/fixtures/catalog-estate), as it is. The second is the same estate with rows added by hand: four more
subject areas, each a case of its own (see wider()).
"""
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
import kb_areas  # noqa: E402
import kb_citations  # noqa: E402
import kb_queries  # noqa: E402
import kb_store  # noqa: E402
import kb_units  # noqa: E402
import kb_used  # noqa: E402

FIXTURES = os.path.join(HERE, "fixtures", "catalog-estate")
CSV = os.path.join(FIXTURES, "knowledge", "full", "csv")
E = "linked-estate"
P = E + "::pres::"
B = E + "::bmm::"
C = E + "::cat::"
DASH_ONE = C + "shared/dash one/dashboard layout"
REPORT_REF = "{com.siebel.analytics.web/dashboard/v1.1}reportRef"
TEXT_USES = "report_column_uses"     # not written by the extractor yet: the walk must work with and without it
CATALOG = ["analyses", "analysis_columns", "analysis_criteria", "analysis_filters", "analysis_prompts", "analysis_views",
           "dashboard_contents", "dashboard_pages", "dashboards", "report_lineage", "saved_filters"]


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = kb.main(list(argv))
    return code, out.getvalue(), err.getvalue()


def add(folder, table, *rows):
    """Adds rows to one table of a CSV Knowledge Base; a column not given is empty."""
    path = os.path.join(folder, table + ".csv")
    header, old = kb_store.read_csv(path)
    for row in rows:
        unknown = set(row) - set(header)
        assert not unknown, "%s has no column %s" % (table, sorted(unknown))
        old.append([row.get(column, "") for column in header])
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, quoting=csv.QUOTE_ALL, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(old)


def clear(folder, table):
    header, old = kb_store.read_csv(os.path.join(folder, table + ".csv"))
    with open(os.path.join(folder, table + ".csv"), "w", encoding="utf-8", newline="") as handle:
        csv.writer(handle, quoting=csv.QUOTE_ALL, lineterminator="\n").writerow(header)


def report(folder, name, blocks):
    """A report: blocks is [(subject area as written, subject area row or "", [(formula, presentation column or
    "", resolution)])]."""
    ident = C + "shared/x/" + name
    add(folder, "analyses", {"row_id": ident, "rpd_id": E, "name": name, "catalog_path": "shared/x/" + name,
                             "criteria_count": str(len(blocks)), "column_count": str(sum(len(b[2]) for b in blocks))})
    for i, (written, area, columns) in enumerate(blocks):
        block = "%s#criteria%d" % (ident, i)
        add(folder, "analysis_criteria", {"row_id": block, "rpd_id": E, "analysis_id": ident, "position": str(i),
                                          "subject_area": written})
        for j, (formula, column, resolution) in enumerate(columns):
            col = "%s#c%d.%d" % (ident, i, j)
            add(folder, "analysis_columns", {"row_id": col, "rpd_id": E, "analysis_id": ident, "criteria_id": block,
                                             "position": str(j), "column_id": "c%d" % j, "formula": formula,
                                             "formula_type": "sawx:sqlExpression", "is_computation": "false",
                                             "uses_eval": "false"})
            add(folder, "report_lineage", {"row_id": col + "#lineage", "rpd_id": E, "analysis_id": ident,
                                           "criteria_id": block, "analysis_column_id": col, "subject_area": written,
                                           "subject_area_id": area, "reference_text": formula,
                                           "presentation_column_id": column, "resolution": resolution,
                                           "source_state": "computed_not_sourced" if column else ""})
    return ident


def place(folder, page, item, target):
    add(folder, "dashboard_contents", {"row_id": "%s#item%d" % (page, item), "rpd_id": E, "container_id": page,
                                       "position": str(item), "element": REPORT_REF, "reference": target,
                                       "resolution": "exact", "target_id": target, "target_kind": "object"})


def wider(folder):
    """The catalog estate with four more subject areas.

    Other SA   Things.Derived, behind it a logical column whose formula names a column of another logical table
               (Third.Base); Things.Plain. The report "two areas" has a block on Linked SA ("Facts"."Region",
               which no report of the estate used) and a block on Other SA ("things"."derived", matched only when
               letter case is ignored, and the calculation "Things"."Plain" * 2); it is placed on two pages. The
               report "loose" uses Things.Plain and is on no page.
    Empty SA   no report.
    Calc SA    one report on a page, and its only column is a calculation.
    Loose SA   one report with a linked column, on no page.
    """
    for area in ("Other SA", "Empty SA", "Calc SA", "Loose SA"):
        table = "Things" if area == "Other SA" else "T"
        add(folder, "presentation_subject_areas", {"row_id": P + area, "rpd_id": E, "name": area,
                                                   "business_model": "Linked BM", "is_auto_aggregate": "true"})
        add(folder, "presentation_tables", {"row_id": "%s%s.%s" % (P, area, table), "rpd_id": E,
                                            "subject_area_id": P + area, "name": table})
        for column in (("Derived", "Plain") if area == "Other SA" else ("C",)):
            add(folder, "presentation_columns", {
                "row_id": "%s%s.%s.%s" % (P, area, table, column), "rpd_id": E, "table_id": "%s%s.%s" % (P, area, table),
                "name": column, "override_logical_name": "false",
                "logical_column_id": B + "Linked BM.Other." + column if area == "Other SA" else ""})
    for table in ("Other", "Third"):
        add(folder, "logical_tables", {"row_id": B + "Linked BM." + table, "rpd_id": E, "business_model": "Linked BM",
                                       "name": table, "source_count": "0"})
    for table, column, refs in (("Other", "Derived", B + "Linked BM.Third.Base"), ("Other", "Plain", ""),
                                ("Third", "Base", ""), ("Third", "Extra", "")):
        add(folder, "logical_columns", {"row_id": "%sLinked BM.%s.%s" % (B, table, column), "rpd_id": E,
                                        "table_id": B + "Linked BM." + table, "name": column, "is_measure": "false",
                                        "source_count": "0", "mapped_source_count": "0",
                                        "derived_expr_text": '"%1" + 1' if refs else "", "derived_expr_refs": refs})
    two = report(folder, "two areas", [
        ('"Linked SA"', P + "Linked SA", [('"Facts"."Region"', P + "Linked SA.Facts.Region", "exact")]),
        ('"Other SA"', P + "Other SA", [('"things"."derived"', P + "Other SA.Things.Derived", "case_normalised"),
                                        ('"Things"."Plain" * 2', "", "not_a_column_reference")])])
    report(folder, "loose", [('"Other SA"', P + "Other SA", [('"Things"."Plain"', P + "Other SA.Things.Plain", "exact")])])
    calc = report(folder, "calc only", [('"Calc SA"', P + "Calc SA", [('"T"."C" + 1', "", "not_a_column_reference")])])
    report(folder, "loose two", [('"Loose SA"', P + "Loose SA", [('"T"."C"', P + "Loose SA.T.C", "exact")])])
    page_two = C + "shared/dash one/page two"
    add(folder, "dashboard_pages", {"row_id": page_two, "rpd_id": E, "dashboard_id": DASH_ONE, "position": "3",
                                    "name": "page two", "catalog_path": "shared/dash one/page two"})
    place(folder, page_two, 0, two)
    place(folder, C + "shared/dash one/page b", 0, two)
    place(folder, C + "shared/dash one/page b", 1, calc)


class UsedCase(unittest.TestCase):
    change = None       # what is done to the copy of the catalog estate before it is loaded

    @classmethod
    def setUpClass(cls):
        cls.work = tempfile.mkdtemp(prefix="kb-used-")
        cls.addClassCleanup(shutil.rmtree, cls.work, True)
        cls.knowledge = os.path.join(cls.work, "knowledge")
        cls.csv = os.path.join(cls.knowledge, "full", "csv")
        shutil.copytree(CSV, cls.csv)
        if cls.change is not None:
            cls.change(cls.csv)
        cls.paths = kb_store.Paths(cls.knowledge)

    def area(self, name="Linked SA"):
        with contextlib.redirect_stdout(io.StringIO()):
            db = kb_areas.open_area(self.paths, name)
        self.addCleanup(db.close)
        return db

    def used(self, db, table):
        return [r[0] for r in db.execute('SELECT row_id FROM kb_used WHERE "table" = ? ORDER BY 1', (table,))]

    def start(self, db, table):
        return db.execute('SELECT row_id, why FROM kb_used_start WHERE "table" = ? ORDER BY 1', (table,)).fetchall()

    def facts(self, db):
        return dict(db.execute("SELECT key, value FROM kb_used_facts").fetchall())

    def assert_part_of_the_slice(self, db):
        outside = db.execute('SELECT u."table", u.row_id FROM kb_used u WHERE NOT EXISTS (SELECT 1 FROM kb_ids i '
                             'WHERE i."table" = u."table" AND i.id = u.row_id)').fetchall()
        self.assertEqual([], outside)
        outside = db.execute('SELECT s."table", s.row_id FROM kb_used_start s WHERE NOT EXISTS (SELECT 1 FROM kb_used u '
                             'WHERE u."table" = s."table" AND u.row_id = s.row_id)').fetchall()
        self.assertEqual([], outside, "every start row is used")


class CatalogEstateTest(UsedCase):
    """The estate kept with the tests: one subject area, three reports on it placed on three pages."""

    def test_the_start_is_the_presentation_columns_that_reports_on_tabs_are_linked_to(self):
        db = self.area()
        facts = "Linked SA.Facts."
        self.assertEqual([
            (P + facts + "Amount", "linked from 3 report column(s) of 3 report(s) placed on 3 tab(s)"),
            (P + facts + "Margin", "linked from 1 report column(s) of 1 report(s) placed on 3 tab(s)"),
            (P + facts + "Note", "linked from 1 report column(s) of 1 report(s) placed on 3 tab(s)"),
            (P + facts + "Quantity", "linked from 2 report column(s) of 1 report(s) placed on 3 tab(s)"),
            # "Facts"."region" names no column as written: the link is by ignoring letter case.
            (P + facts + "REGION", "linked from 1 report column(s) of 1 report(s) placed on 3 tab(s)"),
            (P + facts + "Unbound", "linked from 1 report column(s) of 1 report(s) placed on 3 tab(s)"),
        ], self.start(db, "presentation_columns"))
        self.assertEqual([(P + "Linked SA.Facts", "holds 6 presentation column(s) that a tab uses")],
                         self.start(db, "presentation_tables"))
        self.assertEqual([(P + "Linked SA", "the subject area: a tab uses a column of it")],
                         self.start(db, "presentation_subject_areas"))
        # Unbound has no logical column, so five logical columns stand behind the six.
        self.assertEqual(5, len(self.start(db, "logical_columns")))
        self.assertEqual([C + "shared/linked/area in other case#criteria0", C + "shared/linked/area without quotes#criteria0",
                          C + "shared/linked/every outcome#criteria0"],
                         [row for row, why in self.start(db, "analysis_criteria")])

    def test_what_is_used_is_part_of_the_slice_and_the_column_no_report_uses_is_not_in_it(self):
        db = self.area()
        self.assert_part_of_the_slice(db)
        self.assertNotIn(P + "Linked SA.Facts.Region", self.used(db, "presentation_columns"))
        self.assertEqual(6, len(self.used(db, "presentation_columns")))
        counts = dict(db.execute('SELECT "table", count(*) FROM kb_used GROUP BY 1').fetchall())
        slice_counts = dict(db.execute('SELECT "table", count(*) FROM kb_ids GROUP BY 1').fetchall())
        self.assertEqual({"lineage": (5, 6), "presentation_columns": (6, 7)},
                         {t: (counts.get(t, 0), n) for t, n in slice_counts.items() if counts.get(t, 0) != n})
        self.assertEqual((113, 115), (sum(counts.values()), sum(slice_counts.values())))
        facts = self.facts(db)
        self.assertEqual(("113", "115", "6", "7", "3", "3", ""),
                         tuple(facts[k] for k in ("used_rows", "slice_rows", "presentation_columns_used",
                                                  "presentation_columns", "tabs", "reports_on_tabs", "why_nothing")))

    def test_what_cannot_be_found_without_reading_a_formula_is_counted_and_not_guessed(self):
        facts = self.facts(self.area())
        # "Facts"."Amount" * 2 and four more formulas of the report on the tabs are not one column reference.
        self.assertEqual("5", facts["calculated_report_columns_on_tabs"])
        self.assertEqual("1", facts["unresolved_report_columns_on_tabs"])
        # A prompt of that report asks about "Facts"."Region": a text, so Region is still not used.
        self.assertEqual("2", facts["prompt_columns_not_linked"])
        self.assertEqual("3", facts["dashboard_prompts_on_tabs"])
        self.assertEqual("0", facts["reports_on_no_tab"])

    def test_the_query_that_needs_a_table_the_knowledge_base_lacks_is_not_run_and_a_fact_says_so(self):
        db = self.area()
        facts = dict(db.execute("SELECT key, value FROM kb_used_facts").fetchall())
        self.assertEqual(TEXT_USES, facts["not_run:use-1-1-columns-on-tabs-named-in-texts"])
        self.assertEqual(TEXT_USES, facts["not_run:use-fact-3-named-in-texts"])
        self.assertNotIn("named_in_texts_on_tabs", facts)
        self.assertNotIn("use-1-1-columns-on-tabs-named-in-texts", [r[0] for r in db.execute("SELECT query FROM kb_used_log")])
        meaning = db.execute("SELECT meaning FROM kb_used_facts WHERE key = 'not_run:use-1-1-columns-on-tabs-named-in-texts'").fetchone()[0]
        self.assertTrue(meaning.startswith("a query of kind 'use' that was not run: the Knowledge Base has no table "
                                           "report_column_uses, which it reads. What it is for: The presentation columns"), meaning)
        code, out, err = run("used", "--area", "Linked SA", "--knowledge", self.knowledge)
        self.assertIn("(not_run:use-1-1-columns-on-tabs-named-in-texts): report_column_uses\n", out)

    def test_what_each_query_of_the_walk_brought_is_kept_and_the_area_start_of_the_slice_is_not_run(self):
        db = self.area()
        log = db.execute("SELECT query, rows FROM kb_used_log").fetchall()
        names = [name for name, rows in log]
        self.assertEqual(["use-1-1-columns-on-tabs", "use-1-2-tables-and-subject-area", "scope-1-3-drill-paths",
                          "use-1-4-logical-columns-shown"], names[:4])
        for left_out in ("scope-1-1-subject-area", "scope-1-2-presentation", "scope-1-4-logical-columns-shown",
                         "scope-4-1-report-blocks", "scope-8-2-errors", "scope-8-3-gaps"):
            self.assertNotIn(left_out, names)
        self.assertEqual(6, dict(log)["use-1-1-columns-on-tabs"])
        kinds = dict(db.execute('SELECT "table", kind FROM kb_tables WHERE "table" LIKE \'kb_used%\'').fetchall())
        self.assertEqual(["kb_used", "kb_used_facts", "kb_used_log", "kb_used_start"], sorted(kinds))
        self.assertTrue(all(kind.startswith("added by slice: ") for kind in kinds.values()))

    def test_the_same_cut_twice_is_the_same_database(self):
        def dump():
            code, out, err = run("slice", "--area", "Linked SA", "--knowledge", self.knowledge)
            self.assertEqual((0, ""), (code, err))
            db = sqlite3.connect(self.paths.area_database("Linked SA"))
            try:
                return "\n".join(db.iterdump())
            finally:
                db.close()
        first = dump()
        self.assertIn("kb_used_start", first)
        self.assertEqual(first, dump())

    def test_units_used_adds_the_used_count_and_keeps_every_row_to_cover(self):
        code, plain, err = run("units", "--area", "Linked SA", "--knowledge", self.knowledge)
        self.assertEqual((0, ""), (code, err))
        code, used, err = run("units", "--used", "--area", "Linked SA", "--knowledge", self.knowledge)
        self.assertEqual((0, ""), (code, err))
        plain, used = plain.split("\n"), used.split("\n")
        self.assertEqual(len(plain), len(used))
        self.assertEqual("units: 12, in the order to write them; rows a document must cover: 23", plain[0])
        self.assertEqual("units: 12, in the order to write them; rows a document must cover: 23; of them a tab uses: 22", used[0])
        self.assertIn('2. table-01-fact (logical_table; 1 part; 9 to cover) Logical table "Fact"', plain)
        self.assertIn('2. table-01-fact (logical_table; 1 part; 9 to cover, 8 used) Logical table "Fact"', used)
        for a, b in zip(plain[2:-2], used[2:-2]):
            self.assertEqual(a.split(" to cover")[0], b.split(" to cover")[0])
        self.assertEqual('to print one: python tools/kb.py unit <identifier> --area "<subject area>" --used', used[-2])

    def test_a_unit_printed_with_used_marks_only_the_lines_of_rows_no_tab_uses(self):
        db = self.area()
        rows = kb_areas.used_rows(db)
        changed = 0
        for unit in kb_units.units(db):
            for part in range(1, unit.parts + 1):
                plain = kb_units.unit_text(db, unit.id, part).split("\n")
                used = kb_units.unit_text(db, unit.id, part, used=True).split("\n")
                self.assertEqual(len(plain), len(used), unit.id)
                for at, (a, b) in enumerate(zip(plain, used)):
                    if a == b:
                        if a.endswith(" " + kb_units.MARK) and a.lstrip(" ").startswith("- "):
                            self.assertIn(kb_citations.find(a)[-1][0], {row for table, row in rows}, a)
                        continue
                    self.assertTrue(a.endswith(" " + kb_units.MARK), a)
                    self.assertEqual(a + ", not used by any tab", b)
                    self.assertNotIn(kb_citations.find(a)[-1][0], {row for table, row in rows})
                    changed += 1
        self.assertEqual(1, changed)
        code, out, err = run("unit", "table-01-fact", "--used", "--area", "Linked SA", "--knowledge", self.knowledge)
        self.assertEqual((0, ""), (code, err))
        self.assertEqual(kb_units.unit_text(db, "table-01-fact", used=True), out)
        lines = out.split("\n")
        self.assertEqual("rows the document must cover: 9 in this unit, each on a line that ends with REQUIRED. To cite a row, "
                         "copy the marker in square brackets at the end of its line exactly.", lines[2])
        self.assertIn("  - shown to report authors as: Region; in presentation table: Facts "
                      "[kb:linked-estate::pres::Linked SA.Facts.Region] REQUIRED, not used by any tab", lines)
        code, part, err = run("unit", "table-01-fact", "--area", "Linked SA", "--used", "--part", "1", "--knowledge", self.knowledge)
        self.assertEqual((0, out), (code, part))

    def test_the_required_rows_with_used_are_every_required_row_and_the_used_count_is_those_a_tab_uses(self):
        db = self.area()
        rows = kb_areas.used_rows(db)
        everything = kb_units.required_rows(db)
        self.assertEqual(everything, kb_units.required_rows(db, used=True))
        wanted = [(unit, table, row) for unit, table, row in everything if (table, row) in rows]
        self.assertEqual(len(everything) - 1, len(wanted))
        by_unit = {}
        for unit, table, row in wanted:
            by_unit[unit] = by_unit.get(unit, 0) + 1
        self.assertEqual({u.id: u.used for u in kb_units.units(db, used=True) if u.used}, by_unit)

    def test_without_used_the_units_are_what_the_fixture_says(self):
        with open(os.path.join(FIXTURES, "units.csv"), "r", encoding="utf-8", newline="") as handle:
            wanted = [row for row in csv.DictReader(handle) if row["subject_area"] == "Linked SA"]
        db = self.area()
        self.assertEqual([(row["unit_id"], row["required_rows"], row["parts"]) for row in wanted],
                         [(u.id, str(u.required), str(u.parts)) for u in kb_units.units(db)])

    def test_the_command_used_prints_the_tabs_the_reports_the_counts_and_what_is_left_out(self):
        code, out, err = run("used", "--area", "Linked SA", "--knowledge", self.knowledge)
        self.assertEqual((0, ""), (code, err))
        lines = out.split("\n")
        self.assertEqual('used: what the tabs use of the subject area "Linked SA"', lines[0])
        self.assertIn("- rows of the Slice that a tab uses (used_rows): 113", lines)
        self.assertIn("- presentation columns of the subject area that a tab uses (presentation_columns_used): 6", lines)
        self.assertFalse([line for line in lines if "why_nothing" in line])
        at = lines.index("## The tabs the start came from: each dashboard page that places a report with a column linked "
                         "to the subject area.")
        self.assertEqual([
            "rows: 3",
            "- dashboard: Dash One; tab: page c; reports on it that use the subject area: 1; presentation columns they "
            "use: 6; folder: dash-one/page-c [kb:linked-estate::cat::shared/dash one/page c]",
            "- dashboard: Dash One; tab: page a; reports on it that use the subject area: 2; presentation columns they "
            "use: 6; folder: dash-one/page-a [kb:linked-estate::cat::shared/dash one/page a]",
            "- dashboard: Dash: Two / with a very long name that goes past forty characters; tab: page x; reports on it "
            "that use the subject area: 2; presentation columns they use: 6; folder: "
            "dash-two-with-a-very-long-name-that-goes-past-forty-characters/page-x [kb:linked-estate::cat::shared/dash two/page x]",
        ], lines[at + 2:at + 6])
        self.assertIn("- report: every outcome; catalog path: `shared/linked/every outcome`; tabs that place it: 3; "
                      "presentation columns of the subject area it uses: 6; calculations on the subject area: 5 "
                      "[kb:linked-estate::cat::shared/linked/every outcome]", lines)
        self.assertIn("- table: presentation_columns; rows in the Slice: 7; of which a tab uses: 6", lines)
        self.assertIn("- table: lineage; rows in the Slice: 6; of which a tab uses: 5", lines)
        self.assertIn("- None: every report with a column linked to this subject area is placed on a tab.", lines)
        self.assertIn("- None: every presentation table of the subject area has a column that a tab uses.", lines)
        at = lines.index("## Left out: the presentation columns of the subject area that no tab uses.")
        self.assertEqual(["rows: 1", "- presentation table: Facts; presentation column: Region "
                          "[kb:linked-estate::pres::Linked SA.Facts.Region]"], lines[at + 2:at + 4])
        # Every citation it prints names a row of the area database.
        db = self.area()
        ids = {row[0] for row in db.execute("SELECT id FROM kb_ids")}
        cited = [row for _, row, closed in kb_citations.citations(out) if closed]
        self.assertGreater(len(cited), 6)
        self.assertEqual([], [row for row in cited if row not in ids])

    def test_wrong_usage_is_refused(self):
        code, out, err = run("used", "--knowledge", self.knowledge)
        self.assertEqual(2, code)
        self.assertIn("--area", err)
        code, out, err = run("used", "extra", "--area", "Linked SA", "--knowledge", self.knowledge)
        self.assertEqual(2, code)
        self.assertIn("used takes no other argument", err)
        code, out, err = run("used", "--help")
        self.assertEqual((0, ""), (code, err))
        self.assertIn("usage: python tools/kb.py used --area", out)
        # A database that was cut before it held what the tabs use says what to do.
        run("load", "--knowledge", self.knowledge)
        for argv in (["units", "--used"], ["unit", "overview", "--used"], ["used"]):
            code, out, err = run(*(argv + ["--database", self.paths.database]))
            self.assertEqual(2, code, argv)
            self.assertIn("kb_used", err)


class WiderEstateTest(UsedCase):
    change = staticmethod(wider)

    def test_a_report_on_two_subject_areas_gives_each_only_its_own_columns(self):
        linked = self.area("Linked SA")
        self.assert_part_of_the_slice(linked)
        # Region is now used: by the report "two areas", which two pages place.
        self.assertIn((P + "Linked SA.Facts.Region", "linked from 1 report column(s) of 1 report(s) placed on 2 tab(s)"),
                      self.start(linked, "presentation_columns"))
        self.assertEqual(7, len(self.used(linked, "presentation_columns")))
        self.assertEqual([], [row for row in self.used(linked, "presentation_columns") + self.used(linked, "presentation_tables")
                              + self.used(linked, "presentation_subject_areas") if "Other SA" in row])
        self.assertEqual("5", self.facts(linked)["tabs"])
        other = self.area("Other SA")
        self.assert_part_of_the_slice(other)
        self.assertEqual([P + "Other SA.Things.Derived"], self.used(other, "presentation_columns"))
        self.assertEqual([P + "Other SA.Things"], self.used(other, "presentation_tables"))
        self.assertEqual([P + "Other SA"], self.used(other, "presentation_subject_areas"))

    def test_a_link_by_ignoring_letter_case_counts_and_a_report_on_two_pages_is_one_report(self):
        other = self.area("Other SA")
        self.assertEqual([(P + "Other SA.Things.Derived", "linked from 1 report column(s) of 1 report(s) placed on 2 tab(s)")],
                         self.start(other, "presentation_columns"))
        facts = self.facts(other)
        self.assertEqual(("2", "1", "1", "2"), tuple(facts[k] for k in ("tabs", "reports_on_tabs", "presentation_columns_used",
                                                                         "presentation_columns")))
        self.assertEqual([C + "shared/dash one/page b", C + "shared/dash one/page two"], self.used(other, "dashboard_pages"))
        self.assertEqual([C + "shared/x/two areas"], self.used(other, "analyses"))

    def test_a_calculation_and_a_report_on_no_page_are_not_in_the_start_and_are_counted(self):
        other = self.area("Other SA")
        self.assertNotIn(P + "Other SA.Things.Plain", self.used(other, "presentation_columns"))
        facts = self.facts(other)
        self.assertEqual("1", facts["calculated_report_columns_on_tabs"])
        self.assertEqual("1", facts["reports_on_no_tab"])
        self.assertEqual("1", facts["presentation_columns_only_reports_on_no_tab_use"])
        # The report on no page is in the Slice (the as-is document describes it) and not in what the tabs use.
        self.assertEqual(1, other.execute("SELECT count(*) FROM analyses WHERE name = 'loose'").fetchone()[0])
        self.assertNotIn(C + "shared/x/loose", self.used(other, "analyses"))
        code, out, err = run("used", "--area", "Other SA", "--knowledge", self.knowledge)
        self.assertEqual((0, ""), (code, err))
        self.assertIn("- report: loose; catalog path: `shared/x/loose`; presentation columns of the subject area it uses: 1 "
                      "[kb:linked-estate::cat::shared/x/loose]", out)
        self.assertIn("- presentation table: Things; presentation column: Plain; reports on no tab that use it: 1 "
                      "[kb:linked-estate::pres::Other SA.Things.Plain]", out)
        self.assertIn("- dashboard: Dash One; tab: page two; reports on it that use the subject area: 1; presentation "
                      "columns they use: 1; folder: dash-one/page-two [kb:linked-estate::cat::shared/dash one/page two]", out)

    def test_the_walk_brings_the_columns_that_the_formula_of_a_used_column_names(self):
        other = self.area("Other SA")
        log = dict(other.execute("SELECT query, rows FROM kb_used_log").fetchall())
        self.assertEqual(1, log["scope-2-1-named-in-formulas"], "the existing stage follows the formula")
        columns = self.used(other, "logical_columns")
        self.assertIn(B + "Linked BM.Third.Base", columns)
        self.assertEqual([(B + "Linked BM.Other.Derived", "behind 1 presentation column(s) that a tab uses")],
                         self.start(other, "logical_columns"))
        # As in the Slice, a logical table with a column in use is used whole.
        self.assertEqual([B + "Linked BM.Other", B + "Linked BM.Third"], self.used(other, "logical_tables"))
        self.assertIn(B + "Linked BM.Third.Extra", columns)
        self.assertIn(B + "Linked BM.Other.Plain", columns)

    def test_a_subject_area_no_tab_uses_has_nothing_used_and_says_why(self):
        for name, why in (
                ("Empty SA", "no report is built on this subject area"),
                ("Calc SA", "1 report(s) are built on this subject area and none of their columns is linked to a "
                            "presentation column of it"),
                ("Loose SA", "1 report(s) have a column linked to this subject area and no dashboard page places any of them")):
            db = self.area(name)
            self.assertEqual((0, 0), (db.execute("SELECT count(*) FROM kb_used").fetchone()[0],
                                      db.execute("SELECT count(*) FROM kb_used_start").fetchone()[0]), name)
            self.assertEqual(why, self.facts(db)["why_nothing"], name)
            self.assertEqual("0", self.facts(db)["used_rows"])
            found = kb_units.units(db, used=True)
            self.assertEqual([0] * len(found), [u.used for u in found], name)
            self.assertEqual([u.required for u in kb_units.units(db)], [u.required for u in found], name)
            self.assertGreater(sum(u.required for u in found), 0, name)
            self.assertEqual(kb_units.required_rows(db), kb_units.required_rows(db, used=True))
            code, out, err = run("used", "--area", name, "--knowledge", self.knowledge)
            self.assertEqual((0, ""), (code, err))
            self.assertIn("- why no row is used; empty when rows are used (why_nothing): " + why, out)
            self.assertIn("- None: no dashboard page places a report with a column linked to this subject area.", out)
            self.assertIn("## Left out: the presentation tables of the subject area with no column that a tab uses.\n", out)
            self.assertIn("- presentation table: T; columns: 1 [kb:%s%s.T]" % (P, name), out)
        code, out, err = run("units", "--used", "--area", "Empty SA", "--knowledge", self.knowledge)
        self.assertEqual((0, ""), (code, err))
        self.assertIn("; of them a tab uses: 0\n", out)
        self.assertIn(", 0 used) ", out)
        code, out, err = run("unit", "overview", "--used", "--area", "Empty SA", "--knowledge", self.knowledge)
        self.assertEqual((0, ""), (code, err))
        self.assertTrue(all(line.endswith(", not used by any tab") for line in out.split("\n")
                            if line.endswith(kb_units.MARK) or line.endswith("not used by any tab")))
        self.assertIn("[kb:%sEmpty SA.T] REQUIRED, not used by any tab\n" % P, out)
        self.assertNotIn(" REQUIRED\n", out)


def text_uses(folder):
    """The catalog estate with the extractor's list of the presentation columns named inside texts, as planned:
    a prompt of the report "every outcome" (on three pages) names Region, which no report column is linked to; a
    filter of it names a column the extractor could not link; a report on no page names Amount."""
    report_id = C + "shared/linked/every outcome"
    header, rows = kb_store.read_csv(os.path.join(folder, "manifest.csv"))
    rows = [[key, value + " " + TEXT_USES if key == "tables" else value] for key, value in rows]
    with open(os.path.join(folder, "manifest.csv"), "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, quoting=csv.QUOTE_ALL, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
    with open(os.path.join(folder, TEXT_USES + ".csv"), "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, quoting=csv.QUOTE_ALL, lineterminator="\n")
        writer.writerow(["row_id", "owner_table", "owner_id", "analysis_id", "presentation_column_id", "resolution"])
        writer.writerow([report_id + "#prompt0#use0", "analysis_prompts", report_id + "#prompt0", report_id,
                         P + "Linked SA.Facts.Region", "case_normalised"])
        writer.writerow([report_id + "#filter0#use0", "analysis_filters", report_id + "#filter0", report_id, "", "unresolved"])
        writer.writerow([C + "shared/x/nowhere#filter0#use0", "analysis_filters", C + "shared/x/nowhere#filter0",
                         C + "shared/x/nowhere", P + "Linked SA.Facts.Amount", "exact"])


class TextUsesTest(UsedCase):
    """When the Knowledge Base has the table the guarded queries need, they are run."""
    change = staticmethod(text_uses)

    def test_a_column_named_only_in_a_prompt_of_a_report_on_a_tab_is_used(self):
        db = self.area()
        self.assert_part_of_the_slice(db)
        self.assertIn((P + "Linked SA.Facts.Region",
                       "named in 1 formula(s), filter(s) or prompt(s) of 1 report(s) or prompt(s) placed on 3 tab(s)"),
                      self.start(db, "presentation_columns"))
        self.assertEqual(7, len(self.used(db, "presentation_columns")))
        # The columns named in texts are found before their tables, so the reason a table is used counts them.
        self.assertEqual([(P + "Linked SA.Facts", "holds 7 presentation column(s) that a tab uses")],
                         self.start(db, "presentation_tables"))
        log = dict(db.execute("SELECT query, rows FROM kb_used_log").fetchall())
        self.assertEqual(1, log["use-1-1-columns-on-tabs-named-in-texts"])
        facts = self.facts(db)
        self.assertEqual([], [key for key in facts if key.startswith("not_run:")])
        self.assertEqual(("1", "1", "1"), tuple(facts[k] for k in ("named_in_texts_on_tabs",
                                                                   "presentation_columns_named_only_in_texts",
                                                                   "named_in_texts_not_linked")))
        # Amount keeps the reason it had: a report column is linked to it.
        self.assertEqual("linked from 3 report column(s) of 3 report(s) placed on 3 tab(s)",
                         dict(self.start(db, "presentation_columns"))[P + "Linked SA.Facts.Amount"])
        found = kb_units.units(db, used=True)
        self.assertEqual(23, sum(u.required for u in found), "Region is now required in the shared design as well")


class NoCatalogTest(UsedCase):
    @staticmethod
    def change(folder):
        for table in CATALOG:
            clear(folder, table)

    def test_an_estate_without_reports_has_nothing_used_and_says_why(self):
        db = self.area()
        self.assertEqual(0, db.execute("SELECT count(*) FROM kb_used").fetchone()[0])
        self.assertEqual("the Knowledge Base holds no report: the estate was extracted without a Web Catalog, or its "
                         "catalog has none", self.facts(db)["why_nothing"])
        self.assertEqual(kb_units.required_rows(db), kb_units.required_rows(db, used=True))
        self.assertEqual(0, sum(u.used for u in kb_units.units(db, used=True)))
        self.assertGreater(len(kb_units.required_rows(db)), 0)


class EngineTest(UsedCase):
    """What the engine does with the query files, whatever they say."""

    def queries(self):
        folder = os.path.join(tempfile.mkdtemp(prefix="kb-used-queries-", dir=self.work), "queries")
        shutil.copytree(kb_queries.FOLDER, folder)
        self.addCleanup(setattr, kb_queries, "FOLDER", kb_queries.FOLDER)
        kb_queries.FOLDER = folder
        return folder

    def note(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            kb_areas.open_area(self.paths, "Linked SA").close()
        return out.getvalue()

    def test_it_is_cut_again_when_a_use_query_changed(self):
        folder = self.queries()
        self.note()
        self.assertEqual("", self.note())
        for name in ("use-1-1-columns-on-tabs", "use-fact-1-what-the-tabs-use"):
            with open(os.path.join(folder, name + ".sql"), "a", encoding="utf-8") as handle:
                handle.write("\n")
            self.assertIn("cut it again", self.note(), name)
            self.assertEqual("", self.note())
        # A query the command used prints from is not part of the cut.
        with open(os.path.join(folder, "used-40-rows-by-table.sql"), "a", encoding="utf-8") as handle:
            handle.write("\n")
        self.assertEqual("", self.note())

    def test_a_use_query_that_names_a_row_outside_the_slice_stops_the_cut(self):
        folder = self.queries()
        with open(os.path.join(folder, "use-9-9-outside.sql"), "w", encoding="utf-8") as handle:
            handle.write("-- name: use-9-9-outside\n-- purpose: A row of another kind of thing.\n-- parameters: none\n"
                         "-- kind: use\n-- stage: 9\n-- order: 1\n"
                         "SELECT 'analyses' AS \"table\", row_id, 'because' AS why FROM analyses WHERE name = 'area not in estate'\n")
        code, out, err = run("slice", "--area", "Linked SA", "--knowledge", self.knowledge)
        self.assertEqual(2, code)
        self.assertIn("chose 1 row that the Slice of \"Linked SA\" does not hold", err)

    def test_without_a_use_query_nothing_is_used(self):
        folder = self.queries()
        for name in os.listdir(folder):
            if name.startswith("use-"):
                os.remove(os.path.join(folder, name))
        with contextlib.redirect_stdout(io.StringIO()):
            db = kb_areas.open_area(self.paths, "Linked SA")
        self.addCleanup(db.close)
        self.assertEqual([0, 0, 0, 0], [db.execute("SELECT count(*) FROM %s" % t).fetchone()[0]
                                        for t in ("kb_used", "kb_used_start", "kb_used_log", "kb_used_facts")])
        self.assertIn("- The area database holds no fact about what the tabs use: there is no query of kind use.",
                      kb_used.text(db))

    def test_a_block_longer_than_its_cap_says_how_many_rows_there_are(self):
        folder = self.queries()
        with open(os.path.join(folder, "used-99-capped.sql"), "w", encoding="utf-8") as handle:
            handle.write("-- name: used-99-capped\n-- purpose: Capped.\n-- parameters: none\n-- kind: used\n-- order: 99\n"
                         "-- cap: 2\nSELECT key AS fact FROM kb_used_facts ORDER BY rowid\n")
        with contextlib.redirect_stdout(io.StringIO()):
            db = kb_areas.open_area(self.paths, "Linked SA")
        self.addCleanup(db.close)
        self.assertTrue(kb_used.text(db).endswith(
            "\n## Capped.\nrows: 17. The first 2 are printed (the cap of this block is 2); the query used-99-capped "
            "gives them all.\n- fact: used_rows\n- fact: slice_rows\n"))


class UseQueryFilesTest(unittest.TestCase):
    def test_every_use_query_has_a_stage_and_gives_table_row_id_and_why(self):
        queries = kb_queries.of_kind(kb_areas.USE)
        self.assertEqual(5, len(queries))
        # Only the queries written ahead of the extractor's list of the columns named inside texts need a table.
        self.assertEqual({"use-1-1-columns-on-tabs-named-in-texts": [TEXT_USES], "use-fact-3-named-in-texts": [TEXT_USES]},
                         {q.name: kb_queries.needed_tables(q) for q in kb_queries.all_queries()
                          if kb_queries.needed_tables(q) and q.name.startswith("use")})
        for query in queries:
            self.assertTrue(kb_areas.stage_of(query), query.name)
            self.assertTrue(query.name.startswith("use-"), query.name)
            self.assertTrue(query.purpose.endswith("."), query.name)
            self.assertIn('AS "table"', query.sql, query.name)
            self.assertIn("AS why", query.sql, query.name)
            self.assertTrue(set(query.parameters) <= {"area"}, query.name)
        for query in kb_queries.of_kind(kb_areas.USE_FACT):
            self.assertTrue(query.name.startswith("use-fact-"), query.name)
        for query in kb_queries.of_kind(kb_used.KIND):
            self.assertEqual([], query.parameters, query.name)
            self.assertTrue(query.name.startswith("used-"), query.name)

    def test_the_command_is_listed(self):
        self.assertIn("used", [name for name, what, command in kb.COMMANDS])


if __name__ == "__main__":
    unittest.main()
