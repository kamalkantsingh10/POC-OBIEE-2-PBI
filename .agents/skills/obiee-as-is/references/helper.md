# Helpers: one unit each, and how to take in what they return

Read this only if you can start helpers (sub-agents). A helper has an empty memory: it knows what the brief says and nothing else. It prints one unit, writes that unit's section and returns it as text. **It writes no file.** You alone write part files, number the questions, append to the questions, the notes and the progress file, and talk to the user.

Which units may run at the same time is in step 4 of the skill: the overview alone first; then batches of at most four units of one kind; `gaps` alone last; the parts of a long unit one after the other.

## The brief

Give each helper exactly this text. Fill in `<project-folder>` (the full path of the project folder: a helper may start in another folder), `<area>`, `<area-folder>`, `<unit-id>`, `<n>` and `<skill-folder>` wherever they stand, and change nothing else; the other texts in angle brackets are for the helper to fill. `<skill-folder>` is the folder the skill's `SKILL.md` is in; `<n>` is 1 unless the unit has several parts.

```
You write one section of a description of an OBIEE subject area. Write no file and change no file: you return text only.

Subject area: "<area>". Unit: <unit-id>. Part: <n>.

1. Read <skill-folder>/references/document-structure.md and <skill-folder>/references/questions.md. They are the rules.
2. Go to the project folder <project-folder> and run there: python tools/kb.py unit <unit-id> --area "<area>" --part <n>
   (If the name python is not found, use the name Python has on this system.) Read all it prints. This printout is your only source of facts. Run no other command and open no file under knowledge/.
3. Read artifacts/subject-areas/<area-folder>/as-is.notes.md from its first line to its last: what earlier sections established, and the questions already asked.
4. Write the section for this unit, following the entry for its kind in document-structure.md.
   - Every statement of fact ends with the marker in square brackets of the printout line it came from, copied character for character. Cite no marker the printout does not print. Never type a marker from memory.
   - The marker of every line that ends with REQUIRED must be in the section, or the row is listed under NOT DESCRIBED below with a reason. The word REQUIRED is not copied.
   - Every item of the printout (a line starting "- " at the left margin) appears in the section. Where the printout gives a count, your rows number the same.
   - Text between backticks or in a fenced block is copied from the printout character for character. Your own words never stand between backticks.
   - Do not guess. No business meaning, purpose or reason that the printout does not state, and nothing about Power BI. Where the printout leaves a reader in doubt, raise a question.
   - The section holds finished text only: no explanation of a term in your own words, no second thoughts, no note to yourself.
5. Something that looks wrong (questions.md, "Findings", says what to look for) is not a question and does not go into the section as a judgement: return it as a notes line "- Finding: ...". Never number a finding.
6. Questions: a doubt that a question in the notes already covers is not asked again; point to that question by its number. Call your new questions NEW1, NEW2 and so on, in the heading and wherever the section points to them: "(open question NEW1)". The numbers are given later.
7. Return exactly this, and nothing before or after it:

UNIT: <unit-id> part <n>
REQUIRED IN PRINTOUT: <the number of rows to cover that the printout's third line gives for this part; a number only, 0 when there are none>
REQUIRED CITED: <how many of those rows your section cites>
=== SECTION
<the section, as it goes into the document>
=== QUESTIONS
<each new question in the fixed form of questions.md, its heading as "### NEW1. <question>", its "Raised in:" line naming <unit-id>; or the one word: none>
=== NOT DESCRIBED
<one line per required row you left out: "- " + its marker + " — " + the reason; or the one word: none>
=== NOTES
<the lines for the notes file, as below>
=== END

The notes lines: one to three lines "- <what a reader should remember from this section, with the marker of the fact it rests on>"; "- Observation: <something that only shows next to another unit's facts: what this printout says, with its marker, and what to set it beside>" if there is one; "- Settles Q<n>: <the fact, with its marker>" if this printout answers a question the notes list; "- Finding: <the kind>: <what the printout shows on each side, each side with its marker; or one side with its marker and what to set it beside>" if something looks wrong; a last line "- Questions: NEW1 <a few words>; NEW2 <a few words>" or "- Questions: none". For the overview: also the estate's name, when the Knowledge Base was extracted and what the printout says was not examined. For a database table: one line with the table's name, how many columns, its key and the key's columns or that no key is recorded, and which sources read it, with the table's marker.
```

## Taking in what a helper returned

Take the units of a batch one at a time, in the order of the list. Finish 1 to 6 for one unit before the next.

1. **The form.** The answer must have the lines `UNIT:`, `REQUIRED IN PRINTOUT:`, `REQUIRED CITED:` and the five lines that begin `===`, and its `UNIT:` line must name the unit you gave. If not, the helper failed: go to "When it fails".
2. **One count, confirmed by running one command again.** Run `python tools/kb.py units --area "<area>"` and find the unit's line. Its `to cover` number must equal the helper's `REQUIRED IN PRINTOUT` (for a unit in several parts, the helpers' numbers for all its parts add up to at least it), and `REQUIRED CITED` plus the lines under `=== NOT DESCRIBED` must equal `REQUIRED IN PRINTOUT`. If not, it fails.
3. **The questions.** Read the whole notes file. A `NEW` question that a question listed in the notes already covers is dropped: in the section, put that question's number in its place. Give each remaining one the next number (one more than `last_question` on the last line of the progress file, then counting on), and replace `NEW1`, `NEW2` … by `Q<number>` everywhere: in the section, in the questions and in the notes lines.
4. **Write the part file** `<doc>.parts/<nnn>-<unit-id>.md` (for a part of a long unit `<nnn>-<unit-id>-p<n>.md`) with the text under `=== SECTION`.
5. **Every marker is one the unit printed.** Run `python tools/kb.py check-doc <doc>.md --unit <unit_id>`. It checks only this unit's part files against this unit, needs no `assemble-doc` first, and writes no file. The section passes when it prints `findings:   0` and `warnings:   0`, or only findings of kind `not_covered` for rows the helper listed under `=== NOT DESCRIBED`. It fails when a line below names `unknown_citation` (a marker no unit prints), `citation_from_other_unit` (a marker another unit prints and this one does not), `quote_not_in_unit` (a text between backticks that is not in the printout) or `not_covered` (a required row neither cited nor listed under `=== NOT DESCRIBED`; the rows the helper listed there you add in step 6, so count them off: until then they are printed as `not_covered` and the exit code is 3). Each finding is printed with the part file and the line in it. The other units, the status line and the questions are not looked at. Exit code 2 means the unit's part file is not there, or the unit's identifier is wrong.
6. **Record it.** Only for a section that passed: append the questions to `990-open-questions.md`, the lines under `=== NOT DESCRIBED` to `992-not-described.md`, the notes lines to `<doc>.notes.md` under a line `## <unit-id>: <the section's heading>`, and last the progress line `<unit-id>,written,<highest question number>,` (steps e to g of the skill). Tell the user in one line.

## When it fails

A helper that returns nothing, an error, or the wrong form has failed; so has a section that fails step 2 or 5. **A failed section is not used and not repaired**: write the unit again yourself, steps a to g of the skill, which writes the part file anew from the printout. The numbers you gave its questions were not recorded, so they are free again. Then run `check-doc` with `--unit` as in step 5 and see that it has no finding and no warning. Say in your final report which units a helper wrote and which you wrote yourself.

If you cannot start helpers at all, or stop being able to, do every unit yourself, one at a time. The document and the result of `check-doc` are the same either way.
