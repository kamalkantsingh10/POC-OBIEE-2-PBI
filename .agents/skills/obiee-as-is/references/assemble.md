# The files of a document, and how it is assembled and checked

The as-is skill, the answers procedure and the review skill all use this page. Run every command from the project folder.

## The files

`<area>` is the subject area's exact name ("Sample Sales"); `<area-folder>` is that name in lower case with every run of other characters than letters and digits as one hyphen (`sample-sales`). Write `<doc>` for `artifacts/subject-areas/<area-folder>/as-is`.

| File | What it is | Who changes it |
|---|---|---|
| `knowledge/` | The Knowledge Base and the subject area's database | Only the tools. Never read or write here; use the commands |
| `<doc>.parts/` | The document in pieces, one small file per section | The skills. This is where all writing and correcting happens |
| `<doc>.md` | The document people read. It also keeps the users' answers, in its section Answered questions | Only the commands `assemble-doc` and `answer`. Never edit it yourself, never delete it |
| `<doc>.progress.csv` | Which unit is written, which is reviewed | Lines are added at the end, never changed |
| `<doc>.notes.md` | Two or three lines per unit, for the summary | Added to |
| `<doc>.md.check.csv` | Findings of `check-doc` | The tool |
| `<doc>.md.review.csv` | Findings of the review | The review skill |

The parts, in the order they are joined (the order of their file names):

- `000-summary.md`: the status line, the title, the opening, "The model in one page".
- `<nnn>-<unit-id>.md`: one per unit; `<nnn>` is the unit's position in the list `python tools/kb.py units --area "<area>"` prints, as three digits (`001-overview.md`, `002-table-01-fact-revenue.md`). The name matters: `check-doc` compares a part with the unit it is named after. A unit printed in several parts has one file per printed part, `<nnn>-<unit-id>-p<n>.md`; each is compared with that unit.
- `980-observations.md`: what shows only when two units are put side by side.
- `985-findings.md`: the open findings, F1, F2 …: what looks wrong and waits for the user's decision (`questions.md`). `986-closed-findings.md`: the heading `## Closed findings` only.
- `990-open-questions.md`, `991-answered-questions.md`, `992-not-described.md`, `993-questions-the-export-answered.md`.

Why pieces: no step ever has to read or rewrite the whole document. A correction touches one small file, and the tool rebuilds the document from the pieces, always the same way.

## Assembling

```
python tools/kb.py assemble-doc artifacts/subject-areas/<area-folder>/as-is.md
```

It joins every `.md` file of `<doc>.parts/` in file-name order, puts one empty line between two parts, and writes `<doc>.md`. It prints each part with the lines it became, the number of parts and the number of lines. A part that is empty adds nothing.

**Answers are kept.** Before it writes, it reads the document that is there. That document's section Answered questions is carried over exactly as it is, in the place of the part `991-answered-questions.md`, and a question answered there is left out of Open questions even though `990-open-questions.md` still lists it. It then prints a line `answered:` with the number of questions carried over, their numbers, and the lines of the document they now stand at. So the answered questions are read from the document at those lines, never from the parts. **Closings are kept the same way**: the document's section Closed findings is carried over in the place of the part `986-closed-findings.md`, a finding closed there is left out of Findings even though `985-findings.md` still lists it, and a line names the closed findings and their lines in the document.

- **Exit code 0:** written.
- **Exit code 3: not written.** The document that is there holds an answer a user typed after `Answer:` under an open question. The command lists those questions with the answers as typed. Nothing is lost: record each as it says (`python tools/kb.py answer <doc>.md Q<n>`, with no answer text; see `answers.md`, beside this page), then run the command again. Never get round this by changing or deleting the document.
- **Exit code 2:** the parts folder is missing or has no part; the line that begins `error:` says which.

## Checking

```
python tools/kb.py check-doc artifacts/subject-areas/<area-folder>/as-is.md
```

It works out by itself what the document must cover: it finds the subject area from the document's folder and from the row "Subject area" of the table at the document's top. If it says the two disagree, or that it found none, add `--area "<area>"`.

It prints the status, rows required and covered, citations checked, questions open and answered, the numbered findings of the document open and closed (open ones do not fail the check, as open questions do not), the number of findings and of warnings, the findings counted per unit (`by unit:`), and, unit by unit, each wrong marker and each wrong quote with its line. Exit code 0 means no finding (warnings do not count). Code 3 means findings: they are in `<doc>.md.check.csv`, with the columns `finding`, `row_id`, `table`, `line`, `unit_id`, `detail`. Code 2 means an input is missing; the line that begins `error:` names it.

`unit_id` says where to make the correction: the unit that states the row, or the part the line is in (`overview` is the part `001-overview.md`; `summary`, `observations`, `open-questions` and so on are the opening and closing parts).

It also prints a note naming the parts that belong to no unit (`observations`, `questions-the-export-answered`) and are therefore not compared with a unit. That is expected.

## Fixing findings

Work one unit at a time, in the order the summary lists them. For a unit: read at most 30 lines of the check file to see its findings, print the unit (`python tools/kb.py unit <unit-id> --area "<area>"`), read the unit's part, and correct it: change only the lines concerned, in place if you can edit a file that way, or by writing the part back with them changed. When the units are done, assemble and check again. Repeat until the exit code is 0. Correct in the part, never in `<doc>.md`.

| Finding | What to do |
|---|---|
| `unit_without_progress` | A unit has no line `written` (or one per part) in `<doc>.progress.csv`: the document was assembled before every unit was done. Write that unit's part now, even when it has no row to cover, record its line, and assemble again |
| `not_covered` | A required row is not cited. In the printout of the unit named, find the line that carries this row's marker (it ends with `REQUIRED`), and add what it says to the unit's part, with the marker. Only if there is nothing to say about it, add a line for it to `992-not-described.md` with the reason |
| `unknown_citation` | A marker was mistyped or cut, or names a row that no unit states. In the part named, find it (the `line` is the line of `<doc>.md`; the output of `assemble-doc` says at which line each part starts), and copy the marker again from the printout, exactly. If no line of the printout carries such a marker, the statement has no source: take it out |
| `quote_not_in_unit` | A text between backticks or in a fenced block is not in any unit's printout character for character. If it is meant as a quote, copy it again from the printout, exactly. If it is your own wording (a column written as TABLE.COLUMN, a file name, a suggested query, a word stressed), take the backticks or the fence away |
| `citation_from_other_unit` | A warning, not a failure. A unit's section cites a row that another unit states. Leave a plain pointer as it is. If the sentence says something about the other unit's row, move it to the notes as an observation and out of the section (`questions.md`, "Observations across sections"). The review looks at each one that remains |
| `unknown_answer` | An answer marker names a question that the document's section Answered questions does not hold. If the user gave that answer, record it (`answers.md`); otherwise the statement loses its answer marker and the question stays open |
| a finding of the check about the form of a numbered finding (F1, F2 …) | Restore the form in `questions.md`, "Findings": the heading `### F<n>. …`, the lines `Kind:`, `Found in:`, `What the export shows:`, `Why it may matter:`, `How to check:`, `Closing:`, a number used once |
| `unknown_finding` | The marker names a finding the document's section Closed findings does not hold. If the user closed it, record the closing (`answers.md`); otherwise the statement loses the marker |
| `malformed_question` | Restore the form in `questions.md`: the heading, the lines `Why it matters:`, `How to get the answer:`, `Answer:`, a number used once |
| `not_described_without_reason` | Add the reason after the marker |
| `bad_status` | Line 1 of `000-summary.md` must be exactly `Status: draft, not reviewed` or the reviewed form |
| `reviewed_with_findings`, `reviewed_without_review_log` | The document says reviewed too early. Set line 1 of `000-summary.md` back to `Status: draft, not reviewed`, fix the other findings, and run the review |

If the summary says the document is not its parts joined, run `assemble-doc` and check again before fixing anything.

A document is never called complete, checked or ready while `check-doc` reports a finding.
