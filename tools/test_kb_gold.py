"""Tests of gold-names (story 8.2): the list of a subject area's database tables and columns for Data
Engineering to fill in with gold names, kept across runs and shared between subject areas."""
import contextlib
import csv
import io
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kb  # noqa: E402
import kb_gold  # noqa: E402

CSV = os.path.join(HERE, "fixtures", "catalog-estate", "knowledge", "full", "csv")
HEAD = '"obiee_schema","obiee_table","obiee_column","used_by_tab","gold_table","gold_column"\n'
FIRST = ('"LK","F_AGG","","yes","",""\n'
         '"LK","F_AGG","AMOUNT","yes","",""\n'
         '"LK","F_DETAIL","","yes","",""\n'
         '"LK","F_DETAIL","AMOUNT","yes","",""\n'
         '"LK","F_DETAIL","QTY","yes","",""\n'
         '"LK","F_DETAIL","REGION","yes","",""\n'
         '"LK","F_DETAIL","REGION_UC","yes","",""\n')


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = kb.main(list(argv))
    return code, out.getvalue(), err.getvalue()


def read(path):
    with open(path, encoding="utf-8", newline="") as handle:
        return handle.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)


class GoldNamesTest(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="kb-gold-")
        self.addCleanup(shutil.rmtree, self.work, True)
        self.knowledge = os.path.join(self.work, "knowledge")
        shutil.copytree(CSV, os.path.join(self.knowledge, "full", "csv"))
        self.artifacts = os.path.join(self.work, "artifacts")
        self.file = os.path.join(self.artifacts, "subject-areas", "linked-sa", "gold-names.csv")

    def gold(self, *more):
        return run("gold-names", "--knowledge", self.knowledge, "--artifacts", self.artifacts, *more)

    def test_it_lists_every_table_and_column_of_the_subject_area_with_whether_a_tab_uses_it(self):
        code, out, err = self.gold("--area", "Linked SA")
        self.assertEqual((0, ""), (code, err))
        self.assertEqual(HEAD + FIRST, read(self.file))
        self.assertIn("gold-names.csv: 2 tables, 5 columns (5 of them used by a tab); gold names missing: 7; "
                      "copied from other subject areas: 0; gone: 0\n", out)
        code, out_all, err = self.gold("--all")
        self.assertEqual((0, ""), (code, err))
        self.assertEqual(HEAD + FIRST, read(self.file))

    def test_a_rerun_keeps_what_was_filled_in_and_gives_the_same_bytes(self):
        self.gold("--area", "Linked SA")
        filled = (HEAD + FIRST).replace('"LK","F_DETAIL","","yes","",""', '"LK","F_DETAIL","","yes","gold.fact_detail",""') \
                               .replace('"LK","F_DETAIL","QTY","yes","",""', '"LK","F_DETAIL","QTY","yes","","quantity"')
        write(self.file, filled)
        code, out, err = self.gold("--area", "Linked SA")
        self.assertEqual((0, ""), (code, err))
        self.assertEqual(filled, read(self.file))
        self.assertIn("gold names missing: 5;", out)

    def test_a_row_no_longer_in_the_subject_area_is_kept_as_gone(self):
        self.gold("--area", "Linked SA")
        write(self.file, HEAD + FIRST + '"LK","F_OLD","","yes","gold.old",""\n"LK","F_DETAIL","GONE_COL","no","","x"\n')
        code, out, err = self.gold("--area", "Linked SA")
        self.assertEqual((0, ""), (code, err))
        self.assertEqual(HEAD + FIRST + '"LK","F_DETAIL","GONE_COL","gone","","x"\n"LK","F_OLD","","gone","gold.old",""\n',
                         read(self.file))
        self.assertIn("gone: 2\n", out)
        self.assertIn("gold names missing: 7;", out)

    def test_a_name_given_in_another_subject_area_is_copied_and_two_names_are_a_conflict(self):
        other = os.path.join(self.artifacts, "subject-areas", "other-sa", "gold-names.csv")
        write(other, HEAD + '"LK","F_AGG","","no","gold.fact_agg",""\n"LK","F_AGG","AMOUNT","no","","amount"\n')
        code, out, err = self.gold("--area", "Linked SA")
        self.assertEqual((0, ""), (code, err))
        self.assertIn('"LK","F_AGG","","yes","gold.fact_agg",""\n"LK","F_AGG","AMOUNT","yes","","amount"\n', read(self.file))
        self.assertIn("copied from other subject areas: 2;", out)
        # A third file names F_AGG otherwise: the cell already filled is kept and the conflict is reported.
        third = os.path.join(self.artifacts, "subject-areas", "third-sa", "gold-names.csv")
        write(third, HEAD + '"LK","F_AGG","","no","gold.agg_v2",""\n')
        code, out, err = self.gold("--area", "Linked SA")
        self.assertEqual((3, ""), (code, err))
        self.assertIn("  conflict: F_AGG (LK): here gold.fact_agg, in third-sa gold.agg_v2\n", out)
        self.assertIn('"LK","F_AGG","","yes","gold.fact_agg",""', read(self.file))
        # An empty cell that two other files fill differently stays empty.
        write(self.file, HEAD + FIRST)
        code, out, err = self.gold("--area", "Linked SA")
        self.assertEqual(3, code)
        self.assertIn("conflict: F_AGG (LK): the other subject areas give gold.agg_v2 in third-sa; gold.fact_agg in other-sa", out)
        self.assertIn('"LK","F_AGG","","yes","",""', read(self.file))

    def test_wrong_usage_is_refused(self):
        for argv in ((), ("--area", "Linked SA", "--all"), ("--area", "No Such SA"), ("--all", "extra")):
            code, out, err = self.gold(*argv)
            self.assertEqual(2, code, argv)
            self.assertTrue(err.startswith("error: "), argv)
        write(self.file, '"obiee_table","gold_table"\n"F_AGG","x"\n')
        code, out, err = self.gold("--area", "Linked SA")
        self.assertEqual(2, code)
        self.assertIn("has no column obiee_schema, obiee_column, used_by_tab, gold_column", err)
        self.assertEqual('"obiee_table","gold_table"\n"F_AGG","x"\n', read(self.file))

    def test_missing_counts_a_table_without_gold_table_and_a_column_without_gold_column(self):
        row = dict.fromkeys(kb_gold.HEADER, "")
        self.assertTrue(kb_gold.missing(dict(row, obiee_table="T", used_by_tab="yes")))
        self.assertFalse(kb_gold.missing(dict(row, obiee_table="T", used_by_tab="yes", gold_table="g")))
        self.assertTrue(kb_gold.missing(dict(row, obiee_table="T", obiee_column="C", used_by_tab="no", gold_table="g")))
        self.assertFalse(kb_gold.missing(dict(row, obiee_table="T", obiee_column="C", used_by_tab="no", gold_column="c")))
        self.assertFalse(kb_gold.missing(dict(row, obiee_table="T", used_by_tab="gone")))


if __name__ == "__main__":
    unittest.main()
