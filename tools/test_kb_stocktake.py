"""Tests of the stocktake (tools/kb_stocktake.py): python -m unittest discover -s tools -p "test_kb_stocktake.py".

Three kinds. How a section is printed is tested with toy queries, so that what is tested is the printing and
not what the queries say. Each real query (tools/queries/stocktake-*.sql) is tested on a hand-made estate
where the answer is known: the catalog estate kept with the tests, with its subject areas, dashboards, tabs
and reports replaced by the few rows written out below. And the whole command is run on that estate, on the
catalog estate as it is, and on the sample estates when they are on this machine.
"""
import contextlib
import csv
import io
import os
import re
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kb  # noqa: E402
import kb_citations  # noqa: E402
import kb_queries  # noqa: E402
import kb_stocktake  # noqa: E402
import kb_store  # noqa: E402

ROOT = os.path.dirname(HERE)
CATALOG_ESTATE = os.path.join(HERE, "fixtures", "catalog-estate", "knowledge", "full", "csv")
SAMPLES = os.path.join(ROOT, "samples")
REAL_QUERIES = kb_queries.FOLDER
REPORT_REF = "{com.siebel.analytics.web/dashboard/v1.1}reportRef"
PAGE_REF = "{com.siebel.analytics.web/dashboard/v1.1}dashboardPageRef"
ODD = "Gam|ma, `x` [kb:fake] <b>"          # a name with everything that could break a table cell
ODD_REPORT = "r|4, `q` [kb:e::nothing]\\"


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = kb.main(list(argv))
    return code, out.getvalue(), err.getvalue()


def area(key, name):
    return {"row_id": "e::pres::" + key, "name": name}


def table(key, name):
    return {"row_id": "e::pres::" + key, "subject_area_id": "e::pres::" + key.split(".")[0], "name": name}


def column(key, name):
    return {"row_id": "e::pres::" + key, "table_id": "e::pres::" + key.rsplit(".", 1)[0], "name": name}


def page(key, dashboard, position, name):
    return {"row_id": "e::cat::" + key, "dashboard_id": "e::cat::" + dashboard if dashboard else "", "position": position, "name": name}


def placed(tab, n, report, resolution="exact", element=REPORT_REF):
    return {"row_id": "e::cat::%s#item%d" % (tab, n), "container_id": "e::cat::" + tab, "position": str(n), "element": element,
            "reference": "/" + report, "resolution": resolution,
            "target_id": "e::cat::" + report if resolution in ("exact", "case_normalised") else ""}


def report_column(report, block, n, named, area_key, column_key, resolution):
    """(the criteria block, the report column, its link) of one column of a report."""
    report_id = "e::cat::" + report
    block_id = "%s#criteria%d" % (report_id, block)
    column_id = "%s#c%d.%d" % (report_id, block, n)
    return ({"row_id": block_id, "analysis_id": report_id, "position": str(block), "subject_area": named},
            {"row_id": column_id, "analysis_id": report_id, "criteria_id": block_id, "position": str(n)},
            {"row_id": column_id + "#lineage", "analysis_id": report_id, "criteria_id": block_id, "analysis_column_id": column_id,
             "subject_area": named, "subject_area_id": "e::pres::" + area_key if area_key else "",
             "presentation_column_id": "e::pres::" + column_key if column_key else "", "resolution": resolution})


# The estate. Four subject areas: Alpha and Beta, one with an odd name, and one no report uses.
AREAS = [area("A", "Alpha"), area("B", "Beta"), area("C", ODD), area("U", "Unused")]
TABLES = [table("A.T1", "T1"), table("A.T2", "T2"), table("B.T", "T"), table("C.T", "T"), table("U.T", "T")]
COLUMNS = [column("A.T1.c1", "c1"), column("A.T1.c2", "c2"), column("A.T2.c3", "c3"), column("B.T.b1", "b1"),
           column("C.T.c", "c"), column("U.T.u1", "u1")]
# Six reports. r1: Alpha, a column and a calculation. r2: Beta, linked only when case is ignored. r3: two blocks,
# Alpha and Beta. r4: the odd area, and an odd name. r5: Alpha, nothing linked, on no tab. r6: an area the
# repository does not have.
REPORTS = [{"row_id": "e::cat::r/" + key, "name": name, "catalog_path": "r/" + key}
           for key, name in (("r1", "r1"), ("r2", "r2"), ("r3", "r3"), ("r4", ODD_REPORT), ("r5", "r5"), ("r6", "r6"))]
REPORT_COLUMNS = [
    report_column("r/r1", 0, 0, '"Alpha"', "A", "A.T1.c1", "exact"),
    report_column("r/r1", 0, 1, '"Alpha"', "A", "", "not_a_column_reference"),
    report_column("r/r2", 0, 0, '"beta"', "B", "B.T.b1", "case_normalised"),
    report_column("r/r3", 0, 0, '"Alpha"', "A", "A.T1.c1", "exact"),
    report_column("r/r3", 1, 0, '"Beta"', "B", "B.T.b1", "exact"),
    report_column("r/r4", 0, 0, '"%s"' % ODD, "C", "C.T.c", "exact"),
    report_column("r/r5", 0, 0, '"Alpha"', "A", "", "unresolved"),
    report_column("r/r6", 0, 0, '"Else|where"', "", "", "unresolved"),
]
# Three dashboards: d1 with four tabs (the last holds nothing), d2 with two, d3 with none; and a page no
# dashboard lists, whose one reference to a report did not resolve.
DASHBOARDS = [{"row_id": "e::cat::d1", "name": "D1"}, {"row_id": "e::cat::d2", "name": "D|2"}, {"row_id": "e::cat::d3", "name": "D3"}]
PAGES = [page("d1/t1", "d1", "0", "t1"), page("d1/t2", "d1", "1", "t2"), page("d1/t3", "d1", "2", "t3"), page("d1/t4", "d1", "10", "t4"),
         page("d2/t5", "d2", "0", "t5"), page("d2/t6", "d2", "1", "t6"), page("x/t7", "", "0", "t7")]
CONTENTS = [
    {"row_id": "e::cat::d1#page0", "container_id": "e::cat::d1", "position": "0", "element": PAGE_REF, "reference": "t1",
     "resolution": "exact", "target_id": "e::cat::d1/t1"},
    placed("d1/t1", 0, "r/r1"), placed("d1/t1", 1, "r/r1"),                                    # the same report twice
    placed("d1/t2", 0, "r/r1"), placed("d1/t2", 1, "r/r2", "case_normalised"),                 # a link found by ignoring case
    placed("d1/t3", 0, "r/r3"),
    placed("d2/t5", 0, "r/r4"), placed("d2/t5", 1, "r/r6"),
    placed("d2/t6", 0, "r/r2"),
    placed("x/t7", 0, "r/gone", "unresolved"),
]
ESTATE = {"presentation_subject_areas": AREAS, "presentation_tables": TABLES, "presentation_columns": COLUMNS,
          "dashboards": DASHBOARDS, "dashboard_pages": PAGES, "dashboard_contents": CONTENTS, "analyses": REPORTS,
          "analysis_criteria": list({c[0]["row_id"]: c[0] for c in REPORT_COLUMNS}.values()),
          "analysis_columns": [c[1] for c in REPORT_COLUMNS], "report_lineage": [c[2] for c in REPORT_COLUMNS]}
CATALOG = ["dashboards", "dashboard_pages", "dashboard_contents", "analyses", "analysis_criteria", "analysis_columns", "report_lineage",
           "analysis_filters", "analysis_prompts", "analysis_views", "saved_filters"]


def write_estate(knowledge, tables):
    """The catalog estate with the given tables replaced: each row a dict, a column not given left empty."""
    folder = os.path.join(knowledge, "full", "csv")
    shutil.copytree(CATALOG_ESTATE, folder)
    for name, rows in tables.items():
        path = os.path.join(folder, name + ".csv")
        with open(path, encoding="utf-8", newline="") as handle:
            header = next(csv.reader(handle))
        for row in rows:
            assert not set(row) - set(header), (name, set(row) - set(header))
        with open(path, "w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, quoting=csv.QUOTE_ALL, lineterminator="\n")
            writer.writerow(header)
            for row in sorted(rows, key=lambda r: r["row_id"].encode("utf-8")):
                writer.writerow([row.get(c, "e" if c == "rpd_id" else "") for c in header])
    return knowledge


def add_unparsed(knowledge, rows):
    """Appends rows (kind, object_type, detail, occurrences) to the estate's unparsed.csv."""
    with open(os.path.join(knowledge, "full", "csv", "unparsed.csv"), "a", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, quoting=csv.QUOTE_ALL, lineterminator="\n")
        for row in rows:
            writer.writerow(("linked-estate",) + tuple(row))
    return knowledge


# BI Publisher: two reports and a data model under one top-level folder, a data model at the top, and a report
# that holds a data model of its own (counted as its own data model).
PUBLISHER = [("out_of_scope", "BI Publisher report", "05. published/a.xdo", "5"),
             ("out_of_scope", "BI Publisher report", "05. published/b/c.xdo", "3"),
             ("out_of_scope", "BI Publisher data model", "05. published/b/c.xdo/inner.xdm", "1"),
             ("out_of_scope", "BI Publisher data model", "top.xdm", "2"),
             ("not_a_catalog_object", "File", "PNG image \u2014 present in the tree, never a catalog object", "4")]


class Case(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="kb-stocktake-")
        self.addCleanup(shutil.rmtree, self.work, True)
        self.addCleanup(setattr, kb_queries, "FOLDER", REAL_QUERIES)
        self.artifacts = os.path.join(self.work, "artifacts")
        self.file = os.path.join(self.artifacts, "stocktake.md")

    def estate(self, tables=None, name="knowledge"):
        return write_estate(os.path.join(self.work, name), ESTATE if tables is None else tables)

    def database(self, knowledge):
        with contextlib.redirect_stdout(io.StringIO()):
            db = kb_store.open_database(kb_store.Paths(knowledge))
        self.addCleanup(db.close)
        return db

    def stocktake(self, knowledge):
        code, out, err = run("stocktake", "--knowledge", knowledge, "--artifacts", self.artifacts)
        text = ""
        if os.path.isfile(self.file):
            with open(self.file, encoding="utf-8", newline="") as handle:
                text = handle.read()
        return code, out, err, text

    def rows(self, db, name):
        """The rows of one real query, each a dict by result column."""
        names, rows = kb_queries.run(db, name)
        return [dict(zip(names, row)) for row in rows]


def section(text, title):
    """The lines of one section of the document."""
    parts = text.split("\n## ")
    found = [p for p in parts if p.split("\n")[0] == title]
    assert len(found) == 1, (title, [p.split("\n")[0] for p in parts])
    return found[0].split("\n")


def cells(line):
    return [c.strip() for c in re.split(r"(?<!\\)\|", line)[1:-1]]


class QueriesTest(Case):
    """Each stocktake query on the hand-made estate: the answer is the one worked out by hand above."""

    def setUp(self):
        super().setUp()
        self.db = self.database(self.estate())

    def test_the_head_gives_the_estate_and_the_date_of_the_extract(self):
        names, rows = kb_queries.run(self.db, "stocktake-00-head")
        self.assertEqual([("Estate", "linked-estate"), ("Knowledge Base extracted at", "2026-12-11T00:00:00Z"), ("Extractor version", "0.1.0"),
                          ("Halves extracted for linked-estate", "repository and catalog")], rows)

    def test_no_problem_is_reported_when_report_columns_are_linked(self):
        self.assertEqual([], kb_queries.run(self.db, "stocktake-01-no-catalog")[1])
        self.assertEqual([], kb_queries.run(self.db, "stocktake-02-nothing-linked")[1])

    def test_the_counts(self):
        counts = [(r["what"].split(" (")[0].split(":")[0], r["what"], r["count"]) for r in self.rows(self.db, "stocktake-10-counts")]
        self.assertEqual([("subject areas", 4), ("dashboards", 3), ("tabs", 7), ("reports", 6), ("reports placed on at least one tab", 5),
                          ("references to a report on a tab that lead to no report of this Knowledge Base", 1),
                          ("report columns", 8), ("report columns linked to the repository", 5), ("linked", 1), ("linked", 4),
                          ("report columns not linked to the repository", 3), ("not linked", 1), ("not linked", 2)],
                         [(short, n) for short, _, n in counts])
        whole = {what: n for _, what, n in counts}
        self.assertEqual(1, whole["linked: the names match only when letter case is ignored (case_normalised)"])
        self.assertEqual(4, whole["linked: the names match as written (exact)"])
        self.assertEqual(1, [n for what, n in whole.items() if what.endswith("(not_a_column_reference)")][0])
        self.assertEqual(2, [n for what, n in whole.items() if what.endswith("(unresolved)")][0])

    def test_every_subject_area_with_the_tabs_and_reports_that_depend_on_it(self):
        rows = [(r["subject area"], r["tabs"], r["reports"], r["reports on no tab"], r["linked report columns"], r["cite"])
                for r in self.rows(self.db, "stocktake-20-subject-areas")]
        self.assertEqual([("Alpha", 3, 3, 1, 2, "e::pres::A"), ("Beta", 3, 2, 0, 2, "e::pres::B"), (ODD, 1, 1, 0, 1, "e::pres::C"),
                          ("Unused", 0, 0, 0, 0, "e::pres::U")], rows)

    def test_what_reports_query_that_the_repository_does_not_have(self):
        self.assertEqual([('"Else|where"', 1, 1)], kb_queries.run(self.db, "stocktake-25-named-not-in-repository")[1])

    def test_every_dashboard_and_tab_in_the_order_of_the_dashboard(self):
        rows = [(r["dashboard"], r["tab"], r["reports placed"], r["report references that lead to no report here"], r["subject areas"], r["cite"])
                for r in self.rows(self.db, "stocktake-30-tabs")]
        self.assertEqual([
            ("D1", "t1", 1, 0, "Alpha", "e::cat::d1/t1"),                    # the report placed twice counts once
            ("D1", "t2", 2, 0, "Alpha; Beta", "e::cat::d1/t2"),
            ("D1", "t3", 1, 0, "Alpha; Beta", "e::cat::d1/t3"),              # one report, two subject areas
            ("D1", "t4", 0, 0, "none", "e::cat::d1/t4"),                     # position 10 comes after 2
            ("D3", "(the dashboard has no tab in this Knowledge Base)", None, None, None, "e::cat::d3"),
            ("D|2", "t5", 2, 0, ODD, "e::cat::d2/t5"),
            ("D|2", "t6", 1, 0, "Beta", "e::cat::d2/t6"),
            ("(no dashboard lists this tab)", "t7", 0, 1, "none", "e::cat::x/t7")], rows)

    def test_the_reports_placed_on_each_tab(self):
        rows = [(r["tab"], r["report"], r["subject areas"], r["also queries (not in this repository)"], r["cite"])
                for r in self.rows(self.db, "stocktake-40-reports-on-tabs")]
        self.assertEqual([("t1", "r1", "Alpha", None, "e::cat::r/r1"), ("t2", "r1", "Alpha", None, "e::cat::r/r1"),
                          ("t2", "r2", "Beta", None, "e::cat::r/r2"), ("t3", "r3", "Alpha; Beta", None, "e::cat::r/r3"),
                          ("t5", "r6", "none", '"Else|where"', "e::cat::r/r6"), ("t5", ODD_REPORT, ODD, None, "e::cat::r/r4"),
                          ("t6", "r2", "Beta", None, "e::cat::r/r2")], rows)

    def test_the_tabs_that_draw_on_more_than_one_subject_area(self):
        rows = [(r["dashboard"], r["tab"], r["subject areas"], r["which"], r["cite"])
                for r in self.rows(self.db, "stocktake-50-tabs-on-several-subject-areas")]
        self.assertEqual([("D1", "t2", 2, "Alpha; Beta", "e::cat::d1/t2"), ("D1", "t3", 2, "Alpha; Beta", "e::cat::d1/t3")], rows)

    def test_the_order_of_work(self):
        # Alpha and Beta both have three tabs: the name decides. t1 needs Alpha alone; t2, t3 and t6 are free once
        # Beta is done as well; t5 needs the third.
        self.assertEqual([(1, "Alpha", 3, 3, 1, 1, "e::pres::A"), (2, "Beta", 3, 2, 3, 4, "e::pres::B"), (3, ODD, 1, 1, 1, 5, "e::pres::C")],
                         kb_queries.run(self.db, "stocktake-60-order")[1])

    def test_the_tabs_each_step_frees(self):
        rows = [(r["step"], r["freed by subject area"], r["tab"], r["also needs (not in this repository)"], r["cite"])
                for r in self.rows(self.db, "stocktake-62-tabs-freed")]
        self.assertEqual([(1, "Alpha", "t1", None, "e::cat::d1/t1"), (2, "Beta", "t2", None, "e::cat::d1/t2"),
                          (2, "Beta", "t3", None, "e::cat::d1/t3"), (2, "Beta", "t6", None, "e::cat::d2/t6"),
                          (3, ODD, "t5", '"Else|where"', "e::cat::d2/t5")], rows)

    def test_the_tabs_no_step_frees(self):
        rows = [(r["tab"], r["why"], r["reports placed"]) for r in self.rows(self.db, "stocktake-64-tabs-no-step-frees")]
        self.assertEqual([("t4", "no report is placed on it", 0),
                          ("t7", "its references to reports lead to no report of this Knowledge Base, so what it uses is not known", 0)], rows)

    def test_a_tab_whose_reports_use_nothing_of_the_repository_is_freed_by_no_step(self):
        tables = dict(ESTATE)
        tables["dashboard_contents"] = CONTENTS + [placed("d1/t4", 0, "r/r6")]
        db = self.database(self.estate(tables, "other"))
        rows = [(r["tab"], r["why"], r["reports placed"]) for r in self.rows(db, "stocktake-64-tabs-no-step-frees")]
        self.assertEqual(("t4", "its reports use no subject area of this repository", 1), rows[0])

    def test_what_no_report_uses(self):
        self.assertEqual([("Unused", 1, 1, "e::pres::U")], kb_queries.run(self.db, "stocktake-70-subject-areas-not-used")[1])
        # T2 of Alpha: no column of it is linked. The table of the unused subject area is not repeated.
        self.assertEqual([("Alpha", "T2", 1, "e::pres::A.T2")], kb_queries.run(self.db, "stocktake-72-presentation-tables-not-used")[1])
        # c2 of T1: its table is used, the column is not. c3 of the unused table is not repeated.
        self.assertEqual([("Alpha", "T1", "c2", "e::pres::A.T1.c2")], kb_queries.run(self.db, "stocktake-74-presentation-columns-not-used")[1])

    def test_the_reports_no_dashboard_places(self):
        self.assertEqual([("r5", "r/r5", "Alpha", "e::cat::r/r5")], kb_queries.run(self.db, "stocktake-80-reports-on-no-tab")[1])

    def test_bi_publisher_is_counted_by_top_level_folder_with_a_total(self):
        self.assertEqual([], kb_queries.run(self.db, "stocktake-90-bi-publisher")[1], "the hand-made estate has none")
        db = self.database(add_unparsed(self.estate(name="publisher"), PUBLISHER))
        names, rows = kb_queries.run(db, "stocktake-90-bi-publisher")
        self.assertEqual(["top-level catalog folder", "reports", "data models"], names)
        self.assertEqual([("(top of the catalog)", 0, 1), ("05. published", 2, 1), ("total", 2, 2)], rows)


class DocumentTest(Case):
    def test_the_document_holds_every_section_and_exit_code_is_0(self):
        code, out, err, text = self.stocktake(self.estate())
        self.assertEqual((0, ""), (code, err))
        self.assertIn("wrote %s (14 sections" % self.file, out)
        self.assertTrue(text.startswith("# Stocktake of the estate\n\n- Estate: linked-estate\n- Knowledge Base extracted at: 2026-12-11T00:00:00Z\n"))
        self.assertNotIn("cannot be proposed", text)
        self.assertEqual(["Counts", "Subject areas, and what depends on each", "Queried by reports, and not a subject area of this repository",
                          "Dashboards and tabs", "Reports placed on each tab", "Tabs that draw on more than one subject area",
                          "Proposed order of work", "Tabs each step frees", "Tabs no step frees", "Subject areas no report uses",
                          "Presentation tables no report uses", "Presentation columns no report uses", "Reports no dashboard places",
                          "Out of scope: BI Publisher"],
                         re.findall(r"^## (.*)$", text, re.MULTILINE))
        self.assertIn("The catalog holds no BI Publisher report and no BI Publisher data model.", section(text, "Out of scope: BI Publisher"))
        order = section(text, "Proposed order of work")
        self.assertIn("How the order is worked out:", "\n".join(order))
        self.assertIn("Query: `stocktake-60-order`.", order)
        self.assertIn("| 2 | Beta | 3 | 2 | 3 | 4 | [kb:e::pres::B] |", order)
        self.assertFalse(os.path.exists(self.file + ".tmp"))

    def test_running_it_twice_gives_the_same_bytes(self):
        knowledge = self.estate()
        first = self.stocktake(knowledge)[3]
        with open(self.file, "rb") as handle:
            before = handle.read()
        os.remove(os.path.join(knowledge, "full", "kb.sqlite"))          # loaded again from the same files
        second = self.stocktake(knowledge)[3]
        with open(self.file, "rb") as handle:
            self.assertEqual(before, handle.read())
        self.assertEqual(first, second)
        self.assertNotIn(b"\r", before)

    def test_names_with_bars_backticks_and_brackets_break_no_table_and_make_no_citation(self):
        knowledge = self.estate()
        code, out, err, text = self.stocktake(knowledge)
        db = self.database(knowledge)
        known = {row[0] for row in db.execute("SELECT id FROM kb_ids")}
        found = kb_citations.citations(text)
        self.assertGreater(len(found), 30)
        for number, row_id, closed in found:
            self.assertTrue(closed, number)
            self.assertIn(row_id, known, "line %d cites %r" % (number, row_id))
        self.assertEqual(0, run("check-citations", self.file, "--knowledge", knowledge)[0])
        # Every row of every table has as many cells as its heading.
        width = None
        for line in text.split("\n"):
            if line.startswith("|"):
                width = width or len(cells(line))
                self.assertEqual(width, len(cells(line)), line)
            else:
                width = None
        areas = section(text, "Subject areas, and what depends on each")
        self.assertIn("| Gam\\|ma, \\`x\\` &#91;kb:fake] &lt;b> | 1 | 1 | 0 | 1 | [kb:e::pres::C] |", areas)
        reports = section(text, "Reports placed on each tab")
        self.assertIn("| D\\|2 | t5 | r\\|4, \\`q\\` &#91;kb:e::nothing]\\\\ | Gam\\|ma, \\`x\\` &#91;kb:fake] &lt;b> |  | [kb:e::cat::r/r4] |", reports)

    def test_a_row_identifier_with_a_bar_a_bracket_or_a_backslash_is_cited_as_the_citation_code_reads_it(self):
        odd = "e::pres::A|b]c\\d"
        tables = dict(ESTATE)
        tables["presentation_subject_areas"] = AREAS + [{"row_id": odd, "name": "Odd id"}]
        code, out, err, text = self.stocktake(self.estate(tables))
        line = [l for l in section(text, "Subject areas no report uses") if "Odd id" in l][0]
        self.assertEqual(["Odd id", "0", "0", "[kb:e::pres::A\\|b\\]c\\\\d]"], cells(line))
        self.assertEqual([(odd, True)], kb_citations.find(line))

    def test_without_a_catalog_it_says_so_lists_the_subject_areas_and_proposes_no_order(self):
        tables = dict(ESTATE)
        tables.update({name: [] for name in CATALOG})
        code, out, err, text = self.stocktake(self.estate(tables))
        self.assertEqual(3, code)
        self.assertIn("the order of work cannot be proposed: This Knowledge Base holds no catalog", out)
        top = text.split("\n## ")[0]
        self.assertIn("**The order of work cannot be proposed.** This Knowledge Base holds no catalog", top)
        self.assertEqual(1, text.count("**The order of work cannot be proposed.**"))
        areas = "\n".join(section(text, "Subject areas, and what depends on each"))
        for name in ("| Alpha | 0 | 0 | 0 | 0 | [kb:e::pres::A] |", "| Beta |", "| Unused |"):
            self.assertIn(name, areas)
        for title in ("Proposed order of work", "Tabs each step frees", "Tabs no step frees", "Tabs that draw on more than one subject area",
                      "Subject areas no report uses", "Presentation tables no report uses", "Presentation columns no report uses"):
            lines = section(text, title)
            self.assertIn("Not worked out: see the top of this document.", lines, title)
            self.assertFalse([l for l in lines if l.startswith("|")], title)
        self.assertIn("No dashboard and no tab was extracted.", section(text, "Dashboards and tabs"))
        self.assertIn("| dashboards | 0 |", section(text, "Counts"))

    def test_bi_publisher_is_counted_also_when_the_order_of_work_cannot_be_proposed(self):
        tables = dict(ESTATE)
        tables["report_lineage"] = [dict(row, resolution="unresolved", presentation_column_id="") for row in ESTATE["report_lineage"]]
        code, out, err, text = self.stocktake(add_unparsed(self.estate(tables), PUBLISHER))
        self.assertEqual(3, code)
        lines = section(text, "Out of scope: BI Publisher")
        self.assertIn("they move to Power BI paginated reports as a separate piece of work", "\n".join(lines))
        self.assertIn("| 05. published | 2 | 1 |", lines)
        self.assertIn("| total | 2 | 2 |", lines)
        self.assertNotIn("Not worked out: see the top of this document.", lines)

    def test_with_a_catalog_and_no_report_column_linked_it_says_so_and_proposes_no_order(self):
        tables = dict(ESTATE)
        tables["report_lineage"] = [dict(row, resolution="unresolved", presentation_column_id="") for row in ESTATE["report_lineage"]]
        code, out, err, text = self.stocktake(self.estate(tables))
        self.assertEqual(3, code)
        top = text.split("\n## ")[0]
        self.assertIn("**The order of work cannot be proposed.** The catalog has 6 reports with 8 report columns, and not one report column "
                      "is linked to a presentation column of the repository (unresolved: 8). The repository has 4 subject areas.", top)
        self.assertNotIn("holds no catalog", text)
        self.assertIn("Not worked out: see the top of this document.", section(text, "Proposed order of work"))
        self.assertIn("| Alpha | 3 | 3 | 1 | 0 | [kb:e::pres::A] |", section(text, "Subject areas, and what depends on each"))
        self.assertIn("| D1 | t2 | 2 | 0 | Alpha; Beta | [kb:e::cat::d1/t2] |", section(text, "Dashboards and tabs"))
        self.assertIn("| report columns linked to the repository | 0 |", section(text, "Counts"))

    def test_one_link_found_only_by_ignoring_case_is_enough_for_an_order(self):
        tables = dict(ESTATE)
        tables["report_lineage"] = [row if row["resolution"] == "case_normalised" else dict(row, resolution="unresolved", presentation_column_id="")
                                    for row in ESTATE["report_lineage"]]
        code, out, err, text = self.stocktake(self.estate(tables))
        self.assertEqual(0, code)
        self.assertIn("| 1 | Alpha | 3 | 3 | 1 | 1 | [kb:e::pres::A] |", section(text, "Proposed order of work"))

    def test_wrong_usage_is_exit_code_2_and_writes_nothing(self):
        code, out, err = run("stocktake", "extra", "--knowledge", self.estate(), "--artifacts", self.artifacts)
        self.assertEqual(2, code)
        self.assertIn("stocktake takes no argument", err)
        self.assertFalse(os.path.exists(self.file))
        code, out, err = run("stocktake", "--help")
        self.assertEqual(0, code)
        self.assertIn("Exit code 3", out)
        self.assertIn("stocktake", run("--help")[1])

    def test_the_catalog_estate_kept_with_the_tests(self):
        knowledge = os.path.join(self.work, "catalog-estate")
        shutil.copytree(CATALOG_ESTATE, os.path.join(knowledge, "full", "csv"))
        code, out, err, text = self.stocktake(knowledge)
        self.assertEqual(0, code)
        self.assertEqual(0, run("check-citations", self.file, "--knowledge", knowledge)[0])
        self.assertIn("| 1 | Linked SA | 3 | 3 | 3 | 3 | [kb:linked-estate::pres::Linked SA] |", section(text, "Proposed order of work"))
        # A reference that resolved to something not extracted as a report: the tab is not said to be empty.
        self.assertIn("| Other | page z | 0 | 1 | none | [kb:linked-estate::cat::shared/other/page z] |", section(text, "Dashboards and tabs"))
        # A report found through a reference that matched only when case was ignored is on its tab.
        self.assertIn("| Linked SA | Facts | Region | [kb:linked-estate::pres::Linked SA.Facts.Region] |", section(text, "Presentation columns no report uses"))

    def test_the_sample_estates_when_they_are_on_this_machine(self):
        expected = {"sampleapp": (3, "holds no catalog"), "bi-analytics-2013": (3, "holds no catalog"),
                    "sampleapp-v607": (3, "not one report column is linked"), "linked-estate": (0, "")}
        ran = 0
        for estate, (wanted, said) in sorted(expected.items()):
            source = os.path.join(SAMPLES, estate, "knowledge", "full", "csv")
            if not os.path.isfile(os.path.join(source, "manifest.csv")):
                continue
            knowledge = os.path.join(self.work, estate)
            shutil.copytree(source, os.path.join(knowledge, "full", "csv"))
            code, out, err, text = self.stocktake(knowledge)
            self.assertEqual((wanted, ""), (code, err), estate)
            self.assertIn(said, text.split("\n## ")[0], estate)
            self.assertEqual(0 if "[kb:" in text else 3, run("check-citations", self.file, "--knowledge", knowledge)[0], estate)
            ran += 1
        if not ran:
            self.skipTest("the sample estates are not on this machine (samples/<estate>/knowledge/full/csv)")


def write_query(folder, name, kind, order, sql, **keys):
    os.makedirs(folder, exist_ok=True)
    head = ["-- name: " + name, "-- purpose: What %s gives." % name, "-- parameters: " + keys.pop("parameters", "none"),
            "-- kind: " + kind, "-- order: %d" % order] + ["-- %s: %s" % pair for pair in keys.items()]
    with open(os.path.join(folder, name + ".sql"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(head) + "\n" + sql + "\n")


class PrinterTest(Case):
    """How sections are printed, with toy queries: the program knows nothing of what a query says."""

    def setUp(self):
        super().setUp()
        self.knowledge = self.estate({})
        kb_queries.FOLDER = os.path.join(self.work, "queries")
        self.numbers = "WITH RECURSIVE n(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM n WHERE i < 7) "

    def query(self, name, kind, order, sql, **keys):
        write_query(kb_queries.FOLDER, name, kind, order, sql, **keys)

    def test_sections_come_in_their_order_each_under_its_title_purpose_note_and_query_name(self):
        self.query("stocktake-b", "stocktake", 2, "SELECT 'x' AS \"what it is\", 2 AS n", title="Second", note="How it was worked out.")
        self.query("stocktake-a", "stocktake", 1, "SELECT 1 AS n WHERE 0", empty="Nothing of the kind.")
        self.query("stocktake-head", "stocktake head", 1, "SELECT 'Made' AS what, 'then' AS value UNION ALL SELECT 'By', 'a|b'")
        self.query("other-kind", "units", 1, "SELECT 1")
        code, out, err, text = self.stocktake(self.knowledge)
        self.assertEqual(0, code)
        self.assertEqual(text.split("\n")[:5], ["# Stocktake of the estate", "", "- Made: then", "- By: a\\|b", ""])
        self.assertEqual(text.split("\n## ", 1)[1],
                         "stocktake-a\n\nWhat stocktake-a gives.\n\nQuery: `stocktake-a`.\n\nNothing of the kind.\n\n"
                         "## Second\n\nWhat stocktake-b gives.\n\nHow it was worked out.\n\nQuery: `stocktake-b`.\n\nRows: 1.\n\n"
                         "| what it is | n |\n| --- | --- |\n| x | 2 |\n")

    def test_a_long_list_is_capped_and_says_how_many_of_how_many(self):
        self.query("stocktake-a", "stocktake", 1, self.numbers + "SELECT i FROM n", cap="3")
        self.query("stocktake-b", "stocktake", 2, self.numbers + "SELECT i FROM n", cap="7")
        text = self.stocktake(self.knowledge)[3]
        first, second = section(text, "stocktake-a"), section(text, "stocktake-b")
        self.assertIn("The first 3 of 7 rows are shown (the cap of this section is 3); the query gives them all.", first)
        self.assertEqual(["| 1 |", "| 2 |", "| 3 |"], [l for l in first if l.startswith("| ") and l not in ("| i |", "| --- |")])
        self.assertIn("Rows: 7.", second)
        self.assertEqual(7, len([l for l in second if l.startswith("| ") and l not in ("| i |", "| --- |")]))

    def test_cite_columns_are_printed_as_citations_and_every_other_cell_on_one_line(self):
        self.query("stocktake-a", "stocktake", 1,
                   "SELECT 'two' || char(10) || 'lines  and [kb:not one]' AS \"a | b\", NULL AS empty_one, "
                   "'x::a]b' AS cite, 'p' || char(10) || 'q|r' AS \"cite the report\", '' AS \"cite none\"")
        code, out, err, text = self.stocktake(self.knowledge)
        self.assertEqual("", err)
        lines = section(text, "stocktake-a")
        self.assertIn("| a \\| b | empty_one | row | the report | none |", lines)
        self.assertIn("| two lines and &#91;kb:not one] |  | [kb:x::a\\]b] | [kb:p] [kb:q\\|r] |  |", lines)
        self.assertEqual([("x::a]b", True), ("p", True), ("q|r", True)], kb_citations.find(lines[-2]))

    def test_a_problem_is_printed_at_the_top_stops_the_sections_that_need_none_and_gives_exit_code_3(self):
        self.query("stocktake-p", "stocktake problem", 1, "SELECT 'There is no such thing.' AS problem")
        self.query("stocktake-a", "stocktake", 1, "SELECT 1 AS n", needs="no problem")
        self.query("stocktake-b", "stocktake", 2, "SELECT 2 AS n")
        code, out, err, text = self.stocktake(self.knowledge)
        self.assertEqual(3, code)
        self.assertIn("the order of work cannot be proposed: There is no such thing.", out)
        self.assertIn("\n**The order of work cannot be proposed.** There is no such thing.\n\n## stocktake-a\n", text)
        self.assertIn("Not worked out: see the top of this document.", section(text, "stocktake-a"))
        self.assertIn("| 2 |", section(text, "stocktake-b"))
        # Without the problem the section is worked out.
        os.remove(os.path.join(kb_queries.FOLDER, "stocktake-p.sql"))
        code, out, err, text = self.stocktake(self.knowledge)
        self.assertEqual(0, code)
        self.assertIn("| 1 |", section(text, "stocktake-a"))

    def test_a_query_that_cannot_be_run_stops_with_exit_code_2_and_leaves_the_old_file(self):
        self.query("stocktake-a", "stocktake", 1, "SELECT 1 AS n")
        self.stocktake(self.knowledge)
        with open(self.file, "rb") as handle:
            before = handle.read()
        self.query("stocktake-b", "stocktake", 2, "SELECT x FROM no_such_table")
        code, out, err, text = self.stocktake(self.knowledge)
        self.assertEqual(2, code)
        self.assertIn("the query stocktake-b could not be run on this database", err)
        with open(self.file, "rb") as handle:
            self.assertEqual(before, handle.read())
        self.query("stocktake-b", "stocktake", 2, "SELECT :x AS n", parameters=":x a value")
        self.assertIn("takes parameters", self.stocktake(self.knowledge)[2])
        self.query("stocktake-b", "stocktake", 2, "SELECT 1 AS n", cap="many")
        self.assertIn("'-- cap:' must be a whole number above 0", self.stocktake(self.knowledge)[2])
        shutil.rmtree(kb_queries.FOLDER)
        os.makedirs(kb_queries.FOLDER)
        self.assertIn("there is no query of kind 'stocktake'", self.stocktake(self.knowledge)[2])


class SourceTest(unittest.TestCase):
    def test_every_stocktake_query_has_its_header_and_runs_on_sqlite_3_28(self):
        queries = [q for q in kb_queries.all_queries() if q.name.startswith("stocktake-")]
        self.assertGreater(len(queries), 10)
        self.assertEqual(len(queries), len({(q.kind, q.order) for q in queries}), "two queries of one kind share an order")
        for query in queries:
            self.assertIn(query.kind, ("stocktake", "stocktake head", "stocktake problem"), query.name)
            self.assertEqual([], query.parameters, query.name)
            self.assertTrue(query.purpose.endswith("."), query.name)
            if query.kind == "stocktake":
                self.assertTrue(query.header.get("title"), query.name)
                self.assertIn(query.header.get("needs", "no problem"), ("no problem",), query.name)
            for key in query.header:
                self.assertIn(key, ("name", "purpose", "parameters", "kind", "order", "title", "note", "empty", "cap", "needs"), query.name)
            code = re.sub(r"'(?:[^']|'')*'", "''", query.sql)
            code = re.sub(r'"[^"]*"', '""', code)
            for word in ("MATERIALIZED", "RETURNING", "IIF", "UNIXEPOCH", "JSON", "->>", "HAVING", "FILTER", "NULLS", "RIGHT", "FULL",
                         "STRICT", "GENERATED", "EXCLUDE", "GROUPS", "RECURSIVE"):
                self.assertIsNone(re.search(r"(?<![A-Za-z_])%s(?![A-Za-z_])" % re.escape(word), code, re.IGNORECASE),
                                  "%s uses %s" % (query.name, word))

    def test_the_program_reads_no_table_itself(self):
        with open(os.path.join(HERE, "kb_stocktake.py"), encoding="utf-8") as handle:
            source = handle.read()
        self.assertNotIn(".execute(", source)
        self.assertIsNone(re.search(r"\b(SELECT|FROM|JOIN)\b", source))
        for word in ("time", "datetime", "random"):
            self.assertIsNone(re.search(r"^\s*(import|from)\s+%s\b" % word, source, re.MULTILINE), word)


if __name__ == "__main__":
    unittest.main()
