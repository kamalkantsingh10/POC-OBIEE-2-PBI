"""Tests of table-lineage (story 10.6): the sheet for the estate and for each subject area, from one predefined
query, giving the same bytes as table-lineage.jar."""
import contextlib
import csv
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import kb  # noqa: E402
import kb_store  # noqa: E402

JAR = os.path.join(ROOT, "build", "obi2pbi.jar")
LINEAGE_JAR = os.path.join(ROOT, "build", "table-lineage.jar")
# Hand-made estates in git, then the public samples when they are on the machine (not in git).
# Each is (name, the extract arguments that read it).
FIXTURES = os.path.join(ROOT, "src", "test", "fixtures")
ESTATES = [("linked-estate", [os.path.join(FIXTURES, "linked-estate")]),
           ("constructed-cases", ["--rpd", os.path.join(FIXTURES, "constructed-cases", "constructed"),
                                  "--catalog", os.path.join(FIXTURES, "constructed-cases", "constructed-catalog")])]
ESTATES += [(name, [os.path.join(ROOT, "estates", name)]) for name in ("sampleapp", "bi-analytics-2013")]


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = kb.main(list(argv))
    return code, out.getvalue(), err.getvalue()


def read(path):
    with open(path, "rb") as handle:
        return handle.read()


def rows(path):
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.reader(handle))


@unittest.skipUnless(os.path.isfile(JAR) and os.path.isfile(LINEAGE_JAR) and shutil.which("java"),
                     "needs java, build/obi2pbi.jar and build/table-lineage.jar (run the build)")
class TableLineageTest(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="kblineage-")
        self.addCleanup(shutil.rmtree, self.work, True)

    def build(self, estate):
        """The estate's Knowledge Base (extracted and loaded) and the jar's sheet of it."""
        name, arguments = estate
        knowledge = os.path.join(self.work, name, "knowledge")
        csv_folder = os.path.join(knowledge, "full", "csv")
        for command in (["java", "-jar", JAR, "extract"] + arguments + ["--out", csv_folder],
                        ["java", "-jar", LINEAGE_JAR, csv_folder, "--out", os.path.join(knowledge, "jar.csv")]):
            done = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            self.assertIn(done.returncode, (0, 3), done.stdout.decode("utf-8", "replace"))
        code, out, err = run("load", "--knowledge", knowledge)
        self.assertEqual(0, code, err)
        return knowledge

    def test_the_sheet_is_the_jars_byte_for_byte_and_each_subject_area_has_its_own_rows(self):
        tried = 0
        for estate in ESTATES:
            if not os.path.exists(estate[1][-1]):
                continue
            tried += 1
            knowledge = self.build(estate)
            code, out, err = run("table-lineage", "--all", "--knowledge", knowledge)
            self.assertEqual(0, code, err)
            jar = os.path.join(knowledge, "jar.csv")
            self.assertEqual(read(jar), read(os.path.join(knowledge, "full", "derived", "table-lineage.csv")), estate[0])
            whole = rows(jar)
            header, body = whole[0], whole[1:]
            names = sorted({row[1] for row in body if row[1]})
            for name in names:
                area = rows(os.path.join(knowledge, "areas", "derived", kb_store.folder_name(name) + ".table-lineage.csv"))
                self.assertEqual(header, area[0])
                self.assertEqual([row for row in body if row[1] == name], area[1:], name)
            self.assertIn("estate:", out)
        self.assertGreaterEqual(tried, 2, "the hand-made estates are in git")

    def test_one_subject_area_writes_its_file_only(self):
        knowledge = self.build(ESTATES[0])
        name = rows(os.path.join(knowledge, "jar.csv"))[1][1]
        code, out, err = run("table-lineage", "--area", name, "--knowledge", knowledge)
        self.assertEqual(0, code, err)
        self.assertFalse(os.path.exists(os.path.join(knowledge, "full", "derived")))
        self.assertTrue(os.path.isfile(os.path.join(knowledge, "areas", "derived",
                                                    kb_store.folder_name(name) + ".table-lineage.csv")))
        self.assertNotIn("estate:", out)

    def test_wrong_usage_is_refused(self):
        self.assertEqual(2, run("table-lineage")[0])
        self.assertEqual(2, run("table-lineage", "--all", "--area", "x")[0])


if __name__ == "__main__":
    unittest.main()
