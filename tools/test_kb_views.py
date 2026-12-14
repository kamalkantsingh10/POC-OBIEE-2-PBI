"""Tests of the check of a view's files (Story 8.12, AD-38): the description, the script the AI writes with the gold
names, the data test and the questions file."""
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kb_views  # noqa: E402

M = "bi-analytics-2013::bmm::Vera_Yakimovich_VY.Customer"

VIEW = """Status: reviewed 2026-12-13 (0 findings corrected, 0 turned into questions, 1 questions open)

# vw_customer

Replaces: the business table "Customer" [kb:%(m)s]
Business model: Vera_Yakimovich_VY
Reads the detail source "DIM_CUSTOMERS" [kb:%(m)s.src.DIM_CUSTOMERS], joined left outer to DIM_GEO_CUSTOMERS (question Q1)

| Item | Column | Logical column | Type | Empty allowed | Comes from |
|---|---|---|---|---|---|
| C01 | customer | Customer | text, length 70 | yes | DIM_CUSTOMERS.CUST_DESC [kb:%(m)s.src.DIM_CUSTOMERS#map0] |
| C02 | customer_key | Customer Key | number, precision 20 | not stated | DIM_CUSTOMERS.CUSTOMER_ID [kb:%(m)s.src.DIM_CUSTOMERS#map1] |
""" % {"m": M}

SQL = """-- vw_customer: replaces the OBIEE business table "Customer"
CREATE VIEW reporting.vw_customer AS
SELECT
    c.customer_name AS customer,      -- C01, logical column "Customer"
    c.customer_id AS customer_key     -- C02, logical column "Customer Key"
FROM gold.dim_customer c
LEFT JOIN gold.dim_geo g ON c.country_id = g.country_id;
"""

TEST = """-- Subject area: VY
-- Keys: 2 (every column; the third, the count of rows, is the figure)
-- OBIEE query (logical SQL, run in OBIEE):
SELECT "Customer"."Customer", "Customer"."Customer Key", COUNT(*) FROM "VY";
-- View query (run on the reporting views):
SELECT customer, customer_key, COUNT(*) AS row_count FROM reporting.vw_customer
GROUP BY customer, customer_key;
"""


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


class ViewFilesTest(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="kb-views-")
        self.folder = os.path.join(self.work, "artifacts", "shared-views")
        self.view = os.path.join(self.folder, "vw_customer", "vw_customer.md")
        write(self.view, VIEW)
        write(os.path.join(self.folder, "vw_customer", "vw_customer.sql"), SQL)
        write(os.path.join(self.folder, "vw_customer", "vw_customer.test.sql"), TEST)
        write(os.path.join(self.folder, "vw_customer", "open-questions.md"),
              "# Open questions of vw_customer\n\n## Open questions\n\n## Answered questions\n")

    def tearDown(self):
        shutil.rmtree(self.work, True)

    def problems(self):
        return " | ".join(kb_views.read_view(self.view).problems)

    def test_the_four_files_in_form_pass(self):
        view = kb_views.read_view(self.view)
        self.assertEqual([], view.problems)
        self.assertEqual(["customer", "customer_key"], [c["name"] for c in view.columns])

    def test_each_file_out_of_form_says_why(self):
        for name, old, new, expected in (
                ("vw_customer.md", "| Customer Key |", "|  |", "C02: the logical column is empty"),
                ("vw_customer.md", "Logical column", "Logical", "'Column' and 'Logical column'"),
                ("vw_customer.sql", "CREATE VIEW reporting.vw_customer", "CREATE VIEW reporting.vw_other",
                 "does not create the view vw_customer"),
                ("vw_customer.sql", "AS customer_key", "AS cust_key", "does not name the column C02 customer_key"),
                ("vw_customer.sql", "gold.dim_geo", "<<gold table missing: DIM_GEO>>", "holds a placeholder"),
                ("vw_customer.test.sql", ', COUNT(*) FROM "VY"', ' FROM "VY"', "the OBIEE query selects the columns and a count"),
                ("vw_customer.test.sql", "COUNT(*) AS row_count", "1 AS row_count", "GROUP BY <columns>, without DISTINCT"),
                ("vw_customer.test.sql", "GROUP BY customer, customer_key", "", "GROUP BY <columns>, without DISTINCT"),
                ("vw_customer.test.sql", "SELECT customer,", "SELECT DISTINCT customer,", "without DISTINCT"),
                ("vw_customer.test.sql", "-- View query", "-- Query", "'-- View query'")):
            path = os.path.join(self.folder, "vw_customer", name)
            with open(path, encoding="utf-8") as handle:
                before = handle.read()
            write(path, before.replace(old, new))
            self.assertIn(expected, self.problems(), (name, old))
            write(path, before)
        self.assertEqual("", self.problems())
        os.remove(os.path.join(self.folder, "vw_customer", "vw_customer.sql"))
        os.remove(os.path.join(self.folder, "vw_customer", "open-questions.md"))
        self.assertIn("no script vw_customer.sql", self.problems())
        self.assertIn("shared-views/vw_customer/open-questions.md", self.problems())

    def test_a_lost_or_repeated_row_is_counted_on_both_sides(self):
        # Story 10.9: the old form, SELECT DISTINCT on the view, hid a repeated row; it no longer passes.
        write(os.path.join(self.folder, "vw_customer", "vw_customer.test.sql"),
              TEST.replace(', COUNT(*) FROM "VY"', ' FROM "VY"').replace(
                  "SELECT customer, customer_key, COUNT(*) AS row_count FROM reporting.vw_customer\n"
                  "GROUP BY customer, customer_key;", "SELECT DISTINCT customer, customer_key FROM reporting.vw_customer;"))
        problems = self.problems()
        self.assertIn("the OBIEE query selects the columns and a count of rows", problems)
        self.assertIn("the view query is SELECT <columns>, COUNT(*)", problems)
        # The queries may come in either order, and the count may be spelled with spaces.
        write(os.path.join(self.folder, "vw_customer", "vw_customer.test.sql"),
              "-- View query\nSELECT customer, customer_key, count( * ) FROM reporting.vw_customer GROUP BY 1, 2;\n"
              "-- OBIEE query\nSELECT \"Customer\".\"Customer\", \"Customer\".\"Customer Key\", COUNT(*) FROM \"VY\";\n")
        self.assertEqual("", self.problems())

    def test_a_comment_or_a_join_in_the_script_is_not_read_as_anything_else(self):
        # The script is never read for its meaning: only that it creates the view and names each column.
        write(os.path.join(self.folder, "vw_customer", "vw_customer.sql"),
              SQL.replace("FROM gold.dim_customer c", "-- a = b, missing nothing\nFROM gold.dim_customer c\n"
                          "WHERE c.status = 'A' AND c.part_id = 150"))
        self.assertEqual("", self.problems())


class MoveTest(unittest.TestCase):
    """Story 10.8: the views of the old, flat layout move into a folder each, with no content changed."""
    FILES = ("vw_customer.md", "vw_customer.sql", "vw_customer.test.sql", "vw_customer.md.review.csv",
             "vw_customer.md.check.csv")

    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="kb-views-move-")
        self.folder = os.path.join(self.work, "shared-views")
        for name in self.FILES:
            write(os.path.join(self.folder, name), "text of %s\n" % name)
        write(os.path.join(self.folder, "vw_customer_type.md"), "another view\n")
        write(os.path.join(self.folder, "open-questions", "vw_customer.md"), "questions\n")
        write(os.path.join(self.folder, "shared-views.csv"), "view\n")
        write(os.path.join(self.folder, "views.progress.csv"), "view\n")

    def tearDown(self):
        shutil.rmtree(self.work, True)

    def read(self, *path):
        with open(os.path.join(self.folder, *path), encoding="utf-8") as handle:
            return handle.read()

    def test_each_file_moves_to_its_view_folder_unchanged(self):
        moved, problems = kb_views.move_flat(self.folder)
        self.assertEqual(([("vw_customer", 6), ("vw_customer_type", 1)], []), (moved, problems))
        for name in self.FILES:
            self.assertEqual("text of %s\n" % name, self.read("vw_customer", name))
        self.assertEqual("questions\n", self.read("vw_customer", "open-questions.md"))
        self.assertEqual("another view\n", self.read("vw_customer_type", "vw_customer_type.md"))
        self.assertEqual(["shared-views.csv", "views.progress.csv", "vw_customer", "vw_customer_type"],
                         sorted(os.listdir(self.folder)))
        self.assertEqual([os.path.join(self.folder, "vw_customer", "vw_customer.md"),
                          os.path.join(self.folder, "vw_customer_type", "vw_customer_type.md")],
                         kb_views.view_files(self.folder))
        # Run again: nothing left to move.
        self.assertEqual(([], []), kb_views.move_flat(self.folder))

    def test_a_file_already_in_the_new_place_is_never_overwritten(self):
        write(os.path.join(self.folder, "vw_customer", "open-questions.md"), "newer questions\n")
        moved, problems = kb_views.move_flat(self.folder)
        self.assertEqual([("vw_customer_type", 1)], moved)
        self.assertEqual(1, len(problems))
        self.assertIn("open-questions/vw_customer.md: not moved", problems[0])
        # The view is not split: none of its files moved, and the file there is kept as it was.
        self.assertEqual("newer questions\n", self.read("vw_customer", "open-questions.md"))
        self.assertEqual("questions\n", self.read("open-questions", "vw_customer.md"))
        for name in self.FILES:
            self.assertEqual("text of %s\n" % name, self.read(name))


if __name__ == "__main__":
    unittest.main()
