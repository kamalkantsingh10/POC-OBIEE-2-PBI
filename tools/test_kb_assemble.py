"""Tests of assemble-doc. Run: python -m unittest discover -s tools -p "test_kb_assemble.py"

The first classes need nothing but Python: small parts are written into a temporary folder and the
bytes expected are spelled out (the cases of the jar's AssembleDocTest, and those of answers kept in the
document: the commands answer and fold-answers). (Until Story 7.11 a last class compared assemble-doc with
the jar's, byte for byte; it passed, and was deleted with the jar's command.)
"""
import contextlib
import io
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import kb_assemble  # noqa: E402
import kb_store  # noqa: E402


OPEN = ("\n## Open questions\n\n### Q1. What is the rate?\nWhy it matters: it changes the number.\n"
        "How to get the answer: read the rate table.\nAnswer:\n\n### Q2. Which currency?\nWhy it matters: it is not recorded.\n"
        "How to get the answer: read the ledger.\nAnswer:\n")


def run(*argv):
    """The command as tools/kb.py runs it: (exit code, what it printed, what it printed as errors)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = kb_assemble.command_assemble_doc(list(argv))
        except kb_store.Stop as stop:
            print("error: %s" % stop, file=sys.stderr)
            code = 2
    return code, out.getvalue(), err.getvalue()


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(content if isinstance(content, bytes) else content.encode("utf-8"))


def read(path):
    with open(path, "rb") as handle:
        return handle.read()


class Case(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="kbassemble-")
        self.addCleanup(shutil.rmtree, self.work, True)
        self.document = os.path.join(self.work, "as-is", "e", "sales.md")
        self.parts = os.path.join(self.work, "as-is", "e", "sales.parts")
        self.answers = os.path.join(self.work, "as-is", "e", "sales.answers.md")
        self.part("000-summary.md", "Status: draft, not reviewed\n\n# Sales\n")
        self.part("001-overview.md", "\n## What report authors see\n\nOne table.\n")
        self.part("990-open-questions.md", OPEN)

    def part(self, name, text):
        write(os.path.join(self.parts, name), text)

    def run_it(self):
        return run(self.document)

    def text(self):
        return read(self.document).decode("utf-8")


class JoinTest(Case):
    def test_parts_are_joined_in_file_name_order_with_one_empty_line_between(self):
        self.part("010-joins.md", "## How the tables relate\r\n\r\nTwo joins.\r\n\r\n\r\n")
        self.part("002-table.md", "\n\n## Fact\n\n```\n  kept  \n```")
        self.part("003-stale.md", "\n  \n")
        self.part("notes.txt", "not a part")
        code, out, err = self.run_it()
        self.assertEqual((0, ""), (code, err))
        expected = ("Status: draft, not reviewed\n\n# Sales\n\n## What report authors see\n\nOne table.\n\n## Fact\n\n```\n  kept  \n```\n\n"
                    "## How the tables relate\n\nTwo joins.\n" + OPEN)
        # File-name order; line feeds; empty lines at the ends of a part dropped; one empty line between parts;
        # an empty part adds nothing; a last line with no line end gets one; spaces inside a line kept.
        self.assertEqual(expected.encode("utf-8"), read(self.document))
        self.assertEqual(
            "  000-summary.md                               lines 1-3\n"
            "  001-overview.md                              lines 5-7\n"
            "  002-table.md                                 lines 9-13\n"
            "  010-joins.md                                 lines 15-17\n"
            "  990-open-questions.md                        lines 19-29\n"
            "parts:      6 (1 empty, adding nothing)\n"
            "lines:      29\n"
            "written:    %s\n" % self.document, out)
        first = read(self.document)
        self.assertEqual(0, self.run_it()[0], "a second run")
        self.assertEqual(first, read(self.document), "the same parts give the same bytes")

    def test_the_bytes_do_not_depend_on_the_platform_or_on_how_a_part_ends_its_lines(self):
        shutil.rmtree(self.parts)
        self.part("000-a.md", b"\xef\xbb\xbfTitle \xe2\x82\xac\r\n\r\nold Mac line\rnext\r\n\r\n")
        self.part("001-b.md", b"\n\t\n\xc2\xa0\nB\xc3\xa9ta\n \n")
        self.part("002-c.md", b"")
        self.part("003-d.md", b"last, no line end")
        code, out, err = self.run_it()
        self.assertEqual((0, ""), (code, err))
        # No byte-order mark, no carriage return; a line of white space only at a part's end is dropped.
        self.assertEqual(b"Title \xe2\x82\xac\n\nold Mac line\nnext\n\nB\xc3\xa9ta\n\nlast, no line end\n", read(self.document))
        self.assertIn("parts:      4 (1 empty, adding nothing)\nlines:      8\n", out)

    def test_bytes_that_are_not_utf_8_become_as_many_marks_as_the_jar_makes(self):
        # Java and Python agree except on a surrogate written as three bytes: Java makes one mark of it.
        for data, text in [(b"ok \xe2\x82\xac", "ok \u20ac"), (b"a\xed\xa0\x80b", "a\ufffdb"), (b"\xff\xfe", "\ufffd\ufffd"),
                           (b"x\xe2\x82", "x\ufffd"), (b"\xf0\x9f\x98 y", "\ufffd y"), (b"\xc3(", "\ufffd("),
                           (b"\xe0\x80\x80", "\ufffd\ufffd\ufffd"), (b"\xf4\x90\x80\x80", "\ufffd\ufffd\ufffd\ufffd"),
                           (b"\xc0\xaf", "\ufffd\ufffd")]:
            self.assertEqual(text, kb_assemble.decode(data), data)

    def test_names_sort_by_code_point_so_numbered_parts_stay_in_order(self):
        joined = kb_assemble.join(["000-summary.md", "002-table-01-fact.md"], ["a\nb\n", "c\n"])
        self.assertEqual("a\nb\n\nc\n", joined.text)
        # Each line's unit is its part's name without the number; the empty line before a part goes with it.
        self.assertEqual(["summary", "summary", "table-01-fact", "table-01-fact"], joined.unit_of_line)
        self.assertEqual([("000-summary.md", 1, 2), ("002-table-01-fact.md", 4, 4)], joined.parts)
        self.assertEqual(4, joined.lines)
        self.assertEqual("open-questions", kb_assemble.unit_of("990-open-questions.md"))
        self.assertEqual("notes", kb_assemble.unit_of("notes.md"))
        self.assertEqual("12", kb_assemble.unit_of("12.md"))
        shutil.rmtree(self.parts)
        for name in ["B.md", "a.md", "10-x.md", "9-x.md", "\u00e9.md", "Z.md"]:
            self.part(name, name + "\n")
        self.assertEqual(0, self.run_it()[0])
        self.assertEqual("10-x.md\n\n9-x.md\n\nB.md\n\nZ.md\n\na.md\n\n\u00e9.md\n", self.text())


ANSWERED_PART = ("\n## Answered questions\n\nQuestions that have been answered.\n")
TODAY = "2026-12-11"


def command(function, *argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = function(list(argv))
        except kb_store.Stop as stop:
            print("error: %s" % stop, file=sys.stderr)
            code = 2
    return code, out.getvalue(), err.getvalue()


class AnswersTest(Case):
    """Story 6.4: an answer is kept in the document itself, under 'Answered questions'."""

    def setUp(self):
        Case.setUp(self)
        self.part("991-answered-questions.md", ANSWERED_PART)
        self.part("992-not-described.md", "\n## Not described\n\nNothing.\n")
        self.assertEqual(0, self.run_it()[0], "first assembly")

    def answer(self, *argv):
        return command(kb_assemble.command_answer, self.document, *argv)

    def test_an_answer_moves_the_question_under_its_number_with_the_answer_and_the_date(self):
        before = self.text()
        code, out, err = self.answer("Q2", "Euro, since 2019.", "--date", TODAY)
        self.assertEqual((0, ""), (code, err))
        self.assertIn("recorded:   Q2, answered 2026-12-11, in %s\n" % self.document, out)
        self.assertEqual(
            "Status: draft, not reviewed\n\n# Sales\n\n## What report authors see\n\nOne table.\n\n## Open questions\n\n"
            "### Q1. What is the rate?\nWhy it matters: it changes the number.\nHow to get the answer: read the rate table.\nAnswer:\n\n"
            "## Answered questions\n\nQuestions that have been answered.\n\n"
            "### Q2. Which currency?\nWhy it matters: it is not recorded.\nHow to get the answer: read the ledger.\n"
            "Answered: 2026-12-11\nAnswer: Euro, since 2019.\n\n"
            "## Not described\n\nNothing.\n", self.text())
        self.assertNotEqual(before, self.text())
        # A second answer goes to the end of the section, and the first entry keeps its bytes.
        first = self.text()
        self.assertEqual(0, self.answer("q1", "0.76 on\nmost days", "--date", "2026-12-12")[0])
        entry = "### Q2. Which currency?\nWhy it matters: it is not recorded.\nHow to get the answer: read the ledger.\nAnswered: 2026-12-11\nAnswer: Euro, since 2019.\n"
        self.assertIn(entry + "\n### Q1. What is the rate?\nWhy it matters: it changes the number.\nHow to get the answer: read the rate "
                      "table.\nAnswered: 2026-12-12\nAnswer: 0.76 on\nmost days\n\n## Not described\n", self.text())
        self.assertIn("## Open questions\n\n## Answered questions\n", self.text(), "no question is left open")
        self.assertEqual(first.count(entry), self.text().count(entry))
        self.assertEqual({"2": "Euro, since 2019.", "1": "0.76 on most days"}, kb_assemble.answered_questions(self.text()))

    def test_the_date_is_today_unless_given(self):
        self.assertEqual(0, self.answer("Q1", "0.76")[0])
        import datetime
        self.assertIn("Answered: %s\nAnswer: 0.76\n" % datetime.date.today().isoformat(), self.text())

    def test_what_is_refused_changes_nothing(self):
        self.assertEqual(0, self.answer("Q2", "Euro.", "--date", TODAY)[0])
        before = read(self.document)
        for argv, said in [(["Q2", "Dollar."], "Q2 is already under 'Answered questions'"), (["Q9", "x"], "no open question Q9"),
                           (["Q1", "  "], "the answer is empty"), (["Q1", "one\n## two"], "would be read as a heading"),
                           (["Q1", "x", "--date", "11.12.2026"], "yyyy-mm-dd"), (["Q1", "x", "--date", "2026-13-45"], "yyyy-mm-dd"),
                           (["rate", "x"], "say which question"), (["Q1"], "no answer given"), ([], "say which question")]:
            code, out, err = self.answer(*argv)
            self.assertEqual((2, ""), (code, out), argv)
            self.assertIn(said, err, argv)
            self.assertEqual(before, read(self.document), argv)
        self.assertEqual(2, command(kb_assemble.command_answer, os.path.join(self.work, "none.md"), "Q1", "x")[0])
        code, out, err = command(kb_assemble.command_answer, "--help")
        self.assertEqual((0, ""), (code, err))
        self.assertIn('usage: python tools/kb.py answer <document.md> Q<n> "<the answer>"', out)

    def test_a_regenerated_document_keeps_the_answered_section_and_does_not_ask_again(self):
        self.assertEqual(0, self.answer("Q2", "Euro, since 2019.", "--date", TODAY)[0])
        answered = self.text()
        section = answered[answered.index("## Answered questions"):answered.index("## Not described")]
        self.assertEqual(0, self.run_it()[0], "the same parts again")
        self.assertEqual(answered, self.text(), "the document is what the parts and its own answers give")

        # The skill writes everything again: Q2 is asked again, a Q3 is new, and its answered part says something else.
        self.part("001-overview.md", "\n## What report authors see\n\nTwo tables.\n")
        self.part("990-open-questions.md", OPEN + "\n### Q3. A new one?\nWhy it matters: yes.\nHow to get the answer: ask.\n")
        self.part("991-answered-questions.md", "\n## Answered questions\n\nNone yet.\n\n### Q2. Which currency?\nAnswer: something else\n")
        code, out, err = self.run_it()
        self.assertEqual((0, ""), (code, err))
        text = self.text()
        self.assertIn("Two tables.", text)
        self.assertEqual(section, text[text.index("## Answered questions"):text.index("## Not described")],
                         "the section is carried over unchanged, byte for byte")
        open_section = text[text.index("## Open questions"):text.index("## Answered questions")]
        self.assertIn("### Q1. ", open_section)
        self.assertIn("### Q3. ", open_section)
        self.assertNotIn("### Q2. ", open_section, "an answered question is not asked again")
        self.assertEqual(1, text.count("### Q2. "))
        self.assertIn("answered:   1 question(s) carried over from the document as they were, lines 20-28 (Q2)\n", out)
        self.assertIn("            not asked again under 'Open questions': Q2\n", out)
        self.assertIn("            in the place of: 991-answered-questions.md\n", out)
        self.assertIn("  992-not-described.md                         lines 30-32\n", out)
        self.assertIn("lines:      32\n", out)
        first = read(self.document)
        self.assertEqual(0, self.run_it()[0])
        self.assertEqual(first, read(self.document), "and again gives the same bytes")

        # Also when the parts have no such section, or no part at all after the questions.
        os.remove(os.path.join(self.parts, "991-answered-questions.md"))
        self.assertEqual(0, self.run_it()[0])
        text = self.text()
        self.assertEqual(section, text[text.index("## Answered questions"):text.index("## Not described")])
        os.remove(os.path.join(self.parts, "992-not-described.md"))
        self.assertEqual(0, self.run_it()[0])
        self.assertTrue(self.text().endswith("\n\n" + section.rstrip("\n") + "\n"), "at the end: one line feed")

    def test_each_line_knows_its_part_after_the_answers_are_carried_over(self):
        self.assertEqual(0, self.answer("Q1", "0.76", "--date", TODAY)[0])
        names = sorted(os.listdir(self.parts))
        texts = [read(os.path.join(self.parts, name)).decode("utf-8") for name in names]
        joined = kb_assemble.assemble(names, texts, self.text())
        self.assertEqual(self.text(), joined.text, "the document is its parts joined, with its own answers")
        lines = self.text().split("\n")
        self.assertEqual(len(lines) - 1, len(joined.unit_of_line))
        self.assertEqual("open-questions", joined.unit_of_line[lines.index("### Q2. Which currency?")])
        self.assertEqual("answered-questions", joined.unit_of_line[lines.index("### Q1. What is the rate?")])
        self.assertEqual("not-described", joined.unit_of_line[lines.index("## Not described")])
        self.assertEqual(["1"], joined.carried)
        self.assertEqual(["1"], joined.dropped)
        plain = kb_assemble.assemble(names, texts, None)
        self.assertEqual(kb_assemble.join(names, texts).text, plain.text, "no document: the parts joined, as the jar does")

    def test_an_answer_typed_into_the_document_stops_the_overwrite_until_it_is_recorded(self):
        typed = self.text().replace("read the ledger.\nAnswer:\n", "read the ledger.\nAnswer: Euro,\n  since 2019.\n")
        self.assertNotEqual(typed, self.text(), "premise: the user typed an answer to Q2")
        write(self.document, typed)
        self.part("001-overview.md", "\n## What report authors see\n\nTwo tables.\n")
        code, out, err = self.run_it()
        self.assertEqual((3, ""), (code, err), "not written")
        self.assertEqual(
            "not written: %s holds 1 answer(s) typed under 'Open questions' that are not recorded yet.\n"
            "questions:  Q2\n"
            "  Q2: Euro, since 2019.\n"
            "Record each with: python tools/kb.py answer %s Q<n>   (with no answer text, the typed answer is recorded), "
            "then run this again.\n" % (self.document, self.document), out)
        self.assertEqual(typed, self.text(), "the document is untouched")
        code, out, err = self.answer("Q2", "Dollar.")
        self.assertEqual(2, code, "another answer than the one typed is refused")
        self.assertIn("it is not the one given: Euro, since 2019.", err)
        self.assertEqual(0, self.answer("Q2", "--date", TODAY)[0], "with no text, the typed answer is recorded")
        self.assertIn("Answered: 2026-12-11\nAnswer: Euro,\n  since 2019.\n", self.text())
        self.assertEqual(0, self.run_it()[0])
        self.assertIn("Two tables.", self.text())
        self.assertIn("Answered: 2026-12-11\nAnswer: Euro,\n  since 2019.\n", self.text())

    def test_which_lines_are_an_answer(self):
        typed = kb_assemble.typed_answers(
            "# T\n\n## Scope\n\n### Q7. Not a question section\nAnswer: no\n\n## OPEN QUESTIONS\r\n\r\n### Q1. One?\r\nAnswer:   a\tb \r\n c\r\n"
            "### Q2. Empty?\nAnswer:\n\n### Q3 no full stop\nAnswer: skipped\n### Q4. Twice?\nAnswer: x\n\n## Answered questions\n"
            "### Q5. Answered?\nAnswer: y\n### Q\u0665. Not a digit of ours\nAnswer: z\n")
        self.assertEqual({"1": "a b c", "4": "x"}, typed, "only what is typed under 'Open questions'")
        self.assertEqual({"5": "y"}, kb_assemble.answered_questions("## Open questions\n### Q1. A?\nAnswer: b\n## answered questions\n"
                                                                    "### Q5. B?\nAnswered: 2026-12-11\nAnswer: y\n### Q6. C?\nAnswer:\n"))
        recorded = kb_assemble.recorded_answers("## Q1\nAnswer: a\n  b\n## Q1: again\nAnswered by: me\nAnswer: c\n## Q10x\nAnswer: no\n"
                                                "## Q2\nNo answer line\n# Q3\nAnswer: not a second-level heading\n## Q4 \nAnswer:\n")
        self.assertEqual({"1": ["a b", "c"], "4": [""]}, recorded)


class FoldTest(Case):
    """The one-off move of an answers file of the old kind into its document."""

    def fold(self, *argv):
        return command(kb_assemble.command_fold_answers, self.document, *argv)

    def test_every_answer_of_the_file_goes_under_answered_questions_and_the_file_is_deleted(self):
        self.part("991-answered-questions.md", "\n## Answered questions\n\n### Q5. Already here?\nWhy it matters: it does.\n"
                  "How to get the answer: ask.\nAnswer: Yes.\n")
        self.assertEqual(0, self.run_it()[0])
        write(self.answers, "# Answers\n\n## Q5\nQuestion: Already here?\nAnswered by: finance, 2026-11-24\nAnswer: Yes.\n\n"
              "## Q2\nQuestion: Which currency?\nRaised in: overview\nAnswered by: the user, in the chat, 2026-11-23\nAnswer: Dollar.\n\n"
              "## Q8\nQuestion: Only in the file?\nRaised in: joins\nAnswered by: 2026-11-25\nAnswer: Two\nlines.\n\n"
              "## Q2\nAnswered by: the user, 2026-11-26\nAnswer: Euro.\n")
        code, out, err = self.run_it()
        self.assertEqual(2, code, "assemble-doc does not write while the answers file is there")
        self.assertIn("fold-answers", err)
        code, out, err = self.fold()
        self.assertEqual((0, ""), (code, err))
        self.assertFalse(os.path.exists(self.answers), "the answers file is gone")
        self.assertEqual(
            "Status: draft, not reviewed\n\n# Sales\n\n## What report authors see\n\nOne table.\n\n## Open questions\n\n"
            "### Q1. What is the rate?\nWhy it matters: it changes the number.\nHow to get the answer: read the rate table.\nAnswer:\n\n"
            "## Answered questions\n\n"
            "### Q5. Already here?\nWhy it matters: it does.\nHow to get the answer: ask.\nAnswered: 2026-11-24 (finance)\nAnswer: Yes.\n\n"
            "### Q2. Which currency?\nWhy it matters: it is not recorded.\nHow to get the answer: read the ledger.\n"
            "Earlier answer, replaced by the one below: Dollar.\nAnswered: 2026-11-26 (the user)\nAnswer: Euro.\n\n"
            "### Q8. Only in the file?\nRaised in: joins\nAnswered: 2026-11-25\nAnswer: Two\nlines.\n", self.text())
        self.assertIn("  Q5: was under 'Answered questions'; the date was added.\n", out)
        self.assertIn("  Q2: moved from 'Open questions' to 'Answered questions'.\n", out)
        self.assertIn("  Q8: was only in the answers file; added under 'Answered questions'.\n", out)
        self.assertIn("folded:     3 answer(s) into %s\ndeleted:    %s\n" % (self.document, self.answers), out)
        folded = read(self.document)
        self.assertEqual(0, self.run_it()[0], "and the document can be regenerated")
        self.assertEqual(folded, read(self.document), "to the same bytes")
        self.assertEqual(2, self.fold()[0], "nothing left to fold")

    def test_a_disagreement_or_a_missing_date_stops_it_with_nothing_changed(self):
        self.part("991-answered-questions.md", "\n## Answered questions\n\n### Q5. Already here?\nAnswer: Yes.\n")
        self.assertEqual(0, self.run_it()[0])
        before = read(self.document)
        write(self.answers, "## Q5\nAnswered by: finance, 2026-11-24\nAnswer: No.\n")
        code, out, err = self.fold()
        self.assertEqual((2, ""), (code, out))
        self.assertIn("Q5 has one answer in the document and another in the answers file", err)
        write(self.answers, "## Q1\nAnswer: 0.76\n")
        code, out, err = self.fold()
        self.assertEqual(2, code)
        self.assertIn("has no date; give one with --date", err)
        self.assertEqual(before, read(self.document))
        self.assertTrue(os.path.isfile(self.answers), "the answers file is kept")
        self.assertEqual(0, self.fold("--date", "2026-12-01")[0])
        self.assertIn("Answered: 2026-12-01\nAnswer: 0.76\n", self.text())


class TraceQuestionsTest(unittest.TestCase):
    """A tab's trace-questions.md takes its answers the same way: it has no parts, only the two sections."""

    QUESTIONS = ("# Questions about the trace of monthly\n\n## Open questions\n\n"
                 "### Q1. Which page does the tab replace?\nItem: R1\nFSD anchor: p2\nWhy it matters: nothing to compare with.\n"
                 "How to get the answer: bring back the page's name.\nAnswer:\n\n"
                 "### Q2. Is Revenue net?\nItem: K1\nFSD anchor: t2.r2.c2\nWhy it matters: two readings.\n"
                 "How to get the answer: compare one order.\nSee also: K3\nAnswer:\n\n## Answered questions\n")

    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="kbassemble-trace-")
        self.addCleanup(shutil.rmtree, self.work, True)
        self.document = os.path.join(self.work, "trace-questions.md")
        self.answers = os.path.join(self.work, "trace.answers.md")
        write(self.document, self.QUESTIONS)

    def test_an_answer_is_recorded_in_the_file_of_questions_itself(self):
        code, out, err = command(kb_assemble.command_answer, self.document, "Q2", "Before discounts.", "--date", TODAY)
        self.assertEqual((0, ""), (code, err))
        self.assertEqual(
            "# Questions about the trace of monthly\n\n## Open questions\n\n"
            "### Q1. Which page does the tab replace?\nItem: R1\nFSD anchor: p2\nWhy it matters: nothing to compare with.\n"
            "How to get the answer: bring back the page's name.\nAnswer:\n\n## Answered questions\n\n"
            "### Q2. Is Revenue net?\nItem: K1\nFSD anchor: t2.r2.c2\nWhy it matters: two readings.\n"
            "How to get the answer: compare one order.\nSee also: K3\nAnswered: 2026-12-11\nAnswer: Before discounts.\n",
            read(self.document).decode("utf-8"))
        self.assertEqual(2, command(kb_assemble.command_answer, self.document, "Q2", "After.")[0], "never changed")
        self.assertEqual(["trace-questions.md"], os.listdir(self.work), "no other file is written")

    def test_the_answers_file_of_a_tab_is_folded_into_its_questions(self):
        write(self.answers, "# Answers\n\n## Q2\nQuestion: Is Revenue net?\nItem: K1\nFSD anchor: t2.r2.c2\n"
              "Answered by: the Operator, 2026-11-24\nAnswer: Before discounts.\n")
        code, out, err = command(kb_assemble.command_answer, self.document, "Q1", "Overview.")
        self.assertEqual(2, code, "not while the answers file is there")
        self.assertIn("fold-answers", err)
        code, out, err = command(kb_assemble.command_fold_answers, self.document)
        self.assertEqual((0, ""), (code, err))
        self.assertIn("deleted:    %s\n" % self.answers, out)
        self.assertEqual(["trace-questions.md"], os.listdir(self.work))
        text = read(self.document).decode("utf-8")
        self.assertTrue(text.endswith("See also: K3\nAnswered: 2026-11-24 (the Operator)\nAnswer: Before discounts.\n"))
        self.assertEqual({"2": "Before discounts."}, kb_assemble.answered_questions(text))
        self.assertEqual({}, kb_assemble.typed_answers(text))
        self.assertEqual(0, command(kb_assemble.command_answer, self.document, "Q1", "Overview.")[0])


F1 = ("### F1. Two variable names differ by one letter: a possible misspelling.\nKind: possible misspelling\nFound in: variables\n"
      "What the export shows: PREFERRED_CURRENCY is defined [kb:e::var::P]; the init block reads PREFERED_CURRENCY [kb:e::var::init.I]\n"
      "Why it may matter: the new model would copy the name.\nHow to check: ask which name the server sets.\n")
F2 = ("### F2. A possible unused column.\nKind: possible unused column\nFound in: dbtable-01-c, joins\n"
      "What the export shows: nothing maps C [kb:e::phys::S.C]\nWhy it may matter: it need not be built.\nHow to check: ask the owner.\n")
FINDINGS_PART = "\n## Findings\n\n" + F1 + "Closing:\n\n" + F2 + "Closing:\n"


class FindingsTest(Case):
    """Story 6.7: a finding is closed in the document itself, as a question is answered."""

    def setUp(self):
        Case.setUp(self)
        self.part("985-findings.md", FINDINGS_PART)
        self.part("986-closed-findings.md", "\n## Closed findings\n")
        self.assertEqual(0, self.run_it()[0], "first assembly")

    def answer(self, *argv):
        return command(kb_assemble.command_answer, self.document, *argv)

    def test_closing_moves_the_finding_under_its_number_with_the_date_and_the_resolution(self):
        code, out, err = self.answer("F1", "A misspelling; the init block is wrong.", "--date", TODAY)
        self.assertEqual((0, ""), (code, err))
        self.assertEqual("recorded:   F1, closed 2026-12-11, in %s\n"
                         "resolution: A misspelling; the init block is wrong.\n"
                         "The finding now stands under 'Closed findings'. A statement that rests on the resolution cites "
                         "[finding:F1].\n" % self.document, out)
        text = self.text()
        self.assertIn("## Findings\n\n" + F2 + "Closing:\n\n## Closed findings\n\n" + F1
                      + "Closed: 2026-12-11\nResolution: A misspelling; the init block is wrong.\n\n## Open questions\n", text)
        self.assertEqual({"1": "A misspelling; the init block is wrong."}, kb_assemble.answered_questions(text, kb_assemble.FINDINGS))
        before = read(self.document)
        code, out, err = self.answer("F1", "Something else.")
        self.assertEqual((2, ""), (code, out), "a second closing is refused")
        self.assertIn("F1 is already under 'Closed findings'. A resolution that is recorded is never changed", err)
        for argv, said in [(["F9", "x"], "no open finding F9"), (["F2", " "], "the resolution is empty"),
                           (["F2"], "no resolution given, and none is typed after 'Closing:' under F2")]:
            code, out, err = self.answer(*argv)
            self.assertEqual((2, ""), (code, out), argv)
            self.assertIn(said, err)
        self.assertEqual(before, read(self.document), "what is refused changes nothing")

    def test_questions_and_findings_are_numbered_apart(self):
        self.assertEqual(0, self.answer("Q1", "0.76", "--date", TODAY)[0])
        self.assertEqual(0, self.answer("F1", "Not a fault.", "--date", TODAY)[0])
        text = self.text()
        self.assertEqual({"1": "0.76"}, kb_assemble.answered_questions(text))
        self.assertEqual({"1": "Not a fault."}, kb_assemble.answered_questions(text, kb_assemble.FINDINGS))
        self.assertIn("### Q1. What is the rate?\nWhy it matters: it changes the number.\nHow to get the answer: read the rate "
                      "table.\nAnswered: 2026-12-11\nAnswer: 0.76\n", text)
        self.assertIn("How to check: ask which name the server sets.\nClosed: 2026-12-11\nResolution: Not a fault.\n", text)
        self.assertIn("### Q2. ", text[text.index("## Open questions"):text.index("## Answered questions")])
        self.assertIn("### F2. ", text[text.index("## Findings"):text.index("## Closed findings")])
        self.assertEqual(text, kb_assemble.assemble(*self.names_and_texts(), text).text, "the document is its parts with its own")

    def names_and_texts(self):
        names = sorted(os.listdir(self.parts))
        return names, [read(os.path.join(self.parts, name)).decode("utf-8") for name in names]

    def test_a_regenerated_document_keeps_the_closed_findings_and_does_not_raise_them_again(self):
        self.assertEqual(0, self.answer("F2", "Kept: a report outside OBIEE reads it.", "--date", TODAY)[0])
        closed = self.text()
        section = closed[closed.index("## Closed findings"):closed.index("## Open questions")]
        self.assertEqual(0, self.run_it()[0])
        self.assertEqual(closed, self.text(), "the same parts give the same document")
        # Written again: F2 is raised again, an F3 is new, and the closed part says something else.
        self.part("985-findings.md", FINDINGS_PART + "\n" + F2.replace("F2", "F3") + "Closing:\n")
        self.part("986-closed-findings.md", "\n## Closed findings\n\n### F2. Other.\nResolution: other\n")
        code, out, err = self.run_it()
        self.assertEqual((0, ""), (code, err))
        text = self.text()
        self.assertEqual(section, text[text.index("## Closed findings"):text.index("## Open questions")], "carried over, byte for byte")
        raised = text[text.index("## Findings"):text.index("## Closed findings")]
        self.assertEqual([True, False, True], ["### F%d. " % n in raised for n in (1, 2, 3)], "a closed finding is not raised again")
        first, last = [n + 1 for n, line in enumerate(text.split("\n")) if line.startswith("## Closed findings")
                       or line.startswith("Resolution: Kept")]
        self.assertIn("closed:     1 finding(s) carried over from the document as they were, lines %d-%d (F2)\n"
                      "            not raised again under 'Findings': F2\n"
                      "            in the place of: 986-closed-findings.md\n" % (first, last), out)
        self.assertNotIn("answered:", out)
        joined = kb_assemble.assemble(*self.names_and_texts(), text)
        self.assertEqual(text, joined.text)
        lines = text.split("\n")
        self.assertEqual("closed-findings", joined.unit_of_line[lines.index("Closed: 2026-12-11")])
        self.assertEqual("findings", joined.unit_of_line[lines.index("## Findings")])
        self.assertEqual("open-questions", joined.unit_of_line[lines.index("## Open questions")])
        # Without a part for the section, it stands after 'Findings'.
        os.remove(os.path.join(self.parts, "986-closed-findings.md"))
        self.assertEqual(0, self.run_it()[0])
        self.assertEqual(text, self.text())

    def test_a_resolution_typed_into_the_document_stops_the_overwrite_until_it_is_recorded(self):
        typed = self.text().replace("How to check: ask the owner.\nClosing:\n", "How to check: ask the owner.\nClosing: Kept,\n as it is.\n")
        self.assertNotEqual(typed, self.text())
        write(self.document, typed)
        code, out, err = self.run_it()
        self.assertEqual((3, ""), (code, err))
        self.assertEqual("not written: %s holds 1 resolution(s) typed under 'Findings' that are not recorded yet.\n"
                         "findings:   F2\n"
                         "  F2: Kept, as it is.\n"
                         "Record each with: python tools/kb.py answer %s F<n>   (with no resolution text, the typed resolution "
                         "is recorded), then run this again.\n" % (self.document, self.document), out)
        self.assertEqual(typed, self.text(), "nothing written")
        self.assertEqual(2, self.answer("F2", "Dropped.")[0], "another resolution than the one typed is refused")
        self.assertEqual(0, self.answer("F2", "--date", TODAY)[0])
        self.assertIn("Closed: 2026-12-11\nResolution: Kept,\n as it is.\n", self.text())
        self.assertEqual(0, self.run_it()[0])
        # Both kinds typed: both are listed.
        both_typed = self.text().replace("read the ledger.\nAnswer:\n", "read the ledger.\nAnswer: Euro.\n").replace(
            "ask which name the server sets.\nClosing:\n", "ask which name the server sets.\nClosing: A typo.\n")
        write(self.document, both_typed)
        code, out, err = self.run_it()
        self.assertEqual(3, code)
        self.assertIn("questions:  Q2\n", out)
        self.assertIn("findings:   F1\n", out)

    def test_a_document_without_findings_is_joined_as_before(self):
        os.remove(os.path.join(self.parts, "985-findings.md"))
        os.remove(os.path.join(self.parts, "986-closed-findings.md"))
        os.remove(self.document)
        code, out, err = self.run_it()
        names, texts = self.names_and_texts()
        self.assertEqual(kb_assemble.join(names, texts).text, self.text())
        self.assertNotIn("closed:", out)
        self.assertEqual(0, self.answer("Q2", "Euro.", "--date", TODAY)[0])
        code, out, err = self.run_it()
        self.assertNotIn("closed:", out)
        self.assertNotIn("## Closed findings", self.text())
        self.assertEqual(2, self.answer("F1", "x")[0])
        self.assertIn("the document has no open finding F1 (it has no 'Findings' section)", self.answer("F1", "x")[2])


class UsageTest(Case):
    def test_missing_parts_and_wrong_usage_exit_2_and_write_nothing(self):
        shutil.rmtree(self.parts)
        code, out, err = self.run_it()
        self.assertEqual((2, ""), (code, out), "no parts folder")
        self.assertEqual("error: the parts folder %s was not found.\n" % self.parts, err)
        write(os.path.join(self.parts, "readme.txt"), "x")
        code, out, err = self.run_it()
        self.assertEqual(2, code, "a parts folder with no .md file")
        self.assertEqual("error: the parts folder %s holds no .md file.\n" % self.parts, err)
        self.assertFalse(os.path.exists(self.document), "nothing written")
        self.assertEqual(2, run()[0], "no document")
        code, out, err = run(os.path.join(self.work, "as-is", "e", "sales.txt"))
        self.assertEqual(2, code)
        self.assertIn("the document's name must end in .md", err)
        code, out, err = run(self.document, "--force")
        self.assertEqual(2, code)
        self.assertIn("unknown option '--force'", err)
        code, out, err = run(self.document, self.document)
        self.assertEqual(2, code)
        self.assertIn("more than one document given", err)
        code, out, err = run("--help")
        self.assertEqual((0, ""), (code, err))
        self.assertIn("usage: python tools/kb.py assemble-doc <document.md>", out)

    def test_a_document_named_without_a_folder(self):
        before = os.getcwd()
        os.chdir(os.path.dirname(self.document))
        try:
            code, out, err = run("sales.md")
        finally:
            os.chdir(before)
        self.assertEqual((0, ""), (code, err))
        self.assertIn("written:    sales.md\n", out)
        self.assertTrue(os.path.isfile(self.document))



if __name__ == "__main__":
    unittest.main()
