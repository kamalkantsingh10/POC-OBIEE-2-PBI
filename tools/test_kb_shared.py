"""Tests of shared-views (Story 8.10): the business tables the subject areas of one estate share, one view
each, the files written for them, and the suggested order of subject areas (samples/bi-analytics-2013, 18 subject areas)."""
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

SAMPLE = os.path.join(os.path.dirname(HERE), "samples", "bi-analytics-2013", "knowledge")


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = kb.main(list(argv))
    return code, out.getvalue(), err.getvalue()


@unittest.skipUnless(os.path.isdir(SAMPLE), "the sample estate is not here")
class SharedViewsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work = tempfile.mkdtemp(prefix="kb-shared-")
        cls.knowledge = os.path.join(cls.work, "knowledge")
        shutil.copytree(SAMPLE, cls.knowledge)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.work, True)

    def setUp(self):
        self.artifacts = os.path.join(self.work, "artifacts")
        shutil.rmtree(self.artifacts, True)

    def rows(self):
        with open(os.path.join(self.artifacts, "shared-views", "shared-views.csv"), encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))

    def shared_views(self):
        code, out, err = run("shared-views", "--knowledge", self.knowledge, "--artifacts", self.artifacts)
        self.assertEqual((0, ""), (code, err), out)
        return out

    def test_the_business_tables_of_every_area_are_grouped_most_shared_first(self):
        out = self.shared_views()
        rows = self.rows()
        self.assertIn("subject areas: 18;", out)
        counts = [int(row["areas"]) for row in rows]
        self.assertEqual(sorted(counts, reverse=True), counts)
        top = rows[0]
        self.assertEqual(int(top["areas"]), len(top["area_names"].split("; ")))
        self.assertTrue(top["subject"].startswith("[kb:"))
        self.assertTrue(all(row["view"].startswith("vw_") for row in rows))
        self.assertNotIn("physical", " ".join(row["replaces"].lower() for row in rows))
        # The suggested order starts with the subject areas that hold the most shared units.
        order = out.split("(suggested order: one subject area at a time):\n", 1)[1].strip().split("\n")
        shared = [int(line.split()[-5]) for line in order]
        self.assertTrue(shared[0] > 0)
        self.assertEqual(sorted(shared, reverse=True), shared)
        # The same inputs give the same file.
        path = os.path.join(self.artifacts, "shared-views", "shared-views.csv")
        with open(path, "rb") as handle:
            first = handle.read()
        self.shared_views()
        with open(path, "rb") as handle:
            self.assertEqual(first, handle.read())

    def test_a_view_file_is_matched_to_the_table_it_replaces(self):
        self.shared_views()
        top = self.rows()[0]
        view = os.path.join(self.artifacts, "shared-views", "vw_any", "vw_any.md")
        os.makedirs(os.path.dirname(view))
        with open(view, "w", encoding="utf-8") as handle:
            handle.write("Status: draft, not reviewed\n\n# vw_any\n\nReplaces: the business table %s\n" % top["subject"])
        out = self.shared_views()
        again = [row for row in self.rows() if row["subject"] == top["subject"]][0]
        self.assertEqual(("vw_any", "Status: draft, not reviewed"), (again["view_file"], again["view_status"]))
        self.assertIn("view written: 1", out)

    def test_views_of_the_flat_layout_are_moved_into_a_folder_each(self):
        # Story 10.8: shared-views moves each file of vw_<name> to vw_<name>/, its questions to open-questions.md.
        self.shared_views()
        top = self.rows()[0]
        folder = os.path.join(self.artifacts, "shared-views")
        text = "Status: draft, not reviewed\n\n# vw_any\n\nReplaces: the business table %s\n" % top["subject"]
        for name, body in (("vw_any.md", text), ("vw_any.sql", "sql\n"), ("vw_any.test.sql", "test\n"),
                           ("vw_any.md.review.csv", "log\n"), ("vw_any.md.check.csv", "check\n"),
                           (os.path.join("open-questions", "vw_any.md"), "questions\n")):
            os.makedirs(os.path.dirname(os.path.join(folder, name)), exist_ok=True)
            with open(os.path.join(folder, name), "w", encoding="utf-8", newline="\n") as handle:
                handle.write(body)
        out = self.shared_views()
        self.assertIn("moved: vw_any -> shared-views/vw_any/ (6 files)\n", out)
        self.assertIn("view written: 1", out)
        self.assertEqual(["open-questions.md", "vw_any.md", "vw_any.md.check.csv", "vw_any.md.review.csv", "vw_any.sql",
                          "vw_any.test.sql"], sorted(os.listdir(os.path.join(folder, "vw_any"))))
        with open(os.path.join(folder, "vw_any", "vw_any.md"), encoding="utf-8") as handle:
            self.assertEqual(text, handle.read())
        self.assertFalse(os.path.exists(os.path.join(folder, "open-questions")))
        self.assertNotIn("moved:", self.shared_views())
        # A file already in the new place is not overwritten: a problem, exit code 3.
        with open(os.path.join(folder, "vw_any.sql"), "w", encoding="utf-8") as handle:
            handle.write("older sql\n")
        code, out, err = run("shared-views", "--knowledge", self.knowledge, "--artifacts", self.artifacts)
        self.assertEqual(3, code, out)
        self.assertIn("problem: vw_any.sql: not moved, vw_any/vw_any.sql is already there", out)
        with open(os.path.join(folder, "vw_any", "vw_any.sql"), encoding="utf-8") as handle:
            self.assertEqual("sql\n", handle.read())


if __name__ == "__main__":
    unittest.main()
