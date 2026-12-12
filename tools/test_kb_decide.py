"""Tests of decide: one verdict of the Operator recorded in a tab's decisions.csv (story 7.2)."""

import contextlib
import io
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import kb  # noqa: E402

SAMPLE = os.path.join(ROOT, "samples", "sampleapp")
MONTHLY = os.path.join(SAMPLE, "artifacts", "dashboards", "sales-overview", "monthly")
TEST_TAB = os.path.join(SAMPLE, "artifacts", "dashboards", "test", "test-tab")
HEADER = '"item_id","decision","row_id","note"\n'
REVENUE = "sampleapp::pres::Sample Sales.Fact Revenue.Revenue"
PRODUCT = "sampleapp::pres::Sample Sales.Dim Products.Prod Dsc"


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = kb.main(list(argv))
    return code, out.getvalue(), err.getvalue()


class DecideTest(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="kb-decide-")
        self.artifacts = os.path.join(self.work, "artifacts")
        self.tab = os.path.join(self.artifacts, "dashboards", "sales-overview", "monthly")
        os.makedirs(self.tab)
        for name in ("fsd_items.csv", "matches.csv", "fsd.md"):
            shutil.copy(os.path.join(MONTHLY, name), self.tab)

    def tearDown(self):
        shutil.rmtree(self.work)

    def decide(self, *argv):
        return run("decide", "--tab", "sales-overview/monthly", "--artifacts", self.artifacts, *argv)

    def decisions(self):
        with open(os.path.join(self.tab, "decisions.csv"), "rb") as handle:
            return handle.read().decode("utf-8")

    def test_the_first_verdict_creates_the_file_with_its_header(self):
        code, out, err = self.decide("V2-product", "confirmed", "--note", "the product's name")
        self.assertEqual(0, code, err)
        self.assertEqual(HEADER + '"V2-product","confirmed","","the product\'s name"\n', self.decisions())
        self.assertIn("recorded:   V2-product confirmed (its one proposed column)", out)
        self.assertIn("check-matches --tab sales-overview/monthly", out)

    def test_a_second_verdict_is_appended_and_the_rows_before_it_keep_their_bytes(self):
        handmade = 'item_id,decision,row_id,note\nF4,rejected,,"no region, ask the author"\n'
        with open(os.path.join(self.tab, "decisions.csv"), "w", newline="") as handle:
            handle.write(handmade)
        code, _, err = self.decide("V2-product", "confirmed")
        self.assertEqual(0, code, err)
        self.assertEqual(handmade + '"V2-product","confirmed","",""\n', self.decisions())

    def test_a_file_without_a_last_line_feed_is_appended_to_on_a_new_line(self):
        with open(os.path.join(self.tab, "decisions.csv"), "w", newline="") as handle:
            handle.write(HEADER + '"F4","rejected","",""')
        self.assertEqual(0, self.decide("V2-product", "rejected")[0])
        self.assertEqual(HEADER + '"F4","rejected","",""\n"V2-product","rejected","",""\n', self.decisions())

    def test_a_verdict_on_the_same_item_and_column_replaces_the_earlier_one_and_says_so(self):
        self.decide("F4", "confirmed", "--row", REVENUE, "--note", "first")
        self.decide("V2-product", "confirmed")
        code, out, _ = self.decide("V2-product", "rejected", "--note", "changed my mind")
        self.assertEqual(0, code)
        self.assertIn("replaced:   the earlier verdict on the same item and column: V2-product, confirmed", out)
        self.assertEqual(HEADER + '"F4","confirmed","%s","first"\n"V2-product","rejected","","changed my mind"\n'
                         % REVENUE, self.decisions())

    def test_naming_the_one_proposed_column_or_leaving_it_out_is_the_same_verdict(self):
        self.decide("V2-product", "confirmed")
        code, out, _ = self.decide("V2-product", "rejected", "--row", PRODUCT)
        self.assertEqual(0, code)
        self.assertIn("replaced:", out)
        self.assertEqual(1, self.decisions().count("V2-product"))

    def test_an_item_with_several_proposed_columns_needs_the_column(self):
        code, _, err = self.decide("K1", "confirmed")
        self.assertEqual(2, code)
        self.assertIn("item K1 has 2 proposed columns; say which one with --row", err)
        self.assertIn(REVENUE, err)
        self.assertFalse(os.path.exists(os.path.join(self.tab, "decisions.csv")))
        self.assertEqual(0, self.decide("K1", "confirmed", "--row", REVENUE)[0])

    def test_an_item_with_no_proposal_needs_the_column_the_operator_named(self):
        code, _, err = self.decide("F4", "confirmed")
        self.assertEqual(2, code)
        self.assertIn("item F4 has no proposed column", err)
        self.assertEqual(0, self.decide("F4", "confirmed", "--row", REVENUE)[0])

    def test_a_rejection_is_of_a_proposed_column(self):
        code, _, err = self.decide("F4", "rejected")
        self.assertEqual(2, code)
        self.assertIn("nothing to reject", err)
        code, _, err = self.decide("V2-product", "rejected", "--row", REVENUE)
        self.assertEqual(2, code)
        self.assertIn("a rejection is of a proposed column", err)
        self.assertIn(PRODUCT, err)
        self.assertFalse(os.path.exists(os.path.join(self.tab, "decisions.csv")))

    def test_a_citation_copied_with_its_brackets_is_written_bare(self):
        self.assertEqual(0, self.decide("F4", "confirmed", "--row", "[kb:%s]" % REVENUE)[0])
        self.assertIn('"F4","confirmed","%s",""' % REVENUE, self.decisions())

    def test_quotes_commas_and_line_breaks_in_the_note_keep_the_file_readable(self):
        self.assertEqual(0, self.decide("V2-product", "confirmed", "--note", 'say "net", not\ngross, please')[0])
        self.assertIn('"V2-product","confirmed","","say ""net"", not gross, please"\n', self.decisions())

    def test_refusals_write_nothing(self):
        cases = [(("NOPE", "confirmed"), "no item NOPE"),
                 (("R1", "confirmed"), "names the page the tab replaces"),
                 (("V2-product", "maybe"), "confirmed or rejected"),
                 (("V2-product",), "give the item and the verdict"),
                 (("V2-product", "confirmed", "--bogus"), "unknown option")]
        for argv, message in cases:
            code, _, err = self.decide(*argv)
            self.assertEqual(2, code, argv)
            self.assertIn(message, err, argv)
        self.assertFalse(os.path.exists(os.path.join(self.tab, "decisions.csv")))

    def test_no_tab_folder_or_no_matches_is_refused(self):
        code, _, err = run("decide", "--tab", "nowhere/at-all", "--artifacts", self.artifacts, "K1", "confirmed")
        self.assertEqual(2, code)
        self.assertIn("was not found", err)
        os.remove(os.path.join(self.tab, "matches.csv"))
        code, _, err = self.decide("V2-product", "confirmed")
        self.assertEqual(2, code)
        self.assertIn("has no matches.csv", err)

    @unittest.skipUnless(os.path.isdir(os.path.join(SAMPLE, "knowledge", "full", "csv")),
                         "needs the sample Knowledge Base, which is not kept in git: samples/sampleapp/knowledge")
    def test_what_it_writes_passes_the_match_check(self):
        knowledge = os.path.join(self.work, "knowledge")
        shutil.copytree(os.path.join(SAMPLE, "knowledge", "full", "csv"), os.path.join(knowledge, "full", "csv"))
        self.decide("V2-product", "confirmed", "--note", "as on the page")
        self.decide("K1", "confirmed", "--row", REVENUE)
        self.decide("V1-target", "rejected", "--note", "not the target")
        code, out, err = run("check-matches", "--tab", "sales-overview/monthly", "--knowledge", knowledge,
                             "--artifacts", self.artifacts)
        self.assertEqual(0, code, out + err)
        self.assertIn("decisions:  3 rows", out)

    def test_the_sample_decisions_file_is_read_as_it_is(self):
        shutil.copy(os.path.join(TEST_TAB, "decisions.csv"), self.tab)
        before = self.decisions()
        # F4 has no verdict in the sample file: appended after its 27 rows, which keep their bytes.
        self.assertEqual(0, self.decide("F4", "confirmed", "--row", REVENUE)[0])
        self.assertTrue(self.decisions().startswith(before))
        # V2-product has one: replaced in its place; the file is rendered again and every other row reads the same.
        code, out, _ = self.decide("V2-product", "rejected", "--note", "test")
        self.assertEqual(0, code)
        self.assertIn("replaced:", out)
        old, new = before.splitlines(), self.decisions().splitlines()
        self.assertEqual(len(old) + 1, len(new))
        changed = [i for i, (a, b) in enumerate(zip(old, new)) if a != b]
        self.assertEqual(1, len(changed))
        self.assertTrue(new[changed[0]].startswith('"V2-product","rejected"'))


if __name__ == "__main__":
    unittest.main()
