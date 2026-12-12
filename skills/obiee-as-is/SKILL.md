---
name: obiee-as-is
description: "Describe one OBIEE subject area as it exists today, in plain language, from its units of work: every table, field, measure, source, join, drill path, variable and security rule, each statement cited, ending in numbered findings (what looks wrong, for a person to close) and open questions a person can answer. Use when the user asks to describe a subject area, write or regenerate an as-is document, take in answers to its open questions, or close its findings."
---

# As-is: describe one subject area

## What this produces, and why it works the way it does

You write `artifacts/subject-areas/<area-folder>/as-is.md`: a description of one OBIEE subject area for people who will confirm it and then build from it. Four things matter more than anything else:

- **Complete.** Every row the subject area's units mark as required is described and cited, or listed under "Not described" with a reason. A program (`check-doc`) verifies this; you do not finish until it passes.
- **Traceable.** Every statement of fact ends with the marker of the Knowledge Base row it came from, copied exactly, and every piece of logic is quoted exactly. `check-doc` compares both with the units.
- **Honest.** You describe what was recorded. Where the record does not say, you write an open question that tells the reader how to find the answer. Where the record says something that looks wrong, you write a numbered finding that shows it and leaves the decision to the user. You never fill a gap with a likely meaning.
- **Small steps.** You may be running with a short memory. So the work is cut into units; you print one unit, write one section, record it, and move on. Nothing is kept in your head between units: everything you will need later is written to a file. The run can stop anywhere and be picked up from the files.

The document describes the existing system only. It proposes nothing for Power BI.

## Rules that hold throughout

- What `python tools/kb.py unit` prints (the unit's **printout**) is your only source of facts about the subject area. A unit comes complete: everything a section needs is already joined in it. Never open a file under `knowledge/`, and never write there. If a printout looks wrong, say so in the section and in your final report; the fix belongs in the export or the tools.
- A single lookup is allowed where a step names it, always inside the subject area: `python tools/kb.py find "<term>" --area "<exact name>"` or `python tools/kb.py sql "<one SELECT>" --area "<exact name>"`. It is rarely needed, and it never replaces a printout: a fact goes into a section only with a marker that the unit's printout prints.
- Never read `<doc>.md` whole and never edit it. The tool builds it from the parts (`assemble-doc`). Never delete it either: it holds the users' answers and the closings of findings.
- Backticks and fenced blocks are only for text copied character for character from a printout, which shows source text between back quotes or fence lines. Everything else, including a query you suggest in a question, is ordinary text.
- An answer to a question, and the closing of a finding, is recorded with the command `answer` and in no other way. Never edit the sections Answered questions and Closed findings, and never change or remove what is recorded there.
- If the user asks you to take in answers or to close findings, read `references/answers.md` and follow that instead of the steps below.

## Inputs

`<area>` is the subject area's exact name. `<area-folder>` is that name in lower case with every run of other characters than letters and digits as one hyphen ("Sample Sales" gives `sample-sales`). Write `<doc>` for `artifacts/subject-areas/<area-folder>/as-is`. Run every command from the project folder.

| Input | Needed |
|---|---|
| Python 3.8 or later | Yes. Run the tool as `python tools/kb.py`; where that name is not found, use the name Python has on this system. It uses only what comes with Python: install nothing |
| `knowledge/full/csv/manifest.csv` | Yes. If the tool says there is no Knowledge Base, the export has not been read: it belongs in `knowledge/input/`; give the user `java -jar build/obi2pbi.jar extract knowledge/input --estate <estate name> --out knowledge/full/csv`, and stop |
| `references/document-structure.md` (beside this file) | Yes. The wording rules, what each kind of section holds, a worked example |
| `references/questions.md` (beside this file) | Yes. What a good question is, its form; what a finding is, its form; observations across sections |
| `references/assemble.md` (beside this file) | Yes. The files of a document, the commands that join and check it, what to do about a finding |
| `references/helper.md` (beside this file) | Only when you can start helpers (step 4): the fixed brief and how to take in what a helper returns |
| `<doc>.md` | If it exists: its sections Answered questions and Closed findings hold what users answered and decided earlier. Both are kept; answers are applied again, and a closed finding is not raised again |
| `<doc>.progress.csv` | If it exists: where an earlier run stopped |

The folders are `knowledge` and `artifacts` unless the user names others; then add `--knowledge <folder>` to every command and write under the artifacts folder named. The tool prepares the subject area's database by itself when it is missing or out of date; it then prints a line that begins `note:`. Carry on.

## Steps

### Step 1. Settle the subject area

1. If the user has not named a subject area, run `python tools/kb.py areas`, show the names, and ask. One project holds one estate.
2. Read `references/document-structure.md`, `references/questions.md` and `references/assemble.md`.
3. Run `python tools/kb.py units --area "<area>"`. It is the list of work, in the order to do it, one line per unit: `position. identifier (kind; parts; rows to cover) title`. An unknown name is refused with the list of names; show the user that list and stop. The kinds come in this order: the overview, the business tables (`logical_table`), the database tables (`physical_table`, `dbtable-…`), then joins, drill paths, variables, security, reports, gaps. `parts` is 1 unless the unit's printout is longer than 400 lines.
4. Run `python tools/kb.py sql "SELECT value FROM manifest WHERE key = 'extracted_at'" --area "<area>"`. The value is `<extracted_at>`: when the Knowledge Base was extracted.

### Step 2. Decide: new run, resume, or regenerate

Read `<doc>.progress.csv` if it exists. Its columns are `unit_id,status,last_question,note`. Find its last line whose `unit_id` is `_run`; only the lines after that one count. The `note` of that line is the `<extracted_at>` the run started from. A unit is done when it has a line with the status `written` (or `reviewed`).

| What you find | What it is | Do |
|---|---|---|
| No progress file | A new run | Step 3 |
| The `_run` note equals `<extracted_at>`, and some unit of step 1.3 is not done | An interrupted run | Tell the user you are resuming and at which unit: the first unit of the list that is not done (if its last line says `part <n>`, at its part n + 1). Read `<doc>.parts/990-open-questions.md` once: if it already holds questions whose `Raised in:` line names that unit, an earlier attempt was cut short; use those questions and numbers again and do not add them twice. Go to step 4 |
| The same, and every unit is done | Already written | If there is no `_document,assembled` line, go to step 5. Otherwise say it is written and offer: review it, take in answers, or write it again. Write it again only if the user asks; then treat it as regenerate |
| The `_run` note differs from `<extracted_at>` | The Knowledge Base changed: regenerate | Read `references/answers.md`, section "Regenerating", and follow it. It sends you back here to step 4 |

If there is no progress file and `<doc>.md` exists, the working files were lost: treat it as regenerate, so that its answers are kept.

### Step 3. Start a new run

Create these files.

1. `<doc>.progress.csv`, two lines:
   ```
   unit_id,status,last_question,note
   _run,start,0,<extracted_at>
   ```
2. `<doc>.notes.md`, one line: `# Notes for the summary`.
3. `<doc>.parts/990-open-questions.md`: the line `## Open questions`, an empty line, then: `These are the points the export could not settle. Each says how to find the answer and ends with an empty answer line. Write the answer on that line, or tell the agent; the document will then be updated.`
4. `<doc>.parts/991-answered-questions.md`: `## Answered questions`, an empty line, `Questions that have been answered. Statements that rest on an answer carry the question's number in their marker.` You never write to this part again: the answers are kept in the document.
5. `<doc>.parts/992-not-described.md`: `## Not described`, an empty line, `Rows of the Knowledge Base that this document deliberately leaves out, each with the reason.`
6. `<doc>.parts/993-questions-the-export-answered.md`: `## Questions the export answered`, an empty line, `Questions raised while one section was written and settled by a later section. Their numbers are not used again.`
7. `<doc>.parts/986-closed-findings.md`: the one line `## Closed findings`. You never write to this part again: the closings are kept in the document. (The open findings, `985-findings.md`, are written in step 5.)

### Step 4. Write the units

Take the units in the order of the list. There are two ways to write a unit, and they give the same document.

**With helpers.** If you can start helpers (sub-agents), read `references/helper.md` and follow it: each unit goes to a helper with the fixed brief, word for word; the helper prints the unit, writes the section and returns it, and writes no file. You alone check what it returned, write the part file, number and append the questions, append the notes and the progress line, and talk to the user. Units that do not depend on each other go to several helpers at once, by this rule:

1. `overview` first, alone. Nothing else starts before its notes are written.
2. Then down the list in batches of at most four units that follow each other and are of one kind (business tables together, database tables together). The single units after the tables (joins, drill paths, variables, security, reports, saved filters, whichever the list has) go out in list order, four at a time.
3. `gaps` last, alone. A unit with more than one part is never in a batch: its parts go one after the other, because each needs the notes of the part before.
4. Take a batch in completely, unit by unit in list order, before you give out the next. Helpers of one batch may return in any order: keep a result until every unit before it in the batch is taken in, then take them in, write their parts and record them in list order.

Do not start a helper for a single lookup, for steps 1 to 3 and 5 to 7, or for anything that needs the user's answer.

**Batches when you write yourself.** One chat that writes many units one after the other writes the last ones less carefully than the first (in trials on subject areas of 27 units, the last two units were left unrecorded). So without helpers, one chat writes at most 8 units, counted from the first unit with no `written` line. Then stop: say how many units are written and how many remain, and that the writing goes on in a new chat (the same request), which resumes from the progress file. The steps after the units run in the chat that writes the last batch.

**Without helpers, or when a helper failed or its section failed the check:** write the unit yourself, as below. For each unit, do all of a to g before you look at the next unit. Do not read ahead, and do not print a second unit "for context": what another unit says belongs in that unit's section.

**a. Print the unit**: `python tools/kb.py unit <unit-id> --area "<area>"`, and read all of it. Its first line names the unit and its kind. Its second line says whether this is the whole unit (`part 1 of 1`); if not, add `--part <n>` for each further part and treat each part as a unit of its own for steps a to g. Its third line gives how many rows of the unit a document must cover. Every fact is followed by its marker in square brackets. A line that ends with `REQUIRED` states one of the rows that must be covered; the word is a note to you and is not part of the marker.

**b. Read the whole notes file, `<doc>.notes.md`,** from its first line to its last, before every unit, even when you believe you remember it. After a resume, or once earlier turns have dropped out of your memory, the notes are the only record of what earlier sections established, where the previous part of a long unit stopped, which points and observations are waiting, and which questions were already asked. Reading only its end is not enough: the question you are about to repeat may be in its first lines.

**c. Decide the questions.** Go through the printout against `questions.md`. First check the question lists in the notes: a doubt an earlier question covers is not asked again (point to that question; you may add a `See also:` line to it, as `questions.md` says). The next question number is one more than `last_question` on the last line of the progress file. Give each new question its number now, so the section can point to it. Also look the other way: if this printout settles a question the notes list as asked earlier, say so in the notes (step g); do not touch that question now. And look for what **looks wrong**, in this printout alone or beside the notes: `questions.md`, "Findings", says what to look for. Such a thing is not a question and gets no number now; it goes to the notes as a `- Finding:` line (step g).

**d. Write the section** to `<doc>.parts/<nnn>-<unit-id>.md`, where `<nnn>` is the unit's position in the list as three digits (`003-table-02-fact-target.md`). One unit, one part file. Only for a unit printed in several parts: one file per printed part, `<nnn>-<unit-id>-p<n>.md`. Follow the entry for the unit's kind in `document-structure.md`, and its rules for empty blocks and for saying that something is absent. Before you save, check four things against the printout:

- the marker of every line that ends with `REQUIRED` is in the section; count them and compare with the number on the printout's third line;
- every item of the printout (a line starting `- ` at the left margin) appears, and where the printout gives a count ("not shown to report authors in this subject area: 7", "columns (counted): 4") your rows number the same;
- every formula, rule, filter, query and condition is quoted exactly, and nothing stands between backticks or in a fenced block that is not copied from the printout;
- every marker in the section is one this printout prints. Something that needs another unit's row goes to the notes as an observation (step g), not into this section.

If the file already exists (an earlier attempt, or a regeneration), write it anew from the printout; do not patch the old text.

**e. Append the new questions** to `<doc>.parts/990-open-questions.md`, each in the fixed form, with an empty line after it.

**f. Append to `<doc>.parts/992-not-described.md`** one line for each required row of this unit that you deliberately did not describe, with the reason. Usually there is none.

**g. Append to the notes, then to the progress file.** To `<doc>.notes.md`:

```
## <unit-id>: <the section's heading, or the sub-heading a part that is not the last ended with>
- <one to three lines: what a reader should remember from this section, each with the marker of the fact it rests on>
- Observation: <something that only shows next to another unit's facts; what this printout says, with its marker, and what to set it beside>     (only if there is one)
- Point to note: <for a part that is not the last: a point for the last part's "Points to note", with its marker>
- To check in a later part: <a doubt a later part of this unit may settle>
- Settles Q5: <the fact this printout states that answers the earlier question, with its marker>                      (only if there is one)
- Finding: <the kind>: <what this printout shows on each side, each side with its marker; or one side with its marker and what to set it beside>     (only if there is one)
- Questions: Q7 what distinguishes All Months Revenue from Revenue; Q8 …        (or "Questions: none")
```

For the `overview` unit, also note the estate's name, when the Knowledge Base was extracted and what the printout says was not examined. For a database table (`dbtable-…`), one of the lines is always: the table's name, how many columns, its key and the key's columns or that no key is recorded, and which sources read it, with the table's marker. The opening is written from these. Then one line to `<doc>.progress.csv`: `<unit-id>,written,<the highest question number used so far>,`. This line is what makes the unit done. Write it last: if the run stops before it, the unit is simply written again. For a part that is not the last of its unit, the line is `<unit-id>,part <n>,<highest question number>,` instead.

After each unit, tell the user in one line which unit is done and how many remain, unless nobody is there to read it. Then go on without waiting.

### Step 5. After the last unit: questions, findings, observations, opening

When every unit is done, read `<doc>.notes.md` and `<doc>.parts/990-open-questions.md` once. Do not read the sections.

1. **Questions the export has since answered.** A question can go stale: asked in one unit, answered by a later one. For each open question, look in the notes for a `Settles Q<n>` line, or for a note of a later unit that plainly answers it. For each such question:
   - take it out of `990-open-questions.md` and append it to `993-questions-the-export-answered.md` as its heading, its `Raised in:` line, and one line `Settled by: <the fact, as the note states it, with the note's marker>. See the section "<that unit's heading>".`;
   - read the part of the unit the question was raised in, replace the pointer "(open question Q<n>)" by "(see the section <heading>)", write it back, and append a `written` line for that unit to the progress file with the note `Q<n> settled`.
   The question is not deleted and its number is not used again. A question the notes do not clearly settle stays open. A `- To check in a later part` line that no later part settled becomes an open question now, raised in the unit that noted it.
2. **Findings.** Write `<doc>.parts/985-findings.md` as "Findings" in `questions.md` lays out: the line `## Findings`, an empty line, then one finding for each thing that looks wrong, from the `- Finding:` lines of the notes and the pairs of `- Observation:` lines that look wrong, in the order of the notes; several lines about the same thing (the same misspelt name seen from three units) are one finding, whose `Found in:` names every unit and whose `What the export shows:` cites each place; or the one line `None.` First find out what is closed: if `<doc>.md` exists, run `python tools/kb.py assemble-doc <doc>.md` and read the lines of the document it names for the closed findings (as it names them for the answered questions). A finding that is closed there is not raised again. Number the others F1, F2 and so on in order, leaving out every number a closed finding has.
3. **Observations.** Write `<doc>.parts/980-observations.md` from the `- Observation:` lines of the notes that did not become a finding, as "Observations across sections" in `questions.md` lays out: pair what the units say, each side with the marker its note carries, and conclude nothing.
4. **The opening.** Write `<doc>.parts/000-summary.md` as laid out under "The opening and the closing parts" in `document-structure.md`. Its first line is exactly `Status: draft, not reviewed`. Everything in it comes from the notes, with the markers the notes carry, including the table of database tables. State up front what was not examined or went wrong.
5. Read `<doc>.parts/992-not-described.md`. If it has no line starting `- `, append: `Nothing was left out: every required row is described above.` If `993-questions-the-export-answered.md` has no question, append: `None.`

### Step 6. Assemble and check

Follow `references/assemble.md`: run `python tools/kb.py assemble-doc <doc>.md`, run `python tools/kb.py check-doc <doc>.md`, fix every finding in the parts, and repeat until the exit code of `check-doc` is 0. Then append to the progress file: `_document,assembled,<last question number>,`.

### Step 7. Hand over

The document is a draft until it has been reviewed. Tell the user:

- the path of the document, and that its status is "draft, not reviewed";
- the last output of `check-doc`: rows required and covered, citations checked, questions open, warnings left for the review;
- what the document could not see: errors, unread content, reports not examined;
- how many findings are open, that each shows something that possibly needs a decision before migrating, and that one is closed by telling the agent what was decided, or by typing it after `Closing:`;
- that the open questions are at the end, each with how to find the answer, and that answers can be typed after `Answer:` or told to the agent;
- that the next step is the review, and that it should be run in a new chat: a reviewer who has just written the text tends to agree with it.

Do not call the document ready, complete or final yourself.

## Worked example of one unit

Unit `table-02-fact-target`, position 3, of the subject area "Sample Sales"; the last progress line is `table-01-fact-revenue,written,7,`.

- a. Run `python tools/kb.py unit table-02-fact-target --area "Sample Sales"` (39 lines; line 2 says `part 1 of 1`; line 3 says 9 rows must be covered, and 9 lines end with `REQUIRED`: the table, its source, the two measures, and the five fields shown to report authors).
- b. Read `artifacts/subject-areas/sample-sales/as-is.notes.md`. It says the source "SAMP_REVENUE_F" of Fact Revenue names a level of "Sales Rep Hierarchy".
- c. The printout shows both measures as writeable and says nothing on what a target is or what happens to a typed value. One question, Q8.
- d. Write `artifacts/subject-areas/sample-sales/as-is.parts/003-table-02-fact-target.md`. The markers of all 9 `REQUIRED` lines are in it. That this source names no level of "Sales Rep Hierarchy" while Fact Revenue's does is not written here: it needs the other unit's row.
- e. Append Q8 to `990-open-questions.md`.
- f. Nothing to add to `992-not-described.md`.
- g. Append to the notes:
  ```
  ## table-02-fact-target: Fact Target
  - Fact Target holds two measures, Revenue and Units, both summed, both from the database table SAMP_TARGETS_F [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F].
  - Both measures are writeable: users can type values in [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Revenue] [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Units].
  - Observation: the level of detail of the source "SAMP_TARGETS_F" names no level of "Sales Rep Hierarchy" [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F].
  - Questions: Q8 what the target measures hold and what happens to typed values
  ```
  and to the progress file: `table-02-fact-target,written,8,`.

## If something is missing or goes wrong

- An input in the table above is missing: name it, say how to produce it, and stop. Do not write a document from memory or from another subject area.
- A command ends with exit code 2: it printed a line that begins `error:` and did nothing. Read the line; it names what is wrong (an unknown unit or subject area, a missing folder). Correct the command; do not work round it.
- A unit has nothing to describe (for example no reports): still write its section, in one or two sentences saying so, and record the unit.
- You notice that an earlier section is wrong: correct that part from its unit (print the unit, change the part), append a `- Correction (<unit-id>): <what it says now, with its marker>` line to the notes, and append a `written` line for the unit. Do not carry the correction in your head.
