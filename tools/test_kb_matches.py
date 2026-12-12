"""Tests of check-matches. Run: python -m unittest discover -s tools -p "test_kb_matches.py"

The first classes need nothing but Python: a tiny Knowledge Base is written by hand (with write_kb of
test_kb.py) and the tab's files are written in the test; one test per row of the matrix of the jar's
CheckMatchesTest. The last class compares the command with the jar's check-matches, byte for byte, on
the real example and on the planted set, and is skipped when the jar, java or the examples are not there.

The hand-made Knowledge Base, estate e: the presentation columns Amount, Quantity and Region each reach
a database column; Margin is a formula over Amount, a variable and a column that leads nowhere; Note is
mapped from no database column; Unbound has no logical column. The dashboard "overview" has one page,
"page one", which places the report "outcomes" in one of its sections; the report's columns use Amount,
Quantity and Margin, and not Region.
"""
import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import kb_matches  # noqa: E402
import kb_store  # noqa: E402
import test_kb  # noqa: E402

JAR = os.path.join(ROOT, "build", "obi2pbi.jar")

P = "e::pres::SA.Facts."
L = "e::bmm::M.Fact."
D = "e::phys::S.F."
REPORT = "e::cat::shared/outcomes"
OTHER_REPORT = "e::cat::shared/other"
DASHBOARD = "e::cat::shared/_portal/overview"
PAGE = DASHBOARD + "/page one"

TABLES = {
    "presentation_columns": (["row_id", "logical_column_id"], [
        [P + "Amount", L + "Amount"], [P + "Quantity", L + "Quantity"], [P + "Region", L + "Region"],
        [P + "Margin", L + "Margin"], [P + "Note", L + "Note"], [P + "Unbound", ""]]),
    "logical_columns": (["row_id", "derived_expr_text", "derived_expr_refs"], [
        [L + "Amount", "", ""], [L + "Quantity", "", ""], [L + "Region", "", ""], [L + "Note", "", ""],
        [L + "Margin", "Amount * RATE - Loop", L + "Amount\ne::var::RATE\n" + L + "Loop"],
        [L + "Loop", "Loop2", L + "Loop2"], [L + "Loop2", "Loop", L + "Loop"]]),
    "lineage": (["row_id", "presentation_column_id", "physical_column_id"], [
        [P + "Amount#1", P + "Amount", D + "AMOUNT"], [P + "Quantity#1", P + "Quantity", D + "QTY"],
        [P + "Region#0", P + "Region", ""], [P + "Region#1", P + "Region", D + "REGION"], [P + "Note#1", P + "Note", ""]]),
    "lts_column_map": (["row_id", "logical_column_id", "physical_column_id"], [
        [L + "src#map0", L + "Amount", D + "AMOUNT"], [L + "src#map1", L + "Quantity", D + "QTY"],
        [L + "src#map2", L + "Region", D + "REGION"], [L + "src#map3", L + "Note", ""]]),
    "physical_columns": (["row_id"], [[D + "AMOUNT"], [D + "QTY"], [D + "REGION"]]),
    "analyses": (["row_id"], [[REPORT], [OTHER_REPORT]]),
    "dashboards": (["row_id"], [[DASHBOARD]]),
    "dashboard_pages": (["row_id", "dashboard_id"], [[PAGE, DASHBOARD]]),
    "dashboard_contents": (["row_id", "container_id", "target_id"], [
        [PAGE + "#s0#0", PAGE + "#s0", REPORT], [PAGE + "#1", PAGE, ""], [PAGE + "x#0", PAGE + "x", OTHER_REPORT]]),
    "analysis_columns": (["row_id", "analysis_id", "heading", "formula", "is_computation"], [
        [REPORT + "#c0.0", REPORT, "Amount", '"Facts"."Amount"', "false"],
        [REPORT + "#c0.1", REPORT, "Qty", '"Facts"."Quantity"', "false"],
        [REPORT + "#c0.2", REPORT, "Region code", 'UPPER("Facts".\n"REGION_CODE")', "true"],
        [REPORT + "#c0.3", REPORT, "Margin", '"Facts"."Margin"', "false"],
        [REPORT + "#c0.4", REPORT, "Mystery", '"Gone"."Column"', "false"],
        [REPORT + "#c0.5", REPORT, "Loose", "1", "false"],
        [OTHER_REPORT + "#c0.0", OTHER_REPORT, "Region", '"Facts"."Region"', "false"]]),
    "report_lineage": (["row_id", "analysis_column_id", "presentation_column_id", "logical_column_id", "physical_column_id",
                        "source_state", "resolution"], [
        ["r0", REPORT + "#c0.0", P + "Amount", L + "Amount", D + "AMOUNT", "sourced", "exact"],
        ["r1", REPORT + "#c0.1", P + "Quantity", L + "Quantity", D + "QTY", "sourced", "exact"],
        ["r2", REPORT + "#c0.2", "", "", "", "computed_not_sourced", "not_a_column_reference"],
        ["r3", REPORT + "#c0.3", P + "Margin", L + "Margin", "", "derived", "exact"],
        ["r4", REPORT + "#c0.4", "none", "none", "", "", "unresolved"],
        ["r5", OTHER_REPORT + "#c0.0", P + "Region", L + "Region", D + "REGION", "sourced", "exact"]]),
}

FSD = ("[p1] Monthly\n\n[p2] Replaces Overview / Page One\n\n| [t1.r1.c1] Item | [t1.r1.c2] Name | [t1.r1.c3] Unit |\n"
       "| [t1.r2.c1] K1 | [t1.r2.c2] Amount | [t1.r2.c3] EUR |\n| [t1.r4.c1] K3 | [t1.r4.c2] Margin | [t1.r4.c3] |\n"
       "| [t1.r5.c1] K4 | [t1.r5.c2] Region | [t1.r5.c3] |\n| [t1.r6.c1] K5 | [t1.r6.c2] Note | [t1.r6.c3] |\n"
       "| [t1.r7.c1] K6 | [t1.r7.c2] Customers | [t1.r7.c3] |\n| [t1.r9.c1] K8 | [t1.r9.c2] Returns | [t1.r9.c3] |\n")
ITEMS_HEADER = '"item_id","kind","fsd_anchor","fsd_text","existing_id"\n'
MATCHES_HEADER = '"item_id","fsd_anchor","fsd_text","row_id","confidence","basis","status"\n'
DECISIONS_HEADER = '"item_id","decision","row_id","note"\n'
CHECK_HEADER = '"finding","severity","file","row","item_id","row_id","detail"\n'
CLEAN_ITEMS = ('"PAGE","replaces","p2","Overview / Page One","' + PAGE + '"\n'
               '"K1","measure","t1.r2.c2 t1.r2.c3","Amount","' + '"\n'
               '"K6","measure","t1.r7.c2","Customers",""\n')
CLEAN_MATCHES = ('"K1","t1.r2.c2","Amount","' + P + 'Amount","95","exact name","proposed"\n'
                 '"K6","t1.r7.c2","Customers","","0","no column","unmatched"\n')


def run(*argv):
    """The command as tools/kb.py runs it: (exit code, what it printed, what it printed as errors)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = kb_matches.command_check_matches(list(argv))
        except kb_store.Stop as stop:
            print("error: %s" % stop, file=sys.stderr)
            code = 2
    return code, out.getvalue(), err.getvalue()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(text.encode("utf-8"))


def read(path):
    with open(path, "rb") as handle:
        return handle.read()


def write_knowledge(knowledge, tables):
    with mock.patch.object(test_kb, "TABLES", tables), mock.patch.object(test_kb, "LINKS", {}):
        return test_kb.write_kb(knowledge)


class Case(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shared = tempfile.mkdtemp(prefix="kbmatches-kb-")
        cls.knowledge = os.path.join(cls.shared, "knowledge")
        write_knowledge(cls.knowledge, TABLES)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.shared, True)

    def setUp(self):
        self.artifacts = tempfile.mkdtemp(prefix="kbmatches-")
        self.addCleanup(shutil.rmtree, self.artifacts, True)
        self.folder = os.path.join(self.artifacts, "dashboards", "sales-overview", "monthly")

    def tab(self, items, matches, decisions=None):
        """The tab's folder: fsd.md, and the three files as given (decisions only when not None)."""
        shutil.rmtree(self.folder, True)
        write(os.path.join(self.folder, "fsd.md"), FSD)
        write(os.path.join(self.folder, "fsd_items.csv"), ITEMS_HEADER + items)
        write(os.path.join(self.folder, "matches.csv"), MATCHES_HEADER + matches)
        if decisions is not None:
            write(os.path.join(self.folder, "decisions.csv"), DECISIONS_HEADER + decisions)

    def check(self, knowledge=None):
        return run("--tab", "Sales Overview/Monthly", "--knowledge", knowledge or self.knowledge, "--artifacts", self.artifacts)

    def rows(self):
        text = read(os.path.join(self.folder, "check.csv")).decode("utf-8")
        records = kb_matches.parse_csv(text, "check.csv")
        self.assertEqual(kb_matches.CHECK_COLUMNS, records[0])
        return records[1:]

    def findings(self):
        """The findings as 'finding file row item row_id'."""
        return ["%s %s %s %s %s" % (row[0], row[2], row[3], row[4], row[5]) for row in self.rows()]


class MatrixTest(Case):
    def test_clean_files_give_only_a_header(self):
        self.tab(CLEAN_ITEMS, CLEAN_MATCHES, '"K1","confirmed","",""\n')
        code, out, err = self.check()
        self.assertEqual((0, ""), (code, err))
        self.assertEqual(CHECK_HEADER.encode("utf-8"), read(os.path.join(self.folder, "check.csv")), "only the header")
        check_file = os.path.join(self.folder, "check.csv")
        self.assertEqual(
            "tab:        %s (fsd.md, fsd_items.csv, matches.csv, decisions.csv)\n"
            "knowledge:  %s\n"
            "items:      2 that need data, and 1 naming what the tab replaces\n"
            "matches:    2 rows (1 proposed, 1 unmatched)\n"
            "decisions:  1 rows\n"
            "failures:   0  -> %s\n"
            "warnings:   0\n"
            "note:       compared with 1 report (6 report columns) of %s.\n" % (self.folder, self.knowledge, check_file, PAGE),
            out[out.index("tab:"):])

    def test_an_unknown_identifier_fails(self):
        self.tab(CLEAN_ITEMS, CLEAN_MATCHES.replace(P + "Amount", P + "Amounts"))
        code, out, _ = self.check()
        self.assertEqual(3, code)
        self.assertEqual(["unknown_row matches.csv 1 K1 " + P + "Amounts"], self.findings())
        self.assertEqual(P + "Amounts is not a presentation, logical or report column of the Knowledge Base. Copy it from "
                         "find-columns, character for character.", self.rows()[0][6])
        self.assertIn("failures:   1 {unknown_row=1}  -> ", out)
        self.tab(CLEAN_ITEMS, CLEAN_MATCHES.replace(P + "Amount", D + "AMOUNT"))
        self.check()
        self.assertEqual(D + "AMOUNT is a row of physical_columns, not a presentation, logical or report column.", self.rows()[0][6],
                         "says what the identifier is when it names another kind of row")

    def test_a_column_that_reaches_no_database_table_fails_unless_it_is_derived(self):
        # Without the row that names the page, so that only the column itself is judged.
        no_page = CLEAN_ITEMS[CLEAN_ITEMS.index("\n") + 1:]
        more_items = no_page + '"K5","attribute","t1.r6.c2","Note",""\n'
        self.tab(more_items, CLEAN_MATCHES + '"K5","t1.r6.c2","Note","' + P + 'Note","80","exact name","proposed"\n')
        self.assertEqual(3, self.check()[0])
        self.assertEqual(["no_physical_source matches.csv 3 K5 " + P + "Note"], self.findings())
        self.assertEqual("lineage reaches no database table: no table source maps the logical column " + L + "Note to a "
                         "database column, and it has no formula.", self.rows()[0][6])

        self.tab(more_items, CLEAN_MATCHES + '"K5","t1.r6.c2","Note","' + P + 'Unbound","80","x","proposed"\n')
        self.assertEqual(3, self.check()[0])
        self.assertEqual(["no_physical_source matches.csv 3 K5 " + P + "Unbound"], self.findings(), "no logical column at all")
        self.assertEqual("the presentation column has no logical column, so its lineage reaches no database table.",
                         self.rows()[0][6])

        self.tab(no_page + '"K3","calculation","t1.r4.c2","Margin",""\n',
                 CLEAN_MATCHES + '"K3","t1.r4.c2","Margin","' + P + 'Margin","90","exact name","proposed"\n')
        code, out, _ = self.check()
        self.assertEqual(0, code, "a warning does not fail")
        self.assertEqual([["derived_column", "warning", "matches.csv", "3", "K3", P + "Margin",
                           "a derived column: the logical column " + L + "Margin is computed by its formula and no table source "
                           "maps it; the formula refers to " + L + "Amount (reaches a database column), e::var::RATE (reaches no "
                           "database column), " + L + "Loop (reaches no database column)."]], self.rows())
        self.assertIn("warnings:   1 {derived_column=1}  (in the same file; they do not fail the check)\n", out)
        self.assertIn("  derived_column               matches.csv    row 3    item K3: a derived column: the logical column", out)

    def test_a_logical_column_or_a_report_column_may_be_named(self):
        items = "".join('"K%d","measure","p1","x",""\n' % n for n in range(1, 8))
        columns = [L + "Amount", L + "Margin", REPORT + "#c0.0", REPORT + "#c0.2", REPORT + "#c0.3", REPORT + "#c0.4", REPORT + "#c0.5"]
        self.tab(items, "".join('"K%d","p1","x","%s","90","why","proposed"\n' % (n, column)
                                for n, column in enumerate(columns, start=1)))
        self.assertEqual(3, self.check()[0])
        rows = self.rows()
        self.assertEqual(["derived_column matches.csv 2 K2 " + L + "Margin",
                          "derived_column matches.csv 4 K4 " + REPORT + "#c0.2",
                          "no_physical_source matches.csv 5 K5 " + REPORT + "#c0.3",
                          "no_physical_source matches.csv 6 K6 " + REPORT + "#c0.4",
                          "no_physical_source matches.csv 7 K7 " + REPORT + "#c0.5"], self.findings())
        self.assertEqual('a report column computed by its formula, `UPPER("Facts". "REGION_CODE")`, with no database column of '
                         'its own; check what it is computed from.', rows[1][6])
        self.assertEqual("the report column is not linked to a database column (report_lineage resolution: exact).", rows[2][6])
        self.assertEqual("the report column is not linked to a database column (report_lineage resolution: unresolved).", rows[3][6])
        self.assertEqual("the report column is not linked to a database column (report_lineage resolution: no row).", rows[4][6])

    def test_an_item_with_no_row_fails(self):
        self.tab(CLEAN_ITEMS + '"K8","measure","t1.r9.c2","Returns",""\n', CLEAN_MATCHES)
        self.assertEqual(3, self.check()[0])
        self.assertEqual(["item_without_match fsd_items.csv 4 K8 "], self.findings(), "the finding, on the item's row")
        self.assertEqual("item K8 has no row in matches.csv; write a proposed or an unmatched row.", self.rows()[0][6])

    def test_an_anchor_not_in_fsd_md_fails(self):
        self.tab(CLEAN_ITEMS.replace("t1.r2.c3", "t1.r2.c9"),
                 CLEAN_MATCHES.replace('t1.r7.c2","Customers",""', '[t1.r7.c2]","Customers",""'))
        self.assertEqual(3, self.check()[0])
        self.assertEqual(["unknown_anchor fsd_items.csv 2 K1 "], self.findings(),
                         "an anchor that is not in fsd.md; one written with its brackets is accepted")
        self.assertEqual("anchor t1.r2.c9 is not in fsd.md.", self.rows()[0][6])
        self.tab(CLEAN_ITEMS, CLEAN_MATCHES.replace('"t1.r2.c2","Amount"', '"row 2","Amount"'))
        self.assertEqual(3, self.check()[0])
        self.assertEqual(["unknown_anchor matches.csv 1 K1 ", "unknown_anchor matches.csv 1 K1 "], self.findings(),
                         "each word that is not an anchor")
        self.tab(CLEAN_ITEMS, CLEAN_MATCHES.replace('"t1.r2.c2","Amount"', '"","Amount"'))
        self.check()
        self.assertEqual(["bad_value matches.csv 1 K1 "], self.findings(), "an empty anchor")

    def test_values_the_contract_does_not_allow_fail(self):
        for cells, word in [('"101","exact name","proposed"', "confidence"), ('"9.5","exact name","proposed"', "confidence"),
                            ('"95","exact name","confirmed"', "status"), ('"20","exact name","proposed"', "below 30"),
                            ('"95"," ","proposed"', "basis")]:
            self.tab(CLEAN_ITEMS, CLEAN_MATCHES.replace('"95","exact name","proposed"', cells))
            self.assertEqual(3, self.check()[0], cells)
            self.assertEqual(["bad_value matches.csv 1 K1 " + P + "Amount"], self.findings(), cells)
            self.assertIn(word, self.rows()[0][6])
        self.tab(CLEAN_ITEMS, CLEAN_MATCHES.replace('"' + P + 'Amount"', '""'))
        self.assertEqual(3, self.check()[0])
        self.assertEqual(["bad_value matches.csv 1 K1 "], self.findings(), "proposed with an empty row_id")
        self.tab(CLEAN_ITEMS, CLEAN_MATCHES + '"K1","t1.r2.c2","Amount","","0","x","unmatched"\n')
        self.assertEqual(3, self.check()[0])
        self.assertEqual(["bad_value matches.csv 3 K1 "], self.findings(), "an item both proposed and unmatched")
        self.tab(CLEAN_ITEMS.replace('"measure"', '"figure"'), CLEAN_MATCHES)
        self.check()
        self.assertEqual(["bad_value fsd_items.csv 2 K1 ", "bad_value fsd_items.csv 3 K6 "], self.findings(), "an unknown kind")
        self.tab(CLEAN_ITEMS + '"K 7","measure","p1","x",""\n"K1","filter","p1","x","' + PAGE + '"\n',
                 CLEAN_MATCHES + '"K6","t1.r7.c2","x","' + P + 'Quantity","40","x","unmatched"\n'
                 '"K1","p1","x","' + P + 'Amount","95","x","proposed"\n"PAGE","p1","x","","0","x","unmatched"\n')
        self.check()
        self.assertEqual(["bad_value fsd_items.csv 4 K 7 ", "item_without_match fsd_items.csv 4 K 7 ",
                          "bad_value fsd_items.csv 5 K1 ", "bad_value fsd_items.csv 5 K1 " + PAGE,
                          "bad_value matches.csv 3 K6 " + P + "Quantity", "bad_value matches.csv 3 K6 " + P + "Quantity",
                          "bad_value matches.csv 4 K1 " + P + "Amount", "bad_value matches.csv 5 PAGE "], self.findings(),
                         "an item_id with a space; one used twice; existing_id on an item; an unmatched row with a score "
                         "of 30 or more and with a column; a column proposed twice; a match for the page")

    def test_a_match_the_existing_report_does_not_use_is_a_warning_naming_its_report_columns(self):
        more_items = CLEAN_ITEMS + '"K4","attribute","t1.r5.c2","the Regions",""\n'
        more_matches = CLEAN_MATCHES + '"K4","t1.r5.c2","the Regions","' + P + 'Region","70","same name","proposed"\n'
        self.tab(more_items, more_matches)
        code, out, _ = self.check()
        self.assertEqual(0, code, "a warning does not fail")
        self.assertEqual([["differs_from_existing_report", "warning", "matches.csv", "3", "K4", P + "Region",
                           "the column is not among the 6 report columns of the page the tab replaces; report column sharing a "
                           "word with the item's text: " + REPORT + "#c0.2."]], self.rows())
        self.tab(more_items, more_matches.replace("the Regions", "of the Offices"))   # the words are those of matches.csv
        self.check()
        self.assertTrue(self.rows()[0][6].endswith("replaces; none of them shares a word with the item's text."))

        self.tab(CLEAN_ITEMS.replace(PAGE, DASHBOARD), CLEAN_MATCHES)
        code, out, _ = self.check()
        self.assertEqual(0, code, "a dashboard may be named instead of a page")
        self.assertIn("compared with 1 report (6 report columns) of " + DASHBOARD, out)
        self.tab(more_items.replace(PAGE, OTHER_REPORT), more_matches)
        code, out, _ = self.check()
        self.assertEqual(["differs_from_existing_report matches.csv 1 K1 " + P + "Amount"], self.findings(), "or a report")
        self.assertIn("compared with 1 report (1 report columns) of " + OTHER_REPORT, out)
        self.tab(CLEAN_ITEMS.replace(PAGE, PAGE + "s"), CLEAN_MATCHES)
        self.assertEqual(3, self.check()[0])
        self.assertEqual(["unknown_row fsd_items.csv 1 PAGE " + PAGE + "s"], self.findings(), "a page that does not exist")

    def test_without_reports_it_runs_and_says_no_existing_report_was_available(self):
        knowledge = os.path.join(self.artifacts, "no-catalog")
        tables = dict(TABLES)
        for name in ("analyses", "dashboards", "dashboard_pages", "dashboard_contents", "analysis_columns", "report_lineage"):
            tables[name] = (TABLES[name][0], [])
        write_knowledge(knowledge, tables)
        self.tab(CLEAN_ITEMS, CLEAN_MATCHES)
        code, out, _ = self.check(knowledge)
        self.assertEqual(0, code)
        self.assertIn("note:       no existing report was available: this Knowledge Base has no reports", out)
        self.assertEqual([], self.findings())
        self.tab(CLEAN_ITEMS[CLEAN_ITEMS.index("\n") + 1:], CLEAN_MATCHES)
        self.assertIn("name no page or report that the tab replaces", self.check()[1], "no replaces row: says so")
        self.tab(CLEAN_ITEMS.replace(PAGE, ""), CLEAN_MATCHES)
        self.assertIn("note:       item PAGE says the tab replaces a page that is not in the Knowledge Base", self.check()[1])

    def test_decisions_are_checked_when_present(self):
        self.tab(CLEAN_ITEMS, CLEAN_MATCHES, '"K1","approved","",""\n'
                 '"K1","confirmed","' + P + 'Amountt","a correction"\n'
                 '"K2","rejected","",""\n'
                 '"K6","confirmed","' + P + 'Quantity","the Operator found one"\n')
        code, out, _ = self.check()
        self.assertEqual(3, code)
        self.assertEqual(["bad_value decisions.csv 1 K1 ", "unknown_row decisions.csv 2 K1 " + P + "Amountt",
                          "unknown_item decisions.csv 3 K2 "], self.findings(),
                         "a value other than confirmed or rejected; an unknown row; an unknown item; a correction to a "
                         "real column is accepted")
        self.assertIn("decisions:  4 rows\n", out)
        self.assertIn("failures:   3 {unknown_row=1, unknown_item=1, bad_value=1}  -> ", out)
        self.tab(CLEAN_ITEMS, CLEAN_MATCHES, '"K1","confirmed","",""\n"K1","rejected","' + P + 'Amount",""\n'
                 '"K1","rejected","' + P + 'Region",""\n"K1","rejected","nowhere",""\n"K6","confirmed","",""\n')
        self.check()
        self.assertEqual(["bad_value decisions.csv 2 K1 " + P + "Amount", "bad_value decisions.csv 3 K1 " + P + "Region",
                          "unknown_row decisions.csv 4 K1 nowhere", "bad_value decisions.csv 5 K6 "], self.findings(),
                         "a second verdict on the same column; a rejection of a column not proposed; a rejection of no "
                         "column of the Knowledge Base; an empty row_id on an item with no proposed column")

    def test_findings_are_in_the_order_of_the_files_and_their_rows(self):
        self.tab(CLEAN_ITEMS + '"K8","measure","t1.r9.c2","Returns",""\n',
                 '"K9","p1","x","","0","x","unmatched"\n' + CLEAN_MATCHES, '"K42","confirmed","",""\n')
        self.assertEqual(3, self.check()[0])
        self.assertEqual(["item_without_match fsd_items.csv 4 K8 ", "unknown_item matches.csv 1 K9 ",
                          "unknown_item decisions.csv 1 K42 "], self.findings())

    def test_it_never_changes_the_skills_or_the_operators_files(self):
        self.tab(CLEAN_ITEMS, CLEAN_MATCHES + '"K9","t1.r2.c2","x","","0","x","unmatched"\n', '"K1","confirmed","",""\n')
        before = {name: read(os.path.join(self.folder, name)) for name in os.listdir(self.folder)}
        self.assertEqual(3, self.check()[0], "an unknown item")
        self.assertEqual(["check.csv", "decisions.csv", "fsd.md", "fsd_items.csv", "matches.csv"], sorted(os.listdir(self.folder)),
                         "only check.csv was added")
        for name, content in before.items():
            self.assertEqual(content, read(os.path.join(self.folder, name)), name)
        first = read(os.path.join(self.folder, "check.csv"))
        self.check()
        self.assertEqual(first, read(os.path.join(self.folder, "check.csv")), "the same files give the same bytes")

    def test_missing_inputs_are_wrong_usage(self):
        self.tab(CLEAN_ITEMS, CLEAN_MATCHES)
        os.remove(os.path.join(self.folder, "matches.csv"))
        code, out, err = self.check()
        self.assertEqual((2, ""), (code, out))
        self.assertIn("has no matches.csv", err)
        self.assertEqual(1, len(err.strip().split("\n")))
        write(os.path.join(self.folder, "matches.csv"), '"item_id","row_id"\n')
        code, out, err = self.check()
        self.assertEqual(2, code, "a file without the contract's columns")
        self.assertIn("matches.csv has no column fsd_anchor, fsd_text, confidence, basis, status", err)
        self.assertFalse(os.path.exists(os.path.join(self.folder, "check.csv")))
        self.tab(CLEAN_ITEMS, CLEAN_MATCHES)
        code, out, err = self.check(os.path.join(self.artifacts, "no-such-knowledge"))
        self.assertEqual(2, code)
        self.assertIn("no Knowledge Base at", err)
        self.assertEqual(2, run("--knowledge", self.knowledge, "--artifacts", self.artifacts)[0], "no --tab")
        self.assertIn("was not found", run("--tab", "sales-overview/weekly", "--knowledge", self.knowledge,
                                           "--artifacts", self.artifacts)[2])
        self.assertIn("<dashboard>/<tab>", run("--tab", "monthly", "--knowledge", self.knowledge)[2])
        self.assertIn("unknown option '--kb'", run("--tab", "a/b", "--kb")[2])
        code, out, err = run("--help")
        self.assertEqual((0, ""), (code, err))
        self.assertIn("usage: python tools/kb.py check-matches --tab <dashboard>/<tab>", out)

    def test_a_file_as_a_person_saves_it_is_read(self):
        # Carriage returns, an empty line, a cell with a line break and a doubled quote, an extra column.
        self.tab(CLEAN_ITEMS, "")
        write(os.path.join(self.folder, "matches.csv"),
              'item_id,fsd_anchor,fsd_text,row_id,confidence,basis,status,seen by\r\n\r\n'
              'K1,t1.r2.c2,"Amount, ""net""\r\nof tax",' + P + 'Amount,95,exact name,proposed,me\r\n'
              'K6,t1.r7.c2,Customers,,0,no column,unmatched,\r\n')
        code, out, err = self.check()
        self.assertEqual((0, ""), (code, err))
        self.assertIn("matches:    2 rows (1 proposed, 1 unmatched)\n", out)
        self.assertIn("note:       matches.csv has columns the contract does not have, which were not read: seen by.\n", out)
        self.assertEqual([], self.findings())


class PiecesTest(unittest.TestCase):
    def test_words_are_split_at_capitals_and_at_what_is_not_a_letter_or_digit(self):
        self.assertEqual(["discnt", "value", "q3", "gr\u00f6\u00dfe", "a", "b", "c"], kb_matches.words("DiscntValue_Q3 Gr\u00f6\u00dfe--aB.c"))
        self.assertEqual([], kb_matches.words(""))
        self.assertEqual(["office", "category", "class", "bus"], [kb_matches.stem(w) for w in ["offices", "categories", "class", "bus"]])

    def test_the_csv_text_written_is_the_jars(self):
        self.assertEqual('"a","b"\n"1","say ""x"",\nthen"\n"",""\n', kb_matches.render_csv(["a", "b"], [["1", 'say "x",\nthen'], ["", ""]]))
        self.assertEqual([["a", "b"], ["1", 'say "x",\nthen'], ["", ""]],
                         kb_matches.parse_csv('"a","b"\n"1","say ""x"",\nthen"\n"",""\n', "x"))

    def test_only_confirmed_decisions_give_columns(self):
        rows = kb_matches.Rows
        items = rows(kb_matches.ITEMS_COLUMNS, [["PAGE", "replaces", "p2", "Page", "x"], ["K1", "measure", "p1", "Amount", ""],
                                                ["K2", "measure", "p1", "Two", ""], ["K3", "filter", "p1", "Three", ""],
                                                ["K4", "filter", "p1", "Four", ""], ["K5", "filter", "p1", "Five", ""]])
        matches = rows(kb_matches.MATCHES_COLUMNS, [["K1", "p1", "", "c1", "90", "b", "proposed"], ["K2", "p1", "", "c2", "90", "b", "proposed"],
                                                    ["K2", "p1", "", "c3", "60", "b", "proposed"], ["K4", "p1", "", "", "0", "b", "unmatched"]])
        decisions = rows(kb_matches.DECISIONS_COLUMNS, [["K1", "confirmed", "", "ok"], ["K1", "confirmed", "", "ok"], ["K2", "rejected", "c2", "no"],
                                                        ["K2", "confirmed", "", ""], ["K3", "confirmed", "c9", "found"],
                                                        ["K3", "confirmed", "nowhere", ""], ["K9", "confirmed", "", ""], ["K4", "maybe", "", ""]])
        result = kb_matches.read_decisions(items, matches, decisions, lambda row_id: row_id.startswith("c"))
        self.assertEqual(["c1", "c9"], result.columns)
        self.assertEqual("2 confirmed, 2 rejected, 0 unmatched, 1 undecided", result.status_counts())
        self.assertEqual((5, 1), (result.confirmed_decisions, result.rejected_decisions))
        self.assertEqual(["item::K1", "K1", "measure", "p1", "Amount", "confirmed", "c1", "ok"], result.fields[0])
        self.assertEqual(["K1", "K2", "K3", "K4", "K5"], [field[1] for field in result.fields])
        self.assertEqual(["confirmed", "rejected", "confirmed", "rejected", "undecided"], [field[5] for field in result.fields])
        self.assertEqual(["decisions.csv row 4, item K2: row_id is empty and the item has 2 proposed columns in matches.csv, so the "
                          "column is not known. Name it in row_id.",
                          "decisions.csv row 6, item K3: nowhere is not a presentation, logical or report column of the Knowledge Base.",
                          "decisions.csv row 7: item 'K9' is not an item of fsd_items.csv that needs data.",
                          "decisions.csv row 8, item K4: decision 'maybe' is not confirmed or rejected."], result.problems)


# ---------------------------------------------------------------------- the planted set

PLANTED = os.path.join(ROOT, "src", "test", "fixtures", "matches")
TAB_FILES = ["fsd.md", "fsd_items.csv", "matches.csv", "decisions.csv"]


PLANTED_DASHBOARD = ('<?xml version="1.0" encoding="utf-8"?>\n<sawd:dashboard xmlns:saw="com.siebel.analytics.web/report/v1.1" '
             'xmlns:sawd="com.siebel.analytics.web/dashboard/v1.1" xmlVersion="200810300">\n'
             ' <sawd:dashboardPageRef path="Page One" type="catalog"/>\n</sawd:dashboard>\n')
PLANTED_PAGE = ('<?xml version="1.0" encoding="utf-8"?>\n<sawd:dashboardPage xmlns:sawd="com.siebel.analytics.web/dashboard/v1.1" '
        'xmlns:saw="com.siebel.analytics.web/report/v1.1" xmlVersion="200810300">\n <sawd:dashboardColumn name="Column 0">\n'
        '  <sawd:reportView name="Outcomes"><sawd:reportRef path="/shared/shared/linked/every outcome"/></sawd:reportView>\n'
        ' </sawd:dashboardColumn>\n</sawd:dashboardPage>\n')


@unittest.skipUnless(os.path.isfile(JAR) and shutil.which("java"), "needs java and build/obi2pbi.jar (run the build)")
class PlantedTest(unittest.TestCase):
    """The planted set, src/test/fixtures/matches: one fault of each kind, and the exact check.csv they give.

    Its Knowledge Base is src/test/fixtures/linked-estate with a dashboard page placing the report "every outcome",
    extracted by the jar (the jar's own check-matches test built it the same way until Story 7.11 removed that command)."""

    @classmethod
    def setUpClass(cls):
        cls.work = tempfile.mkdtemp(prefix="kbmatches-planted-")
        estate = os.path.join(cls.work, "le")
        shutil.copytree(os.path.join(ROOT, "src", "test", "fixtures", "linked-estate"), estate)
        portal = os.path.join(estate, "catalog", "shared", "linked", "_portal", "overview")
        os.makedirs(portal, exist_ok=True)
        write(os.path.join(portal, "dashboard+layout"), PLANTED_DASHBOARD)
        write(os.path.join(portal, "page+one"), PLANTED_PAGE)
        cls.csv = os.path.join(cls.work, "knowledge", "full", "csv")
        done = subprocess.run(["java", "-jar", JAR, "extract", estate, "--out", cls.csv], stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT)
        if done.returncode != 0:
            raise AssertionError("extract: " + done.stdout.decode("utf-8", "replace"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.work, True)

    def test_the_planted_set_gives_exactly_the_expected_check_file(self):
        artifacts = os.path.join(self.work, "artifacts")
        folder = os.path.join(artifacts, "dashboards", "sales-overview", "monthly")
        shutil.rmtree(folder, True)
        os.makedirs(folder)
        for name in TAB_FILES:
            if os.path.isfile(os.path.join(PLANTED, name)):
                shutil.copy(os.path.join(PLANTED, name), folder)
        code, out, err = run("--tab", "sales-overview/monthly", "--knowledge", os.path.join(self.work, "knowledge"),
                             "--artifacts", artifacts)
        self.assertEqual("", err)
        self.assertEqual(3, code, out)
        self.assertEqual(read(os.path.join(PLANTED, "expected-check.csv")), read(os.path.join(folder, "check.csv")),
                         "one row per planted fault")


if __name__ == "__main__":
    unittest.main()
