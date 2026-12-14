"""check-doc: checks a skill-written document mechanically (Architecture AD-12, AD-16, AD-18).

No judgement of whether a statement is true: only what is covered, citations, quoted text, the shape of
questions, and the status line. The check works out for itself what the document must cover: it finds
the document's subject area, makes sure that area's database is current, and takes from it the rows a
document must cover and the text of every unit. So it does not rest on what the writer chose to fetch.

This is the jar's check-doc, ported: the same findings and the same summary. Two things are new. The
units are printed whole (the jar cut a long unit into several), so a part named <unit>-p<n> is compared
with the unit <unit>. And an answer is looked for in the document's own section 'Answered questions',
not in a file beside it. The text conventions are in docs/skill-conventions.md.

This module names no table and no column of the Knowledge Base.
"""
import csv
import os
import re

import kb_areas
import kb_assemble
import kb_matches
import kb_store
import kb_units
import kb_views
from kb_assemble import ANSWER, ANSWERED, ANSWERED_QUESTIONS, OPEN_QUESTIONS, WHITE, is_blank, same_ignoring_case
from kb_store import Stop

STATUS_DRAFT = "Status: draft, not reviewed"
STATUS_REVIEWED = "Status: reviewed "
NOT_DESCRIBED = "Not described"
WHY = "Why it matters:"
HOW = "How to get the answer:"

_REST = "[^\n\r\x85\u2028\u2029]*"
REVIEWED = re.compile("Status: reviewed [0-9]{4}-[0-9]{2}-[0-9]{2}([ \t\n\x0b\f\r]" + _REST + ")?")
# A shared design that a tab changed after its review (section 14): not reviewed, and not a fault.
STATUS_CHANGED = "Status: changed since review "
CHANGED = re.compile("Status: changed since review [0-9]{4}-[0-9]{2}-[0-9]{2}( " + _REST + ")?")
SLICE = "the subject area's Slice"
# The documents whose folder is a subject area's folder, artifacts/subject-areas/<area-folder>/ (section 14).
AREA_DOCUMENTS = ("as-is", "to-be-model", "test-plan")
# The documents of section 14, checked by tools/kb_designs.py.
DESIGN_DOCUMENTS = ("to-be-model", "to-be-tab", "test-plan")
# The folder of the reporting views, a folder each, beside the subject areas (AD-36, Story 10.8), and how a design
# names one.
SHARED_VIEWS = "shared-views"
VIEW_OPEN = "[view:"
VIEW_NAME = re.compile(r"\[view:(vw_[a-z0-9_]+)\]")
ANSWERED_LINE = re.compile("Answered: [0-9]{4}-[0-9]{2}-[0-9]{2}( " + _REST + ")?")
ANSWER_CITATION = re.compile(r"\[answer:([^\]]*)\]")
QUESTION_NUMBER = re.compile("Q([0-9]+)")
# The findings a document raises (Story 6.7): '### F<n>. ...' under 'Findings', and under 'Closed findings'.
FINDINGS = kb_assemble.FINDINGS
FINDING_LINES = ("Kind:", "Found in:", "What the export shows:", "Why it may matter:", "How to check:")
CLOSED_LINE = re.compile("Closed: [0-9]{4}-[0-9]{2}-[0-9]{2}( " + _REST + ")?")
FINDING_CITATION = re.compile(r"\[finding:([^\]]*)\]")
FINDING_NUMBER = re.compile("F([0-9]+)")
SPLIT_PART = re.compile("(.+)-p[0-9]+")
SUBJECT_AREA_ROW = re.compile(r"\|\s*Subject area\s*\|\s*(.*?)\s*\|\s*")
OPEN = "[kb:"

CHECK_COLUMNS = ["finding", "row_id", "table", "line", "unit_id", "detail"]
WARNINGS = ("citation_from_other_unit",)
# The findings that come from comparing a part with the units' text; printed line by line under their unit.
PER_UNIT = ("unknown_citation", "citation_from_other_unit", "quote_not_in_unit")
SHOWN_PER_UNIT = 25
# The parts a document has besides one per unit (docs/skill-conventions.md, section 1).
FIXED_PARTS = ("summary", "open-questions", "answered-questions", "not-described", "closed-findings")


def strip(text):
    return text.strip("".join(WHITE))


def find_citations(line):
    """Every citation in one line, left to right: (row identifier, column from 1, the text after it). One
    that is not closed on the line has the identifier None and ends the list."""
    found = []
    at = line.find(OPEN)
    while at >= 0:
        value = []
        i = at + len(OPEN)
        closed = False
        while i < len(line):
            c = line[i]
            if c == "\\" and i + 1 < len(line):
                value.append({"n": "\n", "r": "\r"}.get(line[i + 1], line[i + 1]))
                i += 2
                continue
            if c == "]":
                closed = True
                break
            value.append(c)
            i += 1
        if not closed:
            found.append((None, at + 1, ""))
            break
        found.append(("".join(value), at + 1, line[i + 1:]))
        at = line.find(OPEN, i + 1)
    return found


def reason(rest):
    """The reason of a 'Not described' entry: what follows the citation, without the separator before it."""
    i = 0
    while i < len(rest) and (rest[i] in WHITE or rest[i] in "-\u2013\u2014:.,;|"):
        i += 1
    return rest[i:] if strip(rest[i:]) else ""


class Result:
    """What the check found in one document: the findings, and the numbers for the printed summary."""

    def __init__(self, unit_of_line):
        self.findings = []          # rows of the check file, in the order of CHECK_COLUMNS, warnings included
        self.unit_of_line = unit_of_line
        self.units_compared = False
        self.quotes_checked = 0
        self.status = "missing"     # 'draft', 'reviewed', or 'missing' when the first line is not a status line
        self.rows_required = 0
        self.rows_covered = 0
        self.rows_not_described = 0  # of the covered rows, those covered by an entry of 'Not described' only
        self.citations_checked = 0
        self.answer_citations_checked = 0
        self.open_questions = 0
        self.answered_questions = 0
        self.has_findings = False   # whether the document has a section 'Findings' or 'Closed findings'
        self.open_findings = 0
        self.closed_findings = 0
        self.finding_citations_checked = 0

    def add(self, finding, row_id, table, line, detail, unit=None):
        """A finding; at a line, its unit is the part of the document the line is in, when that is known."""
        if unit is None:
            known = self.unit_of_line is not None and 0 < line <= len(self.unit_of_line)
            unit = self.unit_of_line[line - 1] if known else ""
        self.findings.append([finding, row_id, table, str(line) if line > 0 else "", unit, detail])

    def failing(self):
        return sum(1 for finding in self.findings if finding[0] not in WARNINGS)

    def warnings(self):
        return len(self.findings) - self.failing()

    def passed(self):
        return self.failing() == 0


class UnitTexts:
    """The units' text as the comparison needs it: who states which row, and the text a quote must be found in."""

    def __init__(self, unit_texts):
        self.units_stating = {}     # row identifier to the units whose text cites it, in unit order
        self.texts = []
        for unit, printed in unit_texts.items():
            text = printed.replace("\r\n", "\n").replace("\r", "\n")
            self.texts.append(text)
            for line in text.split("\n"):
                for row_id, _, _ in find_citations(line):
                    if row_id is not None:
                        units = self.units_stating.setdefault(row_id, [])
                        if unit not in units:
                            units.append(unit)

    def holds(self, quote):
        return any(quote in text for text in self.texts)


def unit_of_part(part, unit_texts):
    """The unit a part of the document is compared with: the unit of its own name; for a part named
    <unit>-p<n> (written when a long unit came in several pieces), the unit <unit>. None when there is none."""
    if part in unit_texts:
        return part
    split = SPLIT_PART.fullmatch(part)
    if split and split.group(1) in unit_texts:
        return split.group(1)
    return None


def check(document, required_rows, known_rows, review_log_exists, unit_of_line=None, unit_texts=None,
          whole=True, answered=None, covered_elsewhere=(), closed=None, where=SLICE, changed=False, more=None,
          described_elsewhere=()):
    """Checks one document.

    document           the document's text
    required_rows      the rows it must cover, each (row identifier, table, unit identifier or "")
    known_rows         every row identifier a citation may name, with the table it is in
    review_log_exists  whether the review log is beside the document
    unit_of_line       the part each line of the document is in (index 0 is line 1), or None
    unit_texts            the text of every unit by unit identifier, in unit order, or None. With it, a
                       citation anywhere must be stated in a unit's text; in a part that is a unit, a
                       citation its own unit does not state is the warning citation_from_other_unit, and a
                       text between backticks or fence lines that no unit holds is quote_not_in_unit
    whole              False when the text is the part of one unit and not a document: the status line and
                       the section 'Open questions' are then not looked for
    answered           the numbers of the answered questions, when they are not in the text itself
    closed             the numbers of the closed findings, when they are not in the text itself
    covered_elsewhere  row identifiers that count as covered though the text does not cite them (those
                       listed as not described, when the text is one unit's part)
    described_elsewhere  row identifiers covered and described elsewhere: the rows the views it points to cite
    where              what known_rows is, for the message of unknown_citation
    changed            whether the status line may also read 'Status: changed since review <date> ...' (a
                       shared design that a tab changed after its review, section 14)
    more               a function (lines, result) that adds the findings of one kind of document; it runs
                       before the status line is judged, so that its findings count for a reviewed document
    """
    result = Result(unit_of_line)
    texts = UnitTexts(unit_texts) if unit_texts is not None else None
    result.units_compared = texts is not None and unit_of_line is not None
    lines = [line[:-1] if line.endswith("\r") else line for line in document.split("\n")]
    answered = set(kb_assemble.answered_questions(document)) if answered is None else set(answered)
    closed = set(kb_assemble.answered_questions(document, FINDINGS)) if closed is None else set(closed)

    # Citations, and the entries of the 'Not described' section.
    cited = set(covered_elsewhere) | set(described_elsewhere)
    described = set(described_elsewhere)
    section = ""
    has_open_questions = False
    for i, line in enumerate(lines):
        if line.startswith("## ") or line.startswith("# "):
            section = kb_assemble.section_title(line)
            has_open_questions = has_open_questions or same_ignoring_case(section, OPEN_QUESTIONS)
            result.has_findings = (result.has_findings or same_ignoring_case(section, FINDINGS.open_title)
                                   or same_ignoring_case(section, FINDINGS.closed_title))
        not_described = same_ignoring_case(section, NOT_DESCRIBED)
        citations = find_citations(line)
        for c, (row_id, column, rest) in enumerate(citations):
            result.citations_checked += 1
            if row_id is None:
                result.add("unknown_citation", "", "", i + 1, "A citation starting at column %d has no closing ']' on "
                           "its line." % column)
            elif row_id not in known_rows:
                result.add("unknown_citation", row_id, "", i + 1, "The citation names a row that is not in %s." % where)
            elif texts is not None and row_id not in texts.units_stating:
                result.add("unknown_citation", row_id, known_rows[row_id], i + 1, "The citation names a row that is in "
                           "the subject area's Slice and that no unit states, so it was not copied from a unit's printout.")
            else:
                part = unit_of_line[i] if unit_of_line is not None and i < len(unit_of_line) else ""
                unit = unit_of_part(part, unit_texts) if texts is not None else None
                if unit is not None and unit not in texts.units_stating[row_id]:
                    result.add("citation_from_other_unit", row_id, known_rows[row_id], i + 1, "Warning: this part "
                               "cites a row its own unit (%s) does not state. It is stated in the unit: %s. "
                               "Allowed when the part really speaks about another unit's row."
                               % (unit, ", ".join(texts.units_stating[row_id])))
                cited.add(row_id)
                if not not_described:
                    described.add(row_id)
                elif c == len(citations) - 1 and not reason(rest):
                    result.add("not_described_without_reason", row_id, known_rows[row_id], i + 1,
                               "The 'Not described' entry gives no reason after the citation.")
        for answer in ANSWER_CITATION.finditer(line):
            result.answer_citations_checked += 1
            number = QUESTION_NUMBER.fullmatch(answer.group(1))
            if not number:
                result.add("unknown_answer", "", "", i + 1, "'%s' is not of the form [answer:Q<n>]." % answer.group())
            elif number.group(1) not in answered:
                result.add("unknown_answer", "", "", i + 1, "'%s' is cited and the document's '%s' section has no "
                           "answer for Q%s." % (answer.group(), ANSWERED_QUESTIONS, number.group(1)))

        for cited_finding in FINDING_CITATION.finditer(line):
            result.finding_citations_checked += 1
            number = FINDING_NUMBER.fullmatch(cited_finding.group(1))
            if not number:
                result.add("unknown_finding", "", "", i + 1, "'%s' is not of the form [finding:F<n>]." % cited_finding.group())
            elif number.group(1) not in closed:
                result.add("unknown_finding", "", "", i + 1, "'%s' is cited and the document's '%s' section has no "
                           "%s for F%s. Only a closed finding can be cited."
                           % (cited_finding.group(), FINDINGS.closed_title, FINDINGS.said, number.group(1)))

    if result.units_compared:
        _quotes(lines, unit_of_line, unit_texts, texts, result)
    _questions(lines, result)
    if whole:
        _findings(lines, result)
    if whole and not has_open_questions:
        result.add("malformed_question", "", "", 0, "The document has no '## %s' section." % OPEN_QUESTIONS)

    # A row is a row identifier in a table. Two kinds of object can have the same identifier text (a
    # dimension and a logical table of one name); a citation of that text covers both rows.
    required = {}
    for row in required_rows:
        required.setdefault((row[0], row[1]), row)
    result.rows_required = len(required)
    for row in required.values():
        if row[0] in cited:
            result.rows_covered += 1
            if row[0] not in described:
                result.rows_not_described += 1
        else:
            result.add("not_covered", row[0], row[1], 0, "The document neither cites this row nor lists it in its "
                       "'Not described' section.", unit=row[2] if len(row) > 2 else "")
    if more is not None:
        more(lines, result)

    # The status line (AD-18), last, because a reviewed document must have no other finding.
    first = lines[0] if lines else ""
    if not whole:
        return result
    if first == STATUS_DRAFT:
        result.status = "draft"
    elif changed and CHANGED.fullmatch(first):
        result.status = "changed since review"
    elif REVIEWED.fullmatch(first):
        result.status = "reviewed"
        if result.failing() > 0:
            result.add("reviewed_with_findings", "", "", 1, "The document is marked reviewed and this check has %d "
                       "finding(s)." % result.failing())
        if not review_log_exists:
            result.add("reviewed_without_review_log", "", "", 1, "The document is marked reviewed and there is no "
                       "review log beside it.")
    else:
        result.add("bad_status", "", "", 1, "The first line must be '%s' or '%s<yyyy-mm-dd>'%s." % (
            STATUS_DRAFT, STATUS_REVIEWED, ", or '%s<yyyy-mm-dd> (added for <dashboard>/<tab>)'" % STATUS_CHANGED
            if changed else ""))
    return result


def _quotes(lines, unit_of_line, unit_texts, texts, result):
    """Compares what a part quotes with the units' text. A quote is (a) the text between two runs of
    backticks of the same length on one line, and (b) the lines between a fence line (three or more
    backticks or tildes, after any indentation) and the next fence line of the same kind and at least the
    same length. White space at the two ends of a quote is ignored, and the indentation of an indented
    fence is taken off its lines. Only parts that are units are compared."""
    fence_char = ""
    fence_length = 0
    fence_indent = 0
    fence_line = 0
    fence_unit = ""
    fenced = []
    for i in range(len(lines) + 1):
        unit = unit_of_line[i] if i < len(lines) and i < len(unit_of_line) else ""
        end = i == len(lines) or (fence_char != "" and unit != fence_unit)
        line = lines[i] if i < len(lines) else ""
        indent = 0
        while indent < len(line) and line[indent] == " ":
            indent += 1
        run = 0
        first = line[indent] if indent < len(line) else ""
        if first == "`" or first == "~":
            while indent + run < len(line) and line[indent + run] == first:
                run += 1
        rest = line[min(len(line), indent + run):]
        if fence_char != "":
            closes = not end and first == fence_char and run >= fence_length and is_blank(rest)
            if not closes and not end:
                cut = 0
                while cut < fence_indent and cut < len(line) and line[cut] == " ":
                    cut += 1
                fenced.append(line[cut:])
                continue
            _quote("\n".join(fenced), fence_line, fence_unit, "between fence lines", unit_texts, texts, result)
            fenced = []
            fence_char = ""
            if closes:
                continue
        if i == len(lines):
            break
        if run >= 3 and (first == "~" or "`" not in rest):
            fence_char = first
            fence_length = run
            fence_indent = indent
            fence_line = i + 1
            fence_unit = unit
            continue
        # Text between backticks on this line.
        at = line.find("`")
        while at >= 0:
            start = at
            while at < len(line) and line[at] == "`":
                at += 1
            length = at - start
            close = -1
            search = at
            while search < len(line) and close < 0:
                nxt = line.find("`", search)
                if nxt < 0:
                    break
                stop = nxt
                while stop < len(line) and line[stop] == "`":
                    stop += 1
                if stop - nxt == length:
                    close = nxt
                search = stop
            if close < 0:
                # No closing run of the same length: these backticks are ordinary characters.
                at = line.find("`", at)
                continue
            _quote(line[at:close], i + 1, unit, "between backticks", unit_texts, texts, result)
            at = line.find("`", close + length)


def _quote(text, line, part, where, unit_texts, texts, result):
    quote = strip(text)
    if not quote or unit_of_part(part, unit_texts) is None:
        return
    result.quotes_checked += 1
    if not texts.holds(quote):
        shown = quote.replace("\n", "\\n")
        result.add("quote_not_in_unit", "", "", line, "The text %s is not in the printout of this unit, nor in that "
                   "of any other unit of the subject area, character for character: %s"
                   % (where, shown[:200] + " ... (%d characters)" % len(shown) if len(shown) > 200 else shown))


def _questions(lines, result):
    seen = set()
    section = ""
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("## ") or line.startswith("# "):
            section = kb_assemble.section_title(line)
        is_open = same_ignoring_case(section, OPEN_QUESTIONS)
        closed = same_ignoring_case(section, ANSWERED_QUESTIONS)
        if not (is_open or closed) or not line.startswith("### "):
            i += 1
            continue
        start = i
        i += 1
        body = []
        while i < len(lines) and not lines[i].startswith("### ") and not lines[i].startswith("## ") \
                and not lines[i].startswith("# "):
            body.append(lines[i])
            i += 1
        heading = kb_assemble.QUESTION_HEADING.fullmatch(line)
        if not heading:
            result.add("malformed_question", "", "", start + 1, "A heading in this section must read '### Q<n>. <question>'.")
            continue
        number = heading.group(1)
        if is_open:
            result.open_questions += 1
        else:
            result.answered_questions += 1
        missing = []
        if number in seen:
            missing.append("the number Q%s is used twice" % number)
        seen.add(number)
        answer = None
        for b, text in enumerate(body):
            if text.startswith(ANSWER):
                answer = strip(" ".join([text[len(ANSWER):]] + body[b + 1:]))
                break
        if not any(text.startswith(WHY) for text in body):
            missing.append("no line starting '%s'" % WHY)
        if not any(text.startswith(HOW) for text in body):
            missing.append("no line starting '%s'" % HOW)
        if closed:
            # An answered question carries the day it was answered and the answer. An open one need not
            # have an 'Answer:' line: an answer is recorded with the command answer.
            if not any(ANSWERED_LINE.fullmatch(text) for text in body):
                missing.append("no line '%s <yyyy-mm-dd>'" % ANSWERED)
            if answer is None:
                missing.append("no line starting '%s'" % ANSWER)
            elif not answer:
                missing.append("it is under '%s' and its '%s' line is empty" % (ANSWERED_QUESTIONS, ANSWER))
        if missing:
            result.add("malformed_question", "", "", start + 1, "Q%s: %s." % (number, "; ".join(missing)))


def _findings(lines, result):
    """The findings the document raises: counts them, and reports one whose form is wrong. An open finding
    is not a fault of the document, as an open question is not."""
    seen = set()
    section = ""
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("## ") or line.startswith("# "):
            section = kb_assemble.section_title(line)
        is_open = same_ignoring_case(section, FINDINGS.open_title)
        is_closed = same_ignoring_case(section, FINDINGS.closed_title)
        if not (is_open or is_closed) or not line.startswith("### "):
            i += 1
            continue
        start = i
        i += 1
        body = []
        while i < len(lines) and not lines[i].startswith("### ") and not lines[i].startswith("## ") \
                and not lines[i].startswith("# "):
            body.append(lines[i])
            i += 1
        heading = FINDINGS.heading.fullmatch(line)
        if not heading:
            result.add("malformed_finding", "", "", start + 1, "A heading in this section must read '### F<n>. <finding>'.")
            continue
        number = heading.group(1)
        if is_open:
            result.open_findings += 1
        else:
            result.closed_findings += 1
        wrong = []
        if number in seen:
            wrong.append("the number F%s is used twice" % number)
        seen.add(number)
        for label in FINDING_LINES:
            if not any(text.startswith(label) for text in body):
                wrong.append("no line starting '%s'" % label)
        if is_open:
            at = [b for b, text in enumerate(body) if text.startswith(FINDINGS.typed)]
            if not at:
                wrong.append("no line '%s' at its end" % FINDINGS.typed)
            elif any(text.startswith(label) for text in body[at[0] + 1:] for label in FINDING_LINES):
                wrong.append("'%s' is not its last line" % FINDINGS.typed)
        else:
            if not any(CLOSED_LINE.fullmatch(text) for text in body):
                wrong.append("no line '%s <yyyy-mm-dd>'" % FINDINGS.dated)
            at, decided = kb_assemble.answer_in(body, FINDINGS.final)
            if at is None:
                wrong.append("no line starting '%s'" % FINDINGS.final)
            elif not decided:
                wrong.append("it is under '%s' and its '%s' line is empty" % (FINDINGS.closed_title, FINDINGS.final))
        if wrong:
            result.add("malformed_finding", "", "", start + 1, "F%s: %s." % (number, "; ".join(wrong)))


# ---------------------------------------------------------------------- what the area gives

DONE = ("written", "skipped", "reviewed")


def progress_gaps(document, unit_ids, result):
    """A unit of the subject area with no line written, skipped or reviewed in <doc>.progress.csv beside the
    document: the document was assembled before every unit was done. Checked only when the progress file exists."""
    progress = (document[:-3] if document.endswith(".md") else document) + ".progress.csv"
    if not os.path.isfile(progress) or not unit_ids:
        return
    with open(progress, encoding="utf-8", newline="") as handle:
        done = {row[0] for row in csv.reader(handle) if len(row) > 1 and row[1] in DONE}
    parts = {name.rsplit("-p", 1)[0] for name in done if re.match(r".+-p\d+$", name)}
    for unit in sorted(unit_ids):
        if unit not in done and unit not in parts:
            result.add("unit_without_progress", "", "", 0, "the unit %s has no line written, skipped or reviewed in %s: "
                       "write the unit, or record it, before assembling" % (unit, os.path.basename(progress)), unit)


def area_required_rows(db):
    """The rows a document about this area must cover, each (row identifier, table, unit identifier)."""
    return [(row_id, table, unit) for unit, table, row_id in kb_units.required_rows(db)]


def area_used_rows(db):
    """The rows a shared design of this area must cover (section 14.2, AD-31): every row of the subject area."""
    return [(row_id, table, unit) for unit, table, row_id in kb_units.required_rows(db, used=True)]


def area_unit_texts(db):
    """The text of every unit of the area, whole, by unit identifier, in writing order."""
    unit_texts = {}
    for unit in kb_units.units(db):
        unit_texts[unit.id] = "".join(kb_units.unit_text(db, unit.id, part) for part in range(1, unit.parts + 1))
    return unit_texts


def known_rows(db):
    """Every row identifier of the area database with the table it is a row of; for an identifier that two
    tables have, the table the manifest lists first."""
    order = {}
    for (value,) in db.execute("SELECT value FROM %s WHERE key = 'tables'" % kb_store.MANIFEST):
        for position, name in enumerate(value.split(" ")):
            order.setdefault(name, position)
    known = {}
    for row_id, table in db.execute("SELECT id, \"table\" FROM %s" % kb_store.KB_IDS):
        if row_id not in known or order.get(table, len(order)) < order.get(known[row_id], len(order)):
            known[row_id] = table
    return known


def find_area(db, document, text, given):
    """The subject area a document is about: (row identifier, name, how it was found).

    --area says it outright. Otherwise the document's place says it (the folder of an as-is.md, or the
    document's own name, is the area's name as a folder name), and the row 'Subject area' of the table at
    the top of the document says it; when both speak they must agree, so the wrong area is never taken
    in silence.
    """
    if given is not None:
        area_id, name = kb_areas.find_area(db, given)
        return area_id, name, "given with --area"
    areas = kb_areas.subject_areas(db)
    base = os.path.basename(document)
    base = base[:-3] if base.endswith(".md") else base
    place = os.path.basename(os.path.dirname(os.path.abspath(document))) if base in AREA_DOCUMENTS else base
    by_place = [area for area in areas if kb_store.folder_name(area[1]) == kb_store.folder_name(place)]
    named = None
    for line in text.split("\n")[:80]:
        row = SUBJECT_AREA_ROW.fullmatch(line.rstrip("\r"))
        if row:
            named = row.group(1)
            break
    by_name = [area for area in areas if named is not None and area[1] == named]
    if len(by_name) == 1:
        if by_place and by_name[0] not in by_place:
            raise Stop("the document says its subject area is \"%s\" and its place (%s) is that of \"%s\". Say which "
                       "it is: --area \"<name>\"" % (named, place, by_place[0][1]))
        return by_name[0][0], by_name[0][1], "named in the document"
    if named is not None and not by_name and by_place:
        raise Stop("the document says its subject area is \"%s\", and the Knowledge Base has no subject area of that "
                   "name; its place (%s) is that of \"%s\". Say which it is: --area \"<name>\"" % (named, place, by_place[0][1]))
    if len(by_place) == 1:
        return by_place[0][0], by_place[0][1], "from the document's place, %s" % place
    raise Stop("cannot tell which subject area %s is about: %s. Say it: --area \"<name>\" (the command areas lists "
               "the names)" % (document, "%d subject areas have the folder name %s" % (len(by_place), place) if by_place
                                else "no subject area has the folder name %s, and the document has no table row "
                                "'| Subject area | <name> |' that names one" % place))


def read_required(path):
    """The rows to cover from a CSV file with the columns row_id and table (and unit_id, when it has one)."""
    if not os.path.isfile(path):
        raise Stop("the list of required rows %s was not found." % path)
    try:
        with open(path, "rb") as handle:
            text = handle.read().decode("utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise Stop("cannot read the inputs: %s: %s" % (path, error))
    records = kb_matches.parse_csv(text, path)
    header = records[0] if records else []
    if "row_id" not in header or "table" not in header:
        raise Stop("%s needs the columns row_id and table." % path)
    at = [header.index("row_id"), header.index("table"), header.index("unit_id") if "unit_id" in header else None]
    rows = []
    for number, row in enumerate(records[1:]):
        if len(row) != len(header):
            raise Stop("cannot read the inputs: %s: row %d has %d fields, expected %d" % (path, number, len(row), len(header)))
        rows.append((row[at[0]], row[at[1]], row[at[2]] if at[2] is not None else ""))
    return rows


HELP = """usage: python tools/kb.py check-doc <document.md> [--area "<subject area>"] [--required <csv-file>]
                                  [--knowledge <folder>]
       python tools/kb.py check-doc <document.md> --unit <unit-id> [--area "<subject area>"]

  <document.md>          the markdown document a skill wrote, for example
                         artifacts/subject-areas/sales/as-is.md
  --area <name>          the subject area the document is about, by its name or its row identifier.
                         Without it the check takes the area the document names in the row
                         '| Subject area | <name> |' of the table at its top, and the area whose folder
                         name the document's place has; when the two disagree it stops and asks
  --required <csv-file>  the rows the document must cover, as a CSV file with the columns row_id and
                         table (default: the rows the subject area's units mark as required)
  --unit <unit-id>       check only the part of one unit, while the document is being written (below)
  --knowledge <folder>   the knowledge folder (default: knowledge)

The check makes sure the subject area's database is current, and takes from it the rows the document must
cover and the text of every unit. It reports every required row the document neither cites nor lists
under 'Not described' (not_covered), and every citation that names no row of the subject area or a row
no unit states (unknown_citation), or an answer the document's 'Answered questions' section does not
hold (unknown_answer); a question that lacks one of its lines (malformed_question); and a wrong status
line.

A document may raise findings of its own, '### F<n>. ...' under 'Findings', closed ones under 'Closed
findings'. They are counted on the line 'raised:'. An open finding does not fail the check. One whose
form is wrong is malformed_finding, and a [finding:F<n>] that names no closed finding is unknown_finding.

Each part of the document that is a unit (its file in the parts folder is named <nnn>-<unit>.md) is
compared with the text of that unit: a citation stated only in another unit's text is the warning
citation_from_other_unit, and a text between backticks or fence lines must occur in a unit's text
character for character (quote_not_in_unit). A warning does not fail the check.

Read beside the document, when present: <document>.review.csv (the review log) and the parts folder.
Written beside the document: <document>.check.csv, one row per finding, each with the unit to correct
where that is known; only a header when the document passes. The document is never changed.

With --unit: only the part files of that unit are read (<nnn>-<unit>.md, and <nnn>-<unit>-p<n>.md), straight
from the parts folder, so the document need not be assembled, or even exist. Checked: every row the
unit marks REQUIRED is cited in them, or listed in a part's section 'Not described'; every citation
names a row a unit states; every quote is exact; every answer cited is under 'Answered questions' of
the document. Not checked: the other units, the status line, the questions. The findings are printed,
each with the part file and the line in it; <document>.check.csv is not written or changed.

The kind of document is its file name (docs/skill-conventions.md, section 14):
  as-is.md          as above
  to-be-model.md    the shared design of a subject area: it must cover every row of the subject area
                    (AD-31), cited or under 'Not described'; every T, M, H and S item says 'Used by a
                    tab: yes' or 'no' (else item_without_used_mark), every M and S item has a line that
                    starts 'DAX' (else item_without_dax); its items (T01, T01.C03, R01, M01, H01, S01) are
                    read, and an identifier used twice or a measure defined twice is duplicate_item, an
                    item of the wrong form malformed_item. 'Added for: <dashboard>/<tab>' is counted. The
                    status may also be 'Status: changed since review <date> (added for <dashboard>/<tab>)'.
                    --unit works as for as-is.md.
  to-be-tab.md      the design of one tab, found by its folder artifacts/dashboards/<dashboard>/<tab>/,
                    against fsd_items.csv, matches.csv and decisions.csv beside it: an item that needs
                    data and is neither under 'Fields' (with a 'From:' line) nor under 'Unresolved
                    fields' (with a reason) is field_not_covered; a confirmed column not on a 'Match:'
                    line of its field is match_not_cited; an item of a shared design defined here is
                    item_in_tab_design; a [model:<area-folder>#<identifier>] that names no item of
                    artifacts/subject-areas/<area-folder>/to-be-model.md is unknown_model_item.
                    Citations name rows of the whole Knowledge Base.
  test-plan.md      beside either design: a test without its eight lines in order is malformed_test; an
                    item of the design (T, R, M, H, S; or a field or P item of a tab) that no test names
                    on its 'Tests:' line is item_not_tested; a [test:<area-folder>#TEST-<nnn>] that
                    names no test is unknown_test; a [model:...] that names nothing unknown_model_item.

Exit codes: 0 no finding; 3 findings; 2 wrong usage or a missing input, nothing written. With --unit,
2 also when the subject area has no such unit, or the unit has no part file yet."""


def _counts(pairs):
    counts = {}
    for key in pairs:
        counts[key] = counts.get(key, 0) + 1
    return counts


def _braces(counts):
    return "{%s}" % ", ".join("%s=%d" % item for item in counts.items())


def views_folder(document):
    """artifacts/shared-views for a document in artifacts/subject-areas/<area>/, or for a view's own description,
    artifacts/shared-views/vw_<name>/vw_<name>.md."""
    if kb_views.is_view(document):
        return os.path.dirname(os.path.dirname(os.path.abspath(document)))
    up = os.path.dirname(os.path.dirname(os.path.abspath(document)))
    return os.path.join(os.path.dirname(up), SHARED_VIEWS)


def view_citations(document, text):
    """The rows cited by the views that the text names as [view:<name>]: they count as covered in a shared
    design, whose model tables read those views (AD-36)."""
    found = set()
    folder = views_folder(document)
    for name in sorted(set(VIEW_NAME.findall(text))):
        path = kb_views.view_path(folder, name)
        if os.path.isfile(path):
            with open(path, "rb") as handle:
                for line in kb_assemble.decode(handle.read()).split("\n"):
                    found.update(row_id for row_id, _, _ in find_citations(line) if row_id is not None)
    return found


def _check_unit(paths, document, unit, area, used=False):
    """check-doc --unit: the part files of one unit against that unit. Reads the parts; writes nothing.
    With used (a shared design, section 14.2), the rows to cover are the same: every row (AD-31)."""
    if not os.path.basename(document).endswith(".md"):
        raise Stop("the document's name must end in .md: %s" % document)
    parts_folder = document[:-3] + ".parts"
    if not os.path.isdir(parts_folder):
        raise Stop("there is no parts folder %s, so the unit %s has no part file yet." % (parts_folder, unit))
    try:
        names = sorted(n for n in os.listdir(parts_folder)
                       if n.endswith(".md") and os.path.isfile(os.path.join(parts_folder, n)))
        texts = []
        for name in names:
            with open(os.path.join(parts_folder, name), "rb") as handle:
                texts.append(kb_assemble.decode(handle.read()))
        existing = None
        if os.path.isfile(document):
            with open(document, "rb") as handle:
                existing = kb_assemble.decode(handle.read())
    except OSError as error:
        raise Stop("cannot read the inputs: %s" % error)
    head = texts[0] if texts else ""       # the opening part names the subject area, as the document does
    db = kb_store.open_database(paths)
    try:
        area_id, area_name, how = find_area(db, document, existing if existing is not None else head, area)
    finally:
        db.close()
    db = kb_areas.open_area(paths, area_id)
    try:
        known = known_rows(db)
        required = [row for row in (area_used_rows(db) if used else area_required_rows(db)) if row[2] == unit]
        unit_texts = area_unit_texts(db)
    finally:
        db.close()
    if unit not in unit_texts:
        raise Stop("the subject area \"%s\" has no unit %s. The command units lists them." % (area_name, unit))
    mine = [(name, text) for name, text in zip(names, texts)
            if unit_of_part(kb_assemble.unit_of(name), unit_texts) == unit]
    joined = kb_assemble.join([name for name, _ in mine], [text for _, text in mine])
    if not joined.parts:
        raise Stop("the unit %s has no part file yet in %s (it is named <nnn>-%s.md)." % (unit, parts_folder, unit))
    # Rows listed as not described, in whichever part holds that section, count as covered.
    listed = set()
    section = ""
    for line in kb_assemble.join(names, texts).text.split("\n"):
        if line.startswith("## ") or line.startswith("# "):
            section = kb_assemble.section_title(line)
        elif same_ignoring_case(section, NOT_DESCRIBED):
            listed.update(row_id for row_id, _, _ in find_citations(line) if row_id is not None)
    answered = kb_assemble.answered_questions(existing) if existing is not None else {}
    closed = kb_assemble.answered_questions(existing, FINDINGS) if existing is not None else {}
    result = check(joined.text, required, known, False, joined.unit_of_line, unit_texts,
                   whole=False, answered=answered, covered_elsewhere=listed,
                   described_elsewhere=view_citations(document, joined.text), closed=closed)
    # Where a line of the joined text is: the part file, and the line in that file.
    place = {}
    for name, first, last in joined.parts:
        lines = kb_assemble.lines_of(dict(mine)[name])
        skipped = 0
        while skipped < len(lines) and is_blank(lines[skipped]):
            skipped += 1
        for number in range(first, last + 1):
            place[number] = (name, number - first + 1 + skipped)
    by_kind = _counts(f[0] for f in result.findings if f[0] not in WARNINGS)
    warnings_by_kind = _counts(f[0] for f in result.findings if f[0] in WARNINGS)
    print("unit:       %s of %s (%s)" % (unit, area_name, how))
    print("parts:      %s" % ", ".join(name for name, _, _ in joined.parts))
    print("required:   %d rows%s; covered: %d (%d only listed as not described)"
          % (result.rows_required, "", result.rows_covered, result.rows_not_described))
    print("citations:  %d [kb:...] checked, %d [answer:...] checked" % (result.citations_checked, result.answer_citations_checked))
    print("quotes:     %d texts between backticks or fence lines compared with the units" % result.quotes_checked)
    print("findings:   %d%s" % (result.failing(), " " + _braces(by_kind) if by_kind else ""))
    print("warnings:   %d%s" % (result.warnings(), " " + _braces(warnings_by_kind) if warnings_by_kind else ""))
    for finding in result.findings:
        where = "%s line %d" % place[int(finding[3])] if finding[3] else "no line"
        print("  %-28s %s: %s%s" % (finding[0], where, OPEN + finding[1] + "] " if finding[1] else "", finding[5]))
    print("note:       only this unit's part was checked; %s.check.csv was not written." % os.path.basename(document))
    return 0 if result.passed() else 3


def read_document(document):
    """The document's text, and the part of every line when the document is exactly its parts joined with its
    own answers: (text, unit_of_line or None, whether a parts folder is there and the document differs)."""
    file_name = os.path.basename(document)
    base = file_name[:-3] if file_name.endswith(".md") else file_name
    folder = os.path.dirname(document)
    try:
        with open(document, "rb") as handle:
            text = kb_assemble.decode(handle.read())
        # The part of a line is known when the document is exactly its parts, joined, with its own answers.
        unit_of_line = None
        parts_differ = False
        parts_folder = os.path.join(folder, base + ".parts")
        if os.path.isdir(parts_folder):
            names = sorted(n for n in os.listdir(parts_folder)
                           if n.endswith(".md") and os.path.isfile(os.path.join(parts_folder, n)))
            texts = []
            for name in names:
                with open(os.path.join(parts_folder, name), "rb") as handle:
                    texts.append(kb_assemble.decode(handle.read()))
            joined = kb_assemble.assemble(names, texts, text)
            if joined.text == text:
                unit_of_line = joined.unit_of_line
            else:
                parts_differ = True
    except OSError as error:
        raise Stop("cannot read the inputs: %s" % error)
    return text, unit_of_line, parts_differ


def write_check_file(check_file, result):
    try:
        with open(check_file, "wb") as handle:
            handle.write(kb_matches.render_csv(CHECK_COLUMNS, result.findings).encode("utf-8"))
    except OSError as error:
        raise Stop("cannot write %s: %s" % (check_file, error))


def report(document, result, head, check_file, unit_of_line, parts_differ, unit_texts=None, strangers=True):
    """Prints the summary of a check: the document, the lines of its kind (head), then what every kind prints."""
    by_kind = _counts(f[0] for f in result.findings if f[0] not in WARNINGS)
    warnings_by_kind = _counts(f[0] for f in result.findings if f[0] in WARNINGS)
    print("document:   %s (status: %s)" % (document, result.status))
    for line in head:
        print(line)
    print("quotes:     %s" % ("%d texts between backticks or fence lines compared with the units" % result.quotes_checked
                              if result.units_compared else "not compared with the units"))
    print("findings:   %d%s  -> %s" % (result.failing(), " " + _braces(by_kind) if by_kind else "", check_file))
    print("warnings:   %d%s%s" % (result.warnings(), " " + _braces(warnings_by_kind) if warnings_by_kind else "",
                                  "" if result.warnings() == 0 else "  (listed in the same file; they do not fail the check)"))
    by_unit = {}
    for finding in result.findings:
        by_unit.setdefault(finding[4] or "(no unit)", []).append(finding[0])
    if by_unit:
        print("by unit:")
        for unit, kinds in by_unit.items():
            print("  %-40s %d %s" % (unit, len(kinds), _braces(_counts(kinds))))
    # What the comparison of each part with its unit found, part by part.
    per_unit = {}
    for finding in result.findings:
        if finding[0] in PER_UNIT and finding[4]:
            per_unit.setdefault(finding[4], []).append(finding)
    if per_unit:
        print("each part against its unit:")
        for unit, findings in per_unit.items():
            print("  " + unit)
            for shown, finding in enumerate(findings):
                if shown == SHOWN_PER_UNIT:
                    print("    ... and %d more, in %s" % (len(findings) - SHOWN_PER_UNIT, check_file))
                    break
                if finding[0] == "quote_not_in_unit":
                    what = finding[5][finding[5].index("character for character: ") + 25:]
                else:
                    what = OPEN + finding[1] + "]"
                print("    line %-5s %-25s %s" % (finding[3], finding[0], what[:110] + " ..." if len(what) > 110 else what))
    if unit_of_line is not None and strangers and unit_texts is not None:
        # A part named after no unit was not compared: say so, in case a unit was renamed.
        named = []
        for part in unit_of_line:
            if unit_of_part(part, unit_texts) is None and part not in FIXED_PARTS and part not in named:
                named.append(part)
        if named:
            print("note:       parts that are named after no unit of this subject area and were not compared with a "
                  "unit: %s. A part is named <nnn>-<unit>.md after a unit that the command units lists."
                  % ", ".join(named))
    if parts_differ:
        print("note:       the document is not its parts joined, so findings at a line name no unit, and no part was "
              "compared with its unit. Run assemble-doc, then check again.")
    elif unit_of_line is None:
        print("note:       the document has no parts folder, so no part was compared with its unit.")
    base = os.path.basename(document)
    answers_file = os.path.join(os.path.dirname(document), (base[:-3] if base.endswith(".md") else base) + ".answers.md")
    if os.path.isfile(answers_file):
        print("note:       %s is not read: an answer is looked for in the document's own 'Answered questions' section. "
              "Run fold-answers to put the file's answers there." % answers_file)


def common_head(result):
    """The lines every kind of document prints about its citations, questions and findings."""
    head = ["citations:  %d [kb:...] checked, %d [answer:...] checked%s"
            % (result.citations_checked, result.answer_citations_checked,
               ", %d [finding:...] checked" % result.finding_citations_checked
               if result.has_findings or result.finding_citations_checked else ""),
            "questions:  %d open, %d answered" % (result.open_questions, result.answered_questions)]
    if result.has_findings:
        head.append("raised:     %d findings open, %d closed (the document's own findings, F<n>; an open one does not "
                    "fail the check)" % (result.open_findings, result.closed_findings))
    return head


def command_check_doc(argv):
    argv = list(argv)
    if kb_store.take_flag(argv, "--help") or kb_store.take_flag(argv, "-h"):
        print(HELP)
        return 0
    paths = kb_store.Paths.take(argv)
    area = kb_store.take_option(argv, "--area")
    required_file = kb_store.take_option(argv, "--required")
    only_unit = kb_store.take_option(argv, "--unit")
    document = None
    for argument in argv:
        if argument.startswith("--"):
            raise Stop("unknown option '%s'. Run: python tools/kb.py check-doc --help" % argument)
        if document is not None:
            raise Stop("more than one document given: '%s' and '%s'" % (document, argument))
        document = argument
    if document is None:
        raise Stop("no document given. Run: python tools/kb.py check-doc --help")
    file_name = os.path.basename(document)
    base = file_name[:-3] if file_name.endswith(".md") else file_name
    if base in DESIGN_DOCUMENTS:
        import kb_designs   # here, because it builds on this module
        return kb_designs.check_design(paths, document, base, area, required_file, only_unit)
    here = os.path.dirname(os.path.abspath(document))
    if os.path.basename(here) == SHARED_VIEWS or (os.path.basename(here) == kb_views.OLD_QUESTIONS
                                                  and os.path.basename(os.path.dirname(here)) == SHARED_VIEWS):
        raise Stop("%s is in the layout before Story 10.8: a view's files are in a folder of their own, "
                   "artifacts/shared-views/vw_<name>/. Run: python tools/kb.py shared-views (it moves them)" % document)
    if kb_views.is_questions(document):
        # A view's questions file is checked with its view (AD-38).
        document = os.path.join(here, os.path.basename(here) + ".md")
    if kb_views.is_view(document):
        import kb_designs
        return kb_designs.check_design(paths, document, kb_designs.VIEW, area, required_file, only_unit)
    if only_unit is not None:
        if required_file is not None:
            raise Stop("--unit and --required cannot be given together.")
        return _check_unit(paths, document, only_unit, area)
    if not os.path.isfile(document):
        raise Stop("the document %s was not found." % document)
    text, unit_of_line, parts_differ = read_document(document)
    review_log = os.path.isfile(document + ".review.csv")
    check_file = document + ".check.csv"
    required = read_required(required_file) if required_file is not None else None

    db = kb_store.open_database(paths)
    try:
        area_id, area_name, how = find_area(db, document, text, area)
    finally:
        db.close()
    db = kb_areas.open_area(paths, area_id)
    try:
        known = known_rows(db)
        if required is None:
            required = area_required_rows(db)
        unit_texts = area_unit_texts(db)
    finally:
        db.close()

    result = check(text, required, known, review_log, unit_of_line, unit_texts)
    progress_gaps(document, list(unit_texts), result)
    write_check_file(check_file, result)
    head = ["area:       %s (%s)" % (area_name, how),
            "required:   %d rows" % result.rows_required,
            "covered:    %d rows (%d only listed as not described)" % (result.rows_covered, result.rows_not_described)]
    report(document, result, head + common_head(result), check_file, unit_of_line, parts_differ, unit_texts)
    return 0 if result.passed() else 3
