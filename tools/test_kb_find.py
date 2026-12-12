"""Tests of find (tools/kb_find.py). Run: python3 -m unittest discover -s tools -p "test_kb_find.py"

A small Knowledge Base is built by hand in a temporary folder. (Until Story 7.11 a second kind compared this
command with the jar's find-columns and find-pages on the samples; it passed, and was deleted with them.)
"""
import contextlib
import io
import os
import re
import shutil
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kb_find  # noqa: E402
import kb_queries  # noqa: E402
import kb_store  # noqa: E402
import test_kb  # noqa: E402

ROOT = os.path.dirname(HERE)


def find(*argv):
    """Runs the command as kb.py will: (exit code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = kb_find.command_find(list(argv))
        except kb_store.Stop as stop:
            print("error: %s" % stop, file=sys.stderr)
            code = 2
    return code, out.getvalue(), err.getvalue()


CANDIDATE = re.compile(r"(?m)^[0-9]+\. (?:(page|dashboard|report) )?\[kb:((?:[^\]\\]|\\.)*)\]  \(([^:)]+)")


def shown(out, prefix=""):
    """The candidates printed, as 'row id | group' (for pages 'kind row id | group')."""
    return ["%s%s | %s" % (kind + " " if kind else "", ident.replace(prefix, ""), group)
            for kind, ident, group in CANDIDATE.findall(out)]


# ------------------------------------------------------------------ a small Knowledge Base, by hand

P = "e::pres::Sales."
L = "e::bmm::M."
ODD = P + "Facts.Odd]Name"

FILLERS = [[P + "Bulk.Filler %02d" % n, P + "Bulk", "Filler %02d" % n, ""] for n in range(12)]

TABLES = {
    "presentation_subject_areas": (["row_id", "name"], [["e::pres::Sales", "Sales"], ["e::pres::Other", "Other"]]),
    "presentation_tables": (["row_id", "subject_area_id", "name"], [
        [P + "Facts", "e::pres::Sales", "Facts"],
        [P + "Bulk", "e::pres::Sales", "Bulk"],
        ["e::pres::Other.Facts", "e::pres::Other", "Facts"],
    ]),
    "presentation_columns": (["row_id", "table_id", "name", "logical_column_id"], [
        [P + "Facts.Region", P + "Facts", "Region", L + "Fact.Region"],
        [P + "Facts.REGION", P + "Facts", "REGION", L + "Fact.Region Upper"],
        [P + "Facts.Amount", P + "Facts", "Amount", L + "Fact.Amount"],
        [P + "Facts.Margin", P + "Facts", "Margin", L + "Fact.Margin"],
        [P + "Facts.Quantity", P + "Facts", "Quantity", L + "Fact.Quantity"],
        [P + "Facts.Note", P + "Facts", "Note", L + "Fact.Note"],
        [P + "Facts.Unbound", P + "Facts", "Unbound", ""],
        [ODD, P + "Facts", "DiscntValue", L + "Fact.Missing"],
        ["e::pres::Other.Facts.Amount", "e::pres::Other.Facts", "Amount", L + "Fact.Amount"],
    ] + FILLERS),
    "logical_tables": (["row_id", "name"], [[L + "Fact", "Fact"]]),
    "logical_columns": (["row_id", "table_id", "name", "is_measure", "derived_expr_text", "derived_expr_text_desc",
                         "derived_expr_refs", "mapping_expr_text_desc"], [
        [L + "Fact.Region", L + "Fact", "Region", "false", "", "", "", ""],
        [L + "Fact.Region Upper", L + "Fact", "Region Upper", "false", "", "", "", ""],
        [L + "Fact.Amount", L + "Fact", "Amount", "true", "", "", "", ""],
        [L + "Fact.Margin", L + "Fact", "Margin", "true", "%1 - %2", '"M"."Fact"."Amount" -\n "M"."Fact"."Quantity"',
         L + "Fact.Amount\n" + L + "Fact.Quantity\n" + L + "Fact.Amount", ""],
        [L + "Fact.Quantity", L + "Fact", "Quantity", "true", "", "", "", ""],
        [L + "Fact.Note", L + "Fact", "Note", "false", "", "", "", ""],
    ]),
    "aggregation_rules": (["row_id", "logical_column_id", "is_default", "expr_text", "expr_text_desc"], [
        [L + "Fact.Amount#aggr0", L + "Fact.Amount", "false", 'FIRST("%1")', 'FIRST("M"."Fact"."Amount")'],
        [L + "Fact.Amount#aggr1", L + "Fact.Amount", "true", ' SUM ("%1")', 'SUM("M"."Fact"."Amount")'],
        [L + "Fact.Amount#aggr2", L + "Fact.Amount", "true", 'MAX("%1")', 'MAX("M"."Fact"."Amount")'],
    ]),
    "lts_column_map": (["row_id", "logical_column_id", "logical_expr_text_desc", "physical_expr_text_desc"], [
        [L + "Fact.src#map0", L + "Fact.Quantity", '"M"."Fact"."Quantity"', '"S"."F"."UNITS_SOLD"'],
        [L + "Fact.src#map1", L + "Fact.Note", '"M"."Fact"."Note"', '"S"."F"."REMARK"'],
    ]),
    "lineage": (["row_id", "presentation_column_id", "physical_column_id"], [
        ["l0", P + "Facts.Amount", "e::phys::S.F.E"],
        ["l1", P + "Facts.Amount", "e::phys::S.F.A"],
        ["l2", P + "Facts.Amount", "e::phys::S.F.C"],
        ["l3", P + "Facts.Amount", "e::phys::S.F.B"],
        ["l4", P + "Facts.Amount", "e::phys::S.F.D"],
        ["l5", P + "Facts.Amount", "e::phys::S.F.A"],
        ["l6", P + "Facts.Amount", ""],
        ["l7", P + "Facts.Quantity", "e::phys::S.F.UNITS_SOLD"],
    ]),
    "report_lineage": (["row_id", "analysis_id", "analysis_column_id", "presentation_column_id"], [
        ["r0", "e::cat::shared/b", "e::cat::shared/b#c0.1", P + "Facts.Amount"],
        ["r1", "e::cat::shared/a", "e::cat::shared/a#c0.0", P + "Facts.Amount"],
        ["r2", "e::cat::shared/c", "e::cat::shared/c#c0.0", P + "Facts.Amount"],
        ["r3", "e::cat::shared/gone", "e::cat::shared/a#c0.3", P + "Facts.Amount"],
    ]),
    "analysis_columns": (["row_id", "heading"], [
        ["e::cat::shared/a#c0.0", "Amount sold"], ["e::cat::shared/b#c0.1", ""], ["e::cat::shared/c#c0.0", ""],
        ["e::cat::shared/a#c0.3", "Last"],
    ]),
    "analyses": (["row_id", "name", "catalog_path"], [
        ["e::cat::shared/a", "revenue by month", "shared/a"],
        ["e::cat::shared/b", "b", "shared/b"],
        ["e::cat::shared/c", "c", "shared/c"],
    ]),
    "analysis_criteria": (["row_id", "analysis_id", "subject_area"], [
        ["c0", "e::cat::shared/a", '"Sales"'], ["c1", "e::cat::shared/a", "Sales"], ["c2", "e::cat::shared/a", '"Other"'],
    ]),
    "dashboards": (["row_id", "name", "catalog_path"], [
        ["e::cat::shared/_portal/sales overview/dashboard layout", "sales overview", "shared/_portal/sales overview"],
    ]),
    "dashboard_pages": (["row_id", "dashboard_id", "position", "name", "catalog_path"], [
        ["e::cat::shared/_portal/sales overview/page one", "e::cat::shared/_portal/sales overview/dashboard layout", "0",
         "page one", "shared/_portal/sales overview/page one"],
        ["e::cat::shared/_portal/sales overview/trends", "e::cat::shared/_portal/sales overview/dashboard layout", "1",
         "Trends", "shared/_portal/sales overview/trends"],
    ]),
    "dashboard_contents": (["row_id", "container_id", "element", "reference", "target_id"], [
        ["d0", "e::cat::shared/_portal/sales overview/page one", "saw:reportRef", "/shared/a", "e::cat::shared/a"],
        ["d1", "e::cat::shared/_portal/sales overview/page one", "saw:reportRef", "/shared/lost", ""],
        ["d2", "e::cat::shared/_portal/sales overview/page one", "saw:htmlView", "", ""],
        ["d3", "e::cat::shared/_portal/sales overview/trends", "saw:reportRef", "/shared/a", "e::cat::shared/a"],
        ["d4", "e::cat::shared/nowhere", "saw:reportRef", "/shared/b", "e::cat::shared/b"],
    ]),
}
CATALOG = ["report_lineage", "analysis_columns", "analyses", "analysis_criteria", "dashboards", "dashboard_pages",
           "dashboard_contents"]


def write_kb(knowledge, tables):
    with mock.patch.object(test_kb, "TABLES", tables), mock.patch.object(test_kb, "LINKS", {}):
        return test_kb.write_kb(knowledge)


class FindCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work = tempfile.mkdtemp(prefix="kbfind-")
        cls.knowledge = os.path.join(cls.work, "knowledge")
        write_kb(cls.knowledge, TABLES)
        cls.no_catalog = os.path.join(cls.work, "no-catalog")
        write_kb(cls.no_catalog, {name: (header, [] if name in CATALOG else rows) for name, (header, rows) in TABLES.items()})

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.work, True)

    def find(self, *argv):
        return find(*(list(argv) + ["--knowledge", self.knowledge]))

    def shown(self, *argv):
        code, out, err = self.find(*argv)
        self.assertEqual((0, ""), (code, err))
        return shown(out, P + "Facts.")


class WordsTest(unittest.TestCase):
    def test_words_are_split_at_capitals_after_small_letters_and_at_punctuation(self):
        self.assertEqual(["discnt", "value", "order", "day", "dt"], kb_find.words("DiscntValue order_DAY.Dt"))
        self.assertEqual(["t05", "per", "name", "year", "é"], kb_find.words(" T05 Per-Name  Year (É)"))
        self.assertEqual([], kb_find.words(""))
        self.assertEqual([], kb_find.words("!!! --"))

    def test_plural_endings_are_ignored(self):
        self.assertEqual(["office", "category", "class", "gas", "tie", "sery"],
                         [kb_find.stem(w) for w in ["offices", "categories", "class", "gas", "ties", "series"]])
        self.assertEqual(1.0, kb_find.likeness("offices", "office"))

    def test_an_abbreviation_counts_for_less_and_the_less_the_more_it_leaves_out(self):
        self.assertGreater(kb_find.likeness("discount", "discnt"), kb_find.likeness("discount", "dsc"))
        self.assertLess(kb_find.likeness("discount", "dsc"), 1)
        self.assertEqual(0.25 + 0.5 * 3 / 8, kb_find.likeness("qty", "quantity"))
        self.assertEqual(0.0, kb_find.likeness("month", "year"))
        self.assertEqual(0.0, kb_find.likeness("qt", "quantity"), "two letters are not an abbreviation")
        self.assertEqual(0.0, kb_find.likeness("t05", "t0005"), "an abbreviation is letters only")
        self.assertEqual(0.0, kb_find.likeness("rev", "prev"), "the first letter must be the same")

    def test_a_score_has_two_decimals_at_most_and_a_half_goes_up_as_in_the_jar(self):
        # The jar: String.format("%.2f") rounds the shortest decimal form of the number half up.
        for value, text in [(3.0, "3"), (10.0, "10"), (0.625, "0.63"), (0.125, "0.13"), (1.005, "1.01"), (2.675, "2.68"),
                            (1.875, "1.88"), (3.9375, "3.94"), (2.5, "2.5"), (0.4375, "0.44"), (5.995, "6"), (1.3125, "1.31")]:
            self.assertEqual(text, kb_find.score_text(value), value)

    def test_the_function_of_a_rule(self):
        self.assertEqual("SUM", kb_find.function_of(' SUM("%1")'))
        self.assertEqual("COUNT DISTINCT", kb_find.function_of('COUNT DISTINCT ("%1")'))
        self.assertEqual('"%1"', kb_find.function_of(' "%1" '))
        self.assertEqual('("%1")', kb_find.function_of('("%1")'))


class FindColumnsTest(FindCase):
    def test_whole_names_come_first_then_all_words_then_some_words(self):
        self.assertEqual(["REGION | whole name", "Region | whole name", "Amount | some words", "Margin | some words",
                          "Note | some words", "Quantity | some words"],
                         self.shown("Facts region", "--area", "Sales", "--limit", "6"))
        self.assertEqual(["REGION | all words", "Region | some words"], self.shown("upper region"))
        self.assertEqual(["REGION | whole name", "Region | some words"], self.shown("region-UPPER"),
                         "the logical column's name is a whole name; case and punctuation are ignored")

    def test_inside_a_group_the_columns_own_name_outranks_a_table_name_and_a_formula(self):
        self.assertEqual("Note | whole name", self.shown("facts note", "--area", "Sales")[0])
        self.assertEqual("Note | all words", self.shown("note facts", "--area", "Sales")[0])
        self.assertEqual(["Amount | some words", "Note | some words", "Margin | some words"],
                         self.shown("note amounts", "--area", "Sales"),
                         "a plural is the word; Margin has the word only in its formula")
        self.assertEqual(["Quantity | all words", "Margin | all words"], self.shown("qty"),
                         "an abbreviation; Margin has the word only in its formula, so it comes second")
        self.assertEqual(["Note | all words"], self.shown("remark"), "a word of the mapping from the database")

    def test_the_match_is_printed_with_the_words_found_the_words_not_found_and_the_score(self):
        out = self.find("the amount of nothing", "--area", "Sales", "--limit", "1")[1]
        self.assertIn("words looked for: amount, nothing\n", out)
        self.assertIn("1. [kb:e::pres::Sales.Facts.Amount]  (some words: amount; not found: nothing; score 3)\n", out)
        self.assertIn("(all words: qty; score 1.31)", self.find("qty")[1])
        self.assertIn("words looked for: of, the\n", self.find("of the")[1], "only small words: they are looked for")

    def test_at_most_ten_candidates_unless_the_limit_is_given(self):
        code, out, err = self.find("filler")
        self.assertEqual(10, len(shown(out)))
        self.assertIn("candidates: 12, the first 10 shown (--limit 10)\n", out)
        self.assertEqual(shown(out), sorted(shown(out)), "ties are in row identifier order")
        code, more, err = self.find("filler", "--limit", "12")
        self.assertEqual(12, len(shown(more)))
        self.assertIn("candidates: 12\n", more)
        self.assertEqual(shown(out)[:2], shown(self.find("filler", "--limit", "2")[1]))
        for wrong in ("0", "x", "-1", "1.5"):
            code, out, err = self.find("filler", "--limit", wrong)
            self.assertEqual(2, code)
            self.assertIn("--limit needs a whole number of at least 1, not '%s'" % wrong, err)

    def test_a_term_nothing_fits_says_so_says_it_is_no_proof_and_is_exit_0(self):
        for term in ("customers", "!!!"):
            code, out, err = self.find(term)
            self.assertEqual((0, ""), (code, err))
            self.assertIn("candidates: 0\n", out)
            self.assertIn("No presentation column matches.", out)
            self.assertIn("not proof", out)
            self.assertEqual([], shown(out))

    def test_each_candidate_says_what_its_reader_needs(self):
        out = self.find("amount", "--area", "Sales", "--limit", "1")[1]
        self.assertIn('find "amount" in %s, subject area "Sales"\n' % self.knowledge, out)
        self.assertIn("1. [kb:e::pres::Sales.Facts.Amount]  (whole name: amount; score 3)\n", out)
        self.assertIn('   subject area "Sales", presentation table "Facts", column "Amount"\n', out)
        self.assertIn("   logical column [kb:e::bmm::M.Fact.Amount]: measure, default aggregation SUM "
                      "[kb:e::bmm::M.Fact.Amount#aggr1], and 2 other aggregation rules\n", out,
                      "the first default rule is the default; a second one marked default is another rule")
        self.assertIn("   database columns: [kb:e::phys::S.F.A], [kb:e::phys::S.F.B], [kb:e::phys::S.F.C], "
                      "[kb:e::phys::S.F.D], and 1 more (7 paths to the database)\n", out,
                      "each database column once, in order; every path counted")
        self.assertIn("   report columns: 4 use it, for example:\n"
                      '     [kb:e::cat::shared/a#c0.0] heading "Amount sold" in report "shared/a"\n'
                      '     [kb:e::cat::shared/a#c0.3] heading "Last" in report ""\n'
                      '     [kb:e::cat::shared/b#c0.1] in report "shared/b"\n', out)

        margin = self.find("margin")[1]
        self.assertIn('   formula: "M"."Fact"."Amount" -  "M"."Fact"."Quantity"\n', margin, "a line break is a space")
        self.assertIn("   formula refers to: [kb:e::bmm::M.Fact.Amount], [kb:e::bmm::M.Fact.Quantity]\n", margin)
        self.assertIn("   database columns: none traced to the database (a derived column: computed by its formula)\n", margin)
        self.assertIn("   report columns: none uses it\n", margin)

        self.assertIn("   logical column: none recorded\n   database columns: none traced to the database\n",
                      self.find("unbound")[1])
        odd = self.find("discount value")[1]
        self.assertIn("1. [kb:e::pres::Sales.Facts.Odd\\]Name]  (all words: discount, value; score 4.88)\n", odd,
                      "a ] of the identifier is written as the citation form asks")
        self.assertIn("   logical column [kb:e::bmm::M.Fact.Missing]: not a measure\n", odd,
                      "a logical column that is named and is not in the Knowledge Base")
        self.assertIn("(1 path to the database)", self.find("quantity", "--limit", "1")[1])

    def test_the_subject_area_is_given_by_name_or_by_row_identifier(self):
        self.assertEqual(["e::pres::Other.Facts.Amount | whole name", "Amount | whole name", "Margin | all words"],
                         self.shown("amount"))
        self.assertEqual(["Amount | whole name", "Margin | all words"], self.shown("amount", "--area", "Sales"))
        self.assertEqual(["e::pres::Other.Facts.Amount | whole name"], self.shown("amount", "--area", "e::pres::Other"))
        code, out, err = self.find("amount", "--area", "Nowhere")
        self.assertEqual((2, ""), (code, out))
        self.assertIn("no subject area 'Nowhere'", err)
        self.assertIn("The subject areas: Other, Sales", err)

    def test_formula_finds_columns_by_the_text_of_their_formulas(self):
        self.assertEqual(["Margin | formula"], self.shown("--formula", '"FACT"."amount"  -'),
                         "letter case and runs of spaces are ignored; no term is needed")
        out = self.find("--formula", '"fact"."quantity"', "--area", "Sales")[1]
        self.assertIn('find in %s, subject area "Sales", formula contains ""fact"."quantity""\ncandidates: 2\n' % self.knowledge, out)
        self.assertEqual(["Margin | formula", "Quantity | formula"], shown(out, P + "Facts."), "in row identifier order")
        self.assertIn("1. [kb:e::pres::Sales.Facts.Margin]  (formula)\n", out)
        self.assertIn('   matched in the derived formula: "M"."Fact"."Amount" - "M"."Fact"."Quantity"\n', out,
                      "which formula, and its text with a line break as one space")
        self.assertIn('   matched in the mapping [kb:e::bmm::M.Fact.src#map0]: "M"."Fact"."Quantity"\n', out)
        self.assertIn('   matched in the mapping from the database [kb:e::bmm::M.Fact.src#map1]: "S"."F"."REMARK"\n',
                      self.find("--formula", "remark")[1])
        self.assertIn('   matched in the aggregation rule [kb:e::bmm::M.Fact.Amount#aggr0]: FIRST("M"."Fact"."Amount")\n',
                      self.find("--formula", "first(", "--area", "Sales")[1])
        self.assertIn("   matched in the derived formula, as a template: %1 - %2\n", self.find("--formula", "%1 -")[1])

    def test_with_a_term_the_term_ranks_what_the_formula_allows(self):
        out = self.find("margin quantity", "--formula", 'amount" -')[1]
        self.assertEqual(["Margin | all words"], shown(out, P + "Facts."))
        self.assertIn('find "margin quantity" in %s, all subject areas, formula contains "amount" -"\n' % self.knowledge, out)
        self.assertIn("   matched in the derived formula: ", out)
        self.assertEqual([], self.shown("region", "--formula", "quantity"), "the term fits only columns the formula excludes")

    def test_a_formula_nothing_holds_says_so_and_that_it_is_no_proof(self):
        code, out, err = self.find("--formula", "AGO(")
        self.assertEqual((0, ""), (code, err))
        self.assertIn("candidates: 0\n", out)
        self.assertIn("No presentation column has a formula with this text.", out)
        self.assertIn("not proof", out)
        code, out, err = self.find("!!!", "--formula", "quantity")
        self.assertEqual(0, code)
        self.assertIn("candidates: 0\n", out, "a term with no letter and no digit fits nothing, with a formula too")
        self.assertIn("not proof", out)

    def test_a_long_formula_is_shown_as_the_part_around_the_match(self):
        formula = "SUM(" + '"x" + ' * 40 + "CASE WHEN 1 THEN 2 END" + ' + "y"' * 40 + ")"
        text = kb_find.excerpt(formula, "case when 1")
        self.assertTrue(text.startswith("... ") and text.endswith(" ...") and "CASE WHEN 1 THEN 2 END" in text, text)
        self.assertLess(len(text), 140)
        self.assertEqual("a b", kb_find.excerpt(" a \n\t b ", "b"))
        self.assertEqual("x" * 160 + " ...", kb_find.excerpt("x" * 200, "y"))
        self.assertEqual("y" + "x" * 60 + " ...", kb_find.excerpt("y" + "x" * 200, "y"))

    def test_without_a_catalog_it_says_that_no_report_can_confirm(self):
        code, out, err = find("amount", "--limit", "1", "--knowledge", self.no_catalog)
        self.assertEqual(0, code)
        self.assertIn("   report columns: not known (no catalog in this Knowledge Base)\n", out)
        self.assertIn("\nnote: this Knowledge Base has no report columns (no catalog was extracted)", out)

    def test_usage_errors_are_one_line_and_exit_2(self):
        for argv, message in [([], "no term given"), (["  "], "no term given"), (["a", "b"], "more than one term given: 'a' and 'b'"),
                              (["a", "--formula-contains", "x"], "unknown option '--formula-contains'"),
                              (["a", "--limit"], "--limit needs a value"),
                              (["a", "--pages", "--area", "Sales"], "--area"),
                              (["a", "--pages", "--formula", "x"], "--formula"), (["--formula", " "], "no term given"),
                              (["a", "--formula"], "--formula needs a value")]:
            code, out, err = self.find(*argv)
            self.assertEqual((2, ""), (code, out), argv)
            self.assertIn(message, err)
            self.assertEqual(1, err.count("\n"))
        code, out, err = find("a", "--knowledge", os.path.join(self.work, "none"))
        self.assertEqual(2, code)
        self.assertIn("no Knowledge Base", err)
        self.assertEqual(0, find("--help")[0])
        self.assertIn("usage: python tools/kb.py find", find("--help")[1])

    def test_the_same_search_gives_the_same_text_and_writes_nothing(self):
        before = sorted(os.listdir(os.path.join(self.knowledge, "full", "csv")))
        self.assertEqual(self.find("facts amount"), self.find("facts amount"))
        self.assertEqual(before, sorted(os.listdir(os.path.join(self.knowledge, "full", "csv"))))


class FindPagesTest(FindCase):
    PAGE_ONE = "e::cat::shared/_portal/sales overview/page one"

    def test_a_page_is_found_by_its_dashboard_and_page_name_with_the_reports_on_it(self):
        code, out, err = self.find("Sales Overview / Page one", "--pages")
        self.assertEqual((0, ""), (code, err))
        self.assertIn('find --pages "Sales Overview / Page one" in %s\n' % self.knowledge, out)
        self.assertIn("1. page [kb:%s]  (whole name: sales, overview, page, one; score 10)\n" % self.PAGE_ONE, out)
        self.assertIn('   page "page one", position 0 of dashboard "sales overview" '
                      "[kb:e::cat::shared/_portal/sales overview/dashboard layout]\n"
                      "   catalog path: shared/_portal/sales overview/page one\n"
                      "   reports placed on it: 2\n"
                      "     [kb:e::cat::shared/a] subject area Sales, Other\n"
                      "     not in the catalog: /shared/lost (the reference did not resolve)\n", out)

    def test_dashboards_and_reports_are_found_too_and_pages_come_first_on_a_tie(self):
        out = self.find("sales overview", "--pages")[1]
        self.assertEqual(["dashboard e::cat::shared/_portal/sales overview/dashboard layout | whole name",
                          "page %s | all words" % self.PAGE_ONE,
                          "page e::cat::shared/_portal/sales overview/trends | all words"], shown(out))
        self.assertIn('   dashboard "sales overview", catalog path: shared/_portal/sales overview\n   pages: 2\n'
                      '     0. "page one" [kb:%s]\n     1. "Trends" [kb:e::cat::shared/_portal/sales overview/trends]\n'
                      % self.PAGE_ONE, out)
        report = self.find("revenue month", "--pages", "--limit", "1")[1]
        self.assertIn("1. report [kb:e::cat::shared/a]  (all words: revenue, month; score 6)\n"
                      '   report "revenue by month", catalog path: shared/a\n'
                      "   subject area: Sales, Other\n"
                      "   placed on 2 page(s):\n"
                      '     "sales overview / page one" [kb:%s]\n'
                      '     "sales overview / Trends" [kb:e::cat::shared/_portal/sales overview/trends]\n' % self.PAGE_ONE, report)
        self.assertNotIn("\n2. ", report)
        unplaced = self.find("b", "--pages", "--limit", "1")[1]
        self.assertIn("   subject area: not stated\n   placed on no dashboard page\n", unplaced,
                      "a placement on something that is not a page is not counted")
        self.assertIn("   reports placed on it: 1\n", self.find("trends", "--pages")[1])

    def test_a_term_nothing_fits_says_so_says_it_is_no_proof_and_is_exit_0(self):
        code, out, err = self.find("zebra", "--pages")
        self.assertEqual((0, ""), (code, err))
        self.assertIn("candidates: 0\n", out)
        self.assertIn("No dashboard, page or report matches.", out)
        self.assertIn("not proof", out)

    def test_without_a_catalog_it_says_no_page_can_be_named(self):
        code, out, err = find("overview", "--pages", "--knowledge", self.no_catalog)
        self.assertEqual((0, ""), (code, err))
        self.assertIn("candidates: 0\n", out)
        self.assertIn("built without a catalog", out)


class QueryFilesTest(unittest.TestCase):
    def test_every_query_of_find_has_its_header_and_is_one_select(self):
        mine = [q for q in kb_queries.all_queries() if q.name.startswith("find-")]
        self.assertEqual(12, len(mine))
        for query in mine:
            self.assertTrue(query.kind in ("find columns", "find pages"), query.name)
            self.assertTrue(query.sql.upper().startswith("SELECT"), query.name)
            self.assertNotIn(";", query.sql, query.name)
            self.assertEqual(sorted(set(re.findall(r":([a-z_]+)", query.sql))), sorted(query.parameters), query.name)

    def test_the_module_names_no_table_or_column_of_the_knowledge_base(self):
        with open(os.path.join(HERE, "kb_find.py"), encoding="utf-8") as handle:
            text = re.sub(r'[/"]dashboards[/"]', "", handle.read())
        for word in test_kb.KNOWLEDGE_BASE_TABLES + test_kb.COLUMNS_NOT_TO_NAME:
            self.assertIsNone(re.search(r"(?<![A-Za-z_])%s(?![A-Za-z_])" % word, text), word)



if __name__ == "__main__":
    unittest.main()
