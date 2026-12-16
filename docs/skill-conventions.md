# Conventions for skill-written documents

These are the text rules that `python tools/kb.py check-doc` relies on. A skill that writes a document from the units of a subject area (the as-is skill, later the to-be skill) follows them exactly. They are few on purpose. The code that reads them is `tools/kb_doccheck.py` (the check), `tools/kb_assemble.py` (joining the parts, recording answers) and `tools/kb_citations.py` (the citation form); the tests are `tools/test_kb_doccheck.py` and `tools/test_kb_assemble.py`.

Section 10 is different: it is the contract of the files between an FSD and the Operator's decisions (Epic 3), which the trace skill writes, the Operator writes, and `check-matches` checks.

`check-doc` checks coverage, citations, quoted text, the shape of questions and the status line. It compares each section with the unit it was written from (section 9). It does not judge whether a statement is true. `assemble-doc` builds the document from its parts (section 1); answers are kept in the document itself (section 6), and `assemble-doc` carries them over.

**The folders and the tools.** One project holds one estate. Everything is in two folders (Architecture AD-24): `knowledge/` (the export in `knowledge/input/`, what `extract` writes in `knowledge/full/csv/`, the database `knowledge/full/kb.sqlite`, one database per subject area in `knowledge/areas/`) and `artifacts/` (everything written from it). The jar does two things for a skill: `extract` and `fsd-text`. Everything else is `python tools/kb.py <command>`; run a command with `--help` for its exact arguments:

| Command | What it does |
|---|---|
| `load` | Loads `knowledge/full/csv` into the database and writes `knowledge/schema.md`. Every other command does this itself when the database is missing or old |
| `areas` | Lists the subject areas |
| `slice` | Cuts the Slice of a subject area: its own database, `knowledge/areas/<area-folder>.sqlite`, the same tables with only the rows the subject area needs. Nobody needs to run it: every command that takes `--area` cuts the Slice itself when it is missing or old |
| `units --area "<name>"` | Lists the units of work of a subject area, in the order to write them |
| `unit <unit-id> --area "<name>" [--part <n>]` | Prints one unit: everything about it, already joined, each row with its citation |
| `find "<term>" [--area "<name>"]`, `find "<term>" --pages` | Lists the columns, or the dashboard pages and reports, that a term may mean (10.3, 10.4) |
| `sql "<SELECT>" [--area "<name>"]` | Runs one query and prints the rows, each Row identifier as a citation (section 12) |
| `assemble-doc <document.md>` | Joins the parts into the document (section 1) |
| `check-doc <document.md>` | Checks the document (sections 2 to 9); with `--unit <unit-id>`, only the part of one unit (section 1) |
| `answer <document.md> Q<n> "<answer>"` | Records a user's answer in the document (section 6); with `F<n>`, closes a finding (section 6a) |
| `fold-answers <document.md>` | Once, for a document that still has an answers file of the earlier kind beside it (section 6) |
| `check-matches --tab <dashboard>/<tab>` | Checks a tab's matches (section 10) |
| `check-citations <document.md>` | Checks that every citation names a row (section 12) |

Every command takes `--knowledge <folder>` (default `knowledge`); those that read or write documents of a tab take `--artifacts <folder>` (default `artifacts`). A subject area is named with `--area`, by its name exactly as `areas` lists it or by its Row identifier. A folder name for a subject area, a dashboard or a tab is made from its name: lower case, every run of other characters as one hyphen (`Sample Sales` gives `sample-sales`); this is `<area-folder>` below.

What a unit holds, what belongs to a Slice, and what `find` compares are decided by the predefined queries in `tools/queries/` (`scope-*` for the Slice, `units-*` for the list of units, `unit-*` for what a unit prints, `find-*`, `matches-*`) and by nothing else. A skill does not read them; it reads what the commands print.

## 1. Files

The as-is document of a subject area and the files beside it, all in `artifacts/subject-areas/<area-folder>/`:

| File | Written by | Rule |
|---|---|---|
| `as-is.parts/*.md` | the skill | The document in pieces, one file per section. All writing and correcting happens here |
| `as-is.md` | `assemble-doc`; `answer` for a recorded answer | The document: the parts joined in file-name order, with its own answered questions. Not edited by a skill |
| `as-is.notes.md` | the skill | Its notes for the summary, added to unit by unit. No tool reads it |
| `as-is.progress.csv` | the skill | Which units are written, so that a run can stop and resume. Lines are added, never changed. No tool reads it |
| `as-is.md.review.csv` | the review skill | The document's full file name plus `.review.csv`. `check-doc` looks only at whether it exists (section 2) |
| `as-is.md.check.csv` | `check-doc` | The document's full file name plus `.check.csv`. Rewritten on every run. Header only when the document passes |

The same holds for any document `<name>.md` a skill writes this way: the parts are in `<name>.parts/`, the check file is `<name>.md.check.csv`, the review log `<name>.md.review.csv`. There is no answers file.

**Parts.** A skill writes `000-summary.md` (status line, title, opening), one `<nnn>-<unit-id>.md` per unit (`<nnn>` is the unit's position in the list `units` prints, as three digits), and `990-open-questions.md` and `992-not-described.md`. A document that raises findings also has `985-findings.md` and `986-closed-findings.md` (section 6a). The as-is skill also writes `980-observations.md` (statements that put rows of two units side by side; its heading is `## Observations across sections`) and `993-questions-the-export-answered.md` (questions a later unit settled, moved out of Open questions with a `Settled by:` line and a citation; its heading is `## Questions the export answered`, a free section whose questions `check-doc` does not read). Both belong to no unit: their citations are checked, they are not compared with a unit, and `check-doc` names them in its note. The file-name order decides the order of the document. A part `991-answered-questions.md` may hold the heading `## Answered questions` and an opening line; once the document has an answered question, `assemble-doc` puts the document's own section in its place (section 6), so a skill writes no question there.

**The name decides which unit a part is compared with.** `check-doc` compares a part named `<nnn>-<unit-id>.md` with the unit of that identifier (section 9). A unit is whole: `units` lists `table-01-fact-revenue` once, however long it is. A unit longer than 400 lines is printed in numbered parts (`unit <unit-id> --area "<name>" --part 2`; the second line of every printout says which part it is and how many there are), and no row is cut in two between parts. The skill may write such a unit as one part file, or as one file per printed part named `<nnn>-<unit-id>-p<n>.md` (`002-table-01-fact-revenue-p1.md`, `003-table-01-fact-revenue-p2.md`): a part file named `<unit-id>-p<n>` is checked against the unit `<unit-id>`, the whole of it.

Join: `python tools/kb.py assemble-doc artifacts/subject-areas/<area-folder>/as-is.md`. Every `.md` file of the parts folder, in code-point order of the file names. Line ends become line feeds; empty lines at the start and end of a part are dropped; a part with no other line adds nothing; one empty line stands between two parts; the text is UTF-8 and ends with one line feed. The same parts always give the same bytes. The section `## Answered questions` of the document that is there is carried over exactly as it is, and a question it answers is left out of `## Open questions` (section 6). Exit code 0: written. 2: no parts folder or no part, or an answers file of the earlier kind is still beside the document (run `fold-answers` first); nothing written. 3: **not written**, because an open question of the document that is there has text typed after `Answer:`; the questions are printed with the answers as typed. Record each with `answer` (section 6) and run it again.

Check: `python tools/kb.py check-doc artifacts/subject-areas/<area-folder>/as-is.md`. It works out what the document must cover: it takes the subject area the document names in the row `| Subject area | <name> |` of the table at its top, and the subject area whose folder name the document's place has (the folder of an `as-is.md`, otherwise the file's own name); when the two disagree it stops and asks for `--area "<name>"`, which always decides. It prints the subject area it took. Exit code 0: no finding. 3: findings. 2: a missing input, wrong usage, or a subject area it cannot tell; nothing written.

Check one unit while the document is being written: `python tools/kb.py check-doc artifacts/subject-areas/<area-folder>/as-is.md --unit <unit-id>`. It reads only the part files of that unit (`<nnn>-<unit-id>.md` and `<nnn>-<unit-id>-p<n>.md`) straight from the parts folder, so the document need not be assembled, or exist; it never writes the document, and it does not write or change `as-is.md.check.csv`, which belongs to the check of the whole document. Checked against that unit: every row it marks `REQUIRED` is cited in those files, or listed in a part's `## Not described` section; every citation names a row a unit states (one that only another unit states is the warning of section 3); every quote is exact (section 9); every answer cited is under Answered questions of the document. Not checked: the other units, the status line, the questions. It prints a short summary and each finding with its part file and the line in that file. Exit code 0: no finding (warnings do not count). 3: findings. 2: the subject area has no such unit, or the unit has no part file yet; nothing is written in any case.

## 2. Status line

The **first line** of the document is exactly one of:

```
Status: draft, not reviewed
Status: reviewed 2026-11-23
```

- The reviewed form is `Status: reviewed ` followed by a date as `yyyy-mm-dd`. More text may follow the date after a space (`Status: reviewed 2026-11-23 by the review skill`).
- Anything else on line 1 is the finding `bad_status`.
- A document marked reviewed fails when the check has any other finding (`reviewed_with_findings`) or when `<name>.md.review.csv` is not beside it (`reviewed_without_review_log`).

## 3. Citing a Knowledge Base row

```
Revenue is added up over every dimension [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue#aggr0].
```

- The form is `[kb:` + the Row identifier + `]`, on one line, at the end of the statement it supports. One identifier per pair of brackets; several citations may follow each other.
- **Copy the citation from what `unit` printed, character for character.** A line of a unit that states a row ends with the row's citation, already in this form (`sql` and `find` print citations in the same form). Do not retype, shorten, trim or re-case an identifier. Spaces, dots, quotes, `#` and `/` inside it are part of it.
- **The one escaping rule.** Inside a citation, a `]` that belongs to the identifier is written `\]` and a backslash is written `\\` (a line break would be `\n` or `\r`). Nothing else is changed. The citation therefore ends at the first `]` with no backslash before it. The tools already print identifiers this way, so copying is enough. In the three sample Knowledge Bases, 0 of 58,299 identifiers need it; 2 have a space at one end, which copying preserves.
- A citation of a row that is not in the subject area's Slice, of a row that is in the Slice and that no unit states, or a `[kb:` with no closing `]` on its line, is the finding `unknown_citation`, with the line number. A citation in a document is therefore always copied from a unit. A row that `sql --area` or `find` shows and no unit states cannot be cited in the document.
- In a unit's part, a citation that the unit itself does not state and another unit does is listed as `citation_from_other_unit`. This is a **warning**: it does not fail the check, because a section may rightly speak about another unit's row. The review looks at each one.
- **Do not write the characters `[kb:` anywhere else**, for example in an explanation of how to read the document. They would be read as a citation. Say "the markers in square brackets" instead.
- Rows of `errors` and `unparsed`, counts, and manifest facts have no Row identifier. The heading of the block that prints them says so ("no row identifier"). State them without a citation and name the table.

## 4. Citing a user's answer

```
Revenue is held in euros [answer:Q4].
```

- The form is `[answer:Q<n>]`, `<n>` a whole number.
- The document's own section `## Answered questions` must hold question `Q<n>` with an answer (sections 5 and 6). Otherwise the finding is `unknown_answer`.

## 5. The three fixed sections

Each is a level-2 heading with exactly this text. Letter case is ignored; nothing may be added to the heading (no numbering). A section ends at the next line starting `## ` or `# `. The rest of the document is free.

### `## Open questions`

Every document has this section, even when it is empty. Each question is:

```
### Q7. How are the database tables joined, column to column?
Why it matters: the new tables need the same keys, and the export records the joins without their columns.
How to get the answer: open the Physical layer in the OBIEE Administration Tool, right-click SAMP_REVENUE_F, choose Properties, Foreign Keys, and bring back the column pairs.
Answer:
```

- The heading is `### Q<n>. <question>`: three hashes, a space, `Q`, the number, a full stop, a space, the question. Numbers are never reused, in either section.
- Below it, two lines that **start** with `Why it matters:` and `How to get the answer:`. Other lines may stand between them (the as-is skill adds `Raised in: <unit-id>` and `Assumed meanwhile:`).
- An empty `Answer:` line may end the question, as a place for the user to type. It is not required. `Answer:` is the last line of a question: everything after it, up to the next heading, is read as the answer. A typed answer is not yet recorded: `assemble-doc` refuses to overwrite a document that holds one, until `answer` has recorded it (section 6).
- Any `### ` heading in this section that is not of that form, a missing `Why it matters:` or `How to get the answer:` line, or a number used twice is the finding `malformed_question`. So is a document with no `## Open questions` section.

### `## Answered questions`

Questions that have an answer stand here, moved by `answer` (section 6), never by hand:

```
### Q4. What currency is plain Revenue in?
Why it matters: the new measure needs a currency, and the export records none.
How to get the answer: ask finance which currency the column REVENUE of SAMP_REVENUE_F holds.
Answered: 2026-11-24
Answer: Euro.
```

- The question as it stood under Open questions (its heading and its lines, without an empty `Answer:` line), then a line `Answered: <yyyy-mm-dd>` (text may follow the date after a space, such as who answered: `Answered: 2026-11-24 (finance)`), then `Answer:` with the answer as given. The answer may run over several lines; it ends at the next heading.
- A question here with no `Answered: <yyyy-mm-dd>` line, with no `Answer:` line or an empty one, or without its `Why it matters:` and `How to get the answer:` lines, is `malformed_question`.

### `## Not described`

Rows the document deliberately does not describe, one per line, each with a reason:

```
- [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.SAMP_REVENUE_F_FKey#2] — a database key with no meaning for a business reader; listed in the field map
```

- One row per line. The reason is the text after the (last) citation on the line; a dash, colon or other separator before it is ignored.
- An entry with no reason is the finding `not_described_without_reason`.

## 6. Recording an answer

An answer is kept in the document itself, in its section `## Answered questions` (section 5). There is no answers file.

```
python tools/kb.py answer artifacts/subject-areas/<area-folder>/as-is.md Q4 "Euro." [--date 2026-11-24]
```

- The question is moved, under its number, from Open questions to the end of Answered questions, with the line `Answered: <date>` (today unless `--date` is given) and the answer after `Answer:` exactly as given. The section is created after Open questions when the document has none. Nothing else in the document is changed. The parts are not changed: `assemble-doc` leaves an answered question out of Open questions from then on, whatever the parts hold.
- When the user typed the answer into the document after `Answer:`, run the command with no answer text: the typed answer is recorded.
- **A recorded answer is never changed or removed** (Architecture AD-16). Refused, with nothing changed (exit code 2): a number that is not under Open questions, a number that is already answered, an empty answer, an answer with a line starting `#`, and an answer text that differs from one typed in the document. An answer that turns out wrong is corrected by raising a new question.
- A statement that rests on the answer cites it as `[answer:Q<n>]` (section 4). After recording, the skill rewrites the parts the answer changes, then runs `assemble-doc` and `check-doc`.
- `assemble-doc` carries the section `## Answered questions` of the document over unchanged on every run, in the place of whatever the parts hold for that section. The document is therefore the only place the answers are: do not delete it to regenerate it.
- `answer` works on any markdown file that has an `## Open questions` section with questions in the form of section 5, for example a tab's `trace-questions.md`.

**A document from before.** One that still has `<name>.answers.md` beside it (for a tab's `trace-questions.md`: `trace.answers.md`) is brought over once with `python tools/kb.py fold-answers <document.md>`: every answer of the file goes under Answered questions with its date (`--date` for an entry that has none), and the file is deleted. Until then `assemble-doc` writes nothing (exit code 2) and `check-doc` notes that the file is not read.

## 6a. Findings, which the user closes (Story 6.7)

A finding is something in the export that looks wrong and that a person must decide about: a name that differs from another by one letter, a variable used and not defined, a measure defined twice in different ways. It says what the export shows, never that something is a fault. Findings are kept exactly as questions are: open ones in one section, closed ones in another, moved by `answer`, carried over by `assemble-doc`. The two sections are optional: a document without them is joined and checked as if this section did not exist. Questions and findings are numbered apart: `Q1` and `F1` are two things.

```
## Findings

### F1. The init block reads a variable name that differs by one letter from the variable it sets: a possible misspelling.
Kind: possible misspelling
Found in: variables
What the export shows: the variable PREFERRED_CURRENCY is defined [kb:sampleapp::var::PREFERRED_CURRENCY]; the query of its init block reads PREFERED_CURRENCY [kb:sampleapp::var::init.initBlockPrefCurrency]
Why it may matter: the new model would copy a default that may never be read.
How to check: ask which of the two names the server sets at login.
Closing:
```

- The heading is `### F<n>. <one sentence>`. A number is never used again, in either section.
- Below it, lines that **start** with `Kind:`, `Found in:` (the unit, or units separated by commas), `What the export shows:`, `Why it may matter:` and `How to check:`. Other lines may stand between them.
- `Closing:` is the last line, and is empty while the finding is open. A person may type the resolution after it, as after `Answer:`; a typed resolution is not yet recorded.
- The citations inside a finding are checked like any other, and a row cited there is covered. Text between backticks in a finding is not compared with a unit, because the part is no unit.

```
## Closed findings

### F1. The init block reads a variable name that differs by one letter from the variable it sets: a possible misspelling.
Kind: possible misspelling
Found in: variables
What the export shows: ...
Why it may matter: ...
How to check: ...
Closed: 2026-12-11 (finance)
Resolution: A misspelling in OBIEE; the new model uses PREFERRED_CURRENCY.
```

- A closed finding is the finding as it stood, without the empty `Closing:` line, then `Closed: <yyyy-mm-dd>` (text may follow the date after a space) and `Resolution:` with what was decided, as given.
- **Closing:** `python tools/kb.py answer <document.md> F<n> "<resolution>" [--date <yyyy-mm-dd>]`. It moves the finding, under its number, from Findings to the end of Closed findings; with no text it records what is typed after `Closing:`. The rules are those of section 6: a finding that is closed is never changed or closed again (exit code 2), and a number that is not an open finding, an empty resolution, or a text that differs from a typed one is refused.
- **Parts.** The skill writes `985-findings.md` (the heading `## Findings`, then the open findings, or `None.`) and `986-closed-findings.md` (the heading `## Closed findings` only). `assemble-doc` carries the document's own Closed findings section over unchanged in the place of whatever the parts hold for it, leaves a closed finding out of Findings, and prints a line `closed:` with the lines the section stands at. It writes nothing (exit code 3) while an open finding of the document has a typed resolution that is not recorded, and lists those findings.
- **Citing a resolution.** A statement that rests on what was decided cites it as `[finding:F<n>]`. It must name a finding under Closed findings that has a resolution; otherwise the finding of the check is `unknown_finding`. An open finding cannot be cited.
- **The check.** `check-doc` prints `raised: <n> findings open, <m> closed` when the document has one of the two sections. An open finding does not fail the check, as an open question does not. A finding whose form is wrong is `malformed_finding`: a heading that is not `### F<n>. <text>`, a missing line, `Closing:` missing from an open finding or followed by one of its other lines, a number used twice, a closed finding with no `Closed: <yyyy-mm-dd>` line or no text after `Resolution:`. The part `985-findings.md` belongs to no unit and is named in the note of `check-doc`, like `980-observations.md`; lines of the carried Closed findings have the `unit_id` `closed-findings`. `check-doc --unit` does not look at the findings.

## 7. What must be covered

A row is covered when the document cites it anywhere, or lists it under `## Not described` with a reason. The rows that must be covered are those the units mark: **in what `unit` prints, the one line that states a required row ends with `REQUIRED`** after its citation. The third line of a unit's printout gives the number of such lines in the unit, and `units` gives the number per unit and in all. The word is a note to the skill, not part of the citation, and is not copied into a document. For a subject area the required rows are:

- presentation tables and presentation columns of the subject area;
- logical tables that have columns in the Slice, their keys, their columns that are measures, their table sources, and each join a source makes between its physical tables (`lts_joins`: the join type decides which rows a measure counts);
- physical tables of the Slice, each with its definitions (the object's name in the database, or the SQL of a table that is a query), its keys and **every** column of it, mapped by a logical column or not. These are the rows of the `physical_table` units (`dbtable-<nn>-<name>`), which state one database table whole for the person who builds the new tables;
- business-model joins and physical joins;
- dimensions and the hierarchies offered to report authors;
- variables that have a row in the Slice (a name used inside `VALUEOF(...)` that the repository does not define has no row: the `variables` unit lists it as "used by name, not defined in the repository"; state it without a citation);
- security rows (row filters, object permissions, the roles of their packages);
- report columns that are calculations (typed by the source as a computation, or a formula that is more than one quoted column reference).

Each required row is marked `REQUIRED` in exactly one unit (so a physical table and its columns are marked in the table's own unit; a logical-table unit names them beside each mapping). A skill that writes one section per unit and cites (or lists as not described) the row of every line marked `REQUIRED` will pass. A required row the document never mentions is the finding `not_covered`, with its table and its unit.

The units of a subject area, in the order `units` lists them: `overview`; one `table-<nn>-<name>` per logical table; one `dbtable-<nn>-<name>` per physical table; `joins`; `hierarchies`; `variables`; `security`; `reports`; `gaps`. `<nn>` is a number of two digits and `<name>` the table's name as a folder name.

The list is a parameter: `check-doc --required <csv>` takes any file with the columns `row_id` and `table` (and `unit_id`, when it has one) in place of the units' list.

Two rows of different kinds can have the same identifier text (a dimension and a logical table of one name; 3 cases in the `bi-analytics-2013` sample). One citation of that text covers both.

## 8. Findings

`<name>.md.check.csv` has the columns `finding`, `row_id`, `table`, `line`, `unit_id`, `detail`. It holds findings and warnings. A warning is listed for the reviewer and does not fail the check: the exit code is 0 when there are only warnings. `unit_id` says where to correct: for `not_covered`, the unit that states the row; for a finding at a line, the part the line is in, as the part's file name without its number and `.md` (`overview`, `table-01-fact-revenue`, `table-01-fact-revenue-p2`, `summary`, `open-questions`; `answered-questions` for a line of the answered questions the document carries). It is empty when the document has no parts folder, is not exactly its parts joined (with its own answered questions), or the finding has no line. The printed summary counts the findings per unit.

| Finding | Meaning |
|---|---|
| `not_covered` | A required row is neither cited nor listed as not described |
| `unknown_citation` | A citation names a row that is not in the subject area's Slice, or one that no unit states, or is not closed on its line |
| `quote_not_in_unit` | In a unit's part, a text between backticks or between fence lines is not in what any unit prints, character for character (section 9) |
| `citation_from_other_unit` | **Warning.** In a unit's part, a citation that another unit states and its own does not (section 9) |
| `unknown_answer` | An answer citation names a question that has no answer under Answered questions, or is not of the form `[answer:Q<n>]` |
| `malformed_question` | A question lacks one of its lines, has a wrong heading or a reused number; an answered question has no date or no answer; or the Open questions section is missing |
| `malformed_finding` | A finding the document raises has a wrong form (section 6a) |
| `unknown_finding` | A finding citation names no closed finding, or is not of the form `[finding:F<n>]` (section 6a) |
| `not_described_without_reason` | An entry under Not described gives no reason |
| `bad_status` | Line 1 is not a status line |
| `reviewed_with_findings` | Marked reviewed, and the check has findings |
| `reviewed_without_review_log` | Marked reviewed, and there is no review log beside it |

## 9. Quoting from a unit, and how each part is compared with its unit

**What a unit's printout looks like.** `python tools/kb.py unit <unit-id> --area "<name>"` prints three head lines (the unit, which part this is, how many rows the document must cover), then blocks. A block has a heading `## <what the block holds>`, sometimes one line under it on how to read it, and one line per row: `- <name>: <value>; <name>: <value> ...`, indented under the line it belongs to. A line that states a row ends with the row's citation, and with `REQUIRED` after it when the document must cover the row. A value that is source text (a formula, an SQL text, a name as extracted) is printed character for character between back quotes on the line; when it has a line break or a back quote it is printed between two fence lines directly below the line, and the line says so.

When the document is exactly its parts joined (with its own answered questions, section 6), `check-doc` compares every part that is a unit with what the units print. A part is a unit when its file name is `<nnn>-<unit-id>.md`, or `<nnn>-<unit-id>-p<n>.md`, and `<unit-id>` is in the list of `units` (section 1). The other parts (`000-summary.md`, `990-open-questions.md`, `991-answered-questions.md`, `992-not-described.md`) are not units; their citations are still checked, their quotes are not. A part named after no unit is not compared and is named in a note that `check-doc` prints.

**What counts as a quote.** Two things, and nothing else:

1. **Text between backticks on one line.** A run of one or more backticks opens the quote; the next run of the same number of backticks on the same line closes it. The quote is everything between the two runs. A backtick with no closing run of the same length on its line is an ordinary character.
2. **The lines between two fence lines.** A fence line starts, after any indentation, with three or more backticks, or three or more tildes (`~~~`); a word may follow the opening one (` ```sql `). The quote is every line up to the next fence line of the same character and at least the same length. If the opening fence line is indented, that many spaces are taken off the start of each line of the quote.

**The rule.** Every quote in a unit's part must occur **character for character** in what that unit prints or in what any other unit of the subject area prints: the same letters, digits, spaces, quotation marks, punctuation and letter case, and for a quote of several lines the same line breaks. Only white space at the two ends of a quote is ignored, so `` ` SUM("%1")` `` in a unit may be quoted as `` `SUM("%1")` ``. A quote that is in no unit is the finding `quote_not_in_unit`, with its line and its text. It fails the check.

What follows from the rule:

- **Use backticks and fence lines only for text copied from a unit**: a formula, an SQL text, a name, a value. A unit prints these between back quotes or fence lines already; copy from there.
- **Do not put your own words between backticks**: not a file name, not a suggested query, not a word for emphasis. Write a suggested query in plain text inside an open question's `How to get the answer:` line (the question sections are not compared), and use bold for emphasis.
- A name the unit prints between double quotes (`"Fact Revenue"`) may be written between backticks, because the text between the backticks (`Fact Revenue`) is in the unit. A name spelt differently is not.
- A quote need not be the whole value: any piece of a unit's text passes, as long as the piece is exact.
- A value is never cut between two parts of a unit's printout, so a quote never has to be put together from two parts.
- There is no way to mark a text between backticks as "not a quote". If a text is not in a unit, it does not go between backticks. This includes text that only `sql` or `find` printed.

**Citations, per part.** In a unit's part a citation should come from that unit. One that only another unit states is the warning `citation_from_other_unit` (section 3); one that no unit states is the finding `unknown_citation`.

`check-doc` prints these three kinds of line (`unknown_citation`, `citation_from_other_unit`, `quote_not_in_unit`) grouped by unit, each with its line number and the citation or the quoted text, after the counts per unit. When the document has no parts folder, or is not its parts joined, no part is compared and a note says so: run `assemble-doc` first.

## 10. From an FSD to checked matches (Epic 3)

This section is the contract between `fsd-text`, `find`, the trace skill, the Operator and `check-matches`. The trace skill writes its files exactly as described here; `python tools/kb.py check-matches` checks them. The check is `tools/kb_matches.py` with the queries `tools/queries/matches-*.sql`; its tests are `tools/test_kb_matches.py`. Until the jar is cut back (Story 7.11) the jar still declares the same columns in `MatchSchema.java`, and its test `CheckMatchesTest` fails when this section leaves a declared column or value out.

### 10.1 The files of a tab

One folder per tab: `artifacts/dashboards/<dashboard>/<tab>/`, both names as folder names. A tab is named to the tools as `--tab <dashboard>/<tab>`.

| File | Written by | Holds |
|---|---|---|
| `fsd.docx` | the Operator | The FSD as a Word document |
| `fsd.md` | `fsd-text` | The FSD as text, with an anchor on every paragraph and table cell (10.2). Never edited by hand or by a skill |
| `fsd.manifest.csv` | `fsd-text` | The source file's name, size and SHA-256, and the counts (10.2) |
| `fsd.sections/` | `fsd-text` | Only when `fsd.md` has more than 300 lines: `index.md` and the same text in sections (10.2) |
| `fsd_items.csv` | the trace skill; `tab-matches` for a tab without an FSD (10.11) | The FSD's items that need data, and the page the tab replaces (10.4) |
| `matches.csv` | the trace skill; `tab-matches` for a tab without an FSD (10.11) | The column proposed for each item, or `unmatched` (10.5) |
| `source.md` | `tab-matches` | Only in a tab without an FSD: line 1 says that the matches come from the reports placed on the tab; then the page, the reports and the counts (10.11) |
| `progress.csv` | the trace skill | Its progress, item by item (story 3.2) |
| `trace-questions.md` | the trace skill; `answer` for a recorded answer | Its open questions and, under `## Answered questions`, the answered ones (sections 5 and 6). There is no answers file |
| `check.csv` | `check-matches` | Its findings (10.9). Rewritten on every run |
| `decisions.csv` | the Operator | The verdicts (10.8). No program writes it |

All four CSV files are UTF-8 with a header row and RFC 4180 quoting (a value holding a comma, a quote or a line break is put in double quotes, and a quote inside is doubled). Columns are found by name, so their order does not matter; a column the contract does not have is ignored and named in a note; a missing column stops `check-matches` with exit code 2. Write rows in FSD order. `check.csv` numbers rows from 1, the first row after the header.

### 10.2 Reading `fsd.md`

```
java -jar build/obi2pbi.jar fsd-text artifacts/dashboards/<dashboard>/<tab>/fsd.docx
```

- Every heading, paragraph and list item has an anchor `[p<n>]`; every table cell `[t<n>.r<n>.c<n>]` (table, row, grid column, all from 1). Numbered in document order. The anchor comes first on its line, after a heading's `#` marks or a list item's marker: `## [p3] 1. Purpose`, `[p4] The tab ...`, `- [p14] Amounts ...`, `| [t1.r2.c2] Year |`.
- A table's first row is written as the markdown header row. Every grid position is a cell with an anchor; an empty cell is just its anchor (`| [t1.r4.c2] |`); a position a merged cell covers is `[t1.r3.c1] (merged with t1.r2.c1)`, the text being at the named anchor.
- Text is as the FSD has it. Bold outside headings and tables is `**...**`; a line break inside a paragraph or cell is `<br>`; a `|` in a cell is `\|`. Empty paragraphs, images, comments, deleted text, headers and footers are not there.
- **Long FSDs.** When `fsd.md` has more than 300 lines, `fsd.sections/index.md` lists sections of at most 152 lines, with each section's file, first and last anchor and the heading it is under; read the index, then one section at a time. A section starts at a heading of level 1 or 2, or where the previous one was full; a table longer than a section continues in the next one with its header row repeated. The anchors are those of `fsd.md`.
- `fsd.manifest.csv` (`key`, `value`): `written_by`, `source_file`, `source_bytes`, `source_sha256`, `paragraphs`, `tables`, `cells`, `lines`, `sections` (0 when not split), `section_max_lines`, `files`. When `source_sha256` differs from the one a run of the skill started from, the FSD has changed.

In the CSV files an anchor is written **without** brackets: `p12`, `t3.r2.c1`. A value that holds several anchors separates them with single spaces.

### 10.3 Looking a term up: `find`

```
python tools/kb.py find "net revenue" --area "Sample Sales" --limit 10
```

It prints at most `--limit` candidates (10), best first: whole name, then all words, then some words (the group is printed after the citation, with the words found, the words not found and a score). The term's words are compared with each presentation column's name, its logical column's name, the names of their tables, and the logical column's formulas. Letter case, punctuation and plural endings are ignored, and a short word is taken as an abbreviation of a longer one, which counts for less. For each candidate: subject area, presentation table, column, logical column, measure or not, default aggregation, formula (a derived column), the database columns behind it through lineage, and up to three report columns that use it. `--area` keeps the search to the columns of one subject area. To look inside formulas for a piece of text (`AGO(`), use `sql` (section 12). A candidate's Row identifier is printed as a citation; in `matches.csv` and `decisions.csv` write the text between the opening marker and the last `]`, with `\]` written back as `]` and `\\` as `\` (none of the sample Knowledge Bases has either). A name that matches is not proof of the same meaning, and no candidate is not proof that the thing does not exist; `find` does not judge, the skill does, and an item with no fitting candidate is `unmatched`.

### 10.4 `fsd_items.csv`

One row per item of the FSD that needs data, plus one row of kind `replaces` when the FSD names the page or report the tab replaces.

| Column | Meaning |
|---|---|
| `item_id` | Unique in the file; letters, digits, `-` and `_`. The FSD's own number when it has one (`F1`, `K3`); otherwise `V2-office`, `I07` |
| `kind` | `measure` (a number that is added up), `attribute` (a value shown or grouped by), `filter` (a slicer or prompt), `calculation` (worked out from other figures), or `replaces` (not an item: the page or report the tab replaces). Only `tab-matches` also writes `not_known`: a report column of which the Knowledge Base does not say what it is (10.11) |
| `fsd_anchor` | Where the item is: one anchor, or several separated by single spaces, the main one first (`t2.r2.c2 t2.r2.c3`: the figure's name and its definition) |
| `fsd_text` | The item's words, copied from `fsd.md` |
| `existing_id` | Only on the `replaces` row: the Row identifier of the dashboard page (`dashboard_pages`), dashboard (`dashboards`) or report (`analyses`) the tab replaces. Empty on every other row |

**How an FSD item names the existing report it replaces.** When the FSD says which OBIEE page or report the tab replaces ("It replaces the OBIEE dashboard page "Sample Sales / Overview""), the skill writes one row of kind `replaces`, with the anchor and words of that sentence, and puts the page's Row identifier in `existing_id`. Find it with `find --pages` (below); never by opening `dashboard_pages.csv`. When the Knowledge Base has no catalog, or holds no such page, leave `existing_id` empty and raise an open question; `check-matches` then says the page was not compared. There may be more than one `replaces` row. A `replaces` row has no match.

```
python tools/kb.py find "sales overview" --pages --limit 10
```

`find --pages` compares the words of the term with the names and catalog paths of dashboards, dashboard pages and reports (as `find` compares words for a column; a page's dashboard name counts too, so "Sample Sales / Overview" finds page "Overview" of dashboard "Sample Sales" as a whole name). Pages come before dashboards and reports when the scores are equal. For a page it prints its Row identifier as a citation, the dashboard and its Row identifier, the page's position on the dashboard (from 0), its catalog path, and the reports placed on it with their subject areas (a placement whose report is not in the catalog is printed as not resolved); for a dashboard, its pages; for a report, its subject areas and the pages that place it. Put the page's identifier (the text between the opening marker and the last `]`) in `existing_id`. When the Knowledge Base has no catalog, it says so: leave `existing_id` empty.

### 10.5 `matches.csv`

The columns are fixed (Architecture AD-11). One row per column an item needs: an item computed from two columns (revenue against target) has two rows with the same `item_id`. An item with no fitting column has one `unmatched` row.

| Column | Meaning |
|---|---|
| `item_id` | The item, as in `fsd_items.csv` |
| `fsd_anchor` | The anchor the match is about, usually the item's main anchor |
| `fsd_text` | The FSD's words for it, copied from `fsd.md` |
| `row_id` | The column: a presentation column (preferred), a logical column, or a report column (`analysis_columns`) when the item is a report's own formula. Empty when `unmatched` |
| `confidence` | A whole number from 0 to 100, by the bands of 10.6 |
| `basis` | Why: the evidence and the score; the runners-up when several candidates were close; for a formula, the formula; for `unmatched`, what was searched. Never empty |
| `status` | `proposed` or `unmatched`. The skill never writes `confirmed` or `rejected` |

### 10.6 Confidence bands

| Band | Means | Evidence that earns it |
|---|---|---|
| 90-100 | Almost certainly this column | The FSD names the subject area and the column exactly, or the column is used by the report the tab replaces for the same figure |
| 60-89 | Probably this column | The same column name in another table, or a close name with matching aggregation (a sum for an amount, a count for "number of") |
| 30-59 | Plausible, needs the Operator | A plausible name only |
| 0-29 | No column | Written as `unmatched`, with an empty `row_id`; never the nearest name to fill the gap |

Evidence from an existing report outranks a name. A `proposed` row scores 30 or more and an `unmatched` row less than 30; `check-matches` fails anything else.

### 10.7 What `check-matches` compares with the replaced page

When `fsd_items.csv` names a page (or dashboard, or report) in `existing_id`, the report columns of that page are those of every report the page places (`dashboard_contents`); a match agrees when its column is one of them, or is the presentation or logical column one of them is linked to (`report_lineage`). A match that does not agree is the warning `differs_from_existing_report`, which names the page's report columns that share a word with the item's text.

### 10.8 `decisions.csv`

The Operator's verdicts, one row per verdict (Architecture AD-2, AD-11). The Operator writes the file, or gives each verdict in the chat and the agent records it with `python tools/kb.py decide --tab <dashboard>/<tab> <item_id> confirmed|rejected [--row <row identifier>] [--note "<reason>"]`. The command appends a row, or replaces the verdict on the same item and column and says so; it leaves every other row as it was, and refuses an unknown item, a missing column where the item has several proposals or none, and a rejection of a column that was not proposed. No skill records a verdict the Operator did not give.

| Column | Meaning |
|---|---|
| `item_id` | The item |
| `decision` | `confirmed` or `rejected` |
| `row_id` | The column the verdict is about. Empty: the item's one proposed column (an item with several proposed columns needs the column named). With `confirmed`, a column that was not proposed is the Operator's correction: the column to use instead |
| `note` | The Operator's reason; may be empty |

```
"item_id","decision","row_id","note"
"K1","confirmed","","matches the Overview page"
"K3","confirmed","sampleapp::pres::Sample Sales.Fact Target.Revenue","the target, not the actual"
"F4","rejected","","no region in Sample Sales; ask the FSD author"
```

The skills that come after (the to-be design) use confirmed rows only.

### 10.9 `check.csv` and its findings

```
python tools/kb.py check-matches --tab <dashboard>/<tab>
```

Exit code 0: no failure (warnings do not count). 3: failures. 2: a missing input or wrong usage; nothing written.

| Column | Meaning |
|---|---|
| `finding` | The kind, in the table below |
| `severity` | `failure` or `warning` |
| `file` | `fsd_items.csv`, `matches.csv` or `decisions.csv` |
| `row` | The row of that file, from 1 after the header; 0 when the finding is about a row the file does not have |
| `item_id` | The item of that row |
| `row_id` | The Row identifier the finding is about; empty when none |
| `detail` | What is wrong, and what to look at |

| Finding | Severity | Raised when |
|---|---|---|
| `unknown_row` | failure | A `row_id` (or `existing_id`) is not a presentation, logical or report column (or dashboard page, dashboard or report) of the Knowledge Base |
| `no_physical_source` | failure | The column's lineage reaches no database table: no table source maps it, or the mapping reads no database column, or it has no logical column |
| `item_without_match` | failure | An item of `fsd_items.csv` (not `replaces`) has no row in `matches.csv` |
| `unknown_anchor` | failure | An anchor is not in `fsd.md`, or is not written as an anchor |
| `unknown_item` | failure | An `item_id` of `matches.csv` or `decisions.csv` is not in `fsd_items.csv` |
| `bad_value` | failure | A value the contract does not allow: `confidence` not a whole number from 0 to 100 or outside its band, `status` other than `proposed` / `unmatched`, `proposed` with an empty `row_id`, `unmatched` with one, an empty `basis` or `fsd_anchor`, a repeated `item_id` or column, an item both proposed and unmatched, a `kind` not listed, `existing_id` on an item, a match for a `replaces` row, a `decision` other than `confirmed` / `rejected`, an empty decision `row_id` that does not name one proposal |
| `report_column_without_match` | failure | Only for a tab without an FSD (10.11): a column of a report on the tab's page has no row in `matches.csv` |
| `derived_column` | warning | The column has no database column of its own because a formula computes it (a logical column with a derived formula, or a report column that is a calculation); the detail says what the formula refers to and whether that reaches the database |
| `differs_from_existing_report` | warning | The tab replaces a page, and the column is not among that page's report columns (10.7) |

`check-matches` never changes `fsd_items.csv`, `matches.csv` or `decisions.csv`, and does not judge whether a match means the right thing.

### 10.10 The tab's Slice: removed

The jar's `slice --tab`, which cut a Slice for one tab from its confirmed decisions, was removed in Story 7.11. A tab is now designed from the shared design of its subject area and its confirmed matches (section 14.3, the to-be skill's "Design a tab"); the rows it needs are the used rows of the subject area (`python tools/kb.py used`).

### 10.11 A tab without an FSD: `tab-matches`

A tab that is migrated as it is needs no FSD: the existing report is the specification (FR-28, Architecture AD-11). Its matches are written by a program, from the reports placed on the dashboard page the tab stands for.

```
python tools/kb.py tab-matches --list
python tools/kb.py tab-matches --tab <dashboard>/<tab>
python tools/kb.py check-matches --tab <dashboard>/<tab>
```

- **Which page.** `<dashboard>/<tab>` are the folder names of the dashboard's name and of the page's name (lower case, every run of other characters one hyphen): page "Page One" of dashboard "Sales Overview" is `sales-overview/page-one`. `--list` prints every tab with its dashboard, page, number of reports, and whether its folder has an FSD, matches from reports, or nothing. A name that fits no page is exit code 2 with the tabs that exist; two pages that give the same folder names are exit code 2 with both named.
- **What is written**, in the tab's folder: `fsd_items.csv`, `matches.csv` and `source.md`. The same Knowledge Base gives the same bytes. `decisions.csv` is never written or changed.
- **Items.** One item per column of every report the page places (a report placed twice is taken once), in the page's order and each report's order. `item_id` is `<report>-c<block>-<position>`: the report's name as a folder name, the number of the criteria block and the column's number in it, both from 0, as in the report column's Row identifier (`every-outcome-c0-3` is `...every outcome#c0.3`). When two reports of the page have names that give the same folder name, the catalog path is used for both. `kind` is `measure` or `attribute` by the logical column behind a linked column, `calculation` for a formula that is not one column reference, else `not_known`. One more row, `page`, of kind `replaces`, names the page in `existing_id`. `fsd_anchor` is empty on every row.
- **Matches.** One row per item (a calculation: one per column its formula names). `fsd_anchor` is empty. `fsd_text` is the caption the report shows: the heading its author typed, else the presentation column's name (the default caption), else the formula. A report column the extractor linked to a presentation column (`report_lineage`, `exact` or `case_normalised`) is `proposed` with that column in `row_id` and `confidence` 100: the report itself uses the column, nothing is inferred from a name. Any other is `unmatched` with an empty `row_id` and `confidence` 0. `basis` begins `existing report:`, names the report column by its Row identifier and its report, quotes the report's own formula, and for an unmatched row gives the reason with the value the Knowledge Base records (`unresolved`, `not_a_column_reference`, `outside_semantic_model`). Nothing is guessed. A report column that is a calculation is matched to the presentation columns its formula names, as the extractor linked them (`report_column_uses`, `exact` or `case_normalised`): one `proposed` row per column, each once, in the order the formula first names them, `confidence` 90, and a `basis` that quotes the formula and says the calculation itself is rebuilt in the design. A calculation in which no column was linked (or a Knowledge Base without that table) is `unmatched`, with its formula, for the Operator to decide. `check-matches` counts the columns a report's formulas name as used by that report.
- **What has no row.** A dashboard prompt (it restricts the reports; it is not a column), and a report the page places that is not in the Knowledge Base; `source.md` and the command's output count both.
- **Refusals.** A tab whose folder has `fsd.md` or `fsd.docx` (the trace skill writes that tab's matches), and a folder that has `matches.csv` or `fsd_items.csv` without `source.md` (they were not written by `tab-matches`): exit code 2. A page that places no report of the Knowledge Base: nothing is written, exit code 3.
- **The check.** `check-matches` takes a folder that has `source.md` and neither `fsd.md` nor `fsd.docx` as a tab without an FSD. It checks everything of 10.9 except the anchors, allows the kind `not_known`, and adds `report_column_without_match`: every column of every report on the page named by the `replaces` row must have a row in `matches.csv`. A linked column whose lineage reaches no database table still fails with `no_physical_source`: the Operator decides it, the program does not hide it.
- **Decisions.** As in 10.8: one row of `decisions.csv` per verdict, by `item_id`. For a calculation the Operator confirms with the report column's Row identifier in `row_id` (it is in `basis`), or with the presentation column to use instead.

## 11. The developer test: dropped

The jar's `quiz` and `quiz-score`, which made questions from a Slice for someone to answer from an as-is document alone, were dropped in Story 7.11 (owner's decision, 2026-12-11), not rebuilt in the tools. A document is checked by `check-doc` and by its review (the obiee-review skill), best done in a new chat.

## 12. Researching a question: the ask skill, its report, `sql` and `check-citations`

The ask skill (`skills/obiee-ask/SKILL.md`, a step of `obiee-migration`, on Mary's menu) researches a question about an estate and writes a report. The report is not written from the units of a subject area, so `check-doc` does not apply to it. These are its rules; the tools are `python tools/kb.py sql` and `python tools/kb.py check-citations` (README, "Ask the Knowledge Base a question"). `sql --area "<name>"` runs the query on the database of one subject area (its Slice: the same tables, with only the rows that subject area needs) in place of the whole Knowledge Base; the as-is skill uses it to stay inside its subject area, the ask skill queries the whole.

- **Code fetches and checks; the skill reasons.** No command answers a class of question. The skill decides every table, column and link, and each next query from the last result.
- **The schema first.** Before its first query the skill reads the tables with their row counts and the watch-outs for `*`; before its first query on a table, that table's columns (meaning, `references_table`, `holds_list`, `note`) and its watch-outs. It takes no table, column or link from memory.
- **The plan** is a chain of declared links, each as `table.column -> table`, written before any data is fetched, with the side branches the notes and watch-outs call for. A join the schema does not declare is named in the report with the reason.
- **Counts before rows, one join at a time.** Each stage of the plan has a count taken from the tool. A list is complete: when `rows:` says more exist than were shown, the query is run again with the limit it names.
- **A list column is read through its list table** `<table>__<column>`, never joined on as it is.
- **The file** is `artifacts/research/<date>/<name>.md`: the folder of the day it was written, `<name>` being the question in a few lower-case words joined by hyphens. An existing report is never overwritten: the next one gets `-2`, `-3`.
- **The sections**, in this order: the question as the title; the status line (line 3); a line naming the knowledge folder, the estate and the date; `## Answer`; `## How it was researched` (the plan, the stage counts, the two derivations side by side); `## What was found`; `## How far this can be trusted` (empty links, `errors` and `unparsed`, one line per watch-out, what no Knowledge Base can show); `## Queries` (each in full, inside fenced blocks, one command to a line, in the order run); `## Open points`.
- **Confirmed twice.** Before the report is given to the user: (1) a second derivation that does not reuse the first one's queries, by a helper given only the question and the tool, or by the skill itself from the other end of the path, compared stage by stage; a difference is resolved, or becomes an open point with both numbers. It may be skipped only for an answer taken from one table. (2) One line for every watch-out of every table the queries touched, and of `*`: handled, does not apply, or could not be handled. (3) `check-citations` passes.
- **The status line** is `Status: draft. ...` until then. Afterwards: `Status: confirmed: second derivation agrees, <n> watch-outs handled, <n> citations checked.`; or it names the part that was skipped (`second derivation skipped (one table)`) or failed, in which case it begins with `draft`. It never says reviewed: `confirmed` means the three checks were made and passed, not that a person compared the statements with their rows.
- **Every fact comes from a query run in that chat and carries its citation**, in the form of section 3, copied from the tool's output. `sql` prints every value that is a Row identifier as a citation.
- **Rows without a Row identifier** (`errors`, `unparsed`, `coverage`, `catalog_versions`, the manifest) are stated without a citation, naming the table.
- **Nothing found is reported as nothing found**, with what was searched. Where the Knowledge Base cannot answer (a table the question needs has no rows, or no report column is linked to the repository), the report says so with the counts that show it, and is not filled from general knowledge of OBIEE.
- **Helpers.** Where the client can start them, a branch that is self-contained, reads much and returns little goes to a helper with the fixed brief in the skill; it returns counts, rows with citations and its queries, and writes no file. The skill runs one of a helper's queries again before it uses the result. Without helpers the skill does the same branches itself.
- **A trap found in use becomes a watch-out** in `KbSchema.WATCH_OUTS` (one table's, or `*`), or a column's `note`. It is never a special case in the skill or in the tools.

**What `check-citations <document.md>` checks.** Every citation in the file (found as `check-doc` finds them, section 3, the escapes included) must name a row of the Knowledge Base. Fenced blocks are not read, so the queries listed in a report are not taken for citations. It works on any markdown document, not only on a research report. It shows that the rows exist; it does not show that each statement is true of its row. The code is `tools/kb_citations.py`.

## 13. Helpers (sub-agents): the rule every skill follows

The context a skill works in is small (Architecture AD-17). No step reads a whole Knowledge Base, a whole Slice or a whole document: a skill takes one unit, reads what `unit` prints (one part at a time when it has several), writes that unit's part, and records it in the progress file. Where the client can start helpers, a skill hands pieces of this work to them. The rule is the same in every skill (the helper criteria of Story 6.6):

- **What goes to a helper.** A piece that is self-contained, reads much and returns little, and does not need the Operator: writing the section for one unit; reviewing one unit against what `unit` prints; fetching one branch of a question's plan; the second derivation of a research report (section 12). Pieces that do not depend on each other go to several helpers at once.
- **What does not.** A single lookup, a step that needs the Operator's answer, and pieces that need each other's results. There the skill works itself.
- **The brief is fixed** and written into the skill: the one unit or branch, the commands the helper may run (`unit`, `find`, `sql`, with the `--area` of the skill), the rules on citing (section 3), on quoting (section 9) and on not guessing, and the exact form of what to return.
- **A helper returns text and counts and writes no file.** The main skill alone writes the parts, runs `assemble-doc`, `check-doc` and `answer`, appends to the notes and the progress file, and asks the Operator.
- **A helper's text is checked before it is used.** Every Row identifier it cites is one the unit printed, and one count is confirmed by running one command again. A section that fails is written again, not used.
- **Without helpers the result is the same.** Where the client has none, or one fails, the skill does the same piece itself, one unit at a time, and `check-doc` gives the same result.

## 14. The designs and the test plans (Epics 7 and 8; Architecture AD-25, AD-26, AD-30 to AD-32)

Three kinds of document follow the as-is document. The skills write them, `assemble-doc` joins their parts, `answer` records answers to their questions, and `check-doc` checks them; the kind is the file name and the folder.

| File | Folder | Written by | Checked against |
|---|---|---|---|
| `to-be-model.md` | `artifacts/subject-areas/<area-folder>/` | to-be skill, "Design a subject area" | the units with `--used`: every row of the subject area, each marked used by a tab or not (AD-31) |
| `to-be-tab.md` | `artifacts/dashboards/<dashboard>/<tab>/` | to-be skill, "Design a tab" | the tab's `fsd_items.csv`, `decisions.csv`, and the shared designs it cites |
| `test-plan.md` | either of the two | test-plan skill | the design beside it |

Each is written as parts in `<name>.parts/`, joined in file-name order, with the opening rules of section 1. A shared design's parts are named `<b><nnn>-<unit-id>.md`: a block digit, so that the sections come in the order of 14.2 (0 the opening and overview, 1 new tables, 2 relationships, 3 measures, with `3900-added-for-tabs.md` for measures a tab defines, 4 hierarchies, 5 security, 6 variables, 7 gaps, `9700` Left out, `9800` Not described, `9900`/`9910` the questions), then the unit's position. A design's decisions are open questions with an `Options:` line; there is no section of decisions or findings of its own. The status line: line 1 is the status line (`Status: draft, not reviewed`; `Status: reviewed <date> (...)`; for a shared design that a tab changed after its review, `Status: changed since review <date> (added for <dashboard>/<tab>)`; a second tab is added inside the brackets, after a comma), then a title, then a table of facts about the document. Every one ends with `## Open questions` and `## Answered questions` (sections 4 to 6). Citations of the Knowledge Base are `[kb:...]` (section 3); an answer is `[answer:Q<n>]`.

### 14.1 Items and how they are cited

An item of a shared design has an identifier: a letter for its kind and two digits, and for a column the table's identifier, a dot, `C` and two digits. Past 99 the number simply grows (`M100`); a leading zero beyond two digits (`M001`) or a single digit (`M1`) is malformed.

| Identifier | Item |
|---|---|
| `T01` | a new table or view |
| `T01.C03` | a column of it |
| `R01` | a relationship of the semantic model |
| `M01` | a measure |
| `H01` | a hierarchy |
| `S01` | a security rule |

An item is either a heading that begins with its identifier and a full stop (`### T01. SALES_FACT`, `#### M01. Revenue`), or a row of a markdown table whose first cell is exactly its identifier (`| T01.C03 | ... |`). An identifier is used once in a document and never changes once the design has been reviewed; a removed item leaves its number unused. Another document cites an item as `[model:<area-folder>#<identifier>]`, for example `[model:sample-sales#M01]`. An item added for a tab after the review has, on its own line under the heading or as the last cell of its row, `Added for: <dashboard>/<tab>`.

### 14.2 `to-be-model.md`: the shared design of a subject area

Opening table: `| Subject area | <exact name> |` (this is how `check-doc` finds the area), `| As-is document | as-is.md, <its status line> |`, `| Tabs that use it | <count> |`, `| Storage mode | ... |`, `| Gold names | ... |`.

Every heading item `T`, `M`, `H` and `S` has the line `Used by a tab: yes` or `Used by a tab: no` under its heading (`yes` when any row it cites is used by a tab). Every `M` and `S` item has a line that starts `DAX` outside a fenced block: `DAX (proposal, to be signed):` or `DAX row filter (proposal, to be signed):` followed by the DAX as an indented block, or `DAX: none until Q<n> is answered.` (AD-32; the form and the practices: `skills/obiee-to-be/references/power-bi-practices.md`). A new table that is a reporting view has a last column `Reads from gold`, from `gold-names.csv`.

| Section | Holds |
|---|---|
| `## New tables and views` | Database tables are written first, so that the semantic model can name their columns. One `### T<nn>. <NAME>` per table or view, then a table with the columns: `\| T<nn>.C<nn> \| <column> \| <type> \| <empty allowed> \| <comes from> \|`. `<comes from>` cites the database column or the logical column it is made from (`[kb:...]`); a column that is computed says so and cites what it is computed from. Types are the platform-neutral words of the to-be rules (text, length n; whole number; number with precision and scale as recorded, or "decimal places: missing"; date; date and time; true/false); what the export does not hold is "missing", never a guess |
| `## Semantic model` | A model table is a block `#### Model table <name>` under its measures' part, whose field table's first column header is `#` (so that no row reads as an item); it is not an item, and a field points to its `T..C..`. `### Relationships` (a table of `R<nn>` rows, one per physical join that pairs columns; a join on another condition is a question: from table and column, to table and column, cardinality, direction, each citing the join it replaces), `### Measures` (`#### M<nn>. <name>` each: the OBIEE formula it replaces copied exactly in a fenced block with its citation, the aggregation, and the proposal for the measure labelled `Proposal (not from OBIEE; to be signed):`), `### Hierarchies` (`#### H<nn>. <name>`: levels in drill order, each citing its level), `### Security` (`#### S<nn>. <name>`: the role, what it filters, citing the rule it replaces) |
| `## Proposed for Data Engineering (to be settled with the architects)` | Heavy logic by the team's rules, one `### DE<n>.` each (not an item) |
| `## Not used by any tab today` | Counts and names of what no tab uses, from `python tools/kb.py used --area "<name>"`, by name only (no marker). Designed above all the same (until 2026-12-12 this was `## Left out` and was not designed) |
| `## Not described` | A row of the subject area that the design does not carry, with the reason (as in section 5) |

What must be covered: every row that `units --area "<name>" --used` marks `REQUIRED` (with or without `, not used by any tab`) is cited in the design or listed under `## Not described`. A measure is defined once: two `M` items whose first fenced block holds the same text (white space aside) and that cite the same rows are a `duplicate_item`. (The formula alone is not enough: OBIEE's templates such as `"%1" - "%2"` repeat.)

### 14.3 `to-be-tab.md`: the design of one tab

Opening table: `| Tab | <dashboard>/<tab> |`, `| Matches | from the reports placed on the tab \| from an FSD |`, `| Subject areas | <exact name>; <exact name> |`.

| Section | Holds |
|---|---|
| `## Fields` | One entry per item of `fsd_items.csv` that needs data and has a confirmed verdict: `### <item_id>. <caption>`, then the lines `Match: [kb:<the confirmed row>]` (one per confirmed column) and `From: [model:<area-folder>#<identifier>]` (one or more: the items of the shared designs that supply it), and an optional `Note:` line |
| `## Filters and prompts` | The tab's own filters and prompts as its reports hold them, each a row `\| P<nn> \| <what> \| <the condition or prompt, copied exactly> \| [kb:...] \|`. A tab migrated from an FSD takes them from the FSD's items of kind `filter` |
| `## Unresolved fields` | One line per item that needs data and is not in `## Fields`: `- <item_id>: <the reason>` (no confirmed verdict; rejected and nothing confirmed; the subject area has no shared design yet: name it) |

Every field under `## Fields` has at least one `From:` line with a `[model:...]`, and every unresolved line has a reason; otherwise the field counts as not covered. A tab's design defines no table and no measure: it has no heading or row with a `T`, `R`, `M`, `H` or `S` identifier, other than the tab's own item ids (an FSD item may be called `M01`). A field the shared design lacks is added there first (14.1, `Added for:`), and only then cited.

### 14.4 `test-plan.md`

Opening table: `| Design | to-be-model.md \| to-be-tab.md |`, `| Its status | <the design's status line> |`.

Each test is a heading and eight lines, in this order:

```
### TEST-001. <what is tested, in a few words>
Tests: [model:<area-folder>#M01]
Compares: <the OBIEE side, with the formula as extracted and its citation> with <the new side>
Level of detail: <the grain at which the two are compared>
Filters: <the choices made on both sides, or "none">
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: <what must exist to run it>
Dummy data: can be tried | cannot be tried (<why>)
Result:
```

`Tests:` cites what the test is about: in a subject area's plan one or more items of the shared design; in a tab's plan one or more field item ids or `P` items of the tab's design, written bare (`Tests: K1, P02`). A tab's plan refers to the model's tests by citation, `[test:<area-folder>#TEST-003]`, and does not repeat them. `Result:` stays empty in phase 1. An expected result the Knowledge Base cannot state is an open question.

What must be covered: in a subject area's plan every `T`, `R`, `M`, `H` and `S` item of the shared design is named by at least one test (`[model:<area-folder>#<id>]` on a `Tests:` line; a column is covered by a test of its table, and a test that names only `T01.C03` does not count as a test of `T01`); in a tab's plan every field item and every `P` item, named bare on a `Tests:` line. The plan finds its design from its `| Design |` row, or else the one design beside it. `Result:` stays empty in phase 1: text after it is a `malformed_test`.

### 14.5 What `check-doc` reports for these documents

| Finding | Document | Raised when |
|---|---|---|
| `not_covered` | shared design | a row `units --used` marks required is neither cited nor under `## Not described` |
| `unknown_citation` | all | a `[kb:...]` names a row that is not in the subject area's Slice (for a tab's design: in the Knowledge Base) |
| `duplicate_item` | shared design | an identifier is used twice |
| `malformed_item` | shared design | an item heading or row whose identifier is not of the forms of 14.1 |
| `item_without_used_mark` | shared design | a `T`, `M`, `H` or `S` heading without `Used by a tab: yes` or `no` |
| `item_without_dax` | shared design | an `M` or `S` heading without a line that starts `DAX` |
| `item_in_tab_design` | tab's design | a `T`, `R`, `M`, `H` or `S` item in a tab's design |
| `field_not_covered` | tab's design | an item that needs data is neither under `## Fields` nor under `## Unresolved fields`; a field without a `From: [model:...]`; an unresolved line without a reason |
| `match_not_cited` | tab's design | a confirmed verdict's column is not on a `Match:` line of its field |
| `unknown_model_item` | tab's design, test plan | a `[model:...]` names an item that the subject area's `to-be-model.md` does not hold, or a subject area with no shared design |
| `unknown_test` | test plan | a `[test:...]` names no test of that subject area's plan |
| `malformed_test` | test plan | a test without one of its eight lines, or with them out of order |
| `item_not_tested` | test plan | an item or field the plan must cover (14.4) that no test names |

The status, question and answer findings of section 8 apply to all three; the status `changed since review` is accepted for `to-be-model.md` only. Citations: a shared design's must be rows a unit of the Slice prints (as for `as-is.md`); a subject area's test plan's, rows of the Slice; a tab's design's and a tab's test plan's, rows of the Knowledge Base. Other documents are looked for under the artifacts folder the document's own path is in. `--unit` works on `as-is.md` and `to-be-model.md` only (every row, for both). Exit codes as everywhere: 0 no finding, 3 findings, 2 wrong usage (also: a tab's folder without `fsd_items.csv`, a test plan whose design cannot be found).

## 15. The semantic layer: gold names, the build and the comparison (Epic 8; Architecture AD-31 to AD-34)

| File | Folder | Written by | Holds |
|---|---|---|---|
| `gold-names.csv` | `artifacts/subject-areas/<area-folder>/` | `gold-names`, then Data Engineering | `obiee_schema`, `obiee_table`, `obiee_column` (empty on a table's row), `used_by_tab` (`yes`, `no`, `gone`), `gold_table`, `gold_column`. A column's empty `gold_table` is its table's |
| `to-be-model.spec.json`, `to-be-model.spec.check.csv` | the same | the agent ("Build the semantic layer"), then `check-spec` | The build spec: what the generator needs, copied from the reviewed design by the agent (the form: `skills/obiee-migration/references/build-spec.md`), with the design's checksum and status line; and `check-spec`'s findings against the design. `build-model` builds only from a spec that passes (Architecture AD-35) |
| `build/views/<view>.sql` | the same | `build-model` | One `CREATE VIEW` per T item, an explicit column list, each column commented with its T column and the OBIEE column |
| `build/model/<Area>.pbip`, `<Area>.SemanticModel/`, `<Area>.Report/` | the same | `build-model` | The PBIP project: the model in TMDL (`definition/database.tmdl`, `model.tmdl`, `expressions.tmdl` with the parameters Server and Database, `relationships.tmdl`, `tables/<model table>.tmdl`, `roles/<role>.tmdl`), and an empty report so that Power BI Desktop opens it |
| `build/placeholders.csv`, `build/model-check.csv`, `build/DEPLOY.md` | the same | `build-model` | Every value left open (`<<...>>` in the files); every break of the practices the tool checks; the deployment checklist |
| `build/compare/` | the same | `build-compare` | Per test, `obiee.sql`, `model.dax` and `README.md`, or a README for a test run by hand; `compare` writes `result.csv` beside the exported results |

The generator reads no markdown: it reads the checked spec. What the agent copies into the spec, and `check-spec` finds again in the design, is described in section 14.2 and `skills/obiee-to-be/references/document-structure.md`: the T items' column tables, `Reads:` and `Date table:` under each model table and its field table, the R rows (From is the many side), each M item's `Home table:`, `Format:`, `Display folder:`, `Description:` and DAX block, each H item's level table, each S item's DAX row filter. A figure test of a subject area's test plan carries `OBIEE query:`, `DAX query:` (indented blocks) and `Keys: <n>` between `Dummy data:` and `Result:`.
