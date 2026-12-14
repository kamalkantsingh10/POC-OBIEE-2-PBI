"""Tests of reset (story 10.4): a clean slate for a new export, listed first, deleted only with --yes,
people's documents only with --artifacts."""
import contextlib
import io
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kb  # noqa: E402


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = kb.main(list(argv))
    return code, out.getvalue(), err.getvalue()


def write(path, text="x"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


class ResetTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        self.knowledge = os.path.join(self.root, "knowledge")
        self.artifacts = os.path.join(self.root, "artifacts")
        for half in ("rpd", "catalog"):
            write(os.path.join(self.knowledge, "input", half, "PUT-THE-EXPORT-HERE.md"), "note")
        write(os.path.join(self.knowledge, "input", "rpd", "oracle", "bi", "server", "base", "PhysicalTable", "a.xml"))
        write(os.path.join(self.knowledge, "input", "catalog", "shared", "report"))
        write(os.path.join(self.knowledge, "full", "csv", "manifest.csv"))
        write(os.path.join(self.knowledge, "full", "kb.sqlite"))
        write(os.path.join(self.knowledge, "areas", "sales.sqlite"))
        write(os.path.join(self.knowledge, "schema.md"))
        write(os.path.join(self.artifacts, "subject-areas", "sales", "gold-names.csv"))

    def reset(self, *extra):
        return run("reset", "--knowledge", self.knowledge, "--artifacts-folder", self.artifacts, *extra)

    def exists(self, *parts):
        return os.path.exists(os.path.join(self.root, *parts))

    def test_without_yes_it_lists_everything_and_deletes_nothing(self):
        code, out, _ = self.reset()
        self.assertEqual(0, code)
        for listed in ("input/rpd/ (all but PUT-THE-EXPORT-HERE.md): 1 file",
                       "input/catalog/ (all but PUT-THE-EXPORT-HERE.md): 1 file", "knowledge/full: 2 files",
                       "knowledge/areas: 1 file"):
            self.assertIn(listed, out)
        self.assertNotIn("would delete:  " + self.artifacts, out)
        self.assertIn("nothing deleted", out)
        self.assertTrue(self.exists("knowledge", "full", "kb.sqlite"))
        self.assertTrue(self.exists("knowledge", "input", "rpd", "oracle"))

    def test_with_yes_the_export_and_the_knowledge_base_go_and_the_notes_schema_and_artifacts_stay(self):
        code, out, _ = self.reset("--yes")
        self.assertEqual(0, code)
        self.assertIn("deleted:", out)
        for gone in (("knowledge", "input", "rpd", "oracle"), ("knowledge", "input", "catalog", "shared"),
                     ("knowledge", "full"), ("knowledge", "areas")):
            self.assertFalse(self.exists(*gone), gone)
        for kept in (("knowledge", "input", "rpd", "PUT-THE-EXPORT-HERE.md"),
                     ("knowledge", "input", "catalog", "PUT-THE-EXPORT-HERE.md"), ("knowledge", "schema.md"),
                     ("artifacts", "subject-areas", "sales", "gold-names.csv")):
            self.assertTrue(self.exists(*kept), kept)
        code, out, _ = self.reset()
        self.assertEqual(0, code)
        self.assertIn("nothing to delete", out)

    def test_peoples_documents_go_only_with_artifacts_and_yes(self):
        _, out, _ = self.reset("--artifacts")
        self.assertIn("artifacts: 1 file", out)
        self.assertIn("reset --yes --artifacts", out)
        self.assertTrue(self.exists("artifacts"))
        code, _, _ = self.reset("--artifacts", "--yes")
        self.assertEqual(0, code)
        self.assertFalse(self.exists("artifacts"))
        self.assertTrue(self.exists("knowledge", "schema.md"))

    def test_a_stray_argument_or_a_missing_knowledge_folder_is_refused(self):
        code, _, err = self.reset("now")
        self.assertEqual(2, code)
        self.assertIn("no argument", err)
        code, _, err = run("reset", "--knowledge", os.path.join(self.root, "nowhere"))
        self.assertEqual(2, code)
        self.assertIn("project folder", err)


if __name__ == "__main__":
    unittest.main()
