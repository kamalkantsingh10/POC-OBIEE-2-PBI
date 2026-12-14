"""Tests of check-spec (story 8.9, Architecture AD-35): the build spec the agent writes from a reviewed shared
design is checked against that design, item by item and value by value (tools/fixtures/build)."""
import contextlib
import csv
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kb  # noqa: E402
import kb_spec  # noqa: E402

FIXTURE = os.path.join(HERE, "fixtures", "build", "artifacts")


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = kb.main(list(argv))
    return code, out.getvalue(), err.getvalue()


class CheckSpecTest(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="kb-spec-")
        self.addCleanup(shutil.rmtree, self.work, True)
        self.artifacts = os.path.join(self.work, "artifacts")
        shutil.copytree(FIXTURE, self.artifacts)
        self.area = os.path.join(self.artifacts, "subject-areas", "shop-sales")
        self.design = os.path.join(self.area, kb_spec.DESIGN)

    def read_design(self):
        with open(self.design, encoding="utf-8", newline="") as handle:
            return handle.read()

    def write_design(self, text):
        with open(self.design, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)

    def edit(self, change, refresh=True):
        """Change the spec as the agent (or a person) might, and record the design's checksum in it."""
        path = os.path.join(self.area, kb_spec.SPEC)
        with open(path, encoding="utf-8") as handle:
            spec = json.load(handle)
        if change:
            change(spec)
        if refresh:
            design = kb_spec.DesignText(self.design)
            spec["design_sha256"], spec["design_status"] = design.sha256, design.status
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(spec, handle, indent=2)

    def check(self):
        code, out, err = run("check-spec", "--area", "Shop Sales", "--artifacts", self.artifacts)
        with open(os.path.join(self.area, kb_spec.CHECK), encoding="utf-8", newline="") as handle:
            rows = list(csv.reader(handle))[1:]
        return code, {(row[0], row[1]) for row in rows}

    def measure(self, spec, ident):
        return [entry for entry in spec["measures"] if entry["item"] == ident][0]

    def test_a_spec_true_to_the_design_passes(self):
        self.assertEqual((0, set()), self.check())

    def test_an_item_left_out_or_invented_is_a_finding(self):
        def change(spec):
            spec["measures"] = [m for m in spec["measures"] if m["item"] != "M03"]
            spec["measures"].append(dict(self.measure(spec, "M01"), item="M09"))
        self.edit(change)
        code, found = self.check()
        self.assertEqual(3, code)
        self.assertIn(("item_missing", "M03"), found)
        self.assertIn(("item_unknown", "M09"), found)

    def test_a_value_not_in_the_design_is_a_finding(self):
        def change(spec):
            self.measure(spec, "M01")["dax"] = "Revenue = SUM ( 'Fact Sales'[cost_amt] )"
            self.measure(spec, "M02")["format"] = "0.00%"
            spec["model_tables"][0]["fields"][0]["display_name"] = "Year"     # Date's column, Year's name
            spec["views"][1]["columns"][1]["type"] = "whole number"
        self.edit(change)
        code, found = self.check()
        self.assertEqual({("not_in_design", "M01"), ("not_in_design", "M02"), ("not_in_design", "Dim Date"),
                          ("not_in_design", "T02.C02")}, found)

    def test_what_the_design_leaves_open_stays_open(self):
        def change(spec):
            self.measure(spec, "M03")["dax"] = "Target = 0"
            spec["roles"][1]["open"] = "Q7"
        text = self.read_design().replace("#### H01. Calendar\nUsed by a tab: yes\n",
                                          "#### H01. Calendar\nUsed by a tab: yes\nProposal: none until Q1 is answered.\n")
        self.write_design(text)
        self.edit(change)
        code, found = self.check()
        self.assertIn(("decided", "M03"), found)
        self.assertIn(("open_unknown", "S02"), found)
        self.assertIn(("decided", "H01"), found)

    def test_a_mark_that_disagrees_with_the_design_is_a_finding(self):
        def change(spec):
            self.measure(spec, "M02")["used_by_tab"] = "yes"
            spec["model_tables"][1]["date_table"] = True
        self.edit(change)
        code, found = self.check()
        self.assertEqual({("not_in_design", "M02"), ("not_in_design", "Fact Sales")}, found)

    def test_a_reference_the_spec_does_not_hold_is_a_finding(self):
        def change(spec):
            self.measure(spec, "M01")["home_table"] = "Sales"
            spec["relationships"][0]["to"] = "T01.C09"
        self.edit(change)
        code, found = self.check()
        self.assertIn(("reference", "M01"), found)
        self.assertIn(("reference", "R01"), found)

    def test_a_spec_older_than_the_design_is_stale(self):
        self.write_design(self.read_design().replace("Description: Margin over revenue.", "Description: Margin, over revenue."))
        code, found = self.check()
        self.assertEqual(3, code)
        self.assertIn(("stale", ""), found)

    def test_a_design_edited_by_hand_still_checks_when_its_values_stand(self):
        # A person rewrites the fixed lines in their own words and moves them; the values are the same.
        text = self.read_design()
        text = text.replace("Home table: Fact Sales\nFormat: #,0.00\nDisplay folder: Sales\n",
                            "It lives in the table Fact Sales, in the folder Sales, shown as #,0.00.\n")
        text = text.replace("Reads: T02\nDate table: no\n", "This model table reads the view T02. It is not the date table.\n")
        self.write_design(text)
        self.edit(None)
        self.assertEqual((0, set()), self.check())

    def field(self, spec, ident):
        return [f for table in spec["model_tables"] for f in table["fields"] if f["column"] == ident][0]

    def test_a_field_is_copied_from_its_row_and_its_open_visibility_stays_open(self):
        # Story 10.10: the name in the model, hidden, sort by, display folder and summarise are the cells of the
        # field's row; the date table's key is the one its 'Date table:' line names.
        def change(spec):
            self.field(spec, "T01.C03")["sort_by"] = "T01.C01"         # the row says "-"
            self.field(spec, "T02.C02")["summarize"] = "sum"           # the row says none
            self.field(spec, "T02.C04")["shown"] = False               # the row says Hidden no
            self.field(spec, "T02.C04")["model_name"] = "region_name"  # the row says Region
            self.field(spec, "T01.C02")["display_folder"] = None       # the row says Time
            spec["model_tables"][0]["date_key"] = "T01.C03"            # the line names T01.C02
        self.edit(change)
        code, found = self.check()
        self.assertEqual(3, code)
        self.assertEqual({("not_in_design", "Dim Date"), ("not_in_design", "Fact Sales")}, found)
        with open(os.path.join(self.area, kb_spec.CHECK), encoding="utf-8", newline="") as handle:
            details = " ".join(row[2] for row in csv.reader(handle))
        for words in ("Sort by of T01.C03 is '-'", "Summarise of T02.C02 is 'none' in its row and 'sum'",
                      "T02.C04 is hidden in the spec, and its Hidden cell says 'no'",
                      "Name in the model of T02.C04 is 'Region' in its row and 'region_name'",
                      "Display folder of T01.C02 is 'Time' in its row, and the spec leaves it out",
                      "names T01.C03 as its key"):
            self.assertIn(words, details)
        # The design leaves Region's visibility open: the spec leaves it open with the same question, or fails.
        text = self.read_design().replace("| T02.C04 (region_name) | Region | no |", "| T02.C04 (region_name) | Region | open: Q1 |")
        self.write_design(text)
        shutil.copy(os.path.join(FIXTURE, "subject-areas", "shop-sales", kb_spec.SPEC), os.path.join(self.area, kb_spec.SPEC))
        self.edit(None)
        self.assertEqual((3, {("decided", "Fact Sales")}), self.check())
        self.edit(lambda spec: self.field(spec, "T02.C04").update(shown=None, open="Q2"))
        self.assertEqual((3, {("open_unknown", "Fact Sales")}), self.check())
        self.edit(lambda spec: self.field(spec, "T02.C04").update(shown=None, open="Q1"))
        self.assertEqual((0, set()), self.check())
        # The date table's key: the spec may not leave out the key the design names.
        self.edit(lambda spec: spec["model_tables"][0].update(date_key=None))
        self.assertEqual((3, {("not_in_design", "Dim Date")}), self.check())

    def test_a_proposed_cardinality_in_the_row_is_copied(self):
        # Story 10.10: the export prints no cardinality; the row carries the proposal, so the spec copies it.
        old = "| many to one | single |"
        self.write_design(self.read_design().replace(old, "| missing in the export; many to one (proposal, to be signed) | single |"))
        self.edit(None)
        self.assertEqual((0, set()), self.check())
        self.write_design(self.read_design().replace("many to one (proposal, to be signed)", "missing"))
        self.edit(None)
        self.assertEqual((3, {("not_in_design", "R01")}), self.check())

    def test_no_spec_or_no_design_stops(self):
        os.remove(os.path.join(self.area, kb_spec.SPEC))
        code, out, err = run("check-spec", "--area", "Shop Sales", "--artifacts", self.artifacts)
        self.assertEqual(2, code)
        self.assertIn("the agent writes it from the design", err)
        code, out, err = run("check-spec", "--area", "No Such", "--artifacts", self.artifacts)
        self.assertEqual(2, code)



class TogetherTest(unittest.TestCase):
    def test_a_column_of_a_shared_view_may_stand_as_its_own_c_number(self):
        text = "| 1 | Customer | Customer | C01 | x |\n| 2 | Status | Status | T02.C03 | x |"
        check = kb_spec.Check()
        kb_spec.together(check, text, "Customer", "display name", "T02.C01", "Customer", {"T02"})
        kb_spec.together(check, text, "Customer", "display name", "T02.C03", "Status", {"T02"})
        self.assertEqual([], check.findings)
        kb_spec.together(check, text, "Customer", "display name", "T02.C01", "Customer")   # not a shared view
        kb_spec.together(check, text, "Customer", "display name", "T02.C01", "Status", {"T02"})   # wrong line
        self.assertEqual(2, len(check.findings))

if __name__ == "__main__":
    unittest.main()
