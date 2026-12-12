"""Tests of check-doc. Run: python -m unittest discover -s tools -p "test_kb_doccheck.py"

Two kinds of test.

The first needs nothing: the check itself is a function of texts, and is tested on small documents
written in the test (the cases of the jar's DocCheckTest, and those of answers kept in the document).

The second runs the command on a document in a temporary folder, with the Knowledge Base stood in for
(the subject areas, the rows to cover and the units' text are given by the test), so that what is
tested is the command: finding the subject area, the parts, the files read and written, what is printed.

(Until Story 7.11 a third kind compared the command with the jar's check-doc on the sample documents; it
passed, and was deleted with the jar's command.)
Every test works on copies in a temporary folder.
"""
import contextlib
import csv
import io
import os
import shutil
import sqlite3
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import kb_areas  # noqa: E402
import kb_assemble  # noqa: E402
import kb_doccheck  # noqa: E402
import kb_store  # noqa: E402


A, B, C, D = "e::bmm::M.T.A", "e::bmm::M.T.B", "e::phys::S.C", "e::phys::S.D"
KNOWN = {A: "logical_things", B: "logical_things", C: "database_things", D: "database_things"}
REQUIRED = [(A, "logical_things", "table-01-t"), (B, "logical_things", "table-01-t"), (C, "database_things", "dbtable-01-c")]
UNITS = {
    "table-01-t": "unit table-01-t\n- name: `A`; formula: `SUM(\"x\")` [kb:%s] REQUIRED\n- name: `B` [kb:%s] REQUIRED\n"
                  "- definition: (below)\n```\nselect 1\n  from dual\n```\n" % (A, B),
    "dbtable-01-c": "unit dbtable-01-c\n- name: `C`; type: `CHAR` [kb:%s] REQUIRED\n" % C,
}
QUESTIONS = ("## Open questions\n\n### Q1. What is the rate?\nWhy it matters: it changes the number.\n"
             "How to get the answer: read the rate table.\n")
DOCUMENT = ("Status: draft, not reviewed\n\n# T\n\n## Table T\n\nA is a sum [kb:%s]. B too [kb:%s].\n\n## Database table C\n\n"
            "C is text [kb:%s].\n\n" % (A, B, C) + QUESTIONS)


def check(document, required=REQUIRED, known=KNOWN, review_log=False, unit_of_line=None, unit_texts=None):
    return kb_doccheck.check(document, required, known, review_log, unit_of_line, unit_texts)


def kinds(result):
    return [finding[0] for finding in result.findings]


class CheckTest(unittest.TestCase):
    def test_a_document_that_covers_every_row_has_no_finding(self):
        result = check(DOCUMENT)
        self.assertEqual([], result.findings)
        self.assertTrue(result.passed())
        self.assertEqual(("draft", 3, 3, 0, 3, 0, 1, 0), (result.status, result.rows_required, result.rows_covered,
                                                           result.rows_not_described, result.citations_checked,
                                                           result.answer_citations_checked, result.open_questions,
                                                           result.answered_questions))

    def test_an_uncovered_row_is_reported_with_its_table_and_its_unit(self):
        result = check(DOCUMENT.replace(" B too [kb:%s]." % B, ""))
        self.assertEqual([["not_covered", B, "logical_things", "", "table-01-t",
                           "The document neither cites this row nor lists it in its 'Not described' section."]], result.findings)
        self.assertEqual((3, 2), (result.rows_required, result.rows_covered))
        self.assertFalse(result.passed())

    def test_one_citation_covers_the_rows_of_two_tables_that_have_the_same_identifier(self):
        result = check(DOCUMENT, required=REQUIRED + [(A, "dimension_things", "hierarchies"), (A, "logical_things", "again")])
        self.assertEqual([], result.findings)
        self.assertEqual((4, 4), (result.rows_required, result.rows_covered), "a row is an identifier in a table, counted once")

    def test_a_citation_of_a_row_that_is_not_there_is_reported_with_its_line(self):
        result = check(DOCUMENT.replace("[kb:%s]." % C, "[kb:%s] and [kb:e::phys::S.NOPE] and [kb:e::phys::S.OPEN" % C))
        self.assertEqual([["unknown_citation", "e::phys::S.NOPE", "", "11", "", "The citation names a row that is not in the subject area's Slice."],
                          ["unknown_citation", "", "", "11", "", "A citation starting at column %d has no closing ']' on its line."
                           % (len("C is text [kb:%s] and [kb:e::phys::S.NOPE] and " % C) + 1)]], result.findings)
        self.assertEqual(5, result.citations_checked)
        odd = "e::phys::S.ODD]NAME\\X"
        known = dict(KNOWN)
        known[odd] = "database_things"
        self.assertEqual([], check(DOCUMENT.replace("C is text", "Odd [kb:e::phys::S.ODD\\]NAME\\\\X]. C is text"), known=known).findings,
                         "a ] and a backslash of the identifier are written with a backslash before them")

    def test_an_answer_citation_is_checked_against_the_documents_own_answered_questions(self):
        answered = ("\n## Answered questions\n\n### Q4. Which currency?\nWhy it matters: it is not recorded.\n"
                    "How to get the answer: read the ledger.\nAnswered: 2026-12-11\nAnswer: Euro.\n")
        document = DOCUMENT.replace("C is text", "In euros [answer:Q4]. C is text") + answered
        result = check(document)
        self.assertEqual([], result.findings)
        self.assertEqual((1, 1, 1), (result.answer_citations_checked, result.open_questions, result.answered_questions))
        result = check(document.replace("[answer:Q4]", "[answer:Q4] [answer:Q1] [answer:Q9] [answer:4]"))
        self.assertEqual([["unknown_answer", "", "", "11", "", "'[answer:Q1]' is cited and the document's 'Answered questions' "
                           "section has no answer for Q1."],
                          ["unknown_answer", "", "", "11", "", "'[answer:Q9]' is cited and the document's 'Answered questions' "
                           "section has no answer for Q9."],
                          ["unknown_answer", "", "", "11", "", "'[answer:4]' is not of the form [answer:Q<n>]."]], result.findings)
        self.assertEqual(["unknown_answer"], kinds(check(DOCUMENT.replace("C is text", "In euros [answer:Q4]. C is text"))),
                         "no 'Answered questions' section: no answer")
        self.assertEqual(["unknown_answer", "malformed_question"],
                         kinds(check(document.replace("Answer: Euro.", "Answer:"))), "an empty answer is no answer")

    def test_a_question_without_its_lines_is_malformed(self):
        def details(document):
            return [finding[5] for finding in check(document).findings if finding[0] == "malformed_question"]

        self.assertEqual(["Q1: no line starting 'Why it matters:'."], details(DOCUMENT.replace("Why it matters: it changes the number.\n", "")))
        self.assertEqual(["Q1: no line starting 'Why it matters:'; no line starting 'How to get the answer:'."],
                         details(DOCUMENT[:DOCUMENT.index("Why it matters")]))
        self.assertEqual([], details(DOCUMENT + "Answer:\n"), "an open question may still have an empty 'Answer:' line")
        self.assertEqual(["A heading in this section must read '### Q<n>. <question>'."], details(DOCUMENT.replace("### Q1. What", "### Q1 What")))
        self.assertEqual(["Q1: the number Q1 is used twice."], details(DOCUMENT + "\n" + QUESTIONS[QUESTIONS.index("### Q1"):]))
        self.assertEqual(["The document has no '## Open questions' section."], details(DOCUMENT[:DOCUMENT.index("## Open questions")]))
        self.assertEqual([], details(DOCUMENT.replace("## Open questions", "## OPEN questions")), "letter case is ignored")
        answered = "\n## Answered questions\n\n### Q4. Which currency?\nWhy it matters: x.\nHow to get the answer: y.\n"
        self.assertEqual(["Q4: no line 'Answered: <yyyy-mm-dd>'; no line starting 'Answer:'."], details(DOCUMENT + answered))
        self.assertEqual(["Q4: no line 'Answered: <yyyy-mm-dd>'."], details(DOCUMENT + answered + "Answered: yesterday\nAnswer: Euro.\n"))
        self.assertEqual(["Q4: it is under 'Answered questions' and its 'Answer:' line is empty."],
                         details(DOCUMENT + answered + "Answered: 2026-12-11 (finance)\nAnswer:\n"))
        self.assertEqual(["Q1: the number Q1 is used twice."],
                         details(DOCUMENT + answered.replace("Q4", "Q1") + "Answered: 2026-12-11\nAnswer: Euro.\n"),
                         "a number is never used again, in either section")
        line = [finding[3] for finding in check(DOCUMENT.replace("Why it matters: it changes the number.\n", "")).findings]
        self.assertEqual(["15"], line, "the finding is at the question's heading")

    def test_a_not_described_entry_covers_a_row_and_needs_a_reason(self):
        listed = DOCUMENT.replace("C is text [kb:%s].\n\n" % C, "") + "\n## Not described\n\n- [kb:%s] - a key with no meaning for a reader\n" % C
        result = check(listed)
        self.assertEqual([], result.findings)
        self.assertEqual((3, 1), (result.rows_covered, result.rows_not_described))
        for entry in ("- [kb:%s]\n" % C, "- [kb:%s] - \n" % C, "- [kb:%s]: .\n" % C):
            result = check(listed[:listed.index("- [kb:")] + entry)
            self.assertEqual([["not_described_without_reason", C, "database_things", "19", "",
                               "The 'Not described' entry gives no reason after the citation."]], result.findings, entry)
        self.assertEqual([], check(listed[:listed.index("- [kb:")] + "- [kb:%s] [kb:%s] both are keys\n" % (C, D)).findings,
                         "the reason is what follows the last citation of the line")

    def test_the_status_line(self):
        self.assertEqual(["bad_status"], kinds(check(DOCUMENT.replace("Status: draft, not reviewed", "Status: draft"))))
        self.assertEqual("missing", check("# T\n").status)
        reviewed = DOCUMENT.replace("Status: draft, not reviewed", "Status: reviewed 2026-12-11 by the review skill")
        result = check(reviewed, review_log=True)
        self.assertEqual(("reviewed", []), (result.status, result.findings))
        self.assertEqual([["reviewed_without_review_log", "", "", "1", "", "The document is marked reviewed and there is no review "
                           "log beside it."]], check(reviewed).findings)
        result = check(reviewed.replace(" B too [kb:%s]." % B, ""), review_log=True)
        self.assertEqual(["not_covered", "reviewed_with_findings"], kinds(result))
        self.assertEqual("The document is marked reviewed and this check has 1 finding(s).", result.findings[1][5])
        self.assertEqual(["bad_status"], kinds(check(reviewed.replace("2026-12-11 by", "2026-12-11by"))))
        self.assertEqual(["bad_status"], kinds(check(reviewed.replace("2026-12-11", "11.12.2026"))))


FINDING = ("### F1. Two names differ by one letter: a possible misspelling.\nKind: possible misspelling\nFound in: table-01-t\n"
           "What the export shows: A is a sum [kb:%s]; B is not [kb:%s]\nWhy it may matter: the model would copy it.\n"
           "How to check: ask the owner.\n" % (A, B))
WITH_FINDINGS = (DOCUMENT + "\n## Findings\n\n" + FINDING + "Closing:\n\n## Closed findings\n\n"
                 + FINDING.replace("F1", "F2") + "Closed: 2026-12-11 (finance)\nResolution: Not a fault.\n")


class FindingsTest(unittest.TestCase):
    """Story 6.7: the findings a document raises, F<n>, open under 'Findings' and closed under 'Closed findings'."""

    def details(self, document):
        return [finding[5] for finding in check(document).findings if finding[0] == "malformed_finding"]

    def test_findings_are_counted_and_an_open_one_does_not_fail_the_check(self):
        result = check(WITH_FINDINGS)
        self.assertEqual([], result.findings)
        self.assertTrue(result.passed())
        self.assertEqual((True, 1, 1), (result.has_findings, result.open_findings, result.closed_findings))
        self.assertEqual((1, 0), (result.open_questions, result.answered_questions), "questions are counted apart")
        self.assertEqual(7, result.citations_checked, "the citations inside findings are checked like any other")
        plain = check(DOCUMENT)
        self.assertEqual((False, 0, 0, 0), (plain.has_findings, plain.open_findings, plain.closed_findings,
                                             plain.finding_citations_checked))
        self.assertTrue(check(DOCUMENT + "\n## Findings\n\nNone.\n").has_findings)

    def test_a_citation_inside_a_finding_that_names_no_row_is_reported(self):
        result = check(WITH_FINDINGS.replace("B is not [kb:%s]\nWhy it may matter: the model" % B, "B is not [kb:e::bmm::NOPE]\nWhy it may matter: the model", 1))
        self.assertEqual([["unknown_citation", "e::bmm::NOPE", "", "24"]], [finding[:4] for finding in result.findings])
        covered = check(DOCUMENT.replace(" B too [kb:%s]." % B, "") + "\n## Findings\n\n" + FINDING + "Closing:\n")
        self.assertEqual([], covered.findings, "a row cited in a finding is covered")

    def test_a_finding_whose_form_is_wrong_is_malformed(self):
        self.assertEqual(["F1: no line starting 'Kind:'."], self.details(WITH_FINDINGS.replace("Kind: possible misspelling\n", "", 1)))
        self.assertEqual(["F1: no line starting 'Found in:'; no line starting 'How to check:'."],
                         self.details(WITH_FINDINGS.replace("Found in: table-01-t\n", "", 1).replace("How to check: ask the owner.\n", "", 1)))
        self.assertEqual(["F1: no line 'Closing:' at its end."], self.details(WITH_FINDINGS.replace("Closing:\n", "")))
        self.assertEqual(["F1: 'Closing:' is not its last line."],
                         self.details(WITH_FINDINGS.replace("How to check: ask the owner.\nClosing:\n", "Closing:\nHow to check: ask the owner.\n")))
        self.assertEqual([], self.details(WITH_FINDINGS.replace("Closing:\n", "Closing: typed by a person,\nover two lines\n")),
                         "a resolution typed after 'Closing:' is not a fault of the form")
        self.assertEqual(["F1: the number F1 is used twice."], self.details(WITH_FINDINGS.replace("### F2.", "### F1.")))
        self.assertEqual(["A heading in this section must read '### F<n>. <finding>'."], self.details(WITH_FINDINGS.replace("### F1. Two", "### Finding 1: two")))
        self.assertEqual(["F2: no line 'Closed: <yyyy-mm-dd>'."], self.details(WITH_FINDINGS.replace("Closed: 2026-12-11 (finance)\n", "")))
        self.assertEqual(["F2: no line 'Closed: <yyyy-mm-dd>'; no line starting 'Resolution:'."],
                         self.details(WITH_FINDINGS[:WITH_FINDINGS.index("Closed: 2026")]))
        self.assertEqual(["F2: it is under 'Closed findings' and its 'Resolution:' line is empty."],
                         self.details(WITH_FINDINGS.replace("Resolution: Not a fault.", "Resolution:")))
        result = check(WITH_FINDINGS.replace("Closing:\n", ""))
        self.assertEqual([["malformed_finding", "", "", "21"]], [finding[:4] for finding in result.findings], "at the finding's heading")
        self.assertFalse(result.passed())
        self.assertEqual([], [f for f in check(WITH_FINDINGS.replace("### Q1. What", "### F1. What")).findings if f[0] == "malformed_finding"],
                         "a heading F<n> under 'Open questions' is a malformed question, not a finding")
        self.assertEqual([], self.details(DOCUMENT + "\n## Observations\n\n### F1. Not in a findings section\n"))

    def test_a_finding_citation_must_name_a_closed_finding(self):
        cited = WITH_FINDINGS.replace("C is text", "Not a fault [finding:F2]. C is text")
        result = check(cited)
        self.assertEqual(([], 1), (result.findings, result.finding_citations_checked))
        result = check(cited.replace("[finding:F2]", "[finding:F1] [finding:F9] [finding:2] [answer:Q1]"))
        self.assertEqual([["unknown_finding", "", "", "11", "", "'[finding:F1]' is cited and the document's 'Closed findings' section "
                           "has no resolution for F1. Only a closed finding can be cited."],
                          ["unknown_finding", "", "", "11", "", "'[finding:F9]' is cited and the document's 'Closed findings' section "
                           "has no resolution for F9. Only a closed finding can be cited."],
                          ["unknown_finding", "", "", "11", "", "'[finding:2]' is not of the form [finding:F<n>]."],
                          ["unknown_answer", "", "", "11", "", "'[answer:Q1]' is cited and the document's 'Answered questions' "
                           "section has no answer for Q1."]], sorted(result.findings, key=lambda f: f[0] != "unknown_finding"))
        self.assertEqual(["unknown_finding"], kinds(check(DOCUMENT.replace("C is text", "x [finding:F2]. C is text"))))


class PacketsTest(unittest.TestCase):
    """Each part of the document that is a unit is compared with the units' text."""

    PARTS = [("000-summary.md", "Status: draft, not reviewed\n\n# T\n"),
             ("001-table-01-t.md", "\n## Table T\n\nA is `SUM(\"x\")` [kb:%s]. B too [kb:%s].\n" % (A, B)),
             ("002-dbtable-01-c.md", "\n## Database table C\n\nC is `CHAR` [kb:%s].\n" % C),
             ("990-open-questions.md", "\n" + QUESTIONS)]

    def run_check(self, changes=None, unit_texts=UNITS, known=KNOWN):
        parts = [(name, (changes or {}).get(name, text)) for name, text in self.PARTS]
        parts += [(name, text) for name, text in (changes or {}).items() if name not in dict(self.PARTS)]
        parts.sort()
        joined = kb_assemble.join([name for name, _ in parts], [text for _, text in parts])
        return check(joined.text, known=known, unit_of_line=joined.unit_of_line, unit_texts=unit_texts)

    def test_a_document_that_repeats_what_the_units_state_passes(self):
        result = self.run_check()
        self.assertEqual([], result.findings)
        self.assertTrue(result.units_compared)
        self.assertEqual(2, result.quotes_checked)

    def test_a_citation_no_unit_states_is_unknown_and_one_from_another_unit_is_a_warning(self):
        result = self.run_check({"002-dbtable-01-c.md": "\n## Database table C\n\nC is text [kb:%s], like A [kb:%s] and D [kb:%s].\n" % (C, A, D)})
        self.assertEqual([["citation_from_other_unit", A, "logical_things", "11", "dbtable-01-c",
                           "Warning: this part cites a row its own unit (dbtable-01-c) does not state. It is stated in the "
                           "unit: table-01-t. Allowed when the part really speaks about another unit's row."],
                          ["unknown_citation", D, "database_things", "11", "dbtable-01-c",
                           "The citation names a row that is in the subject area's Slice and that no unit states, so it was not "
                           "copied from a unit's printout."]], result.findings)
        self.assertEqual((1, 1), (result.failing(), result.warnings()))
        self.assertFalse(result.passed())
        only_warning = self.run_check({"002-dbtable-01-c.md": "\n## Database table C\n\nC is text [kb:%s], like A [kb:%s].\n" % (C, A)})
        self.assertTrue(only_warning.passed(), "a warning does not fail the check")
        reviewed = self.run_check({"000-summary.md": "Status: reviewed 2026-12-11\n\n# T\n",
                                   "002-dbtable-01-c.md": "\n## Database table C\n\nC is text [kb:%s], like A [kb:%s].\n" % (C, A)})
        self.assertEqual(["citation_from_other_unit", "reviewed_without_review_log"], kinds(reviewed),
                         "a reviewed document with only warnings has no finding for them")
        summary = self.run_check({"000-summary.md": "Status: draft, not reviewed\n\n# T\n\nA [kb:%s] and C [kb:%s].\n" % (A, C)})
        self.assertEqual([], summary.findings, "a part that is no unit may cite the rows of any unit")

    def test_a_text_between_backticks_or_fence_lines_must_be_in_a_units_text_character_for_character(self):
        part = ("\n## Table T\n\nA is ` SUM(\"x\") ` and not `sum(\"x\")` [kb:%s]. B [kb:%s] is `CHAR`, said ``twice``, and ` ` is nothing, "
                "and a lone ` is a character.\n\n```sql\nselect 1\n  from dual\n```\n\n   ~~~\n   select 2\n   ~~~\n" % (A, B))
        result = self.run_check({"001-table-01-t.md": part})
        self.assertEqual([["quote_not_in_unit", "", "", "7", "table-01-t", "The text between backticks is not in the printout of this "
                           "unit, nor in that of any other unit of the subject area, character for character: sum(\"x\")"],
                          ["quote_not_in_unit", "", "", "7", "table-01-t", "The text between backticks is not in the printout of this "
                           "unit, nor in that of any other unit of the subject area, character for character: twice"],
                          ["quote_not_in_unit", "", "", "14", "table-01-t", "The text between fence lines is not in the printout of "
                           "this unit, nor in that of any other unit of the subject area, character for character: select 2"]], result.findings)
        self.assertEqual(7, result.quotes_checked, "five between backticks (the one from another unit's text included) and two "
                                                    "between fence lines; an empty one is not a quote")
        questions = self.run_check({"990-open-questions.md": "\n" + QUESTIONS.replace("read the rate table", "run `select 9`")})
        self.assertEqual([], questions.findings, "the question sections are not compared")
        long_one = self.run_check({"001-table-01-t.md": "\n## Table T\n\n[kb:%s] [kb:%s] `%s`\n" % (A, B, "x" * 250)})
        self.assertTrue(long_one.findings[0][5].endswith(": " + "x" * 200 + " ... (250 characters)"))

    def test_a_part_written_from_a_piece_of_a_unit_is_compared_with_the_whole_unit(self):
        changes = {"001-table-01-t.md": "", "001-table-01-t-p1.md": "\n## Table T\n\nA is `SUM(\"x\")` [kb:%s].\n" % A,
                   "001-table-01-t-p2.md": "\n## Table T, continued\n\nB [kb:%s], unlike A [kb:%s] and `nowhere`.\n" % (B, A)}
        result = self.run_check(changes)
        self.assertEqual([["quote_not_in_unit", "", "", "11", "table-01-t-p2"]], [finding[:5] for finding in result.findings],
                         "no warning for a row of the same unit; the finding names the part")
        self.assertEqual("table-01-t", kb_doccheck.unit_of_part("table-01-t-p2", UNITS))
        self.assertEqual("table-01-t", kb_doccheck.unit_of_part("table-01-t", UNITS))
        self.assertIsNone(kb_doccheck.unit_of_part("observations", UNITS))
        self.assertIsNone(kb_doccheck.unit_of_part("table-01-t-part2", UNITS))

    def test_without_the_parts_citations_are_still_checked_against_the_units(self):
        result = check(DOCUMENT.replace("C is text", "D [kb:%s]. `nowhere`. C is text" % D), unit_texts=UNITS)
        self.assertEqual(["unknown_citation"], kinds(result))
        self.assertFalse(result.units_compared)
        self.assertEqual(0, result.quotes_checked)


# ---------------------------------------------------------------------- the command, the Knowledge Base stood in for

def run(*argv):
    """The command as tools/kb.py runs it: (exit code, what it printed, what it printed as errors)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = kb_doccheck.command_check_doc(list(argv))
        except kb_store.Stop as stop:
            print("error: %s" % stop, file=sys.stderr)
            code = 2
    return code, out.getvalue(), err.getvalue()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(text if isinstance(text, bytes) else text.encode("utf-8"))


def read(path):
    with open(path, "rb") as handle:
        return handle.read()


AREAS = [("e::pres::Sales", "Sales", 3, 1), ("e::pres::Sales (old)", "Sales (old)", 1, 0), ("e::pres::HR", "HR", 1, 0)]
HEAD = "Status: draft, not reviewed\n\n# Sales\n\n| | |\n|---|---|\n| Subject area | Sales |\n| Estate | e |\n"


class CommandTest(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="kbdoccheck-")
        self.addCleanup(shutil.rmtree, self.work, True)
        self.folder = os.path.join(self.work, "artifacts", "subject-areas", "sales")
        self.document = os.path.join(self.folder, "as-is.md")
        self.opened = []

        def open_area(paths, area):
            self.opened.append(area)
            db = sqlite3.connect(":memory:")
            db.execute("CREATE TABLE manifest (key TEXT, value TEXT)")
            db.execute("INSERT INTO manifest VALUES ('tables', 'database_things dimension_things logical_things')")
            db.execute("CREATE TABLE kb_ids (id TEXT, \"table\" TEXT)")
            db.executemany("INSERT INTO kb_ids VALUES (?, ?)", list(KNOWN.items()) + [(A, "dimension_things")])
            return db

        for target, stand_in in [(kb_store, ("open_database", lambda paths: sqlite3.connect(":memory:"))),
                                 (kb_areas, ("subject_areas", lambda db: AREAS)), (kb_areas, ("open_area", open_area)),
                                 (kb_doccheck, ("area_required_rows", lambda db: list(REQUIRED))),
                                 (kb_doccheck, ("area_unit_texts", lambda db: dict(UNITS)))]:
            patch = mock.patch.object(target, stand_in[0], stand_in[1])
            patch.start()
            self.addCleanup(patch.stop)

    def parts(self, changes=None):
        parts = dict(PacketsTest.PARTS)
        parts["000-summary.md"] = HEAD
        parts.update(changes or {})
        shutil.rmtree(os.path.join(self.folder, "as-is.parts"), True)
        for name, text in parts.items():
            write(os.path.join(self.folder, "as-is.parts", name), text)
        names = sorted(parts)
        write(self.document, kb_assemble.join(names, [parts[name] for name in names]).text)

    def rows(self):
        with open(self.document + ".check.csv", encoding="utf-8", newline="") as handle:
            return list(csv.reader(handle))

    def test_a_document_that_passes_gives_only_a_header_and_exit_0(self):
        self.parts()
        code, out, err = run(self.document)
        self.assertEqual((0, ""), (code, err))
        self.assertEqual(b'"finding","row_id","table","line","unit_id","detail"\n', read(self.document + ".check.csv"))
        self.assertEqual(
            "document:   %s (status: draft)\n"
            "area:       Sales (named in the document)\n"
            "required:   3 rows\n"
            "covered:    3 rows (0 only listed as not described)\n"
            "citations:  3 [kb:...] checked, 0 [answer:...] checked\n"
            "questions:  1 open, 0 answered\n"
            "quotes:     2 texts between backticks or fence lines compared with the units\n"
            "findings:   0  -> %s\n"
            "warnings:   0\n" % (self.document, self.document + ".check.csv"), out)
        self.assertEqual(["e::pres::Sales"], self.opened, "the area's database is opened by the area's identifier")
        self.assertEqual(["as-is.md", "as-is.md.check.csv", "as-is.parts"], sorted(os.listdir(self.folder)))

    def test_findings_are_written_counted_and_grouped_by_unit_and_the_exit_code_is_3(self):
        self.parts({"001-table-01-t.md": "\n## Table T\n\nA is `sum` [kb:%s]. C [kb:%s].\n" % (A, C),
                    "002-dbtable-01-c.md": "\n## Database table C\n\nNobody [kb:e::phys::S.NOPE].\n",
                    "980-observations.md": "\n## Observations\n\nA again [kb:%s].\n" % A})
        before = read(self.document)
        code, out, err = run(self.document)
        self.assertEqual((3, ""), (code, err))
        self.assertEqual(before, read(self.document), "the document is never changed")
        self.assertEqual(["finding", "row_id", "table", "line", "unit_id", "detail"], self.rows()[0])
        self.assertEqual([["citation_from_other_unit", C, "database_things", "12", "table-01-t"],
                          ["unknown_citation", "e::phys::S.NOPE", "", "16", "dbtable-01-c"],
                          ["quote_not_in_unit", "", "", "12", "table-01-t"],
                          ["not_covered", B, "logical_things", "", "table-01-t"]], [row[:5] for row in self.rows()[1:]])
        self.assertIn("findings:   3 {unknown_citation=1, quote_not_in_unit=1, not_covered=1}  -> ", out)
        self.assertIn("warnings:   1 {citation_from_other_unit=1}  (listed in the same file; they do not fail the check)\n", out)
        self.assertIn("by unit:\n"
                      "  table-01-t                               3 {citation_from_other_unit=1, quote_not_in_unit=1, not_covered=1}\n"
                      "  dbtable-01-c                             1 {unknown_citation=1}\n"
                      "each part against its unit:\n"
                      "  table-01-t\n"
                      "    line 12    citation_from_other_unit  [kb:%s]\n"
                      "    line 12    quote_not_in_unit         sum\n"
                      "  dbtable-01-c\n"
                      "    line 16    unknown_citation          [kb:e::phys::S.NOPE]\n" % C, out)
        self.assertIn("note:       parts that are named after no unit of this subject area and were not compared with a unit: "
                      "observations.", out)
        self.assertEqual("logical_things", [row for row in self.rows() if row[0] == "not_covered"][0][2])

    def test_the_subject_area_is_the_one_the_document_names_and_its_place_must_not_contradict_it(self):
        self.parts()
        self.assertIn("area:       Sales (named in the document)\n", run(self.document)[1])
        # No row in the document: the place says it.
        self.parts({"000-summary.md": "Status: draft, not reviewed\n\n# Sales\n"})
        self.assertIn("area:       Sales (from the document's place, sales)\n", run(self.document)[1])
        old_layout = os.path.join(self.work, "as-is", "e", "hr.md")
        shutil.copy(self.document, old_layout) if os.path.isdir(os.path.dirname(old_layout)) else write(old_layout, read(self.document))
        self.assertIn("area:       HR (from the document's place, hr)\n", run(old_layout)[1])
        self.assertEqual("e::pres::HR", self.opened[-1])
        # The two disagree: nothing is checked.
        self.parts({"000-summary.md": HEAD.replace("| Sales |", "| HR |")})
        os.remove(self.document + ".check.csv")
        code, out, err = run(self.document)
        self.assertEqual((2, ""), (code, out))
        self.assertIn('the document says its subject area is "HR" and its place (sales) is that of "Sales"', err)
        self.assertFalse(os.path.exists(self.document + ".check.csv"), "nothing written")
        code, out, err = run(self.document, "--area", "HR")
        self.assertEqual(0 if not err else 2, code)
        self.assertIn("area:       HR (given with --area)\n", out)
        self.assertIn("area:       Sales (old) (given with --area)\n", run(self.document, "--area", "e::pres::Sales (old)")[1])
        # A name the Knowledge Base does not have, and a place that names nothing.
        self.parts({"000-summary.md": HEAD.replace("| Sales |", "| Sails |")})
        self.assertIn('has no subject area of that name', run(self.document)[2])
        nowhere = os.path.join(self.work, "notes", "report.md")
        write(nowhere, "Status: draft, not reviewed\n")
        code, out, err = run(nowhere)
        self.assertEqual(2, code)
        self.assertIn("cannot tell which subject area", err)
        self.assertIn('--area "<name>"', err)
        self.assertIn('no subject area is named "Nope"', run(self.document, "--area", "Nope")[2])

    def test_a_document_that_is_not_its_parts_or_has_none_is_checked_without_naming_units(self):
        self.parts({"001-table-01-t.md": "\n## Table T\n\nA is `sum` [kb:%s]. B [kb:%s] and [kb:e::phys::S.NOPE].\n" % (A, B)})
        write(self.document, read(self.document).replace(b"# Sales\n", b"# Sales, edited by hand\n"))
        code, out, err = run(self.document)
        self.assertEqual(3, code)
        self.assertEqual([["unknown_citation", "e::phys::S.NOPE", "", "12", ""]], [row[:5] for row in self.rows()[1:]])
        self.assertIn("quotes:     not compared with the units\n", out)
        self.assertIn("by unit:\n  (no unit)                                1 {unknown_citation=1}\n", out)
        self.assertIn("note:       the document is not its parts joined, so findings at a line name no unit", out)
        shutil.rmtree(os.path.join(self.folder, "as-is.parts"))
        self.assertIn("note:       the document has no parts folder, so no part was compared with its unit.\n", run(self.document)[1])

    def test_an_answer_is_looked_for_in_the_document_and_the_parts_still_name_the_units(self):
        self.parts({"001-table-01-t.md": "\n## Table T\n\nA is `sum` [kb:%s], in euros [answer:Q1] or not [answer:Q7]. B [kb:%s].\n" % (A, B)})
        text, _ = kb_assemble.record_answer(read(self.document).decode("utf-8"), "1", "Euro.", "2026-12-11")
        write(self.document, text)
        write(os.path.join(self.folder, "as-is.answers.md"), "## Q7\nAnswer: only in a file of the old kind\n")
        code, out, err = run(self.document)
        self.assertEqual((3, ""), (code, err))
        self.assertEqual([["unknown_answer", "", "", "12", "table-01-t"], ["quote_not_in_unit", "", "", "12", "table-01-t"]],
                         [row[:5] for row in self.rows()[1:]])
        self.assertIn("section has no answer for Q7", self.rows()[1][5])
        self.assertIn("citations:  3 [kb:...] checked, 2 [answer:...] checked\nquestions:  0 open, 1 answered\n", out)
        self.assertIn("as-is.answers.md is not read", out)

    def test_the_rows_to_cover_can_be_given_and_the_review_log_is_looked_for(self):
        self.parts({"000-summary.md": HEAD.replace("Status: draft, not reviewed", "Status: reviewed 2026-12-11")})
        self.assertEqual(["reviewed_without_review_log"], [row[0] for row in (run(self.document), self.rows())[1][1:]])
        write(self.document + ".review.csv", '"finding"\n')
        code, out, err = run(self.document)
        self.assertEqual((0, ""), (code, err))
        self.assertIn("(status: reviewed)", out)
        required = os.path.join(self.work, "confirmed.csv")
        write(required, '"table","row_id"\n"database_things","%s"\n"logical_things","%s"\n' % (D, A))
        code, out, err = run(self.document, "--required", required)
        self.assertEqual(3, code)
        self.assertIn("required:   2 rows\ncovered:    1 rows", out)
        self.assertEqual([["not_covered", D, "database_things", "", ""], ["reviewed_with_findings", "", "", "1", "summary"]],
                         [row[:5] for row in self.rows()[1:]])
        write(required, '"row_id"\n"x"\n')
        self.assertIn("needs the columns row_id and table", run(self.document, "--required", required)[2])
        self.assertIn("was not found", run(self.document, "--required", os.path.join(self.work, "none.csv"))[2])

    def unit_parts(self, changes=None):
        """The parts folder only: the document is not assembled."""
        self.parts(changes)
        os.remove(self.document)

    def test_one_unit_is_checked_from_its_part_files_without_the_document_and_nothing_is_written(self):
        self.unit_parts({"002-dbtable-01-c.md": ""})        # another unit is not written yet, and no questions either
        os.remove(os.path.join(self.folder, "as-is.parts", "990-open-questions.md"))
        os.remove(os.path.join(self.folder, "as-is.parts", "000-summary.md"))
        code, out, err = run(self.document, "--unit", "table-01-t")
        self.assertEqual((0, ""), (code, err))
        self.assertEqual(
            "unit:       table-01-t of Sales (from the document's place, sales)\n"
            "parts:      001-table-01-t.md\n"
            "required:   2 rows; covered: 2 (0 only listed as not described)\n"
            "citations:  2 [kb:...] checked, 0 [answer:...] checked\n"
            "quotes:     1 texts between backticks or fence lines compared with the units\n"
            "findings:   0\n"
            "warnings:   0\n"
            "note:       only this unit's part was checked; as-is.md.check.csv was not written.\n", out)
        self.assertEqual(["as-is.parts"], os.listdir(self.folder), "no document and no check file is written")

    def test_one_unit_with_findings_prints_them_with_file_and_line_and_leaves_the_check_file_alone(self):
        self.parts()
        self.assertEqual(0, run(self.document)[0])
        write(self.document + ".check.csv", "the whole-document check wrote this\n")
        # The parts are newer than the document: the part files are what is read.
        write(os.path.join(self.folder, "as-is.parts", "001-table-01-t.md"),
              "\n\n## Table T\n\nA is `sum` [kb:%s], like C [kb:%s], D [kb:%s], nobody [kb:e::phys::S.NOPE] and [answer:Q7].\n" % (A, C, D))
        document = read(self.document)
        code, out, err = run(self.document, "--unit", "table-01-t")
        self.assertEqual((3, ""), (code, err))
        self.assertIn("required:   2 rows; covered: 1 (0 only listed as not described)\n", out)
        self.assertIn("findings:   5 {unknown_citation=2, unknown_answer=1, quote_not_in_unit=1, not_covered=1}\n", out)
        self.assertIn("warnings:   1 {citation_from_other_unit=1}\n", out)
        self.assertIn("  citation_from_other_unit     001-table-01-t.md line 5: [kb:%s] Warning: this part cites" % C, out)
        self.assertIn("  unknown_citation             001-table-01-t.md line 5: [kb:%s] The citation names a row that is in" % D, out)
        self.assertIn("  unknown_citation             001-table-01-t.md line 5: [kb:e::phys::S.NOPE] ", out)
        self.assertIn("  unknown_answer               001-table-01-t.md line 5: '[answer:Q7]' is cited", out)
        self.assertIn("  quote_not_in_unit            001-table-01-t.md line 5: The text between backticks", out)
        self.assertIn("  not_covered                  no line: [kb:%s] " % B, out)
        self.assertEqual(b"the whole-document check wrote this\n", read(self.document + ".check.csv"))
        self.assertEqual(document, read(self.document), "the document is not written")
        self.assertNotIn("bad_status", out)
        self.assertNotIn("malformed_question", out)
        self.assertEqual(0, run(self.document, "--unit", "dbtable-01-c")[0], "the other unit's part is sound")

    def test_one_unit_a_warning_alone_passes_and_a_row_listed_as_not_described_is_covered(self):
        self.unit_parts({"001-table-01-t.md": "\n## Table T\n\nA is a sum [kb:%s], like C [kb:%s].\n" % (A, C),
                         "992-not-described.md": "\n## Not described\n\n- [kb:%s] - a key\n" % B})
        code, out, err = run(self.document, "--unit", "table-01-t")
        self.assertEqual((0, ""), (code, err))
        self.assertIn("required:   2 rows; covered: 2 (1 only listed as not described)\n", out)
        self.assertIn("findings:   0\nwarnings:   1 {citation_from_other_unit=1}\n", out)

    def test_one_unit_written_in_several_part_files_and_an_answer_of_the_document(self):
        self.parts({"001-table-01-t.md": "", "001-table-01-t-p1.md": "\n## Table T\n\nA is `SUM(\"x\")` [kb:%s] [answer:Q1].\n" % A,
                    "001-table-01-t-p2.md": "\n## Table T, continued\n\nB [kb:%s] is `nowhere`.\n" % B})
        text, _ = kb_assemble.record_answer(read(self.document).decode("utf-8"), "1", "Euro.", "2026-12-11")
        write(self.document, text)
        code, out, err = run(self.document, "--unit", "table-01-t")
        self.assertEqual((3, ""), (code, err))
        self.assertIn("parts:      001-table-01-t-p1.md, 001-table-01-t-p2.md\n", out)
        self.assertIn("required:   2 rows; covered: 2 ", out)
        self.assertIn("citations:  2 [kb:...] checked, 1 [answer:...] checked\n", out)
        self.assertIn("findings:   1 {quote_not_in_unit=1}\n", out, "the answer is under 'Answered questions' of the document")
        self.assertIn("  quote_not_in_unit            001-table-01-t-p2.md line 4: ", out)

    def test_one_unit_that_does_not_exist_or_has_no_part_file_yet_is_exit_2(self):
        self.unit_parts({"002-dbtable-01-c.md": ""})
        for unit, said in [("table-99-nope", 'the subject area "Sales" has no unit table-99-nope'),
                           ("dbtable-01-c", "the unit dbtable-01-c has no part file yet")]:
            code, out, err = run(self.document, "--unit", unit)
            self.assertEqual((2, ""), (code, out), unit)
            self.assertIn(said, err)
        os.remove(os.path.join(self.folder, "as-is.parts", "002-dbtable-01-c.md"))
        self.assertIn("has no part file yet", run(self.document, "--unit", "dbtable-01-c")[2])
        shutil.rmtree(os.path.join(self.folder, "as-is.parts"))
        code, out, err = run(self.document, "--unit", "table-01-t")
        self.assertEqual(2, code)
        self.assertIn("there is no parts folder", err)
        self.assertIn("cannot be given together", run(self.document, "--unit", "table-01-t", "--required", "x.csv")[2])
        self.assertEqual([], os.listdir(self.folder))

    def test_findings_of_the_document_are_counted_on_a_line_of_their_own(self):
        closed = "\n## Closed findings\n"
        self.parts({"985-findings.md": "\n## Findings\n\n" + FINDING + "Closing:\n\n" + FINDING.replace("F1", "F2")
                    + "Closing:\n", "986-closed-findings.md": closed})
        text, _ = kb_assemble.record_answer(read(self.document).decode("utf-8"), "2", "Not a fault.", "2026-12-11", kb_assemble.FINDINGS)
        write(self.document, text)
        code, out, err = run(self.document)
        self.assertEqual((0, ""), (code, err), "open findings do not fail the check")
        self.assertIn("citations:  7 [kb:...] checked, 0 [answer:...] checked, 0 [finding:...] checked\n"
                      "questions:  1 open, 0 answered\n"
                      "raised:     1 findings open, 1 closed (the document's own findings, F<n>; an open one does not fail "
                      "the check)\n"
                      "quotes:     2 texts between backticks or fence lines compared with the units\n"
                      "findings:   0  -> ", out)
        self.assertIn("named after no unit of this subject area and were not compared with a unit: findings.", out,
                      "the part of the findings is no unit; the carried closed findings are not named")
        self.assertEqual([["finding", "row_id", "table", "line", "unit_id", "detail"]], self.rows())
        # A wrong form fails, at its line, in the part it stands in; a quote in a finding is not compared.
        self.parts({"985-findings.md": "\n## Findings\n\n" + FINDING.replace("Kind: possible misspelling\n", "Kind: `mine`\n")
                    + "Closing:\n\n### F3. No lines.\nClosing:\n", "986-closed-findings.md": closed})
        code, out, err = run(self.document)
        self.assertEqual(3, code)
        self.assertEqual([["malformed_finding", "", "", "28", "findings"]], [row[:5] for row in self.rows()[1:]])
        self.assertIn("findings:   1 {malformed_finding=1}  -> ", out)
        self.assertIn("raised:     2 findings open, 0 closed ", out)
        # --unit does not look at the findings.
        code, out, err = run(self.document, "--unit", "table-01-t")
        self.assertEqual((0, ""), (code, err))
        self.assertNotIn("raised:", out)
        self.assertNotIn("malformed_finding", out)
        self.assertEqual(2, run(self.document, "--unit", "findings")[0], "the findings are no unit")
        # And a document without the sections prints what it printed before.
        self.parts()
        code, out, err = run(self.document)
        self.assertNotIn("raised:", out)
        self.assertIn("citations:  3 [kb:...] checked, 0 [answer:...] checked\nquestions:  1 open, 0 answered\nquotes: ", out)

    def test_wrong_usage_is_exit_2_and_one_line(self):
        self.parts()
        for argv, said in [([], "no document given"), ([os.path.join(self.work, "none.md")], "was not found"),
                           ([self.document, self.document], "more than one document"), ([self.document, "--slice"], "unknown option '--slice'")]:
            code, out, err = run(*argv)
            self.assertEqual((2, ""), (code, out), argv)
            self.assertIn(said, err)
            self.assertEqual(1, len(err.strip().split("\n")))
        code, out, err = run("--help")
        self.assertEqual((0, ""), (code, err))
        self.assertIn("usage: python tools/kb.py check-doc <document.md>", out)

    def test_the_table_of_an_identifier_two_tables_have_is_the_first_the_manifest_lists(self):
        db = kb_areas.open_area(None, "x")
        try:
            known = kb_doccheck.known_rows(db)
        finally:
            db.close()
        self.assertEqual("dimension_things", known[A])
        self.assertEqual("logical_things", known[B])



class ProgressGapsTest(unittest.TestCase):
    def test_a_unit_with_no_line_in_the_progress_file_is_a_finding(self):
        import tempfile, shutil
        work = tempfile.mkdtemp(prefix="kb-progress-")
        self.addCleanup(shutil.rmtree, work, True)
        document = os.path.join(work, "as-is.md")
        with open(os.path.join(work, "as-is.progress.csv"), "w", encoding="utf-8") as handle:
            handle.write("unit_id,status,last_question,note\n_run,start,0,\noverview,written,0,\n"
                         "table-01-p1,written,0,\ntable-01-p2,written,0,\ngaps,skipped,0,\n")
        result = kb_doccheck.Result(None)
        kb_doccheck.progress_gaps(document, ["overview", "table-01", "gaps", "reports"], result)
        self.assertEqual([["unit_without_progress", "reports"]], [[row[0], row[4]] for row in result.findings])
        os.remove(os.path.join(work, "as-is.progress.csv"))
        result = kb_doccheck.Result(None)
        kb_doccheck.progress_gaps(document, ["reports"], result)
        self.assertEqual([], result.findings)


if __name__ == "__main__":
    unittest.main()
