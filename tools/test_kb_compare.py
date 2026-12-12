"""Tests of build-compare and compare (story 8.5): the kit to compare the deployed semantic model with
OBIEE, collected from the reviewed test plan, and the exact comparison of two exported results."""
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

PLAN = """Status: reviewed 2026-12-12 (0 findings corrected, 0 turned into questions, 0 questions open)

# Shop Sales — test plan of the shared design

## Tests

### TEST-001. Revenue by year
Tests: [model:shop-sales#M01]
Compares: OBIEE's Revenue with the model's Revenue
Level of detail: year
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: OBIEE, the deployed model, the same load of gold
Dummy data: cannot be tried (it compares with OBIEE)
OBIEE query:

    SELECT "Time"."Year" s_1, "Sales"."Revenue" s_2 FROM "Shop Sales"

DAX query:

    EVALUATE
    SUMMARIZECOLUMNS ( 'Dim Date'[Year], "Revenue", [Revenue] )

Keys: 1 (Year)
Result:

### TEST-002. Role East Viewer sees only EAST
Tests: [model:shop-sales#S01]
Compares: the rows a user of the role sees
Level of detail: region
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: a user of the role
Dummy data: can be tried
Result:

## Open questions
"""


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = kb.main(list(argv))
    return code, out.getvalue(), err.getvalue()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)


def read(path):
    with open(path, encoding="utf-8", newline="") as handle:
        return handle.read()


class CompareTest(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="kb-compare-")
        self.addCleanup(shutil.rmtree, self.work, True)
        self.artifacts = os.path.join(self.work, "artifacts")
        self.area = os.path.join(self.artifacts, "subject-areas", "shop-sales")
        write(os.path.join(self.area, "test-plan.md"), PLAN)
        self.kit = os.path.join(self.area, "build", "compare")

    def test_gold_is_profiled_and_a_view_is_tested_layer_by_layer(self):
        # Story 8.11: the build fixture (a reviewed design, its checked spec, gold-names.csv), and a plan with a view test.
        shutil.rmtree(self.artifacts)
        shutil.copytree(os.path.join(HERE, "fixtures", "build", "artifacts"), self.artifacts)
        rules = os.path.join(self.work, "semantic-layer.md")
        write(rules, "## Build settings\n\n- SQL of the view scripts: T-SQL\n- Schema of gold: gold\n")
        view_test = """### TEST-003. vw_w_date_d against OBIEE
Tests: [model:shop-sales#T01]
Compares: the rows of the business table Time in OBIEE with the rows of the view
Level of detail: every column
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: OBIEE, the reporting views, the same load of gold
Dummy data: cannot be tried (it compares with OBIEE)
OBIEE query:

    SELECT "Time"."Date" s_1, "Time"."Year" s_2 FROM "Shop Sales"

SQL query:

    SELECT DISTINCT cal_date, cal_year FROM reporting.vw_w_date_d

Keys: 2 (Date, Year)
Result:

## Open questions
"""
        write(os.path.join(self.area, "test-plan.md"), PLAN.replace("## Open questions\n", view_test))
        code, out, err = run("build-compare", "--area", "Shop Sales", "--artifacts", self.artifacts, "--rules", rules)
        self.assertEqual((0, ""), (code, err), out)
        self.assertIn("layer 1:    2 gold tables profiled, 1 placeholders\n", out)
        self.assertIn("layer 2:    1 view tests\n", out)
        obiee = read(os.path.join(self.kit, "gold", "W_SALES_F", "profile-obiee.sql"))
        gold = read(os.path.join(self.kit, "gold", "W_SALES_F", "profile-gold.sql"))
        self.assertIn('SUM("SALES_AMT") AS total FROM "DW"."SHOP"."W_SALES_F"', obiee)
        self.assertIn("SELECT 'REGION_NAME' AS column_name", obiee)
        self.assertIn("NULL AS total", obiee)                       # text: no sum
        self.assertIn("SELECT 'SALES_AMT' AS column_name, COUNT(*) AS row_count, COUNT(*) - COUNT([sales_amount])", gold)
        self.assertIn("FROM [gold].[fact_sales]", gold)
        self.assertNotIn("COST_AMT", gold)                          # no gold name: left out, and a placeholder
        self.assertEqual(obiee.count("UNION ALL"), 3)                # four columns
        self.assertIn("SELECT DISTINCT cal_date, cal_year FROM reporting.vw_w_date_d\n",
                      read(os.path.join(self.kit, "TEST-003", "view.sql")))
        self.assertIn("--keys 2", read(os.path.join(self.kit, "TEST-003", "README.md")))
        readme = read(os.path.join(self.kit, "README.md"))
        self.assertIn("1. Gold against OBIEE's database (`gold/<TABLE>/`, 2 tables): W_DATE_D, W_SALES_F", readme)
        self.assertIn("2. The views against OBIEE (1): TEST-003", readme)
        self.assertIn("- W_SALES_F.COST_AMT: gold name missing", readme)

        # A profile exported from each side is compared on the column's name.
        head = "column_name,row_count,empty_count,distinct_count,smallest,largest,total\n"
        left = os.path.join(self.work, "obiee.csv")
        right = os.path.join(self.work, "gold.csv")
        write(left, head + "SALES_AMT,100,0,90,1.50,99.00,4000.50\n")
        write(right, head + "SALES_AMT,100,0,90,1.5,99,4000.5\n")
        self.assertEqual(0, run("compare", left, right, "--keys", "1")[0])
        write(right, head + "SALES_AMT,98,0,88,1.5,99,3990.5\n")
        self.assertEqual(3, run("compare", left, right, "--keys", "1")[0])

    def test_the_kit_collects_the_queries_of_the_plan_and_says_how_to_run_them(self):
        code, out, err = run("build-compare", "--area", "Shop Sales", "--artifacts", self.artifacts)
        self.assertEqual((0, ""), (code, err))
        self.assertIn("tests:      1 with queries to compare, 1 by hand\n", out)
        self.assertEqual('SELECT "Time"."Year" s_1, "Sales"."Revenue" s_2 FROM "Shop Sales"\n',
                         read(os.path.join(self.kit, "TEST-001", "obiee.sql")))
        self.assertEqual("EVALUATE\nSUMMARIZECOLUMNS ( 'Dim Date'[Year], \"Revenue\", [Revenue] )\n",
                         read(os.path.join(self.kit, "TEST-001", "model.dax")))
        readme = read(os.path.join(self.kit, "TEST-001", "README.md"))
        self.assertIn("--keys 1", readme)
        self.assertIn("the same load of gold", readme)
        self.assertFalse(os.path.exists(os.path.join(self.kit, "TEST-002", "model.dax")))
        self.assertIn("Run it by hand", read(os.path.join(self.kit, "TEST-002", "README.md")))
        self.assertIn("   By hand (1): TEST-002", read(os.path.join(self.kit, "README.md")))

    def test_a_plan_that_is_not_reviewed_or_missing_is_refused(self):
        write(os.path.join(self.area, "test-plan.md"), PLAN.replace("Status: reviewed 2026-12-12", "Status: draft, not reviewed"))
        code, out, err = run("build-compare", "--area", "Shop Sales", "--artifacts", self.artifacts)
        self.assertEqual(2, code)
        self.assertIn("is not reviewed", err)
        code, out, err = run("build-compare", "--area", "Other", "--artifacts", self.artifacts)
        self.assertEqual(2, code)

    def compare(self, obiee, model, *more):
        a, b = os.path.join(self.work, "obiee.csv"), os.path.join(self.work, "model.csv")
        write(a, obiee)
        write(b, model)
        return run("compare", a, b, *more)

    def test_equal_results_pass_and_numbers_are_compared_as_numbers(self):
        code, out, err = self.compare("Year,Revenue\n2025,1234.50\n2026,10\n", "'Dim Date'[Year],[Revenue]\n2026,10.000\n2025,1234.5\n",
                                      "--keys", "1")
        self.assertEqual((0, ""), (code, err))
        self.assertIn("result:     exactly equal\n", out)
        self.assertEqual('"difference","key","column","obiee","model","note"\n', read(os.path.join(self.work, "result.csv")))

    def test_every_difference_is_listed(self):
        code, out, err = self.compare("Year,Revenue,Cost\n2024,1,1\n2025,100,5\n2025,7,7\n",
                                      "Year,Revenue,Cost\n2025,100.01,5\n2026,3,3\n", "--keys", "1")
        self.assertEqual(3, code)
        result = read(os.path.join(self.work, "result.csv"))
        self.assertIn('"duplicate key","2025"', result)
        self.assertIn('"only in OBIEE","2024"', result)
        self.assertIn('"only in the model","2026"', result)
        self.assertIn('"not equal","2025","Revenue","7","100.01",""', result)
        self.assertIn("result:     NOT equal\n", out)
        # An empty value is not zero.
        code, out, err = self.compare("Year,Revenue\n2025,\n", "Year,Revenue\n2025,0\n", "--keys", "1")
        self.assertEqual(3, code)

    def test_wrong_usage_is_refused(self):
        for files, more in ((("Y,R\n", "Y,R,C\n"), ("--keys", "1")), (("Y,R\n", "Y,R\n"), ()), (("Y,R\n", "Y,R\n"), ("--keys", "x")),
                            (("Y,R\n", "Y,R\n"), ("--keys", "3")), (("Y,R\n1\n", "Y,R\n"), ("--keys", "1"))):
            code, out, err = self.compare(files[0], files[1], *more)
            self.assertEqual(2, code, (files, more))
        code, out, err = run("compare", os.path.join(self.work, "none.csv"), os.path.join(self.work, "none.csv"), "--keys", "1")
        self.assertEqual(2, code)


if __name__ == "__main__":
    unittest.main()
