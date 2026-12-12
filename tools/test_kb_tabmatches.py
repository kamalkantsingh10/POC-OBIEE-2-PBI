"""Tests of tab-matches, and of check-matches on a tab without an FSD.
Run: python3 -m unittest discover -s tools -p "test_kb_tabmatches.py"

Two hand-made estates where the answer is known. tools/fixtures/catalog-estate (copied to a temporary
folder, so that nothing is written into the fixture) has every outcome of linking a report column to the
repository. The other is written here, for the cases the fixture does not have: a report placed twice, two
reports that share a column, two reports with the same name, a report on two subject areas, a reference to
a report that is not there, a page with only a dashboard prompt, two pages with the same folder name, and
names with quotes, commas and line breaks.
"""
import os
import re
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kb_matches  # noqa: E402
import kb_queries  # noqa: E402
import kb_tabmatches  # noqa: E402
import test_kb  # noqa: E402
from test_kb_matches import read, write, write_knowledge  # noqa: E402

FIXTURE = os.path.join(HERE, "fixtures", "catalog-estate", "knowledge")

P = "e::pres::SA.Facts."
L = "e::bmm::M.Fact."
D = "e::phys::S.F."
C = "e::cat::shared/"
BOARD = C + "board/dashboard layout"
TWIN = C + "twin/dashboard layout"
CLEAN, MIXED, PROMPT_ONLY, SAME_NAME = C + "board/clean", C + "board/mixed", C + "board/prompt only", C + "board/same name"
R1, R2, R3, R4 = C + "r/revenue by region", C + "r/edge cases", C + "r/two areas", C + "other/revenue by region"
REPORT_REF = "{com.siebel.analytics.web/dashboard/v1.1}reportRef"
PROMPT_REF = "{com.siebel.analytics.web/dashboard/v1.1}globalFilterView"
CAPTION = 'Net "Amount",\nEUR'
CALCULATION = '"Facts"."Amount" /\n "Facts"."Qty"'


def column(report, block, position, heading, formula, computed="false"):
    return ["%s#c%d.%d" % (report, block, position), report, "%s#criteria%d" % (report, block), str(position), heading, formula, computed]


def link(report, block, position, area, area_id, column_name, outcome, state="sourced"):
    ident = "%s#c%d.%d" % (report, block, position)
    return [ident + "#lineage", ident, area, area_id, P + column_name if column_name else "", outcome,
            L + column_name if column_name and state == "sourced" else "", D + column_name.upper() if column_name and state == "sourced" else "",
            state if column_name else ""]


TABLES = {
    "presentation_columns": (["row_id", "name", "logical_column_id"], [
        [P + "Amount", "Amount", L + "Amount"], [P + "Region", "Region", L + "Region"], [P + "Qty", "Qty", L + "Qty"]]),
    "logical_columns": (["row_id", "is_measure", "derived_expr_text", "derived_expr_refs"], [
        [L + "Amount", "true", "", ""], [L + "Region", "false", "", ""], [L + "Qty", "true", "", ""]]),
    "lineage": (["row_id", "presentation_column_id", "physical_column_id"], [
        [P + "Amount#1", P + "Amount", D + "AMOUNT"], [P + "Region#1", P + "Region", D + "REGION"], [P + "Qty#1", P + "Qty", D + "QTY"]]),
    "lts_column_map": (["row_id", "logical_column_id", "physical_column_id"], [
        [L + "src#map0", L + "Amount", D + "AMOUNT"], [L + "src#map1", L + "Region", D + "REGION"], [L + "src#map2", L + "Qty", D + "QTY"]]),
    "physical_columns": (["row_id"], [[D + "AMOUNT"], [D + "REGION"], [D + "QTY"]]),
    "dashboards": (["row_id", "name"], [[BOARD, 'Sales, "Big" Board'], [TWIN, "Twin"]]),
    "dashboard_pages": (["row_id", "dashboard_id", "position", "name", "catalog_path"], [
        [CLEAN, BOARD, "0", "Clean Page", "shared/board/clean"],
        [MIXED, BOARD, "1", "Mixed", "shared/board/mixed"],
        [PROMPT_ONLY, BOARD, "2", "Prompt Only", "shared/board/prompt only"],
        [SAME_NAME, BOARD, "3", "Same Name", "shared/board/same name"],
        [C + "twin/a b", TWIN, "0", "A b", "shared/twin/a b"],
        [C + "twin/a-b", TWIN, "1", "a-B", "shared/twin/a-b"]]),
    "dashboard_contents": (["row_id", "container_id", "position", "element", "reference", "resolution", "target_id"], [
        [CLEAN + "#item0", CLEAN, "0", PROMPT_REF, "/shared/prompts/year", "exact", C + "prompts/year"],
        [CLEAN + "#item1", CLEAN, "1", REPORT_REF, "/shared/r/revenue by region", "exact", R1],
        # In the file's order item10 comes before item2; the page's order is by the number.
        [MIXED + "#item0", MIXED, "0", REPORT_REF, "/shared/r/revenue by region", "exact", R1],
        [MIXED + "#item10", MIXED, "10", REPORT_REF, "/shared/r/two areas", "exact", R3],
        [MIXED + "#item2", MIXED, "2", REPORT_REF, "/shared/r/edge cases", "exact", R2],
        [MIXED + "#item3", MIXED, "3", REPORT_REF, "/SHARED/R/Revenue By Region", "case_normalised", R1],
        [MIXED + "#item4", MIXED, "4", REPORT_REF, "/shared/r/lost,\nreport", "unresolved", ""],
        [PROMPT_ONLY + "#item0", PROMPT_ONLY, "0", PROMPT_REF, "/shared/prompts/year", "exact", C + "prompts/year"],
        [SAME_NAME + "#item0", SAME_NAME, "0", REPORT_REF, "/shared/r/revenue by region", "exact", R1],
        [SAME_NAME + "#item1", SAME_NAME, "1", REPORT_REF, "/shared/other/revenue by region", "exact", R4]]),
    "analyses": (["row_id", "name", "catalog_path"], [
        [R1, "Revenue by Region", "shared/r/revenue by region"], [R2, "Edge, cases", "shared/r/edge cases"],
        [R3, "Two Areas", "shared/r/two areas"], [R4, "revenue BY region", "shared/other/revenue by region"]]),
    "analysis_criteria": (["row_id", "analysis_id", "position", "subject_area"], [
        [R1 + "#criteria0", R1, "0", '"SA"'], [R2 + "#criteria0", R2, "0", '"SA"'],
        [R3 + "#criteria0", R3, "0", '"SA"'], [R3 + "#criteria1", R3, "1", '"Other SA"'], [R4 + "#criteria0", R4, "0", '"SA"']]),
    "analysis_columns": (["row_id", "analysis_id", "criteria_id", "position", "heading", "formula", "is_computation"], [
        column(R1, 0, 0, "Region", '"Facts"."Region"'),
        column(R1, 0, 1, CAPTION, '"Facts"."Amount"'),
        column(R1, 0, 2, "", '"facts"."QTY"'),
        column(R2, 0, 0, "Amount again", '"Facts"."Amount"'),
        column(R2, 0, 1, "", '"Facts"."Gone"'),
        column(R2, 0, 2, "Price", CALCULATION),
        column(R2, 0, 3, "", ""),
        column(R2, 0, 4, "Upload", "XSA('u'.'d').\"C\".\"X\""),
        column(R2, 0, 5, "No link row", '"Facts"."Region"'),
        column(R2, 0, 6, "Typed as a computation", '"Facts"."Missing"', "true"),
        column(R3, 0, 0, "", '"Facts"."Amount"'),
        column(R3, 1, 0, "", '"Facts"."Amount"'),
        column(R4, 0, 0, "", '"Facts"."Region"')]),
    "report_lineage": (["row_id", "analysis_column_id", "subject_area", "subject_area_id", "presentation_column_id", "resolution",
                        "logical_column_id", "physical_column_id", "source_state"], [
        link(R1, 0, 0, '"SA"', "e::pres::SA", "Region", "exact"),
        link(R1, 0, 1, '"SA"', "e::pres::SA", "Amount", "exact"),
        link(R1, 0, 2, '"SA"', "e::pres::SA", "Qty", "case_normalised"),
        link(R2, 0, 0, '"SA"', "e::pres::SA", "Amount", "exact"),
        link(R2, 0, 1, '"SA"', "e::pres::SA", "", "unresolved"),
        link(R2, 0, 2, '"SA"', "e::pres::SA", "", "not_a_column_reference"),
        link(R2, 0, 3, '"SA"', "e::pres::SA", "", "not_a_column_reference"),
        link(R2, 0, 4, '"SA"', "e::pres::SA", "", "outside_semantic_model"),
        link(R2, 0, 6, '"SA"', "e::pres::SA", "", "unresolved"),
        link(R3, 0, 0, '"SA"', "e::pres::SA", "Amount", "exact"),
        link(R3, 1, 0, '"Other SA"', "", "", "unresolved"),
        link(R4, 0, 0, '"SA"', "e::pres::SA", "Region", "exact")]),
}
NO_CATALOG = ["dashboards", "dashboard_pages", "dashboard_contents", "analyses", "analysis_criteria", "analysis_columns", "report_lineage"]
BOARD_FOLDER = "sales-big-board"


def records(path):
    return kb_matches.parse_csv(read(path).decode("utf-8"), path)


class Case(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shared = tempfile.mkdtemp(prefix="kbtab-kb-")
        cls.knowledge = os.path.join(cls.shared, "knowledge")
        write_knowledge(cls.knowledge, TABLES)
        cls.fixture = os.path.join(cls.shared, "fixture", "knowledge")
        shutil.copytree(os.path.join(FIXTURE, "full", "csv"), os.path.join(cls.fixture, "full", "csv"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.shared, True)

    def setUp(self):
        self.artifacts = tempfile.mkdtemp(prefix="kbtab-")
        self.addCleanup(shutil.rmtree, self.artifacts, True)

    def folder(self, tab):
        return os.path.join(self.artifacts, "dashboards", *tab.split("/"))

    def kb(self, command, *argv, **named):
        return test_kb.run(command, *(list(argv) + ["--knowledge", named.get("knowledge", self.knowledge), "--artifacts", self.artifacts]))

    def tab_matches(self, tab, **named):
        return self.kb("tab-matches", "--tab", tab, **named)

    def check(self, tab, **named):
        return self.kb("check-matches", "--tab", tab, **named)

    def matches(self, tab):
        rows = records(os.path.join(self.folder(tab), "matches.csv"))
        self.assertEqual(kb_matches.MATCHES_COLUMNS, rows[0])
        return rows[1:]

    def items(self, tab):
        rows = records(os.path.join(self.folder(tab), "fsd_items.csv"))
        self.assertEqual(kb_matches.ITEMS_COLUMNS, rows[0])
        return rows[1:]

    def findings(self, tab):
        return ["%s %s %s %s %s" % (row[0], row[2], row[3], row[4], row[5])
                for row in records(os.path.join(self.folder(tab), "check.csv"))[1:]]


class FixtureTest(Case):
    """tools/fixtures/catalog-estate: dashboard "Dash One" with the pages a, b and c, and two more dashboards."""

    def tab_matches(self, tab):
        return Case.tab_matches(self, tab, knowledge=self.fixture)

    def test_one_row_per_column_of_every_report_on_the_page(self):
        code, out, err = self.tab_matches("dash-one/page-a")
        self.assertEqual((0, ""), (code, err))
        rows = self.matches("dash-one/page-a")
        every = "linked-estate::cat::shared/linked/every outcome"
        pres = "linked-estate::pres::Linked SA.Facts."
        expected = [("every-outcome-c0-0", pres + "Amount", "100", "proposed"), ("every-outcome-c0-1", pres + "Quantity", "100", "proposed"),
                    ("every-outcome-c0-2", pres + "Margin", "100", "proposed"), ("every-outcome-c0-3", "", "0", "unmatched"),
                    ("every-outcome-c0-4", "", "0", "unmatched"), ("every-outcome-c0-5", "", "0", "unmatched"),
                    ("every-outcome-c0-6", pres + "Quantity", "100", "proposed"), ("every-outcome-c0-7", "", "0", "unmatched"),
                    ("every-outcome-c0-8", "", "0", "unmatched"), ("every-outcome-c0-9", pres + "Note", "100", "proposed"),
                    ("every-outcome-c0-10", pres + "REGION", "100", "proposed"), ("every-outcome-c0-11", "", "0", "unmatched"),
                    ("every-outcome-c0-12", "", "0", "unmatched"), ("every-outcome-c0-13", pres + "Unbound", "100", "proposed"),
                    ("every-outcome-c0-14", "", "0", "unmatched"), ("area-in-other-case-c0-0", pres + "Amount", "100", "proposed")]
        self.assertEqual(expected, [(row[0], row[3], row[4], row[6]) for row in rows],
                         "the page's order (item 10 after item 2), then each report's order (column 10 after column 9)")
        self.assertEqual({""}, {row[1] for row in rows}, "no anchor: there is no FSD")
        by_item = {row[0]: row for row in rows}
        self.assertEqual("Amount", by_item["every-outcome-c0-0"][2], "no caption typed: the default, the column's name")
        self.assertEqual("existing report: report column %s#c0.0 of report \"shared/linked/every outcome\" uses this column; "
                         "its formula is `\"Facts\".\"Amount\"`, and the names match as written; the report gives no caption "
                         "of its own, so the text is the column's name." % every, by_item["every-outcome-c0-0"][5])
        self.assertIn("the names match only when letter case is ignored", by_item["every-outcome-c0-1"][5])
        self.assertIn("(report_lineage resolution: unresolved); its formula is `\"Facts\".\"Missing\"`", by_item["every-outcome-c0-3"][5])
        self.assertEqual('"Facts"."Amount" * 2', by_item["every-outcome-c0-4"][2], "no caption and no column: the formula")
        self.assertIn("the columns named inside it were not looked for (report_lineage resolution: not_a_column_reference); "
                      "its formula is `\"Facts\".\"Amount\" * 2`", by_item["every-outcome-c0-4"][5])
        self.assertIn("an uploaded dataset, which was never in the repository (report_lineage resolution: "
                      "outside_semantic_model)", by_item["every-outcome-c0-5"][5])
        self.assertIn("the report column has no formula (report_lineage resolution: not_a_column_reference).",
                      by_item["every-outcome-c0-7"][5])
        self.assertEqual("(no caption and no formula)", by_item["every-outcome-c0-7"][2])
        self.assertIn("the repository records no database column for it", by_item["every-outcome-c0-13"][5])
        self.assertIn("matches:    16 rows (8 proposed, 8 unmatched)", out)
        self.assertIn("  unmatched, not_a_column_reference: 6\n  unmatched, outside_semantic_model: 1\n  unmatched, unresolved: 1\n", out)
        self.assertIn("the page has 2 dashboard prompts", out)

    def test_the_items_name_the_page_and_say_what_each_column_is(self):
        self.tab_matches("dash-one/page-a")
        items = self.items("dash-one/page-a")
        self.assertEqual(["page", "replaces", "", "Dash One / page a", "linked-estate::cat::shared/dash one/page a"], items[0])
        self.assertEqual(17, len(items))
        kinds = {row[0]: row[1] for row in items}
        self.assertEqual("attribute", kinds["every-outcome-c0-0"], "its logical column is not a measure")
        self.assertEqual("calculation", kinds["every-outcome-c0-4"])
        self.assertEqual("not_known", kinds["every-outcome-c0-3"], "not linked, and not a calculation: nothing is guessed")
        self.assertEqual("not_known", kinds["every-outcome-c0-13"], "linked to a column that has no logical column")
        self.assertEqual([row[0] for row in items[1:]], [row[0] for row in self.matches("dash-one/page-a")])
        source = read(os.path.join(self.folder("dash-one/page-a"), "source.md")).decode("utf-8")
        self.assertTrue(source.startswith("Matches: from the reports placed on the tab (no FSD)"))
        self.assertIn('Dashboard page: "Dash One" / "page a" [kb:linked-estate::cat::shared/dash one/page a]\n', source)
        self.assertIn('- "every outcome" [kb:linked-estate::cat::shared/linked/every outcome], 15 columns\n', source)
        self.assertIn("Report columns: 16 (8 proposed, 8 unmatched)\n", source)

    def test_the_check_runs_without_an_fsd_and_fails_what_reaches_no_database_table(self):
        self.tab_matches("dash-one/page-a")
        code, out, err = Case.check(self, "dash-one/page-a", knowledge=self.fixture)
        self.assertEqual((3, ""), (code, err))
        self.assertEqual(["derived_column matches.csv 3 every-outcome-c0-2 linked-estate::pres::Linked SA.Facts.Margin",
                          "no_physical_source matches.csv 10 every-outcome-c0-9 linked-estate::pres::Linked SA.Facts.Note",
                          "no_physical_source matches.csv 14 every-outcome-c0-13 linked-estate::pres::Linked SA.Facts.Unbound"],
                         self.findings("dash-one/page-a"))
        self.assertIn("(source.md, fsd_items.csv, matches.csv)", out)
        self.assertIn("compared with 2 reports (16 report columns)", out)
        self.assertIn("each of the page's 16 report columns was looked for in matches.csv", out)

    def test_a_long_dashboard_name_and_the_other_pages(self):
        long_tab = "dash-two-with-a-very-long-name-that-goes-past-forty-characters/page-x"
        code, out, err = self.tab_matches("Dash: Two - with a very long name that goes past forty characters/Page X")
        self.assertEqual((0, ""), (code, err))
        self.assertEqual(16, len(self.matches(long_tab)))
        self.assertEqual("area-without-quotes-c0-0", self.matches(long_tab)[-1][0])
        self.assertEqual(0, self.tab_matches("dash-one/page-c")[0])
        self.assertEqual(15, len(self.matches("dash-one/page-c")))

    def test_a_page_with_no_report_writes_nothing_and_is_exit_3(self):
        for tab, said in [("dash-one/page-b", "none of the Knowledge Base is placed on this page"),
                          ("other/page-z", "the page places /shared/elsewhere/not ours, which is not in the Knowledge Base (exact)")]:
            code, out, err = self.tab_matches(tab)
            self.assertEqual((3, ""), (code, err), tab)
            self.assertIn(said, out)
            self.assertIn("Nothing was written", out)
            self.assertFalse(os.path.exists(self.folder(tab)), "not even the folder")

    def test_the_list_names_every_tab_by_its_folder_names(self):
        self.tab_matches("dash-one/page-c")
        write(os.path.join(self.folder("dash-one/page-b"), "fsd.docx"), "x")
        code, out, err = self.kb("tab-matches", "--list", knowledge=self.fixture)
        self.assertEqual((0, ""), (code, err))
        self.assertIn("tabs: 5 dashboard pages", out)
        self.assertIn('dash-one/page-a  "Dash One" / "page a" [kb:linked-estate::cat::shared/dash one/page a]  reports: 2  (nothing written)\n', out)
        self.assertIn("dash-one/page-b  ", out)
        self.assertIn("reports: 0  (has an FSD)\n", out)
        self.assertIn("reports: 1  (matches from reports)\n", out)
        self.assertLess(out.index("dash-one/page-b"), out.index("dash-one/page-a"), "in the dashboard's order: b is page 1, a page 10")


class EdgeTest(Case):
    MIXED = BOARD_FOLDER + "/mixed"
    CLEAN = BOARD_FOLDER + "/clean-page"

    def test_a_report_placed_twice_is_taken_once_and_two_reports_may_share_a_column(self):
        code, out, err = self.tab_matches(self.MIXED)
        self.assertEqual((0, ""), (code, err))
        rows = self.matches(self.MIXED)
        self.assertEqual(["revenue-by-region-c0-0", "revenue-by-region-c0-1", "revenue-by-region-c0-2",
                          "edge-cases-c0-0", "edge-cases-c0-1", "edge-cases-c0-2", "edge-cases-c0-3", "edge-cases-c0-4",
                          "edge-cases-c0-5", "edge-cases-c0-6", "two-areas-c0-0", "two-areas-c1-0"], [row[0] for row in rows],
                         "the report at place 0 and again at 3 is there once; place 10 comes after place 2")
        self.assertEqual(3, [row[3] for row in rows].count(P + "Amount"), "one row for each report column that uses Amount")
        self.assertIn('reports:    3: "Revenue by Region" (3 columns), "Edge, cases" (7 columns), "Two Areas" (2 columns)', out)
        self.assertIn("note:       the page places /shared/r/lost, report, which is not in the Knowledge Base (unresolved); "
                      "its columns are not in the matches.", out)
        source = read(os.path.join(self.folder(self.MIXED), "source.md")).decode("utf-8")
        self.assertIn("whose columns are therefore not in matches.csv: 1\n- /shared/r/lost, report (unresolved)\n", source)

    def test_every_outcome_of_the_link_is_said_and_nothing_is_guessed(self):
        self.tab_matches(self.MIXED)
        rows = {row[0]: row for row in self.matches(self.MIXED)}
        kinds = {row[0]: row[1] for row in self.items(self.MIXED)}
        self.assertEqual(("Amount again", P + "Amount", "100", "proposed", "measure"),
                         (rows["edge-cases-c0-0"][2], rows["edge-cases-c0-0"][3], rows["edge-cases-c0-0"][4], rows["edge-cases-c0-0"][6],
                          kinds["edge-cases-c0-0"]))
        self.assertEqual("attribute", kinds["revenue-by-region-c0-0"])
        for item, text, kind, reason in [
                ("edge-cases-c0-1", '"Facts"."Gone"', "not_known", "the subject area has no presentation column with those names "
                                                                   "(report_lineage resolution: unresolved)"),
                ("edge-cases-c0-2", "Price", "calculation", "(report_lineage resolution: not_a_column_reference); its formula is `%s`." % CALCULATION),
                ("edge-cases-c0-3", "(no caption and no formula)", "not_known", "the report column has no formula"),
                ("edge-cases-c0-4", "Upload", "not_known", "(report_lineage resolution: outside_semantic_model)"),
                ("edge-cases-c0-5", "No link row", "not_known", "the Knowledge Base has no row that links this report column to "
                                                                "the repository (report_lineage resolution: no row)"),
                ("edge-cases-c0-6", "Typed as a computation", "calculation", "(report_lineage resolution: unresolved)"),
                ("two-areas-c1-0", '"Facts"."Amount"', "not_known", 'the subject area the report names, "Other SA", is not in the repository')]:
            row = rows[item]
            self.assertEqual((text, "", "0", "unmatched", kind), (row[2], row[3], row[4], row[6], kinds[item]), item)
            self.assertIn(reason, row[5], item)
            self.assertTrue(row[5].startswith("existing report: report column %s#c" % (R3 if item.startswith("two") else R2)), item)
        self.assertEqual(P + "Amount", rows["two-areas-c0-0"][3], "the same formula in the block on the subject area that has it")

    def test_a_calculation_proposes_the_columns_its_formula_names_when_the_extractor_found_them(self):
        knowledge = os.path.join(self.artifacts, "with-uses", "knowledge")
        column = R2 + "#c0.2"
        uses = (["row_id", "owner_table", "owner_id", "position", "analysis_id", "presentation_column_id", "resolution"], [
            [column + "#formula#use0", "analysis_columns", column, "0", R2, P + "Amount", "exact"],
            [column + "#formula#use1", "analysis_columns", column, "1", R2, P + "Qty", "case_normalised"],
            [column + "#formula#use2", "analysis_columns", column, "2", R2, "", "unresolved"],
            [column + "#formula#use3", "analysis_columns", column, "3", R2, P + "Amount", "exact"]])
        write_knowledge(knowledge, dict(TABLES, report_column_uses=uses))
        code, out, err = self.tab_matches(self.MIXED, knowledge=knowledge)
        self.assertEqual(0, code, err)
        rows = [row for row in self.matches(self.MIXED) if row[0] == "edge-cases-c0-2"]
        # One row per column named, each once, in the order the formula first names them; the unresolved name adds none.
        self.assertEqual([(P + "Amount", "90", "proposed"), (P + "Qty", "90", "proposed")], [(r[3], r[4], r[6]) for r in rows])
        self.assertIn("is a calculation, its formula is `%s`; it is computed from 2 columns the formula names, of which this "
                      "is one, [kb:%sAmount] (named 2 times" % (CALCULATION, P), rows[0][5])
        self.assertEqual("calculation", {row[0]: row[1] for row in self.items(self.MIXED)}["edge-cases-c0-2"])
        # A calculation nothing linked stays unmatched, as without the table.
        other = [row for row in self.matches(self.MIXED) if row[0] == "edge-cases-c0-6"]
        self.assertEqual([("", "0", "unmatched")], [(r[3], r[4], r[6]) for r in other])
        code, out, err = self.check(self.MIXED, knowledge=knowledge)
        self.assertNotIn("edge-cases-c0-2", out + read(os.path.join(self.folder(self.MIXED), "check.csv")).decode("utf-8"))

    def test_a_column_linked_only_when_case_is_ignored_and_a_column_with_no_caption(self):
        self.tab_matches(self.CLEAN)
        row = self.matches(self.CLEAN)[2]
        self.assertEqual(["revenue-by-region-c0-2", "", "Qty", P + "Qty", "100"], row[:5])
        self.assertIn("its formula is `\"facts\".\"QTY\"`, and the names match only when letter case is ignored; the report "
                      "gives no caption of its own, so the text is the column's name.", row[5])

    def test_names_with_quotes_commas_and_line_breaks_are_written_as_csv(self):
        self.tab_matches(self.CLEAN)
        text = read(os.path.join(self.folder(self.CLEAN), "matches.csv")).decode("utf-8")
        self.assertIn('"revenue-by-region-c0-1","","Net ""Amount"",\nEUR","%sAmount","100","existing report: ' % P, text)
        self.assertEqual(CAPTION, self.matches(self.CLEAN)[1][2], "and read back as it was")
        self.assertEqual(["page", "replaces", "", 'Sales, "Big" Board / Clean Page', CLEAN], self.items(self.CLEAN)[0])
        self.assertNotIn("\r", text)
        self.assertTrue(text.endswith('"proposed"\n'))

    def test_two_reports_with_the_same_name_are_told_apart_by_their_catalog_paths(self):
        code, out, err = self.tab_matches(BOARD_FOLDER + "/same-name")
        self.assertEqual((0, ""), (code, err))
        self.assertEqual(["shared-r-revenue-by-region-c0-0", "shared-r-revenue-by-region-c0-1", "shared-r-revenue-by-region-c0-2",
                          "shared-other-revenue-by-region-c0-0"], [row[0] for row in self.matches(BOARD_FOLDER + "/same-name")])

    def test_a_page_with_only_a_dashboard_prompt_writes_nothing(self):
        code, out, err = self.tab_matches(BOARD_FOLDER + "/prompt-only")
        self.assertEqual((3, ""), (code, err))
        self.assertIn("none of the Knowledge Base is placed on this page; it places 1 dashboard prompt", out)
        self.assertFalse(os.path.exists(self.folder(BOARD_FOLDER + "/prompt-only")))

    def test_the_page_is_found_by_folder_names_and_an_unknown_or_doubtful_one_is_exit_2(self):
        self.assertEqual(0, self.tab_matches('Sales, "Big" Board/Clean Page')[0], "names are turned into folder names")
        code, out, err = self.tab_matches(BOARD_FOLDER + "/weekly")
        self.assertEqual((2, ""), (code, out))
        self.assertIn("no dashboard page gives the folder name sales-big-board/weekly. The tabs of sales-big-board: "
                      "sales-big-board/clean-page, sales-big-board/mixed, sales-big-board/prompt-only, sales-big-board/same-name", err)
        code, out, err = self.tab_matches("nowhere/weekly")
        self.assertEqual(2, code)
        self.assertIn("The tabs: sales-big-board/clean-page, ", err)
        self.assertIn("twin/a-b", err)
        code, out, err = self.tab_matches("twin/a-b")
        self.assertEqual((2, ""), (code, out))
        self.assertIn("2 dashboard pages give the folder name twin/a-b", err)
        self.assertIn('"Twin" / "A b" [kb:e::cat::shared/twin/a b]; "Twin" / "a-B" [kb:e::cat::shared/twin/a-b]', err)
        self.assertFalse(os.path.exists(self.folder("twin/a-b")))
        self.assertIn("PROBLEM: 2 pages give this folder name", self.kb("tab-matches", "--list")[1])

    def test_usage(self):
        for argv, said in [([], "no tab given"), (["--tab", "monthly"], "<dashboard>/<tab>"), (["--tab", "a/b", "--kb"], "unknown option '--kb'"),
                           (["--tab", "a/b", "c"], "takes no other argument"), (["--tab", "a/b", "--list"], "not both")]:
            code, out, err = self.kb("tab-matches", *argv)
            self.assertEqual((2, ""), (code, out), argv)
            self.assertIn(said, err)
            self.assertEqual(1, err.count("\n"))
        code, out, err = test_kb.run("tab-matches", "--help")
        self.assertEqual((0, ""), (code, err))
        self.assertIn("usage: python tools/kb.py tab-matches --tab <dashboard>/<tab>", out)
        self.assertIn("tab-matches", test_kb.run("--help")[1])

    def test_without_a_catalog_it_says_so(self):
        knowledge = os.path.join(self.artifacts, "rpd-only")
        write_knowledge(knowledge, {name: (header, [] if name in NO_CATALOG else rows) for name, (header, rows) in TABLES.items()})
        code, out, err = self.tab_matches("a/b", knowledge=knowledge)
        self.assertEqual(2, code)
        self.assertIn("has no dashboard page (it was built without a catalog)", err)
        self.assertIn("tabs: 0 dashboard pages", self.kb("tab-matches", "--list", knowledge=knowledge)[1])


class OwnershipTest(Case):
    TAB = BOARD_FOLDER + "/clean-page"
    FILES = ["fsd_items.csv", "matches.csv", "source.md"]

    def test_a_rerun_gives_the_same_bytes_and_leaves_the_decisions_alone(self):
        self.assertEqual(0, self.tab_matches(self.TAB)[0])
        folder = self.folder(self.TAB)
        self.assertEqual(sorted(self.FILES), sorted(os.listdir(folder)), "these three and nothing else")
        decisions = '"item_id","decision","row_id","note"\r\n"revenue-by-region-c0-0","confirmed","","mine"\r\n'
        write(os.path.join(folder, "decisions.csv"), decisions)
        before = {name: read(os.path.join(folder, name)) for name in self.FILES}
        code, out, err = self.tab_matches(self.TAB)
        self.assertEqual((0, ""), (code, err))
        self.assertEqual(before, {name: read(os.path.join(folder, name)) for name in self.FILES})
        self.assertEqual(decisions.encode("utf-8"), read(os.path.join(folder, "decisions.csv")))
        self.assertIn("decisions.csv is there and was not touched", out)
        self.assertIn("all three already held exactly this", out)
        self.assertEqual(sorted(self.FILES + ["decisions.csv"]), sorted(os.listdir(folder)), "no temporary file is left")

    def test_a_changed_file_is_written_again_from_the_knowledge_base(self):
        self.tab_matches(self.TAB)
        path = os.path.join(self.folder(self.TAB), "matches.csv")
        first = read(path)
        write(path, first.decode("utf-8").replace('"100"', '"55"'))
        self.tab_matches(self.TAB)
        self.assertEqual(first, read(path))

    def test_a_tab_that_has_an_fsd_is_refused(self):
        for name in ("fsd.md", "fsd.docx"):
            tab = BOARD_FOLDER + "/mixed"
            shutil.rmtree(self.folder(tab), True)
            write(os.path.join(self.folder(tab), name), "[p1] An FSD\n")
            code, out, err = self.tab_matches(tab)
            self.assertEqual((2, ""), (code, out), name)
            self.assertIn("has %s: this tab has an FSD, and the trace skill writes this tab's matches" % name, err)
            self.assertEqual([name], os.listdir(self.folder(tab)))

    def test_files_it_did_not_write_are_not_replaced(self):
        tab = BOARD_FOLDER + "/mixed"
        write(os.path.join(self.folder(tab), "matches.csv"), "someone else's\n")
        code, out, err = self.tab_matches(tab)
        self.assertEqual((2, ""), (code, out))
        self.assertIn("has matches.csv and no source.md", err)
        self.assertEqual(b"someone else's\n", read(os.path.join(self.folder(tab), "matches.csv")))


class CheckWithoutAnFsdTest(Case):
    TAB = BOARD_FOLDER + "/clean-page"

    def setUp(self):
        Case.setUp(self)
        self.assertEqual(0, self.tab_matches(self.TAB)[0])
        self.path = os.path.join(self.folder(self.TAB), "matches.csv")
        self.items_path = os.path.join(self.folder(self.TAB), "fsd_items.csv")

    def drop(self, path, item):
        lines = [line for line in re.split(r"(?<=\")\n(?=\")", read(path).decode("utf-8")) if not line.startswith('"%s"' % item)]
        write(path, "\n".join(lines))

    def test_what_tab_matches_wrote_passes_with_no_fsd_and_no_anchor(self):
        code, out, err = self.check(self.TAB)
        self.assertEqual((0, ""), (code, err))
        self.assertEqual([], self.findings(self.TAB))
        self.assertIn("items:      3 that need data, and 1 naming what the tab replaces", out)
        self.assertIn("matches:    3 rows (3 proposed, 0 unmatched)", out)
        self.assertIn("failures:   0", out)
        self.assertIn("note:       the tab has no FSD", out)
        self.assertFalse(os.path.exists(os.path.join(self.folder(self.TAB), "fsd.md")))

    def test_the_unmatched_rows_of_a_mixed_page_are_not_failures(self):
        tab = BOARD_FOLDER + "/mixed"
        self.tab_matches(tab)
        code, out, err = self.check(tab)
        self.assertEqual((0, ""), (code, err))
        self.assertEqual([], self.findings(tab))
        self.assertIn("matches:    12 rows (5 proposed, 7 unmatched)", out)

    def test_a_deleted_row_fails(self):
        self.drop(self.path, "revenue-by-region-c0-1")
        code, out, err = self.check(self.TAB)
        self.assertEqual(3, code)
        self.assertEqual(["item_without_match fsd_items.csv 3 revenue-by-region-c0-1 "], self.findings(self.TAB))
        # Deleted from the items too: only the Knowledge Base still knows the report column.
        self.drop(self.items_path, "revenue-by-region-c0-1")
        code, out, err = self.check(self.TAB)
        self.assertEqual(3, code)
        self.assertEqual(["report_column_without_match matches.csv 0 revenue-by-region-c0-1 %s#c0.1" % R1], self.findings(self.TAB))
        self.assertIn("failures:   1 {report_column_without_match=1}", out)

    def test_a_changed_row_identifier_fails_and_another_column_is_a_warning(self):
        text = read(self.path).decode("utf-8")
        write(self.path, text.replace(P + "Region", P + "Regio"))
        code, out, err = self.check(self.TAB)
        self.assertEqual(3, code)
        self.assertEqual(["unknown_row matches.csv 1 revenue-by-region-c0-0 %sRegio" % P], self.findings(self.TAB))
        write(self.path, text.replace(P + "Region", L + "Region"))
        self.assertEqual(0, self.check(self.TAB)[0], "the logical column behind a report column agrees with the report")
        write(self.path, text.replace(P + "Region", "e::phys::S.F.REGION"))
        self.assertEqual(3, self.check(self.TAB)[0])
        self.assertEqual(["unknown_row"], [finding.split(" ")[0] for finding in self.findings(self.TAB)])

    def test_the_other_values_are_checked_as_for_any_tab(self):
        text = read(self.path).decode("utf-8")
        write(self.path, text.replace('"100"', '"10"', 1))
        self.assertEqual(3, self.check(self.TAB)[0])
        self.assertEqual(["bad_value matches.csv 1 revenue-by-region-c0-0 %sRegion" % P], self.findings(self.TAB))
        write(self.path, text.replace('"proposed"\n', '"confirmed"\n', 1))
        self.assertEqual(3, self.check(self.TAB)[0])
        self.assertEqual(["bad_value"], [finding.split(" ")[0] for finding in self.findings(self.TAB)])
        write(self.path, text)
        write(self.items_path, read(self.items_path).decode("utf-8").replace('"page","replaces"', '"page","measure"'))
        self.assertEqual(3, self.check(self.TAB)[0])
        self.assertIn("bad_value fsd_items.csv 0  ", self.findings(self.TAB), "no page named: the report columns are not known")

    def test_decisions_are_checked_and_a_calculation_is_confirmed_by_its_report_column(self):
        tab = BOARD_FOLDER + "/mixed"
        self.tab_matches(tab)
        write(os.path.join(self.folder(tab), "decisions.csv"),
              '"item_id","decision","row_id","note"\n"edge-cases-c0-0","confirmed","",""\n'
              '"edge-cases-c0-2","confirmed","%s#c0.2","keep the report\'s formula"\n'
              '"edge-cases-c0-1","confirmed","%sRegion","the report meant Region"\n' % (R2, P))
        code, out, err = self.check(tab)
        self.assertEqual((0, ""), (code, err))
        self.assertEqual(["derived_column decisions.csv 2 edge-cases-c0-2 %s#c0.2" % R2], self.findings(tab))
        self.assertIn("decisions:  3 rows", out)

    def test_a_tab_with_an_fsd_is_checked_as_before(self):
        # source.md beside an fsd.md does not make the tab one without an FSD: the anchors are checked.
        write(os.path.join(self.folder(self.TAB), "fsd.md"), "[p1] Text\n")
        self.assertEqual(3, self.check(self.TAB)[0])
        self.assertIn("bad_value", [finding.split(" ")[0] for finding in self.findings(self.TAB)])
        self.assertTrue(any("fsd_anchor is empty" in row[6] for row in records(os.path.join(self.folder(self.TAB), "check.csv"))[1:]))
        os.remove(os.path.join(self.folder(self.TAB), "fsd.md"))
        os.remove(os.path.join(self.folder(self.TAB), "source.md"))
        code, out, err = self.check(self.TAB)
        self.assertEqual(2, code)
        self.assertIn("has no fsd.md. fsd.md is written by fsd-text", err, "neither an FSD nor source.md: as before")


class QueryFilesTest(unittest.TestCase):
    def test_the_queries_have_their_headers_and_the_module_names_no_table(self):
        mine = [query for query in kb_queries.all_queries() if query.name.startswith("tabmatches-")]
        self.assertEqual(["tabmatches-pages", "tabmatches-placements", "tabmatches-columns", "tabmatches-named"], [query.name for query in mine])
        for query in mine:
            self.assertEqual("tab matches", query.kind)
            self.assertTrue(query.sql.upper().startswith("SELECT"), query.name)
            self.assertNotIn(";", query.sql)
        with open(os.path.join(HERE, "kb_tabmatches.py"), encoding="utf-8") as handle:
            text = re.sub(r'[/"]dashboards[/"]', "", handle.read())   # the artifacts folder, as SourceTest allows
        for word in test_kb.KNOWLEDGE_BASE_TABLES + test_kb.COLUMNS_NOT_TO_NAME:
            self.assertIsNone(re.search(r"(?<![A-Za-z_])%s(?![A-Za-z_])" % word, text), word)


if __name__ == "__main__":
    unittest.main()
