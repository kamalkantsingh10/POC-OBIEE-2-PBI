"""Tests of build-model (stories 8.3, 8.4, 8.6, 8.9): the view scripts, the semantic model project and the
deployment checklist generated from the checked build spec of a reviewed shared design (tools/fixtures/build)."""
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
import kb_build  # noqa: E402
import kb_spec  # noqa: E402

FIXTURE = os.path.join(HERE, "fixtures", "build", "artifacts")
SETTINGS = """# Rules for building the semantic layer

## Build settings

- SQL of the view scripts: T-SQL
- Schema of the reporting views: reporting
- Schema of gold: gold
- Storage mode: Import
- Server: sql.example.invalid
- Database: shop
- Entra ID group of each role: below
- Role East Viewer: grp-east-viewers

## Modelling conventions

- Names report authors see: Not set yet
"""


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


class BuildModelTest(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="kb-build-")
        self.addCleanup(shutil.rmtree, self.work, True)
        self.artifacts = os.path.join(self.work, "artifacts")
        shutil.copytree(FIXTURE, self.artifacts)
        self.area = os.path.join(self.artifacts, "subject-areas", "shop-sales")
        self.design = os.path.join(self.area, "to-be-model.md")
        self.out = os.path.join(self.area, "build")
        self.model = os.path.join(self.out, "model", "Shop Sales.SemanticModel", "definition")
        self.rules = os.path.join(self.work, "semantic-layer.md")
        write(self.rules, SETTINGS)

    def spec(self, edit=None):
        """The fixture spec, changed by edit (as the agent writing it again would), with the design's checksum."""
        path = os.path.join(self.area, kb_spec.SPEC)
        with open(path, encoding="utf-8") as handle:
            spec = json.load(handle)
        if edit:
            edit(spec)
        design = kb_spec.DesignText(self.design)
        spec["design_sha256"], spec["design_status"] = design.sha256, design.status
        write(path, json.dumps(spec, indent=2))

    def item(self, kind, ident):
        return lambda spec: [entry for entry in spec[kind] if entry.get("item", entry.get("name")) == ident][0]

    def build(self, *more):
        return run("build-model", "--area", "Shop Sales", "--artifacts", self.artifacts, "--rules", self.rules, *more)

    def rows(self, name):
        with open(os.path.join(self.out, name), encoding="utf-8", newline="") as handle:
            return list(csv.reader(handle))[1:]

    def change(self, old, new, edit=None):
        """A person changes the design; the agent writes the spec again (edit: what changes in it)."""
        text = read(self.design)
        self.assertIn(old, text)
        write(self.design, text.replace(old, new))
        self.spec(edit)

    def test_the_views_read_gold_by_the_names_data_engineering_gave(self):
        code, out, err = self.build()
        self.assertEqual("", err)
        self.assertEqual(3, code)
        sales = read(os.path.join(self.out, "views", "vw_w_sales_f.sql"))
        self.assertIn("CREATE VIEW [reporting].[vw_w_sales_f] AS\nSELECT\n", sales)
        self.assertIn("    [sales_amount] AS [sales_amt],  -- T02.C02, from W_SALES_F.SALES_AMT\n", sales)
        self.assertIn("    <<gold name missing: W_SALES_F.COST_AMT>> AS [cost_amt],  -- T02.C03", sales)
        self.assertIn("    [region] AS [region_name]  -- T02.C04, from W_SALES_F.REGION_NAME\n", sales)
        self.assertIn("FROM [gold].[fact_sales]\nWHERE status_code <> 'X';\n", sales)
        self.assertNotIn("*", sales.split("\n", 3)[3])
        self.assertIn("FROM [gold].[dim_date];\n", read(os.path.join(self.out, "views", "vw_w_date_d.sql")))
        self.assertIn(["T02.C03", "gold name missing: W_SALES_F.COST_AMT", "<<gold name missing: W_SALES_F.COST_AMT>>"],
                      self.rows("placeholders.csv"))
        # Data Engineering fills it in: the next build reads it, and nothing about the views is open.
        gold = os.path.join(self.area, "gold-names.csv")
        write(gold, read(gold).replace('"COST_AMT","no","",""', '"COST_AMT","no","","cost_amount"'))
        self.build()
        self.assertIn("    [cost_amount] AS [cost_amt],", read(os.path.join(self.out, "views", "vw_w_sales_f.sql")))
        self.assertFalse([row for row in self.rows("placeholders.csv") if row[1].startswith("gold name")])

    def test_without_settings_the_views_use_standard_quoting_and_mark_the_schema(self):
        write(self.rules, "# Rules\n")
        self.build()
        sales = read(os.path.join(self.out, "views", "vw_w_sales_f.sql"))
        self.assertIn('CREATE VIEW <<schema of the reporting views: not set>>.vw_w_sales_f AS', sales)
        self.assertIn('    "sales_amount" AS "sales_amt",', sales)
        self.assertIn('FROM "fact_sales"', sales)
        what = [row[1] for row in self.rows("placeholders.csv")]
        self.assertIn("schema of the reporting views: not set", what)
        self.assertIn("server: not set (a parameter of the model, can be set at deployment)", what)

    def test_the_model_has_an_object_for_every_item_of_the_design(self):
        code, out, err = self.build()
        self.assertIn("items:      views 2 of 2; model tables 2 of 2; columns 7 of 7; relationships 1 of 1; measures 2 of 3; "
                      "hierarchies 1 of 1; roles 1 of 2\n", out)
        self.assertIn("storage:    import\n", out)
        date = read(os.path.join(self.model, "tables", "Dim Date.tmdl"))
        self.assertIn("table 'Dim Date'\n\tdataCategory: Time\n", date)
        self.assertIn("\tcolumn Date\n\t\tdataType: dateTime\n\t\tisKey\n\t\tsourceColumn: cal_date\n", date)
        self.assertIn("\tcolumn date_key\n\t\tdataType: int64\n\t\tsourceColumn: date_key\n\t\tsummarizeBy: none\n\t\tisHidden\n", date)
        self.assertIn("\thierarchy Calendar\n\t\tlevel Year\n\t\t\tcolumn: Year\n\t\tlevel Date\n\t\t\tcolumn: Date\n", date)
        self.assertIn('Data = Source{[Schema="reporting", Item="vw_w_date_d"]}[Data]', date)
        sales = read(os.path.join(self.model, "tables", "Fact Sales.tmdl"))
        self.assertIn("\t/// M01. The sales amount; replaces OBIEE's Revenue.\n"
                      "\tmeasure Revenue = SUM ( 'Fact Sales'[sales_amt] )\n\t\tformatString: #,0.00\n\t\tdisplayFolder: Sales\n", sales)
        self.assertIn("\tmeasure 'Margin %' =\n\t\t\tVAR r = [Revenue]\n\t\t\tRETURN DIVIDE ( r - SUM ( 'Fact Sales'[cost_amt] ), r )\n", sales)
        self.assertIn('\tmeasure Target = ERROR("<<DAX of Target: none until Q1 is answered.>>")\n', sales)
        self.assertIn("\tcolumn Region\n\t\tdataType: string\n\t\tsourceColumn: region_name\n\t\tdisplayFolder: Sales\n\n", sales)
        self.assertIn("\tcolumn sales_amt\n\t\tdataType: decimal\n\t\tsourceColumn: sales_amt\n\t\tsummarizeBy: none\n\t\tisHidden\n", sales)
        self.assertIn("\t\tmode: import\n", sales)
        self.assertEqual("relationship R01\n\tfromColumn: 'Fact Sales'.date_key\n\ttoColumn: 'Dim Date'.date_key\n",
                         read(os.path.join(self.model, "relationships.tmdl")))
        role = read(os.path.join(self.model, "roles", "East Viewer.tmdl"))
        self.assertIn("role 'East Viewer'\n\tmodelPermission: read\n\n\ttablePermission 'Fact Sales' = 'Fact Sales'[Region] = \"EAST\"\n", role)
        self.assertFalse(os.path.exists(os.path.join(self.model, "roles", "Everyone.tmdl")))
        self.assertIn(["S02", "role Everyone not written: DAX row filter none until Q1 is answered.",
                       "<<role Everyone not written: DAX row filter none until Q1 is answered.>>"], self.rows("placeholders.csv"))
        self.assertIn('expression Server = "sql.example.invalid"', read(os.path.join(self.model, "expressions.tmdl")))
        self.assertIn("\tdiscourageImplicitMeasures\n", read(os.path.join(self.model, "model.tmdl")))
        self.assertIn("__PBI_TimeIntelligenceEnabled = 0", read(os.path.join(self.model, "model.tmdl")))
        project = json.loads(read(os.path.join(self.out, "model", "Shop Sales.pbip")))
        self.assertEqual("Shop Sales.Report", project["artifacts"][0]["report"]["path"])
        pbir = json.loads(read(os.path.join(self.out, "model", "Shop Sales.Report", "definition.pbir")))
        self.assertEqual("../Shop Sales.SemanticModel", pbir["datasetReference"]["byPath"]["path"])

    def test_the_practices_are_checked(self):
        code, out, err = self.build()
        self.assertEqual([["practice-19", "S01", "Fact Sales", "the row filter is on a table that holds measures (a fact); "
                           "filter a dimension table instead"]], self.rows("model-check.csv"))
        self.change("    RETURN DIVIDE ( r - SUM ( 'Fact Sales'[cost_amt] ), r )", "    RETURN ( r - [Cost] ) / r",
                    lambda spec: self.item("measures", "M02")(spec).update(dax="Margin % =\nVAR r = [Revenue]\nRETURN ( r - [Cost] ) / r"))
        self.change("Format: #,0.00\n", "", lambda spec: self.item("measures", "M01")(spec).update(format=None))
        self.change("| R01 | T02.C01 (W_SALES_F.DATE_KEY) | T01.C01 (W_DATE_D.DATE_KEY) | many to one | single |",
                    "| R01 | T02.C01 (W_SALES_F.DATE_KEY) | T01.C01 (W_DATE_D.DATE_KEY) | many to one | both |",
                    lambda spec: self.item("relationships", "R01")(spec).update(direction="both"))
        self.change("Date table: no", "Date table: yes",
                    lambda spec: self.item("model_tables", "Fact Sales")(spec).update(date_table=True))
        self.build()
        found = {(row[0], row[1], row[2]) for row in self.rows("model-check.csv")}
        for expected in (("practice-9", "M02", "/"), ("dax-reference", "M02", "[Cost]"), ("practice-8", "M01", "Revenue"),
                         ("practice-4", "R01", "relationship"), ("practice-3", "Dim Date, Fact Sales", "date table")):
            self.assertIn(expected, found)
        # A date table whose key the design does not give is not marked: a placeholder, not a choice of the build.
        self.assertIn(["Fact Sales", "key of the date table Fact Sales: not given in the design; the table is not marked "
                       "as the date table", "<<key of the date table Fact Sales: not given in the design; the table is "
                       "not marked as the date table>>"], self.rows("placeholders.csv"))
        self.assertNotIn("dataCategory", read(os.path.join(self.model, "tables", "Fact Sales.tmdl")))

    def field(self, ident):
        return lambda spec: [f for table in spec["model_tables"] for f in table["fields"] if f["column"] == ident][0]

    def test_every_choice_of_a_column_comes_from_the_spec(self):
        # Story 10.10: the date table's key, the name in the model, sort by and an open visibility are the design's;
        # the build decides none of them.
        self.change("Date table: yes, key T01.C02", "Date table: yes, key T01.C01",
                    lambda spec: self.item("model_tables", "Dim Date")(spec).update(date_key="T01.C01"))
        self.change("| T01.C03 (cal_year) | Year | no | - |", "| T01.C03 (cal_year) | cal_year | open: Q1 | T01.C01 |",
                    lambda spec: self.field("T01.C03")(spec).update(model_name="cal_year", shown=None, open="Q1",
                                                                    sort_by="T01.C01"))
        code, out, err = self.build()
        self.assertEqual("", err)
        date = read(os.path.join(self.model, "tables", "Dim Date.tmdl"))
        self.assertIn("\tcolumn date_key\n\t\tdataType: int64\n\t\tisKey\n\t\tsourceColumn: date_key\n", date)
        self.assertIn("\tcolumn Date\n\t\tdataType: dateTime\n\t\tsourceColumn: cal_date\n\t\tdisplayFolder: Time\n\n", date)
        self.assertIn("\tcolumn cal_year\n\t\tdataType: int64\n\t\tsourceColumn: cal_year\n\t\tsummarizeBy: none\n"
                      "\t\tdisplayFolder: Time\n\t\tsortByColumn: date_key\n\n", date)
        self.assertIn("\t\tlevel Year\n\t\t\tcolumn: cal_year\n", date)
        self.assertIn(["T01.C03", "whether cal_year is hidden: open in the design (Q1); shown written, as Power BI does",
                       "<<whether cal_year is hidden: open in the design (Q1); shown written, as Power BI does>>"],
                      self.rows("placeholders.csv"))
        self.assertIn(("practice-3", "Dim Date", "date table"), {tuple(row[:3]) for row in self.rows("model-check.csv")})

    def test_the_practices_the_build_no_longer_applies_are_findings(self):
        # Story 10.10: a key shown, a numeric column of a fact that adds up, and a relationship between two types are
        # reported, not corrected.
        self.change("| T02.C01 (date_key) | date_key | yes | - | - | none |", "| T02.C01 (date_key) | date_key | no | - | - | none |",
                    lambda spec: self.field("T02.C01")(spec).update(shown=True))
        self.change("| T02.C02 (sales_amt) | sales_amt | yes | - | - | none |", "| T02.C02 (sales_amt) | sales_amt | no | - | - | - |",
                    lambda spec: self.field("T02.C02")(spec).update(shown=True, summarize=None))
        self.change("| T02.C01 | date_key | whole number |", "| T02.C01 | date_key | number, precision 18, scale 0 |",
                    lambda spec: self.item("views", "T02")(spec)["columns"][0].update(type="number, precision 18, scale 0"))
        code, out, err = self.build()
        self.assertEqual("", err)
        found = {tuple(row[:3]) for row in self.rows("model-check.csv")}
        self.assertIn(("practice-14", "T02.C01", "date_key"), found)
        self.assertIn(("practice-7", "T02.C02", "sales_amt"), found)
        self.assertIn(("practice-6", "R01", "relationship"), found)
        sales = read(os.path.join(self.model, "tables", "Fact Sales.tmdl"))
        self.assertIn("\tcolumn sales_amt\n\t\tdataType: decimal\n\t\tsourceColumn: sales_amt\n\n", sales)

    def test_a_proposed_cardinality_leaves_nothing_open(self):
        self.change("| many to one | single |", "| missing in the export; many to one (proposal, to be signed) | single |")
        self.build()
        self.assertFalse([row for row in self.rows("placeholders.csv") if row[0] == "R01"])

    def test_a_missing_cardinality_is_a_placeholder(self):
        self.change("| many to one | single |", "| missing (not printed) | missing |",
                    lambda spec: self.item("relationships", "R01")(spec).update(cardinality=None, direction=None))
        self.build()
        self.assertIn("cardinality of R01 missing in the design; many to one written (From the many side)",
                      [row[1] for row in self.rows("placeholders.csv")])
        self.assertIn("fromColumn: 'Fact Sales'.date_key", read(os.path.join(self.model, "relationships.tmdl")))

    def test_an_open_hierarchy_and_an_open_storage_mode_are_placeholders(self):
        self.change("| Storage mode | Import |", "| Storage mode | missing (open question Q1) |",
                    lambda spec: spec.update(storage_mode=None, storage_mode_open="Q1"))
        self.change("#### H01. Calendar\nUsed by a tab: yes\n", "#### H01. Calendar\nUsed by a tab: yes\nProposal: none until Q1 is answered.\n",
                    lambda spec: spec["hierarchies"][0].update(open="Q1"))
        code, out, err = self.build()
        what = [row[1] for row in self.rows("placeholders.csv")]
        self.assertIn("storage mode open in the design (Q1); import written from the build settings", what)
        self.assertIn("hierarchy Calendar not written: none until Q1 is answered", what)
        self.assertNotIn("hierarchy Calendar", read(os.path.join(self.model, "tables", "Dim Date.tmdl")))

    def test_a_measure_with_the_name_of_a_column_is_a_finding(self):
        self.change("#### M01. Revenue\n", "#### M01. Sales_Amt\n",
                    lambda spec: self.item("measures", "M01")(spec).update(name="Sales_Amt"))
        self.build()
        self.assertIn(("name-clash", "M01", "Sales_Amt"), {(row[0], row[1], row[2]) for row in self.rows("model-check.csv")})

    def test_a_dax_name_that_is_not_in_the_model_is_a_finding(self):
        new = "Revenue = SUM ( 'Sales'[amount] ) + SUM ( 'Fact Sales'[amount] )"
        self.change("Revenue = SUM ( 'Fact Sales'[sales_amt] )", new,
                    lambda spec: self.item("measures", "M01")(spec).update(dax=new))
        self.build()
        found = {(row[0], row[2]) for row in self.rows("model-check.csv")}
        self.assertIn(("dax-reference", "Sales"), found)
        self.assertIn(("dax-reference", "Fact Sales[amount]"), found)

    def test_the_same_inputs_give_the_same_bytes_and_an_old_build_is_replaced(self):
        self.build()
        first = self.snapshot()
        write(os.path.join(self.out, "views", "old_view.sql"), "old")
        self.build()
        self.assertEqual(first, self.snapshot())

    def test_the_order_of_the_spec_does_not_change_the_files(self):
        self.build()
        first = self.snapshot()
        self.spec(lambda spec: [spec[kind].reverse() for kind in ("views", "measures", "model_tables")]
                  or spec["views"][1]["columns"].reverse())
        self.build()
        self.assertEqual(first, self.snapshot())

    def snapshot(self):
        found = {}
        for folder, _, files in os.walk(self.out):
            for name in files:
                path = os.path.join(folder, name)
                found[os.path.relpath(path, self.out)] = read(path)
        return found

    def test_the_deployment_checklist_names_the_views_the_roles_and_the_comparison(self):
        self.build()
        deploy = read(os.path.join(self.out, "DEPLOY.md"))
        self.assertIn("# Deploying the semantic layer of Shop Sales", deploy)
        self.assertIn("(2 views): vw_w_date_d, vw_w_sales_f.", deploy)
        self.assertIn("- [ ] Put the Entra ID group grp-east-viewers into the role East Viewer (S01).", deploy)
        self.assertIn("- [ ] S02 Everyone: not built yet (no DAX row filter in the design).", deploy)
        self.assertIn("Give Build permission", deploy)
        self.assertIn('build-compare --area "Shop Sales"', deploy)
        self.assertIn("the dashboard work comes after it is compared with OBIEE and signed off", deploy)

    def test_a_design_that_is_not_reviewed_or_not_there_is_refused(self):
        self.change("Status: reviewed 2026-12-12", "Status: draft, not reviewed")
        code, out, err = self.build()
        self.assertEqual(2, code)
        self.assertIn("is not reviewed", err)
        self.assertFalse(os.path.exists(self.out))
        code, out, err = run("build-model", "--area", "No Such", "--artifacts", self.artifacts)
        self.assertEqual(2, code)
        self.assertIn("was not found", err)
        code, out, err = run("build-model", "--artifacts", self.artifacts)
        self.assertEqual(2, code)

    def test_without_a_spec_that_passes_nothing_is_built(self):
        # A person edits the design after the spec was written: the spec is stale, and nothing is built.
        write(self.design, read(self.design).replace("Description: Margin over revenue.", "Description: The margin over revenue."))
        code, out, err = self.build()
        self.assertEqual(2, code)
        self.assertIn("does not pass check-spec", err)
        self.assertFalse(os.path.exists(self.out))
        # A value changed by hand in the spec is refused too.
        self.spec(lambda spec: self.item("measures", "M01")(spec).update(dax="Revenue = SUM ( 'Fact Sales'[cost_amt] )"))
        code, out, err = self.build()
        self.assertEqual(2, code)
        os.remove(os.path.join(self.area, kb_spec.SPEC))
        code, out, err = self.build()
        self.assertEqual(2, code)
        self.assertIn("the agent writes it from the design", err)

    def test_a_story_builds_a_part_of_the_model_and_the_full_build_waits_for_every_item(self):
        # Story 8.14: a MEPIC's story adds its items to the spec; --partial checks and builds what is there,
        # the rest of the design is still to do (build/to-do.csv). Without --partial nothing changes.
        def first_part(spec):
            spec["measures"] = [m for m in spec["measures"] if m["item"] == "M01"]
            spec["roles"] = []
            spec["hierarchies"] = []
        self.spec(first_part)
        code, out, err = self.build()
        self.assertEqual(2, code)
        self.assertIn("does not pass check-spec", err)
        code, out, err = run("check-spec", "--area", "Shop Sales", "--artifacts", self.artifacts, "--partial")
        self.assertEqual(0, code, out + err)
        self.assertIn("still to do: 5 item(s) of the design not in the spec yet: H01, M02, M03, S01, S02", out)
        code, out, err = self.build("--partial")
        self.assertIn(code, (0, 3), out + err)
        self.assertEqual([["H01", "not in the spec yet"], ["M02", "not in the spec yet"], ["M03", "not in the spec yet"],
                          ["S01", "not in the spec yet"], ["S02", "not in the spec yet"]], self.rows("to-do.csv"))
        self.assertIn("measures 1 of 1", out)
        self.assertIn("still to do: 5 item(s)", out)
        # What is in the spec is checked as always: a changed value is refused even with --partial.
        self.spec(lambda spec: (first_part(spec), self.item("measures", "M01")(spec).update(dax="Revenue = 1")))
        code, out, err = self.build("--partial")
        self.assertEqual(2, code)
        # The last story puts the rest in: the full build passes and nothing is left to do.
        shutil.copy(os.path.join(FIXTURE, "subject-areas", "shop-sales", kb_spec.SPEC), os.path.join(self.area, kb_spec.SPEC))
        self.spec()
        code, out, err = self.build()
        self.assertEqual([], self.rows("to-do.csv"))
        self.assertNotIn("still to do", out)

    def test_a_shared_view_is_read_from_its_file_and_built_only_when_its_data_is_confirmed(self):
        # AD-36, AD-38: T02 becomes a pointer to artifacts/shared-views/vw_w_sales_f/; the view's own script is its SQL,
        # build-model does not, and the model is built only on a view whose data is confirmed.
        text = read(self.design)
        start, end = text.index("### T02. vw_w_sales_f"), text.index("| T02.C04 |")
        end = text.index("\n", end) + 1
        rows = [line.replace("| T02.C", "| C") for line in text[start:end].split("\n") if line.startswith("| T02.C")]
        rows.append("| C05 | cal_year | whole number | missing | W_DATE_D.CAL_YEAR [kb:shop::phys::DW.SHOP.W_DATE_D.CAL_YEAR] "
                    "| dim_date.year_no |")
        view = os.path.join(self.artifacts, "shared-views", "vw_w_sales_f", "vw_w_sales_f.md")
        body = ("# vw_w_sales_f\n\nReplaces: the business table \"Fact Sales\" [kb:shop::bmm::SHOP.Fact Sales]\n\n"
                "View joins (as OBIEE prints them):\n\n    W_SALES_F.DATE_KEY = W_DATE_D.DATE_KEY (left outer)\n\n"
                "View filter (proposal, to be signed):\n\n    status_code <> 'X'\n\n"
                "| Item | Column | Type | Empty allowed | Comes from | Reads from gold |\n|---|---|---|---|---|---|\n"
                + "\n".join(rows) + "\n")
        status = "Status: reviewed 2026-12-12 (0 findings corrected, 0 turned into questions, 0 questions open)\n"
        write(view, status + "\n" + body)
        write(self.design, text[:start] + "### T02. vw_w_sales_f\nUsed by a tab: yes\nView: [view:vw_w_sales_f]\n\n"
              + text[end:])

        def edit(spec):
            sales = self.item("views", "T02")(spec)
            sales["shared"] = True
            sales["joins"] = [{"left_table": "W_SALES_F", "left_column": "DATE_KEY", "right_table": "W_DATE_D",
                               "right_column": "DATE_KEY", "kind": "left outer"}]
            sales["columns"].append({"item": "T02.C05", "name": "cal_year", "type": "whole number",
                                     "obiee_table": "W_DATE_D", "obiee_column": "CAL_YEAR"})
            spec["view_sha256"] = {"vw_w_sales_f": kb_spec.DesignText(self.design).views["vw_w_sales_f"][1]}
        self.spec(edit)
        self.assertEqual(3, run("check-spec", "--area", "Shop Sales", "--artifacts", self.artifacts)[0])
        self.assertIn("view_not_confirmed", read(os.path.join(self.area, kb_spec.CHECK)))

        # A story that has not added T02 yet is not stopped by it (Story 8.14): with --partial, the findings
        # about an item still to do belong to the story that adds it.
        def date_only(spec):
            edit(spec)
            spec["views"] = [v for v in spec["views"] if v["item"] == "T01"]
            spec["model_tables"] = [t for t in spec["model_tables"] if t["reads"] == "T01"]
            spec["relationships"], spec["measures"], spec["hierarchies"], spec["roles"] = [], [], [], []
        self.spec(date_only)
        code, out, err = run("check-spec", "--area", "Shop Sales", "--artifacts", self.artifacts, "--partial")
        self.assertEqual(0, code, read(os.path.join(self.area, kb_spec.CHECK)))
        self.assertNotIn("view_not_confirmed", out)
        self.assertIn("T02", out.split("still to do:")[1])
        self.assertEqual(3, run("check-spec", "--area", "Shop Sales", "--artifacts", self.artifacts)[0])
        shutil.copy(os.path.join(FIXTURE, "subject-areas", "shop-sales", kb_spec.SPEC), os.path.join(self.area, kb_spec.SPEC))
        self.spec(edit)

        write(view, status + "Data confirmed: 2026-12-14 (layer 1 and 2 equal)\n\n" + body)

        def again(spec):
            spec["view_sha256"] = {"vw_w_sales_f": kb_spec.DesignText(self.design).views["vw_w_sales_f"][1]}
        self.spec(again)
        self.assertEqual(0, run("check-spec", "--area", "Shop Sales", "--artifacts", self.artifacts)[0],
                         read(os.path.join(self.area, kb_spec.CHECK)))
        code, out, err = self.build()
        self.assertEqual("", err)
        self.assertFalse(os.path.exists(os.path.join(self.out, "views", "vw_w_sales_f.sql")))
        self.assertFalse(os.path.exists(os.path.join(self.artifacts, "shared-views", "build")))
        self.assertIn("their data confirmed (each by its own script, `artifacts/shared-views/<view>/<view>.sql`; 1): "
                      "vw_w_sales_f.", read(os.path.join(self.out, "DEPLOY.md")))
        self.assertIn("views 2 of 2", out)

        # Story 10.10: the shared view's own script follows the build settings (schema, SQL); build-model reports one
        # that does not, so that it is written again.
        def view_findings():
            self.build()
            return [row[3] for row in self.rows("model-check.csv") if row[0] == "view-settings"]
        self.assertIn("has no script", view_findings()[0])
        script = os.path.join(self.artifacts, "shared-views", "vw_w_sales_f", "vw_w_sales_f.sql")
        test = os.path.join(self.artifacts, "shared-views", "vw_w_sales_f", "vw_w_sales_f.test.sql")
        write(script, "-- View: vw_w_sales_f\n-- SQL: not set yet\nCREATE VIEW vw_w_sales_f AS\nSELECT 1 AS x;\n")
        found = view_findings()
        self.assertIn("its CREATE VIEW is in schema (none) and the build settings say reporting", found[0])
        self.assertIn("its '-- SQL:' line says not set yet and the build settings say T-SQL", found[0])
        write(script, "-- View: reporting.vw_w_sales_f\n-- SQL: T-SQL\nCREATE VIEW [reporting].[vw_w_sales_f] AS\nSELECT 1 AS x;\n")
        write(test, "-- OBIEE query (logical SQL):\nSELECT 1;\n-- View query (on the views):\n"
                    "SELECT x, COUNT(*) FROM vw_w_sales_f GROUP BY x;\n")
        self.assertIn("its test's view query reads vw_w_sales_f", view_findings()[0])
        write(test, read(test).replace("FROM vw_w_sales_f", "FROM reporting.vw_w_sales_f"))
        self.assertEqual([], view_findings())

        # The view's file changes after the spec was written, or it is not reviewed: nothing is built.
        write(view, read(view).replace("Status: reviewed 2026-12-12", "Status: draft, not reviewed\nWas: 2026-12-12"))
        self.assertEqual(2, self.build()[0])
        with open(os.path.join(self.area, kb_spec.CHECK), encoding="utf-8", newline="") as handle:
            kinds = [row[0] for row in csv.reader(handle)][1:]
        self.assertEqual(["not_reviewed", "stale"], sorted(set(kinds)))

    def test_a_script_says_its_schema_and_its_sql(self):
        self.assertEqual(("reporting", "T-SQL"), kb_build.script_settings(
            "-- SQL:   T-SQL\n-- the view\ncreate or alter view [reporting].[vw_x] AS SELECT 1;", "vw_x"))
        self.assertEqual((None, None), kb_build.script_settings("CREATE VIEW \"vw_x\" AS SELECT 1;", "vw_x"))
        self.assertTrue(kb_build.same_sql("T-SQL", "t sql"))

    def test_types_map_to_power_bi_types(self):
        for text, kind in (("whole number", "int64"), ("number, precision 18, scale 2", "decimal"), ("text, length 30", "string"),
                           ("date", "dateTime"), ("date and time", "dateTime"), ("true/false", "boolean"),
                           ("VARCHAR(50)", "string"), ("DECIMAL(18,2)", "decimal"), ("FLOAT", "double"), ("BIGINT", "int64"),
                           ("geography", None)):
            self.assertEqual(kind, kb_build.data_type(text), text)


if __name__ == "__main__":
    unittest.main()
