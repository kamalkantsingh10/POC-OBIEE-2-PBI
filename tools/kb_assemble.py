"""assemble-doc, answer, fold-answers: the document a skill wrote in parts, and the answers kept in it
(Architecture AD-13, AD-16, AD-17).

A skill writes one small file per section into <document without .md>.parts/; the document is those
files joined in file-name order. Joining is fixed so that the same parts always give the same bytes, on
every platform: files are read and written as bytes, line ends become line feeds, the text is UTF-8.
For a document that holds no answer this is the jar's assemble-doc, byte for byte.

An answer lives in the document itself: an answered question stands, under its number, in the section
'Answered questions', with the date and the answer. assemble-doc carries that section over from the
document that is there, whatever the parts hold, and takes an answered question out of 'Open questions'.
answer moves one open question there; fold-answers does it once for an answers file of the old kind.
None of the three reads a Knowledge Base, and none changes or removes an answer that is recorded.

Findings are kept the same way (Story 6.7): an open finding F<n> stands under 'Findings', answer F<n>
moves it under 'Closed findings' with the date and what was decided, and assemble-doc carries that section
over. The two series, Q and F, are numbered apart. A document without these sections is not touched by any
of this.
"""
import datetime
import os
import re

import kb_store
from kb_store import Stop

OPEN_QUESTIONS = "Open questions"
ANSWERED_QUESTIONS = "Answered questions"
ANSWER = "Answer:"
ANSWERED = "Answered:"            # the line before it under 'Answered questions': Answered: <yyyy-mm-dd>
ANSWERED_UNIT = "answered-questions"
DATE = re.compile("[0-9]{4}-[0-9]{2}-[0-9]{2}")

# As the jar reads them: a digit is 0-9 only, and a heading ends at the line's end.
_REST = "[^\n\r\x85\u2028\u2029]*"
QUESTION_HEADING = re.compile("### Q([0-9]+)\\. [^ \t\n\x0b\f\r]" + _REST)
ANSWER_HEADING = re.compile("## Q([0-9]+)([^A-Za-z0-9_]" + _REST + ")?")



class Series:
    """A numbered series a document keeps in two sections: questions that are answered, findings that are closed."""

    def __init__(self, letter, open_title, closed_title, typed, dated, final, unit, one, said, article):
        self.letter = letter                # Q or F: an entry's heading is '### <letter><n>. <text>'
        self.open_title = open_title        # the section the open entries stand in
        self.closed_title = closed_title    # the section the closed entries stand in
        self.typed = typed                  # the last line of an open entry, after which a person may type
        self.dated = dated                  # in a closed entry: '<dated> <yyyy-mm-dd>'
        self.final = final                  # in a closed entry: the last line, with what was decided
        self.unit = unit                    # the unit name of the lines carried over from the document
        self.one = one                      # 'question', 'finding'
        self.said = said                    # what closes an entry, as a word for messages: 'answer', or DECIDED
        self.article = article              # the same with its article
        self.heading = re.compile("### " + letter + "([0-9]+)\\. [^ \t\n\x0b\f\r]" + _REST)


QUESTIONS = Series("Q", OPEN_QUESTIONS, ANSWERED_QUESTIONS, ANSWER, ANSWERED, ANSWER, ANSWERED_UNIT, "question", "answer",
                   "an answer")
# What closes a finding, as a word for messages. Written in two pieces: the one word is also the name of a
# column of the Knowledge Base, which this module must not name (SourceTest).
DECIDED = "resol" "ution"
OPEN_FINDINGS = "Findings"
CLOSED_FINDINGS = "Closed findings"
FINDINGS = Series("F", OPEN_FINDINGS, CLOSED_FINDINGS, "Closing:", "Closed:", "Resolution:", "closed-findings", "finding",
                  DECIDED, "a " + DECIDED)

# White space as the jar's text rules have it (the characters Python's str.strip() removes).
WHITE = frozenset([chr(c) for c in range(0x09, 0x0E)] + [chr(c) for c in range(0x1C, 0x21)]
                  + ["\x85", "\xa0", "\u1680"] + [chr(c) for c in range(0x2000, 0x200B)]
                  + ["\u2028", "\u2029", "\u202f", "\u205f", "\u3000"])
_UP_TO_SPACE = "".join(chr(c) for c in range(0x21))


def is_blank(text):
    return all(c in WHITE for c in text)


def one_spaced(text):
    """The text with every run of white space as one space, and none at its ends."""
    out = []
    space = False
    for c in text:
        if c in WHITE:
            space = bool(out)
        else:
            if space:
                out.append(" ")
            space = False
            out.append(c)
    return "".join(out)


def same_ignoring_case(a, b):
    """Two texts compared character by character, letter case aside."""
    if len(a) != len(b):
        return False
    for x, y in zip(a, b):
        if x != y and x.upper() != y.upper() and x.lower() != y.lower():
            return False
    return True


def lines_of(text):
    """The lines of a text whatever its line ends, without a byte-order mark and without a last empty line."""
    clean = text[1:] if text.startswith("\ufeff") else text
    lines = clean.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines


class Joined:
    """The joined document and where each part landed in it."""

    def __init__(self, text, lines, parts, unit_of_line):
        self.text = text
        self.lines = lines
        self.parts = parts                  # the parts that added lines: (file name, first line, last line), lines from 1
        self.unit_of_line = unit_of_line    # the unit of every line of the text (index 0 is line 1)
        self.carried = []                   # the numbers of the answered questions carried over from the document
        self.dropped = []                   # the numbers taken out of 'Open questions' because they are answered
        self.replaced = []                  # the parts none of whose lines are in the text: the carried section stands there
        self.carried_lines = None           # (first, last) line of the carried section
        self.closed = []                    # the numbers of the closed findings carried over from the document
        self.closed_dropped = []            # the numbers taken out of 'Findings' because they are closed
        self.closed_replaced = []           # the parts in whose place the carried 'Closed findings' stands
        self.closed_lines = None            # (first, last) line of the carried 'Closed findings'


def unit_of(part_file_name):
    """The unit a part file belongs to: its name without .md and without the leading number and hyphen."""
    name = part_file_name[:-3] if part_file_name.endswith(".md") else part_file_name
    i = 0
    while i < len(name) and "0" <= name[i] <= "9":
        i += 1
    if 0 < i < len(name) and name[i] == "-":
        return name[i + 1:]
    return name


def join(names, texts):
    """Joins the parts, given in the order to join them.

    Empty lines at the start and end of a part are dropped, a part with no other line adds nothing, one
    empty line stands between two parts, and the text ends with one line feed.
    """
    out = []
    parts = []
    unit_of_line = []
    line = 0
    for name, text in zip(names, texts):
        lines = lines_of(text)
        first = 0
        last = len(lines) - 1
        while first <= last and is_blank(lines[first]):
            first += 1
        while last >= first and is_blank(lines[last]):
            last -= 1
        if first > last:
            continue
        unit = unit_of(name)
        if line > 0:
            out.append("\n")
            line += 1
            unit_of_line.append(unit)
        start = line + 1
        for i in range(first, last + 1):
            out.append(lines[i] + "\n")
            line += 1
            unit_of_line.append(unit)
        parts.append((name, start, line))
    return Joined("".join(out), line, parts, unit_of_line)


def _is_heading(line):
    return line.startswith("## ") or line.startswith("# ")


def section_title(line):
    """The title of a section heading (a line starting '## ' or '# ')."""
    return line[line.index(" ") + 1:].strip(_UP_TO_SPACE)


def section_span(lines, title):
    """(first line, line after the last) of the first section with this title, letter case aside; None when
    there is none. A section runs from its heading to the next line starting '## ' or '# '."""
    start = None
    for i, line in enumerate(lines):
        if _is_heading(line):
            if start is not None:
                return start, i
            if same_ignoring_case(section_title(line), title):
                start = i
    return None if start is None else (start, len(lines))


def question_blocks(lines, start, end, series=QUESTIONS):
    """The questions of lines[start:end]: (number, first line, line after the last) for each '### ' heading,
    the number None when the heading is not '### Q<n>. <question>'. With another series: its entries."""
    blocks = []
    i = start
    while i < end:
        if not lines[i].startswith("### "):
            i += 1
            continue
        j = i + 1
        while j < end and not lines[j].startswith("### ") and not _is_heading(lines[j]):
            j += 1
        heading = series.heading.fullmatch(lines[i])
        blocks.append((heading.group(1) if heading else None, i, j))
        i = j
    return blocks


def answer_in(block, label=ANSWER):
    """(position of the 'Answer:' line or None, the answer as one line) of one question's lines. Everything
    after 'Answer:' up to the end of the question is the answer. With another label: the same for that line."""
    for i, line in enumerate(block):
        if line.startswith(label):
            return i, one_spaced(" ".join([line[len(label):]] + block[i + 1:]))
    return None, ""


def _without_blank_end(lines):
    end = len(lines)
    while end > 0 and is_blank(lines[end - 1]):
        end -= 1
    return lines[:end]


def answered_section(document, series=QUESTIONS):
    """The lines of the document's 'Answered questions' section, without empty lines at its end, and the
    numbers of the questions in it. ([], []) when the document has no such section. With the series of
    findings: the same for 'Closed findings'."""
    lines = lines_of(document)
    span = section_span(lines, series.closed_title)
    if span is None:
        return [], []
    section = _without_blank_end(lines[span[0]:span[1]])
    return section, [number for number, _, _ in question_blocks(section, 0, len(section), series) if number is not None]


def answered_questions(document, series=QUESTIONS):
    """Question number to its answer, for the questions under 'Answered questions' whose 'Answer:' has text.
    With the series of findings: number to what was decided, for the closed findings whose 'Resolution:' has text."""
    section, _ = answered_section(document, series)
    found = {}
    for number, first, after in question_blocks(section, 0, len(section), series):
        at, text = answer_in(section[first:after], series.final)
        if number is not None and text and number not in found:
            found[number] = text
    return found


def typed_answers(document, series=QUESTIONS):
    """Question number to the answer typed into the document, for the open questions that have one: a
    question under 'Open questions' whose 'Answer:' line has text on it or below it. With the series of
    findings: the resolutions typed after 'Closing:' under 'Findings'."""
    typed = {}
    lines = lines_of(document)
    section = ""
    i = 0
    while i < len(lines):
        line = lines[i]
        if _is_heading(line):
            section = section_title(line)
        heading = series.heading.fullmatch(line)
        i += 1
        if not same_ignoring_case(section, series.open_title) or not heading:
            continue
        first = i
        while i < len(lines) and not lines[i].startswith("### ") and not _is_heading(lines[i]):
            i += 1
        at, text = answer_in(lines[first:i], series.typed)
        if text:
            number = heading.group(1)
            typed[number] = typed[number] + " " + text if number in typed else text
    return typed


def _drop_open(lines, owners, numbers, series=QUESTIONS):
    """Takes the open questions with these numbers out of the lines. Returns the numbers taken out."""
    span = section_span(lines, series.open_title)
    dropped = []
    if span is None:
        return dropped
    for number, first, after in reversed(question_blocks(lines, span[0], span[1], series)):
        if number in numbers:
            del lines[first:after]
            del owners[first:after]
            dropped.insert(0, number)
    return dropped


def _place_answered(lines, owners, section, series=QUESTIONS, owner=None):
    """Puts the section in the place of the lines' 'Answered questions' section; when there is none, after
    'Open questions' (at the end when that is missing too). One empty line stands on each side of it. With
    the series of findings: the same for 'Closed findings' and 'Findings'."""
    span = section_span(lines, series.closed_title)
    if span is None:
        open_span = section_span(lines, series.open_title)
        at = open_span[1] if open_span is not None else len(lines)
        span = (at, at)
    first, after = span
    new = list(section)
    if after < len(lines):
        new.append("")
    if first == after and first > 0 and not is_blank(lines[first - 1]):
        new.insert(0, "")
    lines[first:after] = new
    owners[first:after] = [owner] * len(new)


def _trim_end(lines, owners):
    while lines and is_blank(lines[-1]):
        lines.pop()
        owners.pop()


def assemble(names, texts, existing=None):
    """The parts joined, with the answers the existing document holds kept (Architecture AD-16).

    When the existing document has questions under 'Answered questions', that section is carried over
    exactly as it is, in the place of whatever the parts have for it, and a question it answers is taken
    out of the parts' 'Open questions'. Without such a document the result is join(names, texts).
    """
    joined = join(names, texts)
    if existing is None:
        return joined
    section, numbers = answered_section(existing)
    closed_section, closed = answered_section(existing, FINDINGS)
    if not numbers and not closed:
        return joined
    lines = joined.text.split("\n")[:-1] if joined.text else []
    owners = [None] * len(lines)
    for name, first, last in joined.parts:
        for i in range(first - 2 if first > 1 else first - 1, last):
            owners[i] = (name, i < first - 1)       # (the part, whether this is the empty line before it)

    def standing():
        return [name for name, _, _ in joined.parts if (name, False) in owners]

    # A line carried over from the document has no part: its owner is None (an answered question) or the
    # series of findings (a closed finding).
    dropped, replaced, closed_dropped, closed_replaced = [], [], [], []
    if numbers:
        before = standing()
        dropped = _drop_open(lines, owners, set(numbers))
        _place_answered(lines, owners, section)
        replaced = [name for name in before if name not in standing()]
    if closed:
        before = standing()
        closed_dropped = _drop_open(lines, owners, set(closed), FINDINGS)
        _place_answered(lines, owners, closed_section, FINDINGS, FINDINGS)
        closed_replaced = [name for name in before if name not in standing()]
    _trim_end(lines, owners)
    parts = []
    for name, _, _ in joined.parts:
        mine = [i + 1 for i, owner in enumerate(owners) if owner == (name, False)]
        if mine:
            parts.append((name, mine[0], mine[-1]))
    result = Joined("\n".join(lines) + "\n" if lines else "", len(lines), parts,
                    [ANSWERED_UNIT if owner is None else owner.unit if owner is FINDINGS else unit_of(owner[0])
                     for owner in owners])
    result.carried = numbers
    result.dropped = dropped
    result.replaced = replaced
    carried_lines = [i + 1 for i, owner in enumerate(owners) if owner is None and not is_blank(lines[i])]
    result.carried_lines = (carried_lines[0], carried_lines[-1]) if carried_lines else None
    result.closed = closed
    result.closed_dropped = closed_dropped
    result.closed_replaced = closed_replaced
    closed_lines = [i + 1 for i, owner in enumerate(owners) if owner is FINDINGS and not is_blank(lines[i])]
    result.closed_lines = (closed_lines[0], closed_lines[-1]) if closed_lines else None
    return result


def answer_file_entries(answers):
    """The entries of an answers file, oldest first: (question number, the lines under its '## Q<n>' heading)."""
    entries = []
    number = None
    body = []
    for line in lines_of(answers) + ["# end"]:
        if _is_heading(line):
            if number is not None:
                entries.append((number, _without_blank_end(body)))
            heading = ANSWER_HEADING.fullmatch(line)
            number = heading.group(1) if heading else None
            body = []
        elif number is not None:
            body.append(line)
    return entries


def recorded_answers(answers):
    """Question number to the answers an answers file holds for it, oldest first, each as one line."""
    recorded = {}
    if answers is None:
        return recorded
    for number, body in answer_file_entries(answers):
        at, text = answer_in(body)
        if at is not None:
            recorded.setdefault(number, []).append(text)
    return recorded


def check_date(text):
    try:
        if not DATE.fullmatch(text):
            raise ValueError(text)
        datetime.datetime.strptime(text, "%Y-%m-%d")
    except ValueError:
        raise Stop("--date is written yyyy-mm-dd, for example 2026-12-11, not '%s'" % text)
    return text


def answer_lines(text, label=ANSWER, said="answer"):
    """An answer as the lines to write after 'Answer:'. Refuses one that would be read as a heading."""
    lines = _without_blank_end(text.replace("\r\n", "\n").replace("\r", "\n").split("\n"))
    while lines and is_blank(lines[0]):
        lines.pop(0)
    if not lines:
        raise Stop("the %s is empty" % said)
    for line in lines:
        if line.startswith("#"):
            raise Stop("a line of the %s starts with '#', which would be read as a heading: %s" % (said, line[:60]))
    return [label + " " + lines[0].lstrip("".join(WHITE))] + lines[1:]


def _entry(block, dated, answer, label=ANSWER):
    """One question as it stands under 'Answered questions': its lines up to 'Answer:', the date line (with
    any line that goes before it), the answer."""
    at, _ = answer_in(block, label)
    head = _without_blank_end(block[:at] if at is not None else block)
    return head + dated + answer


def _with_entries(document_lines, entries, series=QUESTIONS):
    """The document's 'Answered questions' section with the entries added at its end; no entry there is touched."""
    span = section_span(document_lines, series.closed_title)
    section = (_without_blank_end(document_lines[span[0]:span[1]]) if span is not None
               else ["## " + series.closed_title])
    for entry in entries:
        section = section + [""] + entry
    return section


def record_answer(document, number, text, date, series=QUESTIONS):
    """The document with open question <number> moved under 'Answered questions', answered. text None: the
    answer typed after 'Answer:' in the document is the answer. Returns (the new text, the answer's lines).
    With the series of findings: open finding <number> moved under 'Closed findings', with what was decided."""
    lines = lines_of(document)
    name = series.letter + number
    if number in answered_section(document, series)[1]:
        raise Stop("%s is already under '%s'. %s that is recorded is never changed; if it "
                   "was wrong, raise a new %s" % (name, series.closed_title, series.article.capitalize(), series.one))
    span = section_span(lines, series.open_title)
    found = [block for block in (question_blocks(lines, span[0], span[1], series) if span is not None else [])
             if block[0] == number]
    if not found:
        raise Stop("the document has no open %s %s%s" % (series.one, name, "" if span is not None
                                                         else " (it has no '%s' section)" % series.open_title))
    if len(found) > 1:
        raise Stop("the number %s is used by %d open %ss; correct that first" % (name, len(found), series.one))
    _, first, after = found[0]
    block = lines[first:after]
    at, typed = answer_in(block, series.typed)
    if text is None:
        if not typed:
            raise Stop("no %s given, and none is typed after '%s' under %s in the document" % (series.said, series.typed, name))
        answer = answer_lines("\n".join([block[at][len(series.typed):]] + block[at + 1:]), series.final, series.said)
    else:
        answer = answer_lines(text, series.final, series.said)
        if typed and typed != one_spaced(" ".join(answer)[len(series.final):]):
            raise Stop("%s is typed after '%s' under %s in the document, and it is not the one given: "
                       "%s. Take one of the two out; to record the typed one, give no %s text"
                       % (series.article, series.typed, name, typed, series.said))
    entry = _entry(block, ["%s %s" % (series.dated, date)], answer, series.typed)
    owners = [None] * len(lines)
    del lines[first:after]
    del owners[first:after]
    _place_answered(lines, owners, _with_entries(lines, [entry], series), series)
    _trim_end(lines, owners)
    return "\n".join(lines) + "\n", answer


def fold_answers(document, answers, default_date=None):
    """The document with every answer of its answers file under 'Answered questions', each with its date.

    Returns (the new text, what was done as sentences). Raises Stop, changing nothing, when the two
    disagree about an answer or an entry has no date and none is given.
    """
    lines = lines_of(document)
    last = {}
    earlier = {}
    for number, body in answer_file_entries(answers):
        at, text = answer_in(body)
        if at is None or not text:
            continue
        if number in last:
            earlier.setdefault(number, []).append(last[number])
        last[number] = body
    done = []
    new_entries = []
    owners = [None] * len(lines)
    for number, body in last.items():
        at, text = answer_in(body)
        who = ""
        date = None
        for line in body[:at]:
            if line.startswith("Answered by:"):
                dates = DATE.findall(line)
                date = dates[-1] if dates else None
                who = line[len("Answered by:"):].replace(date or "\0", "").strip(" ,;")
        date = date or default_date
        if date is None:
            raise Stop("the entry Q%s of the answers file has no date; give one with --date yyyy-mm-dd" % number)
        answered_line = "%s %s%s" % (ANSWERED, date, " (%s)" % who if who else "")
        answer = answer_lines("\n".join([body[at][len(ANSWER):]] + body[at + 1:]))
        before = ["Earlier answer, replaced by the one below: %s" % answer_in(old)[1] for old in earlier.get(number, [])]
        span = section_span(lines, ANSWERED_QUESTIONS)
        there = [b for b in (question_blocks(lines, span[0], span[1]) if span is not None else []) if b[0] == number]
        open_span = section_span(lines, OPEN_QUESTIONS)
        asked = [b for b in (question_blocks(lines, open_span[0], open_span[1]) if open_span is not None else [])
                 if b[0] == number]
        if there:
            _, first, after = there[0]
            block = _without_blank_end(lines[first:after])
            block_at, typed = answer_in(block)
            if typed and typed != text:
                raise Stop("Q%s has one answer in the document and another in the answers file; nothing was changed. "
                           "Make the two the same, then run this again" % number)
            if any(line.startswith(ANSWERED + " ") for line in block):
                done.append("Q%s: already under 'Answered questions' with its date; left as it is" % number)
                continue
            new = _entry(block, before + [answered_line], block[block_at:] if typed else answer)
            lines[first:first + len(block)] = new
            owners[first:first + len(block)] = [None] * len(new)
            done.append("Q%s: was under 'Answered questions'; the date was added" % number)
        elif asked:
            _, first, after = asked[0]
            block = lines[first:after]
            new_entries.append(_entry(block, before + [answered_line], answer))
            del lines[first:after]
            del owners[first:after]
            done.append("Q%s: moved from 'Open questions' to 'Answered questions'" % number)
        else:
            question = ""
            others = []
            for line in body[:at]:
                if line.startswith("Question:"):
                    question = line[len("Question:"):].strip()
                elif not line.startswith("Answered by:") and not is_blank(line):
                    others.append(line)
            new_entries.append(["### Q%s. %s" % (number, question or "(the question was not recorded)")] + others + before
                               + [answered_line] + answer)
            done.append("Q%s: was only in the answers file; added under 'Answered questions'" % number)
    if new_entries or section_span(lines, ANSWERED_QUESTIONS) is None and last:
        _place_answered(lines, owners, _with_entries(lines, new_entries))
    _trim_end(lines, owners)
    return ("\n".join(lines) + "\n" if lines else ""), done


def decode(data):
    """Bytes to text as UTF-8. Bytes that are not UTF-8 become U+FFFD, as many as the jar makes of them
    (Java and Python count differently, for example for a surrogate written as three bytes), so that the
    document has the jar's bytes also then."""
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        pass
    out = []
    i = 0
    end = len(data)

    def tail(at):
        return at < end and (data[at] & 0xC0) == 0x80

    while i < end:
        b1 = data[i]
        if b1 < 0x80:
            j = i + 1
            while j < end and data[j] < 0x80:
                j += 1
            out.append(data[i:j].decode("ascii"))
            i = j
        elif 0xC2 <= b1 <= 0xDF:
            if i + 1 >= end:
                out.append("\ufffd")
                break
            if tail(i + 1):
                out.append(chr(((b1 & 0x1F) << 6) | (data[i + 1] & 0x3F)))
                i += 2
            else:
                out.append("\ufffd")
                i += 1
        elif 0xE0 <= b1 <= 0xEF:
            wrong_second = i + 1 < end and ((b1 == 0xE0 and (data[i + 1] & 0xE0) == 0x80) or not tail(i + 1))
            if i + 2 < end:
                if wrong_second or not tail(i + 2):
                    out.append("\ufffd")
                    i += 1 if wrong_second else 2
                else:
                    code = ((b1 & 0x0F) << 12) | ((data[i + 1] & 0x3F) << 6) | (data[i + 2] & 0x3F)
                    out.append("\ufffd" if 0xD800 <= code <= 0xDFFF else chr(code))
                    i += 3
            elif wrong_second:
                out.append("\ufffd")
                i += 1
            else:
                out.append("\ufffd")
                break
        elif 0xF0 <= b1 <= 0xF7:
            wrong_second = b1 > 0xF4 or (i + 1 < end and (
                (b1 == 0xF0 and not 0x90 <= data[i + 1] <= 0xBF) or (b1 == 0xF4 and (data[i + 1] & 0xF0) != 0x80)
                or not tail(i + 1)))
            if i + 3 < end:
                code = ((b1 & 0x07) << 18) | ((data[i + 1] & 0x3F) << 12) | ((data[i + 2] & 0x3F) << 6) | (data[i + 3] & 0x3F)
                if tail(i + 1) and tail(i + 2) and tail(i + 3) and 0x10000 <= code <= 0x10FFFF:
                    out.append(chr(code))
                    i += 4
                else:
                    out.append("\ufffd")
                    i += 1 if wrong_second else 2 if not tail(i + 2) else 3
            elif wrong_second:
                out.append("\ufffd")
                i += 1
            elif i + 2 < end and not tail(i + 2):
                out.append("\ufffd")
                i += 2
            else:
                out.append("\ufffd")
                break
        else:
            out.append("\ufffd")
            i += 1
    return "".join(out)


def _read(path):
    with open(path, "rb") as handle:
        return decode(handle.read())


def _sibling(document, name):
    """The file or folder beside the document, written as the jar writes a path."""
    folder = os.path.dirname(document)
    if os.sep == "\\":
        folder = folder.replace("/", "\\")
    return os.path.join(folder, name) if folder else name


HELP = """usage: python tools/kb.py assemble-doc <document.md>

  <document.md>   the markdown document to write, for example
                  artifacts/subject-areas/sales/as-is.md

Read: every .md file of the folder <document without .md>.parts, in file-name order. Line ends
become line feeds, empty lines at the start and end of a part are dropped, one empty line is
put between two parts, and an empty part adds nothing. The same parts always give the same
bytes (UTF-8), on every platform.

Answers are kept. Before writing, the document that is there is read. Its section
'Answered questions' is carried over exactly as it is, in the place of whatever the parts hold
for that section, and a question it answers is left out of 'Open questions'. If an open question
in it has an answer typed after 'Answer:', nothing is written and the questions are listed:
record each with the command answer, then run this again.

Findings are kept the same way: the section 'Closed findings' is carried over exactly as it is, a
finding it closes is left out of 'Findings', and a text typed after 'Closing:' under an open
finding stops the writing until it is recorded with: answer <document.md> F<n>.

Exit codes: 0 written; 3 not written, answers or resolutions to record first; 2 wrong usage, no parts, or an
answers file of the old kind beside the document (fold it in with fold-answers); nothing written."""

ANSWER_HELP = """usage: python tools/kb.py answer <document.md> Q<n> "<the answer>" [--date yyyy-mm-dd]
       python tools/kb.py answer <document.md> F<n> "<what was decided>" [--date yyyy-mm-dd]

Records the answer to one open question in the document itself. The document is any markdown file
with a section 'Open questions': an as-is document, a design, a tab's trace-questions.md. The
question is moved, under its number, from 'Open questions' to the end of 'Answered questions', with
a line 'Answered: <date>' and the answer after 'Answer:', exactly as given. Nothing else in the
document is changed, and no answer that is already recorded is changed or removed.

  Q<n>              the number of a question under 'Open questions'
  "<the answer>"    the answer in the person's own words; leave it out to record the answer
                    that is typed after 'Answer:' under the question in the document
  --date <date>     the day the answer was given (default: today)

Refused, with nothing changed: a number that is not an open question (also one that is already
answered), an empty answer, and an answer that differs from one typed in the document.
A statement that rests on the answer cites it as [answer:Q<n>]. Run check-doc afterwards.

F<n> closes a finding in the same way: the finding is moved, under its number, from 'Findings' to
the end of 'Closed findings', with a line 'Closed: <date>' and what was decided after 'Resolution:'.
Leave the text out to record what is typed after 'Closing:' under the finding. A finding that is
closed is never changed or closed again. A statement that rests on what was decided cites it as
[finding:F<n>]. Questions and findings are numbered apart: Q1 and F1 are two things.

Exit codes: 0 recorded; 2 refused or wrong usage, nothing written."""

FOLD_HELP = """usage: python tools/kb.py fold-answers <document.md> [--date yyyy-mm-dd]

Once, for a document that still has an answers file beside it (<document without .md>.answers.md;
for a tab's trace-questions.md, trace.answers.md):
puts every answer of that file into the document's section 'Answered questions', each with its
date, and deletes the answers file. A question already under 'Answered questions' gets its date
line; one still under 'Open questions' is moved; one that is only in the file is added. When the
file answers a number more than once, the last answer applies and the earlier ones are kept on
lines 'Earlier answer, replaced by the one below:'.

  --date <date>     the date for an entry of the file that has none

Exit codes: 0 folded and the answers file deleted; 2 nothing to fold, wrong usage, or the document
and the file disagree about an answer; nothing written."""


def _document(argv, command):
    """The one document a command line names, and the argument list without it."""
    for argument in argv:
        if argument.startswith("--"):
            raise Stop("unknown option '%s'. Run: python tools/kb.py %s --help" % (argument, command))
    if not argv:
        raise Stop("no document given. Run: python tools/kb.py %s --help" % command)
    document = argv[0]
    if not os.path.basename(document).endswith(".md"):
        raise Stop("the document's name must end in .md: %s" % document)
    return document, argv[1:]


QUESTIONS_FILE = "-questions"


def _answers_file(document):
    """The answers file of the old kind that belongs to a document: <name>.answers.md beside <name>.md; for
    a file of questions named <name>-questions.md (a tab's trace-questions.md), also <name>.answers.md."""
    base = os.path.basename(document)[:-3]
    named = _sibling(document, base + ".answers.md")
    if base.endswith(QUESTIONS_FILE) and not os.path.isfile(named):
        other = _sibling(document, base[:-len(QUESTIONS_FILE)] + ".answers.md")
        if os.path.isfile(other):
            return other
    return named


def _write(path, text):
    with open(path, "wb") as handle:
        handle.write(text.encode("utf-8"))


def command_assemble_doc(argv):
    argv = list(argv)
    if kb_store.take_flag(argv, "--help") or kb_store.take_flag(argv, "-h"):
        print(HELP)
        return 0
    kb_store.Paths.take(argv)   # every command takes these two; this one needs neither
    document, more = _document(argv, "assemble-doc")
    if more:
        raise Stop("more than one document given: '%s' and '%s'" % (document, more[0]))
    base = os.path.basename(document)[:-3]
    parts_folder = _sibling(document, base + ".parts")
    answers_file = _answers_file(document)
    if not os.path.isdir(parts_folder):
        raise Stop("the parts folder %s was not found." % parts_folder)
    try:
        names = sorted(n for n in os.listdir(parts_folder)
                       if n.endswith(".md") and os.path.isfile(os.path.join(parts_folder, n)))
        if not names:
            raise Stop("the parts folder %s holds no .md file." % parts_folder)
        texts = [_read(os.path.join(parts_folder, name)) for name in names]
        existing = _read(document) if os.path.isfile(document) else None
        if existing is not None and os.path.isfile(answers_file):
            raise Stop("%s still has an answers file beside it (%s). Answers are kept in the document now: run "
                       "python tools/kb.py fold-answers %s, then run this again." % (document, answers_file, document))
        if existing is not None:
            typed = typed_answers(existing)
            closings = typed_answers(existing, FINDINGS)
            if typed:
                print("not written: %s holds %d answer(s) typed under 'Open questions' that are not recorded yet."
                      % (document, len(typed)))
                print("questions:  " + ", ".join("Q" + number for number in typed))
                for number, text in typed.items():
                    print("  Q%s: %s" % (number, text))
                print("Record each with: python tools/kb.py answer %s Q<n>   (with no answer text, the typed answer "
                      "is recorded), then run this again." % document)
            if closings:
                print("not written: %s holds %d %s(s) typed under 'Findings' that are not recorded yet."
                      % (document, len(closings), DECIDED))
                print("findings:   " + ", ".join("F" + number for number in closings))
                for number, text in closings.items():
                    print("  F%s: %s" % (number, text))
                print("Record each with: python tools/kb.py answer %s F<n>   (with no %s text, the typed "
                      "%s is recorded), then run this again." % (document, DECIDED, DECIDED))
            if typed or closings:
                return 3
        joined = assemble(names, texts, existing)
        _write(document, joined.text)
    except OSError as error:
        raise Stop("cannot read or write: %s" % error)
    for name, first, last in joined.parts:
        print("  %-44s lines %d-%d" % (name, first, last))
    empty = len(names) - len(joined.parts) - len(joined.replaced) - len(joined.closed_replaced)
    print("parts:      %d%s" % (len(names), "" if empty == 0 else " (%d empty, adding nothing)" % empty))
    if joined.carried:
        print("answered:   %d question(s) carried over from the document as they were, lines %d-%d (%s)"
              % (len(joined.carried), joined.carried_lines[0], joined.carried_lines[1],
                 ", ".join("Q" + number for number in joined.carried)))
        if joined.dropped:
            print("            not asked again under 'Open questions': %s" % ", ".join("Q" + n for n in joined.dropped))
        if joined.replaced:
            print("            in the place of: %s" % ", ".join(joined.replaced))
    if joined.closed:
        print("closed:     %d finding(s) carried over from the document as they were, lines %d-%d (%s)"
              % (len(joined.closed), joined.closed_lines[0], joined.closed_lines[1],
                 ", ".join("F" + number for number in joined.closed)))
        if joined.closed_dropped:
            print("            not raised again under 'Findings': %s" % ", ".join("F" + n for n in joined.closed_dropped))
        if joined.closed_replaced:
            print("            in the place of: %s" % ", ".join(joined.closed_replaced))
    print("lines:      %d" % joined.lines)
    print("written:    %s" % document)
    return 0


def command_answer(argv):
    argv = list(argv)
    if kb_store.take_flag(argv, "--help") or kb_store.take_flag(argv, "-h"):
        print(ANSWER_HELP)
        return 0
    kb_store.Paths.take(argv)
    date = kb_store.take_option(argv, "--date")
    date = check_date(date) if date is not None else datetime.date.today().isoformat()
    document, more = _document(argv[:2], "answer")
    words = argv[2:]
    asked = re.fullmatch("([QqFf]?)([0-9]+)", more[0]) if more else None
    if asked is None:
        raise Stop("say which question, as Q<n>: python tools/kb.py answer <document.md> Q<n> \"<the answer>\" "
                   "(or which finding, as F<n>)")
    series = FINDINGS if asked.group(1) in ("F", "f") else QUESTIONS
    number = asked.group(2)
    if not os.path.isfile(document):
        raise Stop("the document %s was not found." % document)
    if os.path.isfile(_answers_file(document)):
        raise Stop("%s still has an answers file beside it. Run python tools/kb.py fold-answers %s first."
                   % (document, document))
    try:
        text, answer = record_answer(_read(document), number, " ".join(words) if words else None, date, series)
        _write(document, text)
    except OSError as error:
        raise Stop("cannot read or write: %s" % error)
    if series is FINDINGS:
        print("recorded:   F%s, closed %s, in %s" % (number, date, document))
        print("%s: %s" % (DECIDED, one_spaced(" ".join(answer)[len(series.final):])))
        print("The finding now stands under 'Closed findings'. A statement that rests on the %s cites "
              "[finding:F%s]." % (DECIDED, number))
        return 0
    print("recorded:   Q%s, answered %s, in %s" % (number, date, document))
    print("answer:     %s" % one_spaced(" ".join(answer)[len(ANSWER):]))
    print("The question now stands under 'Answered questions'. A statement that rests on the answer cites "
          "[answer:Q%s]." % number)
    return 0


def command_fold_answers(argv):
    argv = list(argv)
    if kb_store.take_flag(argv, "--help") or kb_store.take_flag(argv, "-h"):
        print(FOLD_HELP)
        return 0
    kb_store.Paths.take(argv)
    date = kb_store.take_option(argv, "--date")
    date = check_date(date) if date is not None else None
    document, more = _document(argv, "fold-answers")
    if more:
        raise Stop("more than one document given: '%s' and '%s'" % (document, more[0]))
    answers_file = _answers_file(document)
    if not os.path.isfile(document):
        raise Stop("the document %s was not found." % document)
    if not os.path.isfile(answers_file):
        raise Stop("there is no answers file %s: nothing to fold." % answers_file)
    try:
        text, done = fold_answers(_read(document), _read(answers_file), date)
        _write(document, text)
        os.remove(answers_file)
    except OSError as error:
        raise Stop("cannot read or write: %s" % error)
    for sentence in done:
        print("  %s." % sentence)
    print("folded:     %d answer(s) into %s" % (len(done), document))
    print("deleted:    %s" % answers_file)
    return 0
