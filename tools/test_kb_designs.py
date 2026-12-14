"""Tests of check-doc, assemble-doc and answer on the designs and test plans of Epic 7
(docs/skill-conventions.md section 14; tools/kb_designs.py).

    python -m unittest discover -s tools -p "test_kb_designs.py"

The Knowledge Base is the hand-made estate kept with the tests, tools/fixtures/catalog-estate, copied to a
temporary folder (its database and the Slice of "Linked SA" are made there, never in the fixture). Its one
subject area, "Linked SA", has three tabs that use it. The documents are written by the tests: a shared
design that passes, a tab's design on it (page a of "Dash One", with its fsd_items.csv, matches.csv and
decisions.csv written by hand), a test plan of each; then every finding raised by one small change. The
tab also draws on a second subject area, "Other SA", whose shared design is a hand-made file: the estate
has only one subject area, and a [model:...] is resolved by reading the cited area's to-be-model.md.
"""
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
import kb_designs  # noqa: E402

FIXTURE = os.path.join(HERE, "fixtures", "catalog-estate", "knowledge", "full", "csv")
P = "linked-estate::pres::Linked SA.Facts."
B = "linked-estate::bmm::Linked BM."
D = "linked-estate::phys::LK."
R = "linked-estate::cat::shared/linked/every outcome#"


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = kb.main(list(argv))
    return code, out.getvalue(), err.getvalue()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(text.encode("utf-8"))


def read(path):
    with open(path, "rb") as handle:
        return handle.read().decode("utf-8")


def write_csv(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        csv.writer(handle, quoting=csv.QUOTE_ALL, lineterminator="\n").writerows(rows)


QUESTIONS = """## Open questions

### Q1. How many decimal places does AMOUNT have?
Why it matters: the new column needs a precision.
How to get the answer: ask the database owner for the definition of F_DETAIL.AMOUNT.
Answer:

## Answered questions
"""

# The shared design of "Linked SA", in parts. It covers the 22 rows the tabs use: cited, or under Not described.
MODEL_PARTS = {
    "000-summary.md": """Status: draft, not reviewed

# Shared design: Linked SA

| | |
|---|---|
| Subject area | Linked SA |
| As-is document | as-is.md, Status: draft, not reviewed |
| Tabs that use it | 3 |
""",
    "010-new-tables.md": """## New tables and views

### T01. SALES_DETAIL
Used by a tab: yes
One table for the detail [kb:%(D)sF_DETAIL] and the aggregate [kb:%(D)sF_AGG], which the logical table [kb:%(B)sFact] reads through two sources [kb:%(B)sFact.src.A Detail] [kb:%(B)sFact.src.B Aggregate].

| Column | Name | Type | Empty allowed | Comes from |
|---|---|---|---|---|
| T01.C01 | AMOUNT | number, decimal places: missing | missing | [kb:%(D)sF_DETAIL.AMOUNT] [kb:%(D)sF_AGG.AMOUNT] |
| T01.C02 | QTY | whole number | missing | [kb:%(D)sF_DETAIL.QTY] |
| T01.C03 | REGION | text, length missing | missing | [kb:%(D)sF_DETAIL.REGION] |
| T01.C04 | REGION_UC | text, length missing | missing | [kb:%(D)sF_DETAIL.REGION_UC] |
""",
    "020-semantic-model.md": """## Semantic model

The model has one table, Facts [kb:linked-estate::pres::Linked SA.Facts].

### Relationships

| R01 | SALES_DETAIL.REGION | SALES_DETAIL.REGION_UC | one to one | single | stands for the two region columns [kb:%(P)sREGION] |

### Measures

#### M01. Amount
```
SUM(AMOUNT)
```
Replaces [kb:%(P)sAmount], and the report's own calculation [kb:%(R)sc0.4].
Aggregation: sum.
Used by a tab: yes
Proposal (not from OBIEE; to be signed): Amount = SUM(SALES_DETAIL.AMOUNT)
DAX (proposal, to be signed):

    Amount = SUM ( SALES_DETAIL[AMOUNT] )

#### M02. Margin
```
"Linked BM"."Fact"."Amount" - "Linked BM"."Fact"."Quantity"
```
Replaces [kb:%(P)sMargin], computed from [kb:%(P)sQuantity].
Aggregation: none; computed from two measures.
Used by a tab: yes
Proposal (not from OBIEE; to be signed): Margin = [Amount] - [Quantity]
DAX (proposal, to be signed):

    Margin = [Amount] - [Quantity]

### Hierarchies

#### H01. Region
Used by a tab: yes
Levels: REGION, from the new column T01.C03.

### Security

#### S01. Everyone
Used by a tab: yes
Role: every user; no filter.
DAX row filter: none (every row).
""",
    "030-left-out.md": """## Left out

1 presentation column that no tab uses, Region [kb:%(P)sRegion]: it is carried by T01.C03 and marked not used by any tab.
""",
    "040-not-described.md": """## Not described

- [kb:%(P)sUnbound] — a presentation column with no logical column: nothing to build
- [kb:%(P)sNote] — a text column no report shows a figure of
- [kb:%(R)sc0.5] — outside the semantic model
- [kb:%(R)sc0.11] — a bin over a dataset, outside the semantic model
- [kb:%(R)sc0.12] — outside the semantic model
- [kb:%(R)sc0.14] — not a column reference
""",
    "990-open-questions.md": QUESTIONS,
}
MODEL_PARTS = {name: text % {"P": P, "B": B, "D": D, "R": R} for name, text in MODEL_PARTS.items()}

# The shared design of a second subject area: hand-made, only read for its items.
OTHER_MODEL = """Status: draft, not reviewed

# Shared design: Other SA

| | |
|---|---|
| Subject area | Other SA |

## New tables and views

### T01. REGIONS

| T01.C01 | REGION_NAME | text | missing | from the database |

## Open questions

## Answered questions
"""

ITEMS = [["item_id", "kind", "fsd_anchor", "fsd_text", "existing_id"],
         ["page", "replaces", "p1", "It replaces Dash One / page a", "linked-estate::cat::shared/dash one/page a"],
         ["K1", "measure", "t1.r2.c1", "Amount", ""],
         ["K2", "measure", "t1.r3.c1", "Margin", ""],
         ["A1", "attribute", "t1.r4.c1", "Region", ""],
         ["F1", "filter", "p5", "Region filter", ""],
         ["X1", "calculation", "t1.r5.c1", "Amount times two", ""]]
MATCHES = [["item_id", "fsd_anchor", "fsd_text", "row_id", "confidence", "basis", "status"],
           ["K1", "t1.r2.c1", "Amount", P + "Amount", "95", "the same name", "proposed"],
           ["K2", "t1.r3.c1", "Margin", P + "Margin", "95", "the same name", "proposed"],
           ["A1", "t1.r4.c1", "Region", P + "REGION", "70", "a close name", "proposed"],
           ["F1", "p5", "Region filter", P + "Region", "70", "a close name", "proposed"],
           ["X1", "t1.r5.c1", "Amount times two", "", "0", "nothing fits", "unmatched"]]
# K1 and A1 are confirmed with an empty row_id: the item's one proposed column (section 10.8).
DECISIONS = [["item_id", "decision", "row_id", "note"],
             ["K1", "confirmed", "", ""],
             ["K2", "confirmed", P + "Margin", "as proposed"],
             ["A1", "confirmed", "", ""],
             ["F1", "confirmed", "", ""]]

TAB_PARTS = {
    "000-summary.md": """Status: draft, not reviewed

# Tab design: Dash One / page a

| | |
|---|---|
| Tab | dash-one/page-a |
| Matches | from an FSD |
| Subject areas | Linked SA; Other SA |
""",
    "010-fields.md": """## Fields

### K1. Amount
Match: [kb:%(P)sAmount]
From: [model:linked-sa#M01]

### K2. Margin
Match: [kb:%(P)sMargin]
From: [model:linked-sa#M02]

### A1. Region
Match: [kb:%(P)sREGION]
From: [model:linked-sa#T01.C04]
From: [model:other-sa#T01.C01]
Note: the region's name comes from the second subject area.

### F1. Region filter
Match: [kb:%(P)sRegion]
From: [model:linked-sa#T01.C03]
""",
    "020-filters.md": """## Filters and prompts

| P01 | Region | the prompt on the page | [kb:linked-estate::cat::shared/dash one/page a#item2] |
""",
    "030-unresolved.md": """## Unresolved fields

- X1: no confirmed verdict; the report's own formula is for the Operator to decide.
""",
    "990-open-questions.md": """## Open questions

### Q1. Is the filter on Region a prompt or fixed?
Why it matters: a prompt is a slicer, a fixed filter is not.
How to get the answer: ask the owner of the dashboard.
Answer:

## Answered questions
""",
}
TAB_PARTS = {name: text % {"P": P} for name, text in TAB_PARTS.items()}


def test(number, what, tests, compares="the OBIEE figure with the new one"):
    return ("### TEST-%03d. %s\nTests: %s\nCompares: %s\nLevel of detail: the whole table\nFilters: none\n"
            "Equal when: exact\nNeeds: both databases\nDummy data: can be tried\nResult:\n" % (number, what, tests, compares))


MODEL_PLAN = ("Status: draft, not reviewed\n\n# Test plan: Linked SA\n\n| | |\n|---|---|\n| Design | to-be-model.md |\n"
              "| Its status | Status: draft, not reviewed |\n\n## Tests\n\n"
              + test(1, "Rows of SALES_DETAIL", "[model:linked-sa#T01]", "the rows of [kb:%sF_DETAIL] with the rows of "
                     "SALES_DETAIL" % D) + "\n"
              + test(2, "Amount", "[model:linked-sa#M01]") + "\n"
              + test(3, "Margin and the region relationship", "[model:linked-sa#M02] [model:linked-sa#R01]") + "\n"
              + test(4, "Region drill and security", "[model:linked-sa#H01], [model:linked-sa#S01]") + "\n"
              + QUESTIONS)

TAB_PLAN = ("Status: draft, not reviewed\n\n# Test plan: Dash One / page a\n\n| | |\n|---|---|\n| Design | to-be-tab.md |\n"
            "| Its status | Status: draft, not reviewed |\n\n## Tests\n\n"
            + test(1, "The figures", "K1, K2", "the page with the new report; the measures are proven by "
                   "[test:linked-sa#TEST-002] and [test:linked-sa#TEST-003]") + "\n"
            + test(2, "The region and its filter", "A1, F1, P01") + "\n"
            + QUESTIONS)


class DesignsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shared = tempfile.mkdtemp(prefix="kbdesigns-kb-")
        cls.knowledge = os.path.join(cls.shared, "knowledge")
        shutil.copytree(FIXTURE, os.path.join(cls.knowledge, "full", "csv"))
        code, out, err = run("units", "--area", "Linked SA", "--used", "--knowledge", cls.knowledge)
        assert code == 0, err

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.shared, True)

    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="kbdesigns-")
        self.addCleanup(shutil.rmtree, self.work, True)
        self.artifacts = os.path.join(self.work, "artifacts")
        self.area = os.path.join(self.artifacts, "subject-areas", "linked-sa")
        self.tab = os.path.join(self.artifacts, "dashboards", "dash-one", "page-a")
        self.model = os.path.join(self.area, "to-be-model.md")
        self.design = os.path.join(self.tab, "to-be-tab.md")
        self.model_plan = os.path.join(self.area, "test-plan.md")
        self.tab_plan = os.path.join(self.tab, "test-plan.md")
        self.write_parts(self.model, MODEL_PARTS)
        write(os.path.join(self.artifacts, "subject-areas", "other-sa", "to-be-model.md"), OTHER_MODEL)
        write_csv(os.path.join(self.tab, "fsd_items.csv"), ITEMS)
        write_csv(os.path.join(self.tab, "matches.csv"), MATCHES)
        write_csv(os.path.join(self.tab, "decisions.csv"), DECISIONS)
        self.write_parts(self.design, TAB_PARTS)
        write(self.model_plan, MODEL_PLAN)
        write(self.tab_plan, TAB_PLAN)

    # ------------------------------------------------------------------ helpers

    def write_parts(self, document, parts, changes=None):
        parts = dict(parts)
        parts.update(changes or {})
        folder = document[:-3] + ".parts"
        shutil.rmtree(folder, True)
        for name, text in parts.items():
            if text is not None:
                write(os.path.join(folder, name), text)
        code, out, err = run("assemble-doc", document)
        self.assertEqual((0, ""), (code, err), out)

    def check(self, document, *more):
        return run("check-doc", document, "--knowledge", self.knowledge, *more)

    def findings(self, document):
        with open(document + ".check.csv", encoding="utf-8", newline="") as handle:
            return [row for row in csv.reader(handle)][1:]

    def kinds(self, document):
        return [row[0] for row in self.findings(document)]

    def assertPasses(self, document, *more):
        code, out, err = self.check(document, *more)
        self.assertEqual((0, ""), (code, err), out + "\n" + read(document + ".check.csv"))
        return out

    def assertFinds(self, document, expected, *more):
        code, out, err = self.check(document, *more)
        self.assertEqual((3, ""), (code, err), out)
        self.assertEqual(expected, self.kinds(document), out + "\n" + read(document + ".check.csv"))
        return out

    def change(self, path, old, new):
        text = read(path)
        self.assertIn(old, text)
        write(path, text.replace(old, new, 1))

    # ------------------------------------------------------------------ the shared design

    def test_the_shared_design_passes_and_says_what_it_holds(self):
        out = self.assertPasses(self.model)
        self.assertEqual(
            "document:   %s (status: draft)\n"
            "kind:       shared design (to-be-model.md): covers the whole subject area\n"
            "area:       Linked SA (named in the document)\n"
            "required:   23 rows of the subject area\n"
            "used:       5 items marked used by a tab, 0 not\n"
            "covered:    23 rows (6 only listed as not described)\n"
            "items:      10 (tables 1, columns 4, relationships 1, measures 2, hierarchies 1, security rules 1)\n"
            "added for tabs: 0\n"
            "citations:  23 [kb:...] checked, 0 [answer:...] checked\n"
            "questions:  1 open, 0 answered\n"
            "quotes:     0 texts between backticks or fence lines compared with the units\n"
            "findings:   0  -> %s\n"
            "warnings:   0\n" % (self.model, self.model + ".check.csv"), out)
        self.assertEqual("", read(self.model + ".check.csv").split("\n", 1)[1])

    def test_a_used_row_neither_cited_nor_not_described_is_not_covered(self):
        self.write_parts(self.model, MODEL_PARTS, {"040-not-described.md": MODEL_PARTS["040-not-described.md"].replace(
            "- [kb:%sNote] — a text column no report shows a figure of\n" % P, "")})
        self.assertFinds(self.model, ["not_covered"])
        self.assertEqual([P + "Note", "presentation_columns", "", "table-01-fact"], self.findings(self.model)[0][1:5])

    def test_a_row_the_tabs_do_not_use_need_not_be_covered_and_may_be_cited(self):
        # Region (no tab uses it) is in the Slice and its unit states it: it may be cited, and is not required.
        self.write_parts(self.model, MODEL_PARTS, {"030-left-out.md": "## Left out\n\nRegion [kb:%sRegion].\n" % P})
        self.assertPasses(self.model)

    def test_a_citation_outside_the_slice_is_unknown(self):
        self.write_parts(self.model, MODEL_PARTS, {"030-left-out.md": "## Left out\n\nNone [kb:%sNope]. Region [kb:%sRegion].\n" % (P, P)})
        self.assertFinds(self.model, ["unknown_citation"])
        self.assertIn("not in the subject area's Slice", self.findings(self.model)[0][5])

    def test_an_identifier_used_twice_is_a_duplicate_item(self):
        self.write_parts(self.model, MODEL_PARTS, {"010-new-tables.md": MODEL_PARTS["010-new-tables.md"]
                                                   + "| T01.C02 | QTY again | whole number | missing | computed |\n"})
        self.assertFinds(self.model, ["duplicate_item"])
        self.assertIn("T01.C02 is used a second time", self.findings(self.model)[0][5])
        self.assertEqual("new-tables", self.findings(self.model)[0][4], "the part to correct")

    def test_an_item_without_its_used_mark_or_its_dax_is_a_finding(self):
        semantic = MODEL_PARTS["020-semantic-model.md"]
        no_mark = semantic.replace("#### H01. Region\nUsed by a tab: yes\n", "#### H01. Region\n")
        self.write_parts(self.model, MODEL_PARTS, {"020-semantic-model.md": no_mark})
        self.assertFinds(self.model, ["item_without_used_mark"])
        self.assertIn("H01 has no line 'Used by a tab: yes'", self.findings(self.model)[0][5])
        maybe = semantic.replace("#### H01. Region\nUsed by a tab: yes\n", "#### H01. Region\nUsed by a tab: maybe\n")
        self.write_parts(self.model, MODEL_PARTS, {"020-semantic-model.md": maybe})
        self.assertFinds(self.model, ["item_without_used_mark"])
        no_dax = semantic.replace("DAX row filter: none (every row).", "")
        self.write_parts(self.model, MODEL_PARTS, {"020-semantic-model.md": no_dax})
        self.assertFinds(self.model, ["item_without_dax"])
        self.assertIn("S01 has no DAX", self.findings(self.model)[0][5])
        # DAX written only inside a fenced block does not count: the line must start 'DAX' outside it.
        fenced = semantic.replace("DAX row filter: none (every row).", "```\nDAX row filter\n```")
        self.write_parts(self.model, MODEL_PARTS, {"020-semantic-model.md": fenced})
        self.assertFinds(self.model, ["item_without_dax"])
        # A not-used item passes with 'no'; columns and relationships need neither line.
        self.write_parts(self.model, MODEL_PARTS, {"020-semantic-model.md": semantic.replace(
            "#### H01. Region\nUsed by a tab: yes\n", "#### H01. Region\nUsed by a tab: no\n")})
        out = self.assertPasses(self.model)
        self.assertIn("used:       4 items marked used by a tab, 1 not\n", out)

    def test_two_measures_with_the_same_formula_and_rows_are_a_duplicate_item(self):
        again = ("#### M03. Margin again\nUsed by a tab: yes\nDAX: [Margin]\n```\n\"Linked BM\".\"Fact\".\"Amount\"  -  \"Linked BM\".\"Fact\".\"Quantity\"\n"
                 "```\nReplaces [kb:%sMargin], computed from [kb:%sQuantity].\n\n### Hierarchies" % (P, P))
        self.write_parts(self.model, MODEL_PARTS, {"020-semantic-model.md": MODEL_PARTS["020-semantic-model.md"].replace(
            "### Hierarchies", again)})
        self.assertFinds(self.model, ["duplicate_item"])
        self.assertIn("M03 has the same OBIEE formula", self.findings(self.model)[0][5])
        # The same formula text over other rows is another measure.
        self.write_parts(self.model, MODEL_PARTS, {"020-semantic-model.md": MODEL_PARTS["020-semantic-model.md"].replace(
            "### Hierarchies", again.replace("[kb:%sQuantity]" % P, "[kb:%sAmount]" % P))})
        self.assertPasses(self.model)

    def test_a_rule_in_a_table_row_or_a_hierarchy_without_columns_is_a_finding(self):
        semantic = MODEL_PARTS["020-semantic-model.md"]
        self.write_parts(self.model, MODEL_PARTS, {"020-semantic-model.md": semantic.replace(
            "Levels: REGION, from the new column T01.C03.", "Levels: REGION.")})
        self.assertFinds(self.model, ["hierarchy_without_levels"])
        self.write_parts(self.model, MODEL_PARTS, {"020-semantic-model.md": semantic.replace(
            "Levels: REGION, from the new column T01.C03.", "Levels: none until Q1 is answered.")})
        self.assertPasses(self.model)
        self.write_parts(self.model, MODEL_PARTS, {"020-semantic-model.md": semantic + "\n| Item | Rule |\n|---|---|\n| S09 | Everyone else |\n"})
        self.assertFinds(self.model, ["item_not_a_heading"])

    def test_a_model_table_that_reads_two_views_is_a_finding(self):
        self.write_parts(self.model, MODEL_PARTS, {"020-semantic-model.md": MODEL_PARTS["020-semantic-model.md"]
                                                   + "\n#### Model table Two\nReads: T01, T02\n"})
        self.assertFinds(self.model, ["reads_more_than_one"])

    def write_view(self, name="vw_sales_detail", rows=None, extra="", questions=True):
        # AD-36, AD-38, Story 10.8: a reporting view is a folder of artifacts/shared-views/, its questions in it.
        if rows is None:
            rows = []
            for line in MODEL_PARTS["010-new-tables.md"].split("\n"):
                if line.startswith("| T01.C"):
                    cell = [c.strip() for c in line.split("|")[1:-1]]
                    rows.append("| %s | %s | %s | %s | %s | F_DETAIL.%s %s |" % (
                        cell[0][4:], cell[1].lower(), cell[1].title(), cell[2], cell[3], cell[1], cell[4]))
            rows = "\n".join(rows)
        count = len([r for r in rows.split("\n") if r.startswith("| C")])
        path = os.path.join(self.artifacts, "shared-views", name, name + ".md")
        write(path, "Status: draft, not reviewed\n\n# %s\n\nReplaces: the business table \"Fact\" [kb:%sFact]\n"
                    "Business model: Sales\nOBIEE schema: DB.S\nFrom table: F_DETAIL\n%s\n"
                    "| Item | Column | Logical column | Type | Empty allowed | Comes from |\n|---|---|---|---|---|---|\n%s\n\n"
                    "View filter: none\n\n## Data test\n\nSubject area: Sales\nOBIEE query:\n\n    SELECT \"Fact\".\"Amount\" "
                    "FROM \"Sales\"\n\nSQL query:\n\n    SELECT DISTINCT amount FROM %s\n\nKeys: %d (every column)\n"
                    % (name, B, extra, rows, name, count))
        cols = [r.split("|")[2].strip() for r in rows.split("\n") if r.startswith("| C")]
        write(path[:-3] + ".sql", "CREATE VIEW reporting.%s AS\nSELECT\n%s\nFROM gold.f_detail;\n"
              % (name, ",\n".join("    %s AS %s" % (c, c) for c in cols) or "    1 AS one"))
        write(path[:-3] + ".test.sql", "-- Subject area: Sales\n-- OBIEE query\nSELECT \"Fact\".\"Amount\", COUNT(*) FROM \"Sales\";\n"
              "-- View query\nSELECT amount, COUNT(*) FROM reporting.%s GROUP BY amount;\n" % name)
        if questions:
            write(os.path.join(self.artifacts, "shared-views", name, "open-questions.md"),
                  "# Open questions of %s\n\n## Open questions\n\n## Answered questions\n" % name)
        return path

    def test_a_model_table_reads_a_view_of_the_shared_views_folder(self):
        intro = [line for line in MODEL_PARTS["010-new-tables.md"].split("\n") if line.startswith("One table for")][0]
        view = self.write_view(extra="\n" + intro + "\n")
        pointer = ("## New tables and views\n\n### T01. vw_sales_detail\nUsed by a tab: yes\n"
                   "View: [view:vw_sales_detail]\n")
        self.write_parts(self.model, MODEL_PARTS, {"010-new-tables.md": pointer})
        self.assertPasses(self.model)                      # the view's citations cover the rows
        self.assertPasses(view)

        self.write_parts(self.model, MODEL_PARTS, {"010-new-tables.md": pointer.replace("[view:vw_sales_detail]",
                                                                                         "[view:vw_nowhere]")})
        self.assertEqual(["unknown_view"], [k for k in self.kinds(self.model) if "view" in k]
                         if self.check(self.model)[0] == 3 else [])

        self.write_parts(self.model, MODEL_PARTS, {"010-new-tables.md": pointer + "Read with T01.C09.\n"})
        self.assertFinds(self.model, ["unknown_view_column"])

        self.write_parts(self.model, MODEL_PARTS, {"010-new-tables.md": pointer.replace(
            "View: [view:vw_sales_detail]\n", "")})
        self.assertIn("view_not_shared", self.kinds(self.model) if self.check(self.model)[0] == 3 else [])

        bad = self.write_view(rows="")
        code, out, err = self.check(bad)
        self.assertEqual(3, code, out)
        self.assertEqual(["malformed_view"], sorted(set(self.kinds(bad))))

        # The questions file is checked with the view; without it the view is malformed (AD-38).
        os.remove(os.path.join(self.artifacts, "shared-views", "vw_sales_detail", "open-questions.md"))
        self.write_view(extra="\n" + intro + "\n", questions=False)
        self.assertIn("malformed_view", self.kinds(view) if self.check(view)[0] == 3 else [])
        details = " | ".join(row[5] for row in self.findings(view))
        self.assertIn("shared-views/vw_sales_detail/open-questions.md", details)

    def test_a_view_is_checked_from_its_folder_and_its_questions_file_with_it(self):
        # Story 10.8: everything of a view is in artifacts/shared-views/vw_<name>/.
        intro = [line for line in MODEL_PARTS["010-new-tables.md"].split("\n") if line.startswith("One table for")][0]
        view = self.write_view(extra="\n" + intro + "\n")
        out = self.assertPasses(view)
        self.assertIn("reporting view (shared-views/vw_sales_detail/)", out)
        self.assertTrue(os.path.isfile(os.path.join(os.path.dirname(view), "vw_sales_detail.md.check.csv")))
        questions = os.path.join(os.path.dirname(view), "open-questions.md")
        code, out, err = self.check(questions)
        self.assertEqual((0, ""), (code, err), out)
        self.assertIn("questions:  %s" % questions, out)
        # A view still in the old, flat layout is not checked: shared-views moves it first.
        flat = os.path.join(self.artifacts, "shared-views", "vw_sales_detail.md")
        write(flat, read(view))
        code, out, err = self.check(flat)
        self.assertEqual(2, code)
        self.assertIn("python tools/kb.py shared-views", err)

    def test_items_of_a_wrong_form_are_malformed(self):
        wrong = ("| T01.C5 | X | text | missing | computed |\n| T02.C01 | Y | text | missing | computed |\n\n"
                 "### M1. Revenue\n\n### S01 Everyone else\n\n### H02. Time\nAdded for: page a\nUsed by a tab: no\nLevels: Year, from T01.C03.\n")
        self.write_parts(self.model, MODEL_PARTS, {"010-new-tables.md": MODEL_PARTS["010-new-tables.md"] + wrong})
        self.assertFinds(self.model, ["malformed_item"] * 5)
        details = " | ".join(row[5] for row in self.findings(self.model))
        for expected in ("'T01.C5'", "T02.C01 belongs to the table T02", "'### M1. Revenue'", "'### S01 Everyone else'",
                         "H02: 'Added for:' must name the tab"):
            self.assertIn(expected, details)

    def test_items_are_not_read_in_fenced_blocks_or_question_sections(self):
        self.write_parts(self.model, MODEL_PARTS, {"020-semantic-model.md": MODEL_PARTS["020-semantic-model.md"].replace(
            "SUM(AMOUNT)\n", "SUM(AMOUNT)\n### M1. not a heading\n| T9 | not a row |\n")})
        self.assertPasses(self.model)

    def test_an_item_added_for_a_tab_is_counted_and_the_status_may_say_changed_since_review(self):
        added = ("#### M03. Amount doubled\nAdded for: dash-one/page-a\nUsed by a tab: yes\n```\nSUM(AMOUNT) * 2\n```\n"
                 "DAX (proposal, to be signed):\n\n    Amount doubled = [Amount] * 2\n\n"
                 "### Hierarchies")
        changes = {"020-semantic-model.md": MODEL_PARTS["020-semantic-model.md"].replace("### Hierarchies", added),
                   "010-new-tables.md": MODEL_PARTS["010-new-tables.md"]
                   + "| T01.C05 | DOUBLE | number | missing | computed | Added for: dash-one/page-c |\n",
                   "000-summary.md": MODEL_PARTS["000-summary.md"].replace(
                       "Status: draft, not reviewed", "Status: changed since review 2026-12-10 (added for dash-one/page-a)")}
        self.write_parts(self.model, MODEL_PARTS, changes)
        out = self.assertPasses(self.model)
        self.assertIn("(status: changed since review)", out)
        self.assertIn("items:      12 (tables 1, columns 5, relationships 1, measures 3, hierarchies 1, security rules 1)\n"
                      "added for tabs: 2 (dash-one/page-c: T01.C05; dash-one/page-a: M03)\n", out)
        model = kb_designs.model_items(read(self.model))
        self.assertEqual({"dash-one/page-a": ["M03"], "dash-one/page-c": ["T01.C05"]}, model.added())

    def test_the_status_line_rules_hold_for_the_shared_design(self):
        self.write_parts(self.model, MODEL_PARTS, {"000-summary.md": MODEL_PARTS["000-summary.md"].replace(
            "Status: draft, not reviewed", "Status: reviewed 2026-12-11 (review skill)")})
        self.assertFinds(self.model, ["reviewed_without_review_log"])
        write(self.model + ".review.csv", "unit_id,verdict\n")
        self.assertPasses(self.model)
        self.write_parts(self.model, MODEL_PARTS, {
            "000-summary.md": MODEL_PARTS["000-summary.md"].replace("Status: draft, not reviewed",
                                                                    "Status: reviewed 2026-12-11"),
            "030-left-out.md": "## Left out\n\nRegion [kb:%sRegion]\n\n### M1. Wrong\n" % P})
        self.assertFinds(self.model, ["malformed_item", "reviewed_with_findings"])
        self.write_parts(self.model, MODEL_PARTS, {"000-summary.md": MODEL_PARTS["000-summary.md"].replace(
            "Status: draft, not reviewed", "Status: changed since review")})
        self.assertFinds(self.model, ["bad_status"])

    def test_one_unit_of_the_shared_design_is_checked_against_the_rows_a_tab_uses(self):
        part = ("## Fact\n\n" + "".join("- [kb:%s]\n" % row for row in (
            B + "Fact", P + "Amount", P + "Margin", P + "Note", P + "Quantity", P + "REGION",
            B + "Fact.src.A Detail")))
        self.write_parts(self.model, {"000-summary.md": MODEL_PARTS["000-summary.md"], "002-table-01-fact.md": part})
        code, out, err = self.check(self.model, "--unit", "table-01-fact")
        self.assertEqual((3, ""), (code, err), out)
        self.assertIn("required:   9 rows; covered: 7 (0 only listed as not described)\n", out)
        self.assertIn("not_covered                  no line: [kb:%sFact.src.B Aggregate]" % B, out)
        self.assertIn("not_covered                  no line: [kb:%sRegion]" % P, out)
        self.write_parts(self.model, {"000-summary.md": MODEL_PARTS["000-summary.md"],
                                      "002-table-01-fact.md": part + "- [kb:%sFact.src.B Aggregate]\n- [kb:%sRegion]\n" % (B, P)})
        code, out, err = self.check(self.model, "--unit", "table-01-fact")
        self.assertEqual((0, ""), (code, err), out)
        # The as-is document of the same area must cover more of the unit: every row, used or not.
        write(os.path.join(self.area, "as-is.parts", "002-table-01-fact.md"), part)
        write(os.path.join(self.area, "as-is.parts", "000-summary.md"), MODEL_PARTS["000-summary.md"])
        code, out, err = run("check-doc", os.path.join(self.area, "as-is.md"), "--knowledge", self.knowledge,
                             "--unit", "table-01-fact")
        self.assertIn("required:   9 rows", out)

    # ------------------------------------------------------------------ the tab's design

    def test_the_tab_design_on_two_subject_areas_passes_and_says_what_it_holds(self):
        out = self.assertPasses(self.design)
        self.assertEqual(
            "document:   %s (status: draft)\n"
            "kind:       tab design (to-be-tab.md): checked against fsd_items.csv, matches.csv, decisions.csv and the "
            "shared designs it cites\n"
            "tab:        dash-one/page-a (%s)\n"
            "fields:     5 items need data: 4 under 'Fields', 1 unresolved, 0 neither (4 confirmed, 0 rejected, "
            "1 unmatched, 0 undecided)\n"
            "matches:    4 confirmed columns of the fields, 4 cited on a 'Match:' line\n"
            "filters:    1 P items\n"
            "model:      5 [model:...] checked, naming 2 shared designs (linked-sa, other-sa)\n"
            "citations:  5 [kb:...] checked, 0 [answer:...] checked\n"
            "questions:  1 open, 0 answered\n"
            "quotes:     not compared with the units\n"
            "findings:   0  -> %s\n"
            "warnings:   0\n" % (self.design, self.tab, self.design + ".check.csv"), out)

    def test_an_item_neither_under_fields_nor_unresolved_is_not_covered(self):
        self.write_parts(self.design, TAB_PARTS, {"030-unresolved.md": "## Unresolved fields\n\nNone.\n"})
        self.assertFinds(self.design, ["field_not_covered"])
        self.assertIn("The item X1 of fsd_items.csv needs data", self.findings(self.design)[0][5])
        self.write_parts(self.design, TAB_PARTS, {"030-unresolved.md": "## Unresolved fields\n\n- X1:\n"})
        self.assertFinds(self.design, ["field_not_covered"])
        self.assertIn("without a reason", self.findings(self.design)[0][5])

    def test_a_field_with_no_from_line_is_not_covered(self):
        self.write_parts(self.design, TAB_PARTS, {"010-fields.md": TAB_PARTS["010-fields.md"].replace(
            "From: [model:linked-sa#M02]\n", "")})
        self.assertFinds(self.design, ["field_not_covered"])
        self.assertIn("The field K2 has no 'From:' line", self.findings(self.design)[0][5])

    def test_a_confirmed_column_not_on_a_match_line_is_not_cited(self):
        # K1 is confirmed with an empty row_id: the column is its one proposal, Amount.
        self.write_parts(self.design, TAB_PARTS, {"010-fields.md": TAB_PARTS["010-fields.md"].replace(
            "Match: [kb:%sAmount]" % P, "Match: [kb:%sQuantity]" % P)})
        self.assertFinds(self.design, ["match_not_cited"])
        self.assertEqual(P + "Amount", self.findings(self.design)[0][1])
        # A correction by the Operator: the confirmed column is the decision's own.
        write_csv(os.path.join(self.tab, "decisions.csv"), DECISIONS + [["K1", "confirmed", P + "Quantity", "fixed"]])
        self.assertFinds(self.design, ["match_not_cited"])
        self.write_parts(self.design, TAB_PARTS, {"010-fields.md": TAB_PARTS["010-fields.md"].replace(
            "Match: [kb:%sAmount]" % P, "Match: [kb:%sAmount] [kb:%sQuantity]" % (P, P))})
        self.assertPasses(self.design)

    def test_a_table_or_measure_in_the_tab_design_is_an_item_in_tab_design(self):
        self.write_parts(self.design, TAB_PARTS, {"020-filters.md": TAB_PARTS["020-filters.md"]
                                                  + "\n### M01. My own revenue\n\n| T01.C01 | a column | text |\n"})
        self.assertFinds(self.design, ["item_in_tab_design", "item_in_tab_design"])

    def test_a_field_whose_item_id_looks_like_an_item_is_a_field(self):
        items = ITEMS + [["M01", "measure", "t1.r6.c1", "Quantity", ""]]
        write_csv(os.path.join(self.tab, "fsd_items.csv"), items)
        self.write_parts(self.design, TAB_PARTS, {"030-unresolved.md": TAB_PARTS["030-unresolved.md"]
                                                  + "- M01: no verdict yet\n"})
        self.assertPasses(self.design)

    def test_a_model_citation_that_names_nothing_is_an_unknown_model_item(self):
        self.write_parts(self.design, TAB_PARTS, {"010-fields.md": TAB_PARTS["010-fields.md"]
                         .replace("[model:linked-sa#M02]", "[model:linked-sa#M09]")
                         .replace("[model:other-sa#T01.C01]", "[model:nowhere#T01.C01]")
                         .replace("Note: the region", "Note: see [model:linked-sa] and [model:Linked SA#M01]; the region")})
        self.assertFinds(self.design, ["unknown_model_item"] * 4)
        details = [row[5] for row in self.findings(self.design)]
        self.assertIn("holds no item M09", details[0])
        self.assertIn("which has no shared design", details[1])
        self.assertIn("is not of the form", details[2])
        self.assertIn("is not of the form", details[3])

    def test_a_tab_design_cites_the_whole_knowledge_base(self):
        # page a is a row of the Knowledge Base; a row that no subject area holds may be cited in a tab's design.
        self.write_parts(self.design, TAB_PARTS, {"030-unresolved.md": TAB_PARTS["030-unresolved.md"]
                         + "\nThe other dashboard [kb:linked-estate::cat::shared/other/page z]. And [kb:nope].\n"})
        self.assertFinds(self.design, ["unknown_citation"])
        self.assertEqual("nope", self.findings(self.design)[0][1])
        self.assertIn("not in the Knowledge Base", self.findings(self.design)[0][5])

    def test_a_tab_without_its_items_or_with_area_given_is_wrong_usage(self):
        os.remove(os.path.join(self.tab, "fsd_items.csv"))
        code, out, err = self.check(self.design)
        self.assertEqual(2, code)
        self.assertIn("has no fsd_items.csv", err)
        code, out, err = self.check(self.design, "--area", "Linked SA")
        self.assertEqual(2, code)
        self.assertIn("--area is not for to-be-tab.md", err)
        code, out, err = self.check(self.design, "--unit", "overview")
        self.assertEqual(2, code)

    # ------------------------------------------------------------------ questions and answers, on every kind

    def test_answer_and_assemble_doc_keep_an_answer_in_every_kind(self):
        for document, parts in ((self.model, MODEL_PARTS), (self.design, TAB_PARTS)):
            code, out, err = run("answer", document, "Q1", "Two.", "--date", "2026-12-11")
            self.assertEqual((0, ""), (code, err))
            before = read(document)
            self.write_parts(document, parts)
            self.assertEqual(before, read(document), "assemble-doc carries the answered question over")
            self.assertIn("### Q1.", read(document).split("## Answered questions")[1])
            self.assertNotIn("### Q1.", read(document).split("## Answered questions")[0])
            self.assertIn("questions:  0 open, 1 answered\n", self.assertPasses(document))
        code, out, err = run("answer", self.model_plan, "Q1", "Two.", "--date", "2026-12-11")
        self.assertEqual((0, ""), (code, err))
        self.change(self.model_plan, "Equal when: exact\nNeeds", "Equal when: to two places [answer:Q1]\nNeeds")
        self.assertPasses(self.model_plan)
        self.change(self.model_plan, "[answer:Q1]", "[answer:Q2]")
        self.assertFinds(self.model_plan, ["unknown_answer"])

    def test_a_question_without_its_lines_is_malformed_in_every_kind(self):
        for document in (self.model, self.design, self.model_plan, self.tab_plan):
            self.change(document, "Why it matters:", "Why:")
            self.assertFinds(document, ["malformed_question"])

    def test_the_same_inputs_give_the_same_bytes(self):
        for document in (self.model, self.design, self.model_plan, self.tab_plan):
            first = self.check(document)
            written = read(document + ".check.csv")
            self.assertEqual(first, self.check(document))
            self.assertEqual(written, read(document + ".check.csv"))
        before = read(self.design)
        self.write_parts(self.design, TAB_PARTS)
        self.assertEqual(before, read(self.design))

    # ------------------------------------------------------------------ the test plans

    def test_the_plan_of_the_shared_design_passes(self):
        out = self.assertPasses(self.model_plan)
        self.assertIn("kind:       test plan of the shared design (to-be-model.md beside it)\n"
                      "area:       Linked SA (from the document's place, linked-sa)\n"
                      "tests:      4 (0 malformed)\n"
                      "tested:     6 of 6 items of the design (T, R, M, H, S) named by a test\n"
                      "model:      6 [model:...] checked, 0 [test:...] checked\n", out)

    def test_the_plan_of_the_tab_passes(self):
        out = self.assertPasses(self.tab_plan)
        self.assertIn("kind:       test plan of the tab's design (to-be-tab.md beside it)\n"
                      "tab:        dash-one/page-a (%s)\n"
                      "tests:      2 (0 malformed)\n"
                      "tested:     5 of 5 fields and P items of the design named by a test\n"
                      "model:      0 [model:...] checked, 2 [test:...] checked\n" % self.tab, out)

    def test_a_test_without_a_line_or_out_of_order_is_malformed(self):
        self.change(self.model_plan, "Needs: both databases\n", "")
        self.assertFinds(self.model_plan, ["malformed_test"])
        self.assertIn("TEST-001: no line starting 'Needs:'", self.findings(self.model_plan)[0][5])
        write(self.model_plan, MODEL_PLAN)
        self.change(self.model_plan, "Filters: none\nEqual when: exact\n", "Equal when: exact\nFilters: none\n")
        self.assertFinds(self.model_plan, ["malformed_test"])
        self.assertIn("not in the order", self.findings(self.model_plan)[0][5])
        write(self.model_plan, MODEL_PLAN)
        self.change(self.model_plan, "Dummy data: can be tried\nResult:\n", "Dummy data: maybe\nResult: equal\n")
        self.assertFinds(self.model_plan, ["malformed_test"])
        self.assertIn("'Dummy data:' is", self.findings(self.model_plan)[0][5])
        self.assertIn("'Result:' has text", self.findings(self.model_plan)[0][5])
        write(self.model_plan, MODEL_PLAN)
        self.change(self.model_plan, "### TEST-004.", "### TEST-1.")
        self.assertFinds(self.model_plan, ["malformed_test", "item_not_tested", "item_not_tested"])
        write(self.model_plan, MODEL_PLAN)
        self.change(self.model_plan, "### TEST-004.", "### TEST-003.")
        self.assertFinds(self.model_plan, ["malformed_test"])
        self.assertIn("used twice", self.findings(self.model_plan)[0][5])
        write(self.model_plan, MODEL_PLAN)
        self.change(self.model_plan, "Dummy data: can be tried\nResult:\n", "Dummy data: cannot be tried (no keys)\nResult:\n")
        self.assertPasses(self.model_plan)

    def test_an_item_of_the_shared_design_no_test_names_is_not_tested(self):
        self.change(self.model_plan, "[model:linked-sa#M02] [model:linked-sa#R01]", "[model:linked-sa#T01.C01]")
        self.assertFinds(self.model_plan, ["item_not_tested", "item_not_tested"])
        details = [row[5] for row in self.findings(self.model_plan)]
        self.assertIn("R01 (to-be-model.md line", details[0])
        self.assertIn("M02 (to-be-model.md line", details[1])

    def test_a_field_or_p_item_of_the_tab_no_test_names_is_not_tested(self):
        self.change(self.tab_plan, "Tests: A1, F1, P01", "Tests: A1")
        self.assertFinds(self.tab_plan, ["item_not_tested", "item_not_tested"])
        details = [row[5] for row in self.findings(self.tab_plan)]
        self.assertIn("F1 (to-be-tab.md line", details[0])
        self.assertIn("P01 (to-be-tab.md line", details[1])

    def test_a_test_citation_that_names_no_test_is_unknown(self):
        self.change(self.tab_plan, "[test:linked-sa#TEST-003]", "[test:linked-sa#TEST-009]")
        self.assertFinds(self.tab_plan, ["unknown_test"])
        write(self.tab_plan, TAB_PLAN)
        self.change(self.tab_plan, "[test:linked-sa#TEST-003]", "[test:other-sa#TEST-001] and [test:linked-sa#3]")
        self.assertFinds(self.tab_plan, ["unknown_test", "unknown_test"])
        self.assertIn("has no test plan", self.findings(self.tab_plan)[0][5])

    def test_a_model_citation_in_a_plan_that_names_nothing_is_unknown(self):
        self.change(self.model_plan, "Tests: [model:linked-sa#M01]", "Tests: [model:linked-sa#M01] [model:linked-sa#M07]")
        self.assertFinds(self.model_plan, ["unknown_model_item"])

    def test_a_plan_needs_its_design_beside_it(self):
        os.remove(self.design)
        code, out, err = self.check(self.tab_plan)
        self.assertEqual(2, code)
        self.assertIn("was not found beside it", err)
        self.change(self.model_plan, "| Design | to-be-model.md |", "| Design | the model |")
        code, out, err = self.check(self.model_plan)
        self.assertEqual(2, code)
        self.assertIn("names neither", err)

    def test_the_fixture_is_left_as_it_was(self):
        self.assertEqual([], [name for name in os.listdir(FIXTURE) if not name.endswith(".csv")])
        knowledge = os.path.dirname(os.path.dirname(FIXTURE))
        for name in ("schema.md", "areas"):
            self.assertFalse(os.path.exists(os.path.join(knowledge, name)))
        self.assertFalse(os.path.exists(os.path.join(knowledge, "full", "kb.sqlite")))


if __name__ == "__main__":
    unittest.main()
