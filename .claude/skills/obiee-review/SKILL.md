---
name: obiee-review
description: "Review what a skill wrote before it goes to users. An as-is document, a to-be design and a test plan are checked against the units they were written from, one unit at a time; the matches proposed for an FSD are checked item by item against the FSD and a fresh lookup. Findings are logged, clear errors corrected, doubts turned into questions, and only then is the output marked reviewed. Use when the user asks to review or check an as-is document, the matches of an FSD, a to-be design or a test plan, or after one has been written or changed."
---

# Review a document before it goes to users

## Why this exists

The as-is document was written by an AI, and people will build tables from it. A sentence that reads well and is wrong is the worst outcome of this whole project. Your job is to find such sentences before a user does.

The work is divided. `check-doc` does the mechanical part: it proves that every required row is cited, that every marker is one a unit prints, and that every text between backticks or in a fenced block is in a unit's printout character for character. It cannot tell whether a sentence says what its row says. That is your part, and it is where your effort goes: **meaning**.

Three habits make a review worth having:

- **Do not trust the writer, and do not trust your memory.** A review is only worth anything if it checks the text against the source and not against what someone remembers of the source. So you print each unit again, every time, even if you wrote the section a moment ago and are sure you know the unit. If you wrote this document earlier in this chat, the review is less independent: say so, and record it in the status line (step 7).
- **Read the unit's printout first, the section second.** Form your own view of what the section must say before you see what it says. Then check the section against the printout, never the printout against the section.
- **Settle or ask; never smooth over.** A clear error is corrected from the printout and logged. A doubt you cannot settle from the printout becomes an open question. Nothing is quietly reworded to sound safer.

You are not an editor. Leave correct text alone, however you would have phrased it.

This skill reviews five things. **An as-is document**: the rest of this file. **The matches the trace skill proposed for an FSD** (`artifacts/dashboards/<dashboard>/<tab>/matches.csv`): read `references/matches.md`, beside this file, and follow that instead of the steps below. **A to-be design**, the shared design of a subject area (`artifacts/subject-areas/<area-folder>/to-be-model.md`) or the design of a tab (`artifacts/dashboards/<dashboard>/<tab>/to-be-tab.md`): read `references/to-be.md` and follow it; it builds on the rules and the log of this file. **A test plan** (`test-plan.md` beside either design): read `references/test-plan.md` and follow it. **A reporting view** (`artifacts/shared-views/vw_<name>/vw_<name>.md`): read `references/view.md` and follow it. The three habits above hold for all five.

## Rules that hold throughout

- One unit at a time: one printout (what `python tools/kb.py unit` prints), one section, the findings logged, the unit recorded, then the next. Never read the whole document, and never open a file under `knowledge/`.
- Read every printout whole, as the command prints it. Never pass it through `grep`, `cut`, `head` or any other filter: a line cut short or left out is a line you have not checked. A unit too long to read at once is printed part by part with `--part <n>`.
- Corrections are made in the parts, never in `<doc>.md`, which the tool rebuilds from them (`assemble-doc`). To correct a part, change only the lines the finding concerns, in whatever way you can edit a file: replace those lines in place, or read the part and write it back with them changed. Nothing else in the part changes.
- Backticks and fenced blocks are only for text copied exactly from a printout. A correction never adds any other text between them.
- Never change or remove a recorded answer or the closing of a finding, and never edit the document's sections Answered questions and Closed findings. Never remove an open question that has no answer.
- Never write into `knowledge/`.
- The status line changes to reviewed at the very end, and only if every unit was reviewed and `check-doc` passes. If you stop early for any reason, the document stays a draft.

## Inputs

`<area>` is the subject area's exact name; `<area-folder>` is that name in lower case with every run of other characters than letters and digits as one hyphen ("Sample Sales" gives `sample-sales`). `<doc>` is `artifacts/subject-areas/<area-folder>/as-is`. Run every command from the project folder. The skills live side by side, so `../obiee-as-is/` is the as-is skill's folder.

| Input | Needed |
|---|---|
| Python 3.8 or later | Yes. Run the tool as `python tools/kb.py`; where that name is not found, use the name Python has on this system. Install nothing |
| The Knowledge Base under `knowledge/` | Yes. `python tools/kb.py units --area "<area>"` must list the units. If it ends with a line that begins `error:`, the document cannot be reviewed; show the line and stop |
| `<doc>.parts/` and `<doc>.progress.csv` | Yes. If missing, there is no document written by the as-is skill at that path; list the folders under `artifacts/subject-areas/` and stop |
| `../obiee-as-is/references/document-structure.md`, `questions.md` | Yes. What a section must contain, the wording rules; the form of a question, observations |
| `../obiee-as-is/references/assemble.md` | Yes. The files, the commands `assemble-doc` and `check-doc`, what to do about each finding |
| `<doc>.notes.md` | Yes, but you do not read it before step 5: until then you only append to it, so that the writer's summary does not colour your reading of the units |
| `<doc>.md` | Yes. Its section Answered questions holds the users' answers; `assemble-doc` prints, on its line `answered:`, the lines of the document they stand at |

## The review log

`<doc>.md.review.csv`, one line per finding. Put every value in double quotes and double any double quote inside a value.

```
"unit","line","kind","detail","action"
```

- `unit`: the unit id. For a finding about a question: the unit in the question's `Raised in:` line. For the opening: `_summary`; for the observations part: `_observations`; for the document's numbered findings (F1, F2 …, the part `985-findings.md`): `_findings`.
- `line`: the line number, in the part file, where the statement stood before your correction (for `missing`, the line where you added it). For a finding about a question: the line of its `### Q<n>.` heading in `990-open-questions.md` as the file was when you first read it in step 4, before any correction; note the numbers then.
- `kind`: one of `unsupported`, `wrong`, `missing`, `misquoted`, `unclear`, `bad_question`. `bad_question` is for the form and the how-to of a question. A wrong or unsupported fact inside a question's "Why it matters" or "Assumed meanwhile" is `wrong` or `unsupported`, logged under the question's unit.
- `detail`: the first words of the statement, what was wrong with it, and what the printout says.
- `action`: `corrected: <what it says now>`, `removed`, `added`, `moved to observations`, `moved to findings`, `question rewritten`, `noted: the export answers it`, or `asked as Q<n>`.

A unit with no finding gets no line.

**Every finding that changes a fact also goes into the notes.** The notes file is only ever added to, and the opening was written from it, so a statement you correct in a section can live on there and return in the summary. Append to `<doc>.notes.md`, under a line `## review`, one line per such finding, in one of three forms. Each names the note it supersedes by that note's first words, so that step 5 can match them; you find those words in step 5, when you read the notes, and until then write `supersedes: to be matched`.

- changed: `- Correction (<unit_id>): <what the section says now, with its marker>; no longer: "<first words of what it said>"; supersedes the note "<first words>"`
- added (`missing`): `- Correction (<unit_id>): added: <the statement, with its marker>; supersedes no note`
- removed: `- Correction (<unit_id>): removed, the printout does not say it: "<first words>"; supersedes the note "<first words>"`

## Steps

### Step 1. See what there is to review

1. Read the reference files named above, then run `python tools/kb.py units --area "<area>"`: the units in order, each as `position. identifier (kind; parts; rows to cover) title`.
2. Read `<doc>.progress.csv` (columns `unit_id,status,last_question,note`). Only the lines after the last line whose `unit_id` is `_run` count. For each unit, its state is the status on its last line: `written` means it needs review, `reviewed` means it has been reviewed since it was last written.
3. If a unit of that list has no line at all, the document is not finished. Say which units are missing, say the as-is skill must finish first, and stop.
4. If no unit is `reviewed` yet, this is a fresh review: write the log anew with only its header line. Otherwise leave it and add to it.
5. Tell the user how many units are to be reviewed and, if some are already done, that you are resuming.
6. **A large document is reviewed in batches.** One chat that reads many units one after the other reads the last ones less carefully than the first: in trials on subject areas of 27 units, reviewers skipped checks near the end. So one chat reviews at most **8 units** (step 3), counted from the first unit still `written`. If more than 8 units are `written`, tell the user now: this chat reviews the next 8, then stops; the review goes on in a new chat (start this agent again and choose the same review item), which resumes here from the progress file, as often as needed. Steps 4 to 8 run in the chat that reviews the last batch. If you can start helpers, you need no new chat: each unit goes to its own helper, which reads only that unit (step 3, "With helpers"), and the agent can give a whole batch to a batch helper (the migration agent's "Helpers"). A new chat per batch is the way only without helpers.

### Step 2. Let the tool do the mechanical part first

Run `python tools/kb.py assemble-doc <doc>.md` and `python tools/kb.py check-doc <doc>.md` (`assemble.md`). If `assemble-doc` refuses because the user has typed answers into the document, stop the review, say so, and take the answers in first (`../obiee-as-is/references/answers.md`).

`check-doc` covers only the rows marked `REQUIRED`, the markers and the quotes. An item of a unit that is not required can be missing from a section without any finding; step 3 is where that is caught.

Deal with what `check-doc` prints, unit by unit, as `assemble.md` says, before you read anything for meaning. Log each correction: a wrong quote as `misquoted`, a marker that no unit states as `unsupported`, a required row not covered as `missing`. Leave the `citation_from_other_unit` warnings for step 3: note which units have them.

### Step 3. Review the units, one at a time

Take the units whose state is `written`, in the order of the list, at most 8 in this chat (step 1.6). For each, do all of a to d before the next. If you can start helpers (sub-agents), see "With helpers" after d: a helper does a to c for one unit, and you do d.

**a. Print the unit**, `python tools/kb.py unit <unit-id> --area "<area>"`, now, whatever you remember of it (if its second line says it is not the whole unit, print every part with `--part <n>`). Before opening the section, note for yourself what the section must say: the items (lines starting `- ` at the left margin), the lines that end with `REQUIRED`, every piece of logic, and **the printout's own counts** ("not shown to report authors in this subject area: 7", "levels: 5", "columns (counted): 4"). You will count the section's rows against them: in a test with planted errors, every missing item was found this way and in no other.

**b. Read the section**, `<doc>.parts/<nnn>-<unit_id>.md` (`<nnn>` is the unit's position in the list as three digits; a unit printed in several parts has one file per part, `<nnn>-<unit_id>-p<n>.md`). Read every line, and in a table every row and every cell: most statements of a section are table rows, and a wrong cell is a wrong statement. If the section has answer markers, read the answered questions too: the lines of `<doc>.md` that `assemble-doc` named on its line `answered:` in step 2.

**c. Check each statement for meaning.** Each failure is a finding of the kind shown.

1. *The sentence says what its row says.* For each marker, find the line of the printout that carries it. Does that line say what the sentence or table row says: the same thing, the same number, the same names, no more? If the line says nothing of the kind: `unsupported`. If it says something different (a sum described as an average, the wrong database table, a wrong count, "none" where the printout says "not recorded"): `wrong`.
2. *No statement of fact stands without a marker.* The exceptions: lines or blocks the printout marks "no row identifier"; a fact from a line with no marker of its own, which carries the marker of the item it belongs to; a sentence that something is absent, in the form `document-structure.md` gives ("No content filter is recorded for this source."), when the printout indeed has no such line; a sentence that starts "In OBIEE generally," (and in a design or a test plan, "In Power BI generally,"); pointers to other sections or to questions. Anything else without a marker: `unsupported`. If half of a sentence is supported and half is not, cut it back to the supported half.
3. *Nothing was added.* A business meaning, a purpose, a reason, what a user sees, what a formula or condition does when it runs, what an unread attribute might hold, a sum of amounts the writer added up, "not null" where the printout says nullable not stated, a recommendation, any mention of Power BI: `unsupported`, unless a line of the printout states it. A count of items the section itself lists is fine, and so is a count taken from another unit when that unit's section is named.
4. *Nothing in the printout is missing.* Count the rows of each table and list against the printout's counts. Each item of the printout appears; each piece of logic is quoted; the columns `document-structure.md` gives for this kind of section are there; a block with nothing in it keeps its heading and one sentence. Anything absent: `missing`.
5. *Statements resting on an answer say what the answer says.* Compare with the answer recorded for that question under Answered questions. A difference is `wrong`, and it is the statement you correct, never the answer.
6. *A marker from another unit* (the warnings of step 2). A plain pointer to another section is fine: leave it. So is a marker from an earlier part of the same unit under "Points to note"; check it against that part of the printout. A sentence that says something about the other unit's row cannot be checked against this printout: do not delete it for that reason. Move it: take it out of the section, append it to the notes as `- Observation: …` with its markers, and log it `unsupported`, action `moved to observations`. Step 5 checks it there.
7. *Anything you cannot settle.* If the printout itself can be read two ways and the section picked one without asking: `unclear`.

**d. Act, log, record.**

| Kind | What you do |
|---|---|
| `unsupported` | If the printout supports the statement under another marker, put the right marker. If it supports nothing of the kind, remove the statement; if the point matters to a reader, ask it as an open question instead |
| `wrong` | Restate it from the line of the printout, keeping the marker |
| `missing` | Add it from the printout, with its marker, in the place `document-structure.md` gives it |
| `misquoted` | Replace the quoted text with the printout's text, exactly |
| `unclear` | Add a new open question with the next number (one more than the highest of `last_question` on the last line of the progress file and the highest `Q<n>` in the questions parts: a writer's line can be behind), in the fixed form, to `990-open-questions.md`; in the section, state only what is recorded and point to the question |

Append the findings to the log and the correction lines to the notes. Then append to `<doc>.progress.csv`: `<unit_id>,reviewed,<highest question number>,<number of findings> findings`. The highest question number is the highest `Q<n>` in the document's questions parts now, whether or not this unit raised one: never a count. If you find an error in a section later (in step 4 or 5, or while checking another unit), that is fine: correct it, log it under its unit, and append a further line `<unit_id>,reviewed,<highest question number>,<n> more findings`. The counts of step 7 are taken from the log, not from these notes. Tell the user in one line: the unit, the number of findings, how many units remain.

**With helpers.** Reviewing one unit needs nothing from another unit, so where you can start helpers (sub-agents), give each unit to a helper, up to four at once, with exactly this brief. Fill in `<project-folder>` (the full path of the project folder: a helper may start in another folder), `<area>`, `<area-folder>`, `<unit-id>`, `<nnn>` and `<skill-folder>` (the folder this file is in) and change nothing else. A helper does a to c and returns findings; it changes no file. You alone do d: correct the parts, write the log, the notes, the questions and the progress file, and talk to the user. Steps 1, 2 and 4 to 8 are yours; no helper for a single lookup or for anything that needs the user.

```
You review one section of a description of an OBIEE subject area against its source. Write no file and change no file: you return text only.
Subject area: "<area>". Unit: <unit-id>.
1. Read in <skill-folder>/SKILL.md the three habits and step 3, a to c, and read <skill-folder>/../obiee-as-is/references/document-structure.md.
2. Go to the project folder <project-folder> and run there: python tools/kb.py unit <unit-id> --area "<area>"   (every part, if its second line says there are more). Note what the section must say before you open it.
3. Read artifacts/subject-areas/<area-folder>/as-is.parts/<nnn>-<unit-id>.md, every line and every cell, and check each statement as step 3c says. Do not guess: a finding names the line of the printout it rests on.
4. Return exactly this and nothing else:
UNIT: <unit-id>
REQUIRED IN PRINTOUT: <the number of rows to cover on the printout's third line>
FINDINGS: <how many>
then for each finding:
LINE: <its line number in the part file>
KIND: <unsupported, wrong, missing, misquoted or unclear>
DETAIL: <the first words of the statement, what is wrong, what the printout says>
NEW TEXT: <the corrected line in full, every marker and quote copied from the printout; or REMOVE; or, for unclear, the question to ask>
=== END
```

Before you use what a helper returned: (1) its `UNIT:` line names the unit, and its `REQUIRED IN PRINTOUT` equals the unit's `to cover` number when you run `python tools/kb.py units --area "<area>"` again; (2) after you have put its corrections into the part, run `python tools/kb.py check-doc <doc>.md --unit <unit_id>` (it checks this unit's part alone, needs no `assemble-doc`, and writes no file): it must print `findings:   0`, and no `citation_from_other_unit` warning that it did not print before you put the corrections in (you check this, not the helper: run the same command before and after), which shows that every marker in the corrections is one the unit printed. If either fails, or the helper returned nothing or another form, its findings are not used: put the part back as it was and review the unit yourself, a to d. Then log, note and record as d says. Without helpers, do every unit yourself, one at a time; the result is the same.

**End of a batch.** When this chat has reviewed 8 units and units are still `written`, run `assemble-doc` and `check-doc` (step 2), so the next chat starts from a clean check, and stop. Tell the user how many units are reviewed, how many remain, and to start the review again in a new chat. Do not touch the status line.

### Step 4. Review the open questions, once

Questions are not read with each unit. Read `<doc>.parts/990-open-questions.md` once, now, and note the line number of each heading. Group the questions by their `Raised in:` unit. Print again the unit of each unit that raised a question, and only those: a question is judged against its unit, and by now you have read many units since that one. A question the document holds under Answered questions is not reviewed, even if the part still lists it. First check the facts each question states in "Why it matters" and "Assumed meanwhile" against the printout (`wrong`, `unsupported`; correct them in the question). Then the question itself fails as `bad_question` when:

- the printout answers it. State the fact in the section with its marker if it is not there, and add to the question, before its `Answer:` line, a line `Note from the review: the export records <fact>; confirm or correct.` Do not delete it: only an answer closes a question. Action: `noted: the export answers it`;
- "How to get the answer" does not say what to look at or run, where, and what to bring back; or it names a person, a team or a role in place of a step; or it gives a menu path, a tab or a screen name as if verified. It may name what a printout names, describe an action in general terms, and give a query as ordinary text. Rewrite the line. Action: `question rewritten`;
- it has text between backticks that is not copied from a printout. Take the backticks away;
- one of its lines is missing, or `Answer:` is not its last line.

Also read `<doc>.parts/993-questions-the-export-answered.md`: each `Settled by:` line must say what the notes line with the same marker says. If it does not, the question was closed wrongly: move it back to `990-open-questions.md` in the fixed form and log it `bad_question`.

Log each finding (unit and line as defined above), then append to the progress file: `_questions,reviewed,<highest question number>,`.

### Step 5. Review the findings, the observations, the opening and the closing parts

1. Read `<doc>.notes.md` now, in full, and your log. For each `- Correction` line you wrote, find the note line of that unit that says what was corrected, and append a line that completes it: `- Correction (<unit_id>) supersedes the note "<first words of that line>"`, or `supersedes no note` when no note says what was corrected (a marker or a statement added). From here on a superseded note does not count.
2. Read `<doc>.parts/980-observations.md`, adding any observation you moved to the notes in step 3. Markers from several units are legitimate here; that is what this part is for. For each observation, print the unit of each side and read the lines that carry its markers, and check that it states only what those lines say, side by side, and concludes nothing. Each side has one marker, and that marker's line must carry the whole of the side's claim; a side the printout marks "no row identifier" names its section instead. An observation with three sides, or a side resting on two rows, is split into two. A conclusion is `unsupported`: cut the observation back to the two facts, or ask an open question. Log with unit `_observations`.
3. Read `<doc>.parts/985-findings.md` when it exists (an as-is document has it; a design or a test plan may not, and then there is nothing to do here): the document's numbered findings, F1, F2 …, things the export shows and that look wrong (`../obiee-as-is/references/questions.md`, "Findings"). They are not findings of this review. For each, print the units its `Found in:` line names and read the lines that carry its markers. It holds when: each side of "What the export shows" says what its line says, and no more; nothing is concluded, it says "possible" and never that something is a fault, and it proposes no fix; it is not a question in disguise (a side the export does not hold makes it a question: move it to `990-open-questions.md` in the fixed form, action `asked as Q<n>`); it has its six lines, `Closing:` last and empty. Correct a side from the printout (`wrong`). A finding that does not hold, because the printouts do not show the two sides or the sides do not disagree, is removed (`unsupported`, action `removed`); its number is not given to another. The other way round, a pair in the observations that plainly looks wrong may be moved here as a finding, with the next number no open or closed finding has (action `moved to findings`). A finding that `assemble-doc` lists as closed is not reviewed and not touched. Log with unit `_findings` and the line of the `### F<n>.` heading.
4. Read `<doc>.parts/000-summary.md`. Each statement of fact under "The model in one page" must match a line of the notes and carry the same marker. A statement with no such note is `unsupported`; one that says what a `- Correction` line says is no longer so is `wrong`. Correct it; log it with unit `_summary`. Leave line 1 as it is for now.
5. Read `<doc>.parts/992-not-described.md`. A line whose reason says nothing ("not relevant", "minor") hides a required row: log `missing` for the row's unit, take the line out, and describe the row in its unit's section from the printout (after the next `check-doc`, the finding `not_covered` names the unit).
6. Append to the progress file: `_summary,reviewed,<highest question number>,`.

### Step 6. Assemble and check

Run `assemble-doc` and `check-doc`, fix every finding, and repeat until the exit code of `check-doc` is 0. A correction of yours may have dropped a marker or changed a quote; this is where that shows.

### Step 7. Mark the document reviewed

Only when all hold: every unit's last progress line says `reviewed`; `_questions` and `_summary` are reviewed; `check-doc` just ended with exit code 0.

1. Count from the log, every line of it, whichever step wrote it: `a` = lines whose action starts `corrected`, `removed`, `added`, `moved`, `question rewritten` or `noted`; `b` = lines whose action starts `asked as`. Every line falls into one of the two, so `a` + `b` is the number of lines in the log. Take `c`, the number of open questions, from the last `check-doc` output.
2. Change line 1 of `000-summary.md` to exactly this form, with the three numbers written as digits, 0 included:
   ```
   Status: reviewed <yyyy-mm-dd> (<a> findings corrected, <b> turned into questions, <c> questions open)
   ```
   If the document was written in this same chat, the form is:
   ```
   Status: reviewed <yyyy-mm-dd> (<a> findings corrected, <b> turned into questions, <c> questions open; reviewed in the same session as the writing)
   ```
   The date is today's. If you do not know it, ask the user, or run `date +%F` (Linux, macOS) or `powershell -c "Get-Date -Format yyyy-MM-dd"` (Windows).
3. Run `assemble-doc` and `check-doc` once more. It must end with exit code 0 and print the reviewed status. If it does not, set line 1 back to `Status: draft, not reviewed`, fix what it reports, and come back to this step.
4. Append to the progress file: `_document,reviewed,<highest question number>,<date>`.

### Step 8. Report

Tell the user: the document's path and its status line; units reviewed; findings by kind; what was corrected and what became a question; the number of open questions and that each says how to find its answer; the number of open numbered findings of the document, and that one is closed by telling the agent what was decided or by typing it after `Closing:`; and, if so, that the review ran in the same session as the writing and an independent one in a new chat would be worth more. If you stopped before step 7, say plainly that the document is still a draft and why.

## Worked example of one finding

Unit `table-02-fact-target`. The printout says:

```
- logical column: Units; is: MEASURE; writeable: true; mapped in: 1 of 1 table sources: "SAMP_TARGETS_F" [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Units] REQUIRED
  - aggregation rule: ` SUM("SAMPLESALES"."Fact Target"."Units")`; is the default rule: yes [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Units#aggr0]
```

Line 9 of the section is the table row for Units. Its second cell reads "Average:" followed by the rule, quoted correctly; its third cell says the measure cannot be typed into. `check-doc` has nothing to report: the markers and the quote are right. Both cells are `wrong`: the rule is a sum, and the printout says writeable: true. Both are corrected from the line of the printout, the log gets

```
"table-02-fact-target","9","wrong","Units is described as an average; the printout's rule is SUM","corrected: Sum"
"table-02-fact-target","9","wrong","Units is said not to be typed into; the printout says writeable: true","corrected: yes"
```

and the notes get, under `## review`: `- Correction (table-02-fact-target): Units is summed and can be typed into [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Units]; no longer: Units is an average`.

## If the run is interrupted

Start again at step 1, in a new chat if the last one was long. The progress file shows which units are reviewed; the log already holds their findings. A review in batches is the same: each new chat starts at step 1 and goes on from the progress file. The status line has not been touched, so the document is still a draft, which is correct.
