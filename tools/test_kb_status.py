"""Tests of status (tools/kb_status.py): python -m unittest discover -s tools -p "test_kb_status.py".

The Knowledge Base is the hand-made estate of the stocktake's tests, written into a temporary folder from a
copy of tools/fixtures/catalog-estate (nothing is written beside the fixture). Its subject areas: Alpha (step 1
of the order), Beta (step 2), an odd name with a comma (step 3), and Unused (no tab). Its tabs: d1/t1 (Alpha),
d1/t2 and d1/t3 (Alpha and Beta), d1/t4 (no report), d-2/t5 (the odd one), d-2/t6 (Beta), no-dashboard/t7.
An artifacts folder is built beside it with every state the table reports.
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
import kb_queries  # noqa: E402
import kb_status  # noqa: E402
import test_kb_stocktake as estate  # noqa: E402

ROOT = os.path.dirname(HERE)
SAMPLE = os.path.join(ROOT, "samples", "sampleapp")
ODD_FOLDER = "gam-ma-x-kb-fake-b"

DRAFT = "Status: draft, not reviewed"
REVIEWED = "Status: reviewed 2026-12-11 by the review skill"
CHANGED = "Status: changed since review (Added for: d1/t2)"

AS_IS_ALPHA = """{status}
# Alpha as it is

## Findings

### F1. A name differs by one letter.
Kind: possible misspelling
Found in: overview
What the export shows: two names.
Why it may matter: one is never read.
How to check: ask.
Closing:

## Closed findings

### F2. Another one.
Kind: possible misspelling
Found in: overview
What the export shows: two names.
Why it may matter: one is never read.
How to check: ask.
Closed: 2026-12-10
Resolution: intended.

## Open questions

### Q1. What currency?
Why it matters: the measure needs one.
How to get the answer: ask finance.
Answer:

### Q3. Which key?
Why it matters: the join needs one.
How to get the answer: ask the DBA.

## Answered questions

### Q2. Which calendar?
Why it matters: the dates.
How to get the answer: ask.
Answered: 2026-12-10
Answer: Gregorian.
"""

TAB_DESIGN = """{status}
# Design of d1/t1

## Fields

### r1-c0-0
Supplied by [model:alpha#M01].

## Unresolved fields

### r1-c0-1
Reason: no confirmed match.

### K9
Reason: the shared design of Beta does not exist.

## Open questions

### Q1. Which year?
Why it matters: the filter.
How to get the answer: ask.
"""

AREA_MEPIC = """# MEPIC: Alpha's semantic layer

### Story S1: The dimension tables
### Story S2: The measures
"""

DASHBOARD_MEPIC = """# MEPIC: dashboard D1

Tab: t1
Tab: t2
Tab: T3

### Story S1: Screen t1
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


def items_csv(*items):
    rows = [["page", "replaces", "", "D1 / t", "e::cat::d1/t1"]] + [[item, "measure", "", item, ""] for item in items]
    return kb_status.kb_matches.render_csv(kb_status.kb_matches.ITEMS_COLUMNS, rows)


def decisions_csv(*verdicts):
    return kb_status.kb_matches.render_csv(kb_status.kb_matches.DECISIONS_COLUMNS, [[i, d, "", ""] for i, d in verdicts])


class Case(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="kb-status-")
        self.addCleanup(shutil.rmtree, self.work, True)
        self.artifacts = os.path.join(self.work, "artifacts")
        self.file = os.path.join(self.artifacts, "status.csv")

    def knowledge(self, tables=None):
        return estate.write_estate(os.path.join(self.work, "knowledge"), estate.ESTATE if tables is None else tables)

    def put(self, relative, text):
        write(os.path.join(self.artifacts, *relative.split("/")), text)

    def status(self, knowledge, *more):
        code, out, err = run("status", "--knowledge", knowledge, "--artifacts", self.artifacts, *more)
        data = b""
        if os.path.isfile(self.file):
            with open(self.file, "rb") as handle:
                data = handle.read()
        return code, out, err, data

    @staticmethod
    def table(data):
        rows = list(csv.reader(io.StringIO(data.decode("utf-8"), newline="")))
        return rows[0], [dict(zip(rows[0], row)) for row in rows[1:]]

    @staticmethod
    def by_folder(rows):
        return dict((row["folder"], row) for row in rows)

    def every_state(self):
        """Artifacts with every state."""
        # Alpha: all reviewed. Beta: shared design changed since review, test plan draft. The odd one: as-is
        # draft. Unused: nothing.
        self.put("subject-areas/alpha/as-is.md", AS_IS_ALPHA.format(status=REVIEWED))
        self.put("subject-areas/alpha/to-be-model.md", REVIEWED + "\n# Model\n\n## Open questions\n\n### Q1. Scale?\n"
                 "Why it matters: x.\nHow to get the answer: y.\n")
        self.put("subject-areas/alpha/test-plan.md", REVIEWED + "\n# Tests\n\n## Open questions\n\nNone.\n")
        self.put("subject-areas/beta/as-is.md", REVIEWED + "\n# Beta\n")
        self.put("subject-areas/beta/to-be-model.md", CHANGED + "\n# Model\n")
        self.put("subject-areas/beta/test-plan.md", DRAFT + "\n# Tests\n")
        self.put("subject-areas/%s/as-is.md" % ODD_FOLDER, DRAFT + "\n# Odd\n")
        # d1/t1: matches from reports, every item decided, design reviewed with two unresolved fields.
        self.put("dashboards/d1/t1/source.md", "Matches: from the reports placed on the tab (no FSD)\n")
        self.put("dashboards/d1/t1/fsd_items.csv", items_csv("r1-c0-0", "r1-c0-1"))
        self.put("dashboards/d1/t1/matches.csv", "")
        self.put("dashboards/d1/t1/decisions.csv", decisions_csv(("r1-c0-0", "confirmed"), ("r1-c0-1", "rejected")))
        self.put("dashboards/d1/t1/to-be-tab.md", TAB_DESIGN.format(status=REVIEWED))
        # d1/t2: an FSD (Word only), the matches reviewed, some items decided.
        self.put("dashboards/d1/t2/fsd.docx", "not really Word")
        self.put("dashboards/d1/t2/trace-status.md", REVIEWED + "\n")
        self.put("dashboards/d1/t2/fsd_items.csv", items_csv("K1", "K2", "K3"))
        self.put("dashboards/d1/t2/decisions.csv", decisions_csv(("K1", "confirmed"), ("K1", "rejected"), ("K9", "confirmed")))
        self.put("dashboards/d1/t2/trace-questions.md", "# Questions\n\n## Open questions\n\n### Q4. Which?\nWhy it matters: a.\n"
                 "How to get the answer: b.\n")
        # d1/t3: matches from reports, no decision yet.
        self.put("dashboards/d1/t3/source.md", "Matches: from the reports placed on the tab (no FSD)\n")
        self.put("dashboards/d1/t3/fsd_items.csv", items_csv("r3-c0-0"))
        # d-2/t5: an FSD as text, not traced.
        self.put("dashboards/d-2/t5/fsd.md", "# [p1] FSD\n")
        self.put("subject-areas/alpha/mepic.md", AREA_MEPIC)
        self.put("subject-areas/alpha/mepic/s1-the-dimension-tables.md", "# Story S1\n\nState: done (12 Dec 2026, Kamal)\n")
        self.put("subject-areas/alpha/mepic/s2-the-measures.md", "# Story S2\n\nState: in progress\n")
        self.put("subject-areas/beta/mepic.md", "# MEPIC: Beta\n\n### Story S1: All of it\n")
        self.put("dashboards/d1/mepic.md", DASHBOARD_MEPIC)
        self.put("dashboards/d1/mepic/s1-screen-t1.md", "# Story S1\n\nState: review\n")


class StatusTest(Case):
    def test_every_state_of_a_subject_area_and_a_tab(self):
        self.every_state()
        code, out, err, data = self.status(self.knowledge())
        self.assertEqual(0, code, out + err)
        header, rows = self.table(data)
        self.assertEqual(kb_status.COLUMNS, header)
        self.assertEqual(4 + 7, len(rows))
        row = self.by_folder(rows)

        alpha = row["subject-areas/alpha"]
        self.assertEqual(("subject area", "Alpha", "1", "reviewed", "reviewed", "reviewed"),
                         (alpha["kind"], alpha["name"], alpha["order_step"], alpha["as_is"], alpha["design"], alpha["test_plan"]))
        self.assertEqual("3", alpha["open_questions"])      # Q1 and Q3 of the as-is document, Q1 of the model
        self.assertEqual("1", alpha["open_findings"])       # F1; F2 is closed
        self.assertEqual(("3", "1", "stories done: 1 of 2"), (alpha["tabs"], alpha["tabs_designed"], alpha["mepic"]))
        self.assertEqual("none", alpha["build"])
        self.assertEqual(("Baahubali", "Do a MEPIC story"), (alpha["agent"], alpha["menu_item"]))
        self.assertTrue(alpha["next_step"].startswith("build the semantic layer"))

        beta = row["subject-areas/beta"]
        self.assertEqual(("2", "reviewed", "changed since review", "draft", "stories done: 0 of 1"),
                         (beta["order_step"], beta["as_is"], beta["design"], beta["test_plan"], beta["mepic"]))
        self.assertEqual(("review the shared design again: it changed since its review", "Sivagami", "Review a document"),
                         (beta["next_step"], beta["agent"], beta["menu_item"]))

        odd = row["subject-areas/" + ODD_FOLDER]
        self.assertEqual((estate.ODD, "3", "draft", "none", "none"),
                         (odd["name"], odd["order_step"], odd["as_is"], odd["design"], odd["test_plan"]))
        self.assertEqual(("review the as-is document", "Kattappa", "Review a document"), (odd["next_step"], odd["agent"], odd["menu_item"]))

        unused = row["subject-areas/unused"]
        self.assertEqual(("", "none", "0", "0"), (unused["order_step"], unused["as_is"], unused["tabs"], unused["tabs_designed"]))
        self.assertEqual(("none: no tab uses this subject area, so there is nothing to design", ""), (unused["next_step"], unused["agent"]))

        t1 = row["dashboards/d1/t1"]
        self.assertEqual(("tab", "D1 / t1", "1", "from reports", "", "all", "2 of 2", "reviewed", "none", "2"),
                         (t1["kind"], t1["name"], t1["order_step"], t1["matches"], t1["match_review"], t1["decisions"],
                          t1["items_decided"], t1["design"], t1["test_plan"], t1["unresolved_fields"]))
        self.assertEqual(("Alpha", "", "stories done: 0 of 1", "1"), (t1["subject_areas"], t1["waits_for"], t1["mepic"], t1["open_questions"]))
        self.assertEqual(("resolve the tab's unresolved fields, then design the tab again", "Bhallaladeva", "Design a tab"),
                         (t1["next_step"], t1["agent"], t1["menu_item"]))

        t2 = row["dashboards/d1/t2"]
        self.assertEqual(("2", "from an FSD", "reviewed", "some", "1 of 3", "none", "", "Alpha; Beta", "Beta", "stories done: 0 of 1", "1"),
                         (t2["order_step"], t2["matches"], t2["match_review"], t2["decisions"], t2["items_decided"], t2["design"],
                          t2["unresolved_fields"], t2["subject_areas"], t2["waits_for"], t2["mepic"], t2["open_questions"]))
        self.assertEqual(("record decisions on the matches", "Bhallaladeva", "Record decisions on a tab's matches"),
                         (t2["next_step"], t2["agent"], t2["menu_item"]))

        t3 = row["dashboards/d1/t3"]
        self.assertEqual(("from reports", "none", "0 of 1", "stories done: 0 of 1"), (t3["matches"], t3["decisions"], t3["items_decided"], t3["mepic"]))
        self.assertEqual("record decisions on the matches", t3["next_step"])

        t5 = row["dashboards/d-2/t5"]
        self.assertEqual(("3", "none", "none", estate.ODD), (t5["order_step"], t5["matches"], t5["match_review"], t5["subject_areas"]))
        self.assertEqual(("trace the tab from its FSD", "Bhallaladeva", "Trace a tab"), (t5["next_step"], t5["agent"], t5["menu_item"]))

        t6 = row["dashboards/d-2/t6"]
        self.assertEqual(("none", "none", "Beta", "Beta"), (t6["matches"], t6["decisions"], t6["subject_areas"], t6["waits_for"]))
        self.assertEqual("trace the tab or take its matches from its reports", t6["next_step"])
        self.assertEqual("", row["dashboards/no-dashboard/t7"]["order_step"])
        self.assertEqual("no dashboard / t7", row["dashboards/no-dashboard/t7"]["name"])

        # The order of the table: subject areas by name, then the tabs in the order of their dashboards.
        self.assertEqual(["Alpha", "Beta", estate.ODD, "Unused", "D1 / t1", "D1 / t2", "D1 / t3", "D1 / t4", "D|2 / t5", "D|2 / t6",
                          "no dashboard / t7"], [r["name"] for r in rows])

        # The summary: counts, and the next five steps in the stocktake's order.
        self.assertIn("4 subject areas, 7 tabs, 0 folders not in the Knowledge Base", out)
        self.assertIn("as-is: none 1, draft 1, reviewed 2 | design: none 2, reviewed 1, changed since review 1 | "
                      "test plan: none 2, draft 1, reviewed 1", out)
        self.assertIn("matches: none 4, from reports 2, from an FSD 1 | decisions: none 5, some 1, all 1 | design: none 6, reviewed 1", out)
        steps = [line.strip() for line in out.split("\n") if re.match(r"  [0-9]\. ", line)]
        self.assertEqual(['1. subject area "Alpha": build the semantic layer from the reviewed design, story by story '
                          '(ask Baahubali: Do a MEPIC story)',
                          '2. tab "D1 / t1": resolve the tab\'s unresolved fields, then design the tab again '
                          '(ask Bhallaladeva: Design a tab)',
                          '3. subject area "Beta": review the shared design again: it changed since its review '
                          '(ask Sivagami: Review a document)',
                          '4. tab "D1 / t2": record decisions on the matches (ask Bhallaladeva: Record decisions on a tab\'s matches)',
                          '5. tab "D1 / t3": record decisions on the matches (ask Bhallaladeva: Record decisions on a tab\'s matches)'],
                         steps)
        self.assertIn("| semantic layer: none 4", out)
        self.assertIn("... and 5 more in the table", out)

    def test_a_tab_waits_for_a_shared_design_that_is_not_reviewed(self):
        self.put("subject-areas/beta/as-is.md", REVIEWED + "\n")
        self.put("dashboards/d-2/t6/source.md", "Matches: from the reports\n")
        self.put("dashboards/d-2/t6/fsd_items.csv", items_csv("a"))
        self.put("dashboards/d-2/t6/decisions.csv", decisions_csv(("a", "confirmed")))
        knowledge = self.knowledge()
        t6 = self.by_folder(self.table(self.status(knowledge)[3])[1])["dashboards/d-2/t6"]
        self.assertEqual(("wait for the shared design of: Beta", "Sivagami", "Design a subject area"),
                         (t6["next_step"], t6["agent"], t6["menu_item"]))
        self.put("subject-areas/beta/to-be-model.md", DRAFT + "\n")
        t6 = self.by_folder(self.table(self.status(knowledge)[3])[1])["dashboards/d-2/t6"]
        self.assertEqual(("wait for the review of the shared design of: Beta", "Review a document"), (t6["next_step"], t6["menu_item"]))
        self.put("subject-areas/beta/to-be-model.md", REVIEWED + "\n")
        t6 = self.by_folder(self.table(self.status(knowledge)[3])[1])["dashboards/d-2/t6"]
        self.assertEqual(("", "design the tab", "Design a tab"), (t6["waits_for"], t6["next_step"], t6["menu_item"]))
        self.put("dashboards/d-2/t6/to-be-tab.md", REVIEWED + "\n## Unresolved fields\n\nNone.\n")
        t6 = self.by_folder(self.table(self.status(knowledge)[3])[1])["dashboards/d-2/t6"]
        self.assertEqual(("0", "write the tab's test plan", "Sivagami", "Write a test plan for a subject area or a tab"),
                         (t6["unresolved_fields"], t6["next_step"], t6["agent"], t6["menu_item"]))
        self.put("dashboards/d-2/t6/test-plan.md", REVIEWED + "\n")
        t6 = self.by_folder(self.table(self.status(knowledge)[3])[1])["dashboards/d-2/t6"]
        self.assertEqual(("put the tab in a MEPIC", "Write a MEPIC with its stories"), (t6["next_step"], t6["menu_item"]))

    def test_the_same_files_give_the_same_bytes(self):
        self.every_state()
        knowledge = self.knowledge()
        first = self.status(knowledge)
        second = self.status(knowledge)
        self.assertEqual(first[3], second[3])
        printed = [[line for line in result[1].split("\n") if not line.startswith("note: ")] for result in (first, second)]
        self.assertEqual(printed[0], printed[1])
        self.assertFalse(os.path.exists(self.file + ".tmp"))

    def test_a_folder_for_nothing_in_the_knowledge_base_is_listed_and_gives_exit_code_3(self):
        self.put("subject-areas/gone/as-is.md", DRAFT + "\n")
        self.put("dashboards/old/tab/source.md", "x\n")
        os.makedirs(os.path.join(self.artifacts, "research", "2026-12-11"))        # not a subject area or a tab: not looked at
        code, out, err, data = self.status(self.knowledge())
        self.assertEqual(3, code, out + err)
        row = self.by_folder(self.table(data)[1])
        for folder, kind in (("subject-areas/gone", "subject area"), ("dashboards/old/tab", "tab")):
            self.assertEqual((kind, ""), (row[folder]["kind"], row[folder]["name"]))
            self.assertTrue(row[folder]["next_step"].startswith("not in the Knowledge Base"), row[folder])
            self.assertIn("problem: %s matches no %s of the Knowledge Base" % (folder, kind), out)
        self.assertEqual("draft", row["subject-areas/gone"]["as_is"])
        self.assertEqual("from reports", row["dashboards/old/tab"]["matches"])
        self.assertNotIn("research", "".join(row))
        self.assertIn("2 folders not in the Knowledge Base", out)

    def test_an_estate_without_a_catalog_lists_the_subject_areas_and_no_tab(self):
        tables = dict(estate.ESTATE)
        tables.update({name: [] for name in estate.CATALOG})
        self.put("dashboards/d1/t1/source.md", "x\n")
        code, out, err, data = self.status(self.knowledge(tables))
        self.assertEqual(3, code, out + err)          # the tab's folder matches nothing now
        rows = self.table(data)[1]
        self.assertEqual(["subject area"] * 4 + ["tab"], [r["kind"] for r in rows])
        for row in rows[:4]:
            self.assertEqual(("", "", "", "describe the subject area", "Kattappa"),
                             (row["order_step"], row["tabs"], row["tabs_designed"], row["next_step"], row["agent"]))
        self.assertIn("tabs           none: the Knowledge Base has no dashboard page (no catalog)", out)
        self.assertIn('1. subject area "Alpha": describe the subject area (ask Kattappa: Describe a subject area)', out)

    def test_an_unreadable_status_line_is_unknown_with_a_note_and_exit_code_3(self):
        self.put("subject-areas/alpha/as-is.md", "Draft\n# Alpha\n")
        self.put("dashboards/d1/t2/fsd.md", "# [p1]\n")
        self.put("dashboards/d1/t2/trace-status.md", "Status: reviewed yesterday\n")
        code, out, err, data = self.status(self.knowledge())
        self.assertEqual(3, code, out + err)
        row = self.by_folder(self.table(data)[1])
        self.assertEqual("unknown", row["subject-areas/alpha"]["as_is"])
        self.assertEqual("line 1 of as-is.md is not a status line: 'Draft'", row["subject-areas/alpha"]["notes"])
        self.assertEqual("review the as-is document", row["subject-areas/alpha"]["next_step"])
        self.assertEqual(("from an FSD", "unknown", "review the matches of the FSD"),
                         (row["dashboards/d1/t2"]["matches"], row["dashboards/d1/t2"]["match_review"], row["dashboards/d1/t2"]["next_step"]))
        self.assertIn("problem: subject-areas/alpha: line 1 of as-is.md is not a status line: 'Draft'", out)
        self.assertIn("problem: dashboards/d1/t2: line 1 of trace-status.md is not a status line: 'Status: reviewed yesterday'", out)

    def test_names_with_commas_and_quotes_are_quoted_as_the_other_csv_files(self):
        tables = dict(estate.ESTATE)
        tables["presentation_subject_areas"] = estate.AREAS + [estate.area("Q", 'Say "hi", world')]
        self.put("subject-areas/say-hi-world/as-is.md", DRAFT + "\n")
        code, out, err, data = self.status(self.knowledge(tables))
        self.assertEqual(0, code, out + err)
        text = data.decode("utf-8")
        self.assertIn('"subject area","Say ""hi"", world","subject-areas/say-hi-world",', text)
        self.assertIn('"subject area","%s","subject-areas/%s",' % (estate.ODD, ODD_FOLDER), text)
        for line in text.split("\n")[:-1]:
            self.assertTrue(line.startswith('"') and line.endswith('"'), line)
        row = self.by_folder(self.table(data)[1])
        self.assertEqual(('Say "hi", world', "draft"), (row["subject-areas/say-hi-world"]["name"], row["subject-areas/say-hi-world"]["as_is"]))
        self.assertTrue(text.endswith("\n") and "\r" not in text)

    def test_without_a_mepic_file_the_column_is_empty(self):
        self.every_state()
        os.remove(os.path.join(self.artifacts, "subject-areas", "alpha", "mepic.md"))
        os.remove(os.path.join(self.artifacts, "subject-areas", "beta", "mepic.md"))
        os.remove(os.path.join(self.artifacts, "dashboards", "d1", "mepic.md"))
        shutil.rmtree(os.path.join(self.artifacts, "dashboards", "d1", "mepic"))
        code, out, err, data = self.status(self.knowledge())
        self.assertEqual(0, code, out + err)
        rows = self.table(data)[1]
        self.assertEqual({""}, set(r["mepic"] for r in rows))
        alpha = self.by_folder(rows)["subject-areas/alpha"]
        self.assertEqual(("put the subject area in a MEPIC", "Bhallaladeva", "Write a MEPIC with its stories"),
                         (alpha["next_step"], alpha["agent"], alpha["menu_item"]))

    def test_a_dashboards_mepic_that_names_a_tab_it_does_not_have_is_a_problem_and_its_story_folder_no_tab(self):
        self.put("dashboards/d1/mepic.md", "# MEPIC: D1\n\nTab: t1\nTab: t9\n\n### Story S1: Screen t1\n")
        self.put("dashboards/d1/mepic/s1-screen-t1.md", "# Story S1\n\nState: done (12 Dec 2026, Kamal)\n")
        code, out, err, data = self.status(self.knowledge())
        self.assertEqual(3, code, out + err)
        self.assertIn("problem: dashboards/d1/mepic.md names the tab 't9' (line 4), which the dashboard does not have", out)
        self.assertNotIn("dashboards/d1/mepic matches no", out)
        rows = self.by_folder(self.table(data)[1])
        self.assertEqual("stories done: 1 of 1", rows["dashboards/d1/t1"]["mepic"])
        self.assertEqual("", rows["dashboards/d1/t2"]["mepic"])

    def test_wrong_usage_and_no_knowledge_base_are_exit_code_2_and_write_nothing(self):
        knowledge = self.knowledge()
        self.assertEqual(2, self.status(knowledge, "--nonsense")[0])
        self.assertEqual(2, self.status(knowledge, "extra")[0])
        self.assertEqual(2, self.status(os.path.join(self.work, "nothing-here"))[0])
        self.assertFalse(os.path.exists(self.file))
        self.assertEqual(0, run("status", "--help")[0])


class PartsTest(unittest.TestCase):
    def test_status_lines(self):
        for line, state in ((DRAFT, "draft"), (DRAFT + " ", "draft"), ("Status: reviewed 2026-11-23", "reviewed"), (REVIEWED, "reviewed"),
                            ("Status: changed since review", "changed since review"), (CHANGED, "changed since review"),
                            ("Status: changed since review, 2026-12-11", "changed since review"),
                            ("Status: changed since reviews", "unknown"), ("Status: reviewed", "unknown"), ("", "unknown"),
                            ("status: draft, not reviewed", "unknown"), ("# Title", "unknown")):
            self.assertEqual(state, kb_status.state_of_line(line), line)

    def test_unresolved_fields_as_headings_as_list_items_or_none(self):
        self.assertEqual(2, kb_status.unresolved_fields(TAB_DESIGN.format(status=DRAFT)))
        self.assertEqual(3, kb_status.unresolved_fields("## Unresolved fields:\n\n- K1: no match\n- K2: no design\n1. K3\n  - a reason\n## Next\n- x\n"))
        self.assertEqual(1, kb_status.unresolved_fields("### unresolved FIELDS\n#### K1\n- why\n##### deeper\n### Other\n#### K2\n"))
        self.assertEqual(0, kb_status.unresolved_fields("## Unresolved fields\n\nNone.\n"))
        self.assertEqual(0, kb_status.unresolved_fields("## Fields\n\n- K1\n"))

    def test_open_questions_and_findings_are_read_as_assemble_doc_reads_them(self):
        text = AS_IS_ALPHA.format(status=REVIEWED)
        self.assertEqual(2, kb_status.open_entries(text))
        self.assertEqual(1, kb_status.open_entries(text, kb_status.kb_assemble.FINDINGS))
        self.assertEqual(0, kb_status.open_entries("Status: draft, not reviewed\n# x\n"))

    def test_the_build_state_is_read_from_what_build_model_wrote(self):
        work = tempfile.mkdtemp(prefix="kb-status-build-")
        self.addCleanup(shutil.rmtree, work, True)
        folder = kb_status.Folder(work, "subject-areas/x")
        self.assertEqual("none", kb_status.build_state(folder))
        os.makedirs(os.path.join(work, "build"))
        for name in ("placeholders.csv", "model-check.csv"):
            with open(os.path.join(work, "build", name), "w", encoding="utf-8") as handle:
                handle.write('"a","b"\n')
        self.assertEqual("built", kb_status.build_state(folder))
        with open(os.path.join(work, "build", "placeholders.csv"), "a", encoding="utf-8") as handle:
            handle.write('"T01.C01","gold name missing"\n')
        self.assertEqual("placeholders", kb_status.build_state(folder))
        row = dict((column, "") for column in kb_status.COLUMNS)
        for state, key in (("placeholders", "area settle build"), ("built", "area done")):
            words, agent, item = kb_status.STEPS[key]
            self.assertTrue(words, state)
        self.assertEqual("Baahubali", kb_status.STEPS["area settle build"][1])
        self.assertIn("only then build its dashboard reports", kb_status.STEPS["area done"][0])

    def test_every_next_step_names_an_item_of_the_menu_of_its_agent(self):
        menu = ["Take stock of the estate", "Describe a subject area", "Review a document", "Trace a tab",
                "Record decisions on a tab's matches", "Design a subject area", "Design a tab", "Write a test plan for a subject area or a tab",
                "Create dummy data for a subject area", "Write a MEPIC with its stories", "Show where everything stands",
                "Take in answers to open questions, and closings of findings", "Build the semantic layer",
                "Prepare the comparison with legacy (semantic layer)", "Compare the results (semantic layer)",
                "Show the deployment checklist (semantic layer)", "Do a MEPIC story"]
        for key, (words, agent, item) in kb_status.STEPS.items():
            if agent == kb_status.TEAM:
                # Building and testing: no menu item; the MEPIC's stories say who does it.
                self.assertEqual("", item, key)
                self.assertTrue(words.startswith("build ") or words.startswith("deploy the semantic layer"), key)
            elif agent:
                self.assertIn(agent, ("Kattappa", "Sivagami", "Bhallaladeva", "Baahubali"), key)
                self.assertIn(item, menu, key)
            else:
                self.assertEqual("", item, key)
                self.assertTrue(words.startswith("none:") or words.startswith("not in the Knowledge Base"), key)


class SourceTest(unittest.TestCase):
    def test_the_status_queries_have_their_header_and_run_on_sqlite_3_28(self):
        mine = [q for q in kb_queries.all_queries() if q.name.startswith("status-")]
        self.assertTrue(mine)
        for query in mine:
            self.assertEqual("status", query.kind, query.name)
            self.assertEqual([], query.parameters, query.name)
            self.assertTrue(query.purpose.endswith("."), query.name)
            for word in ("MATERIALIZED", "RETURNING", "IIF(", "UNIXEPOCH", "JSON", "->>", "FILTER", "NULLS", "RIGHT JOIN", "FULL JOIN"):
                self.assertNotIn(word, query.sql.upper(), query.name)

    def test_the_program_reads_no_table_itself_and_no_clock(self):
        with open(os.path.join(HERE, "kb_status.py"), encoding="utf-8") as handle:
            source = handle.read()
        self.assertNotIn(".execute(", source)
        self.assertIsNone(re.search(r"\b(SELECT|FROM|JOIN)\b", source))
        for word in ("time", "datetime", "random"):
            self.assertIsNone(re.search(r"^\s*(import|from)\s+%s\b" % word, source, re.MULTILINE), word)

    def test_status_is_a_command_of_kb(self):
        self.assertIn("status", [name for name, _, _ in kb.COMMANDS])


@unittest.skipUnless(os.path.isfile(os.path.join(SAMPLE, "knowledge", "full", "csv", "manifest.csv")), "needs samples/sampleapp")
class SampleTest(Case):
    def test_the_sample_estate_on_a_copy_of_its_artifacts(self):
        shutil.copytree(os.path.join(SAMPLE, "artifacts"), self.artifacts)
        code, out, err, data = self.status(os.path.join(SAMPLE, "knowledge"))
        self.assertEqual(3, code, out + err)             # the sample has no catalog, so its tab folders match no tab
        rows = self.table(data)[1]
        areas = [r for r in rows if r["name"]]
        self.assertEqual(["subject area"] * 3, [r["kind"] for r in areas])
        sales = self.by_folder(rows)["subject-areas/sample-sales"]
        self.assertEqual(("reviewed", "design the subject area", "Sivagami"), (sales["as_is"], sales["next_step"], sales["agent"]))
        self.assertFalse(os.path.exists(os.path.join(SAMPLE, "artifacts", "status.csv")))


if __name__ == "__main__":
    unittest.main()
