# Answers and closings: taking them in, and keeping them when the document is written again

An answer is the user's. It is kept in the document itself: the question moves, under its number, from the section Open questions to the section Answered questions, with the date and the answer as given. Once recorded it is never changed or removed, by any skill, and it survives every regeneration of the document. A statement that rests on an answer says so with the marker `[answer:Q<n>]`, so that nobody reads it as something OBIEE recorded.

Read `assemble.md` (beside this page) first: it names the files and gives the two commands, `assemble-doc` and `check-doc`. `<doc>` is `artifacts/subject-areas/<area-folder>/as-is`, `<area>` the subject area's exact name.

## Inputs

`<doc>.md`, `<doc>.parts/` and `<doc>.progress.csv`. If the document or its parts are missing, there is nothing to take answers into: say so and stop.

## Recording an answer

```
python tools/kb.py answer artifacts/subject-areas/<area-folder>/as-is.md Q<n> "<the answer in the user's words>"
```

- Add `--date yyyy-mm-dd` if the answer was given on another day than today.
- If the user typed the answer after `Answer:` in the document, run the same command with no answer text: `python tools/kb.py answer <doc>.md Q<n>`. The typed answer is recorded.
- The command moves the question in the document and adds the lines `Answered: <date>` and `Answer: <text>`. It prints `recorded:` and ends with exit code 0. Nothing else in the document changes.
- It refuses, with a line that begins `error:` and exit code 2, a number that is not an open question, a question that is already answered, and an empty answer.
- Do not edit the sections Open questions or Answered questions of the document by hand, and never change a recorded answer. If one turns out wrong, raise a new question (step 3d below).
- **Closing a finding is the same command with the finding's number**: `python tools/kb.py answer <doc>.md F<n> "<what was decided, in the user's words>"`; with no text it records what the user typed after `Closing:`. The finding moves from the section Findings to the section Closed findings, with the lines `Closed: <date>` and `Resolution: <text>`. A second closing of the same finding is refused. A closing is never changed or removed, and the sections Findings and Closed findings of the document are never edited by hand. The parts `985-findings.md` and `986-closed-findings.md` stay as they were: `assemble-doc` takes the closed findings from the document and leaves them out of Findings.
- The part `990-open-questions.md` still lists the question afterwards, and the part `991-answered-questions.md` stays as it was. Leave both: `assemble-doc` takes the answered questions from the document and leaves them out of Open questions. Wherever a step reads `990-open-questions.md`, a question that the document holds under Answered questions counts as answered, not as open.

## Taking in answers

**1. Collect.** Answers come two ways:

- typed into the document: run `python tools/kb.py assemble-doc <doc>.md`. If it ends with exit code 3, it has written nothing and prints each open question that has a typed answer, with the answer as typed (`Q4: Euro.`). Those are the answers to take in. If it ends with 0, no answer was waiting in the document;
- said in the chat: match each to its question number, or to its finding number when the user says what was decided about a finding. If you cannot tell which question or finding it belongs to, ask. A closing cannot be undone: before you record one, read the finding's heading, and if what the user says does not fit it (they speak of a misspelling and the finding is about two sources that differ), quote the heading back and ask which finding they mean. This step needs the user, so you do it yourself, never through a helper.

"I don't know" or "to be checked" is not an answer: leave the question open and say so.

**2. Record each answer and each closing first**, with the command above, all of them, before changing any section, so that nothing is lost if the run stops.

**3. For each answer, in turn:**

a. Read `990-open-questions.md` and find the question's `Raised in:` line. Print that unit (`python tools/kb.py unit <unit-id> --area "<area>"`), then read that unit's part. Change only the statements the answer bears on: where the section said "not recorded (open question Q4)", state what the answer says and end the statement with `[answer:Q4]`. Leave everything else in the section as it is. Write the part back.

b. If the answer disagrees with what the printout records, do not overwrite the recorded fact. State both: what the export records, with its marker, and what the answer says, with its answer marker. If someone has to decide between them, add a new open question saying how to check.

c. If the answer is partial or raises a further doubt, add a new question with the next number (one more than `last_question` on the last line of the progress file) to `990-open-questions.md`.

d. If the user says an answer recorded earlier was wrong, the recorded answer stays. Add a new open question that asks again, with one more line placed before its `Answer:` line: `Earlier answer (Q<n>, <date>): <the answer> — said to be wrong because <what the user said>`. Record the new answer under the new number, and make the statements cite the new number.

e. Read `000-summary.md`. If it mentions the question or the point, update it the same way and write it back. If its first line says reviewed, set it to `Status: draft, not reviewed`: the text has changed since the review.

f. Append to `<doc>.notes.md` under a line `## answers`: `- Q4 answered: <the statement> [answer:Q4]`.

g. Append to `<doc>.progress.csv`: `<unit-id>,written,<highest question number>,answer Q4`. The `written` line tells the review to look at this section again.

**3F. For each closing, in turn.** Most closings change no section: the finding is closed and that is all. Only if the resolution changes what a section should say (the user states which of the two sides holds, or how the thing is to be read): print each unit named in the finding's `Found in:` line (read it in `985-findings.md`), read that unit's part, and add or change the one statement concerned so that it says what was decided and ends with `[finding:F<n>]`. What the export records stays, with its own marker; the resolution never replaces it. Then do e to g as for an answer, writing `- F<n> closed: <the statement> [finding:F<n>]` in the notes and `closing F<n>` in the progress line. A resolution that is partial or raises a new doubt becomes a new open question.

**4. Assemble and check** as in `assemble.md`: run `assemble-doc` and `check-doc` until `assemble-doc` writes the document and `check-doc` has no finding. The `answered:` line of `assemble-doc` must name every question you recorded, and its line about closed findings every finding you closed.

**5. Report**: which answers and closings were recorded, which sections changed, how many questions and how many findings are still open, and that the document is a draft until the changed sections have been reviewed.

## Regenerating: writing the document again after the Knowledge Base changed

The sections are written again from the new units. The questions and the answers are kept and applied again; the closed findings are kept and not raised again. Never delete `<doc>.md`: the answers and the closings are in it.

**1.** If `<doc>.md` exists, run `assemble-doc`. It refuses (exit code 3) if the document holds a typed answer that is not recorded: record those first (above) and run it again. When it writes, it lists the parts that exist, and its line `answered:` gives the lines of the document where the answered questions stand: read those lines of the document, and only those. If it ends with exit code 2 because the parts are gone, find the line `## Answered questions` in the document and read from there to the next line that starts with `## `.

**1F.** The same run of `assemble-doc` names, on its line `closed:`, the lines of the document where the closed findings stand (without it, find the line `## Closed findings` and read to the next line that starts with `## `). Read them: step 5.2 of the skill raises none of them again and reuses none of their numbers. Where a resolution was applied to a section (`[finding:F<n>]`), apply it again when you write that unit, as for an answer in the table below. Create `986-closed-findings.md` as in step 3 of the skill if it is missing; `985-findings.md` is written anew in step 5.

**2.** Read `990-open-questions.md` and `993-questions-the-export-answered.md`, if they exist. Find the highest question number in them, in the answered questions and in the progress file.

**3.** Start the new run:
- append to `<doc>.progress.csv` (create it with its header line if missing): `_run,start,<highest question number>,<extracted_at>` (step 1.4 of the skill gives the value);
- write `<doc>.notes.md` anew with its one heading line, and `992-not-described.md` and `993-questions-the-export-answered.md` anew as in step 3 of the skill; create `990-open-questions.md` and `991-answered-questions.md` as in step 3 if they are missing. A question that was in the old `993` part is not carried over: if the doubt comes up again it is a new question with a new number;
- compare the parts that exist with the new list of units. A part numbered 001 to 989 whose file name is not exactly the name a unit of the new list gets (`<nnn>-<unit-id>.md` with its new position, or `<nnn>-<unit-id>-p<n>.md` for a unit printed in parts) belongs to a unit that is gone or has moved: write it as an empty file, so that it adds nothing when the parts are joined.

**4.** Go back to the skill, step 4, and write every unit. For each unit, after printing it and before deciding the questions, take the questions whose `Raised in:` line names this unit: the open ones from `990-open-questions.md`, the answered ones from the lines you read in step 1. A unit that has such a question you write yourself, not through a helper. The unit identifiers may have changed since the question was asked (an older document may name `table-01-fact-revenue-p1`): a question belongs to the unit whose printout now holds what it asks about, and when you keep an open one you correct its `Raised in:` line.

| The question is | And the new printout | Do |
|---|---|---|
| open | still leaves the doubt | Keep it as it is, with its number. Point to it from the section. Do not add it again |
| open | now settles it | Take it out of `990-open-questions.md` and append it to `993-questions-the-export-answered.md` with a `Settled by:` line (step 5.1 of the skill). State the fact in the section with its marker |
| answered | does not contradict the answer, and what it is about still exists | Apply the answer: state it in the section with `[answer:Q<n>]`. Do not ask the question again |
| answered | contradicts it, or what it was about is gone | Do not apply it. Add a new open question with a new number that asks again, with one more line, placed before its `Answer:` line: `Earlier answer (Q<n>, <date>): <the answer> — no longer fits because <what changed>`. The old question stays under Answered questions, untouched |

New doubts get new numbers, as always. A number is never used again.

**5.** When all units are written, finish with steps 5 to 7 of the skill. `assemble-doc` carries the sections Answered questions and Closed findings over unchanged. In the report, list: answers applied again, questions asked again because the answer no longer fits, questions the export now answers, and any answered question whose unit no longer exists (its answer stays in the document and is applied nowhere).
