# Helpers: one unit of a shared design each, and how to take in what they return

Read this only if you can start helpers (sub-agents), for step 4 of "Design a subject area". A helper has an empty memory: it knows what the brief says and nothing else. It prints one unit, writes that unit's part and returns it as text. **It writes no file.** You alone give the identifiers and the question numbers, write the part files, append to the questions, the notes and the progress file, and talk to the user.

Which units may run at the same time is in step 4 of the skill: `overview` alone first; the database tables, at most four at once; then the business tables, four at once (each writes its view and its model table from the gold tables, so every database table must be taken in first); then `joins`, `hierarchies`, `security`, `variables` and the reports units, four at once; `gaps` last, alone. The parts of a long unit go one after the other. "Design a tab" starts no helper: each of its fields is a few lookups, and an addition changes a shared file.

## The brief

Give each helper exactly this text. Fill in `<project-folder>` (the full path of the project folder), `<skill-folder>` (the folder of the skill's `SKILL.md`), `<area>`, `<area-folder>`, `<unit-id>`, `<n>` (1 unless the unit has several parts), `<part-name>` (the part file the unit will get, as step 4f names it) and `<asis-parts>` (the as-is part file(s) of the same unit, step 4c, or "none"). Change nothing else; the other texts in angle brackets are for the helper to fill.

```
You write one part of the shared design of an OBIEE subject area for its move to Power BI. Write no file and change no file: you return text only.

Subject area: "<area>". Unit: <unit-id>. Part: <n>.

1. Read <skill-folder>/references/document-structure.md, <skill-folder>/references/obiee-features.md and <skill-folder>/references/power-bi-practices.md. They are the rules.
2. Go to the project folder <project-folder> and run there: python tools/kb.py unit <unit-id> --area "<area>" --used --part <n>
   (If the name python is not found, use the name Python has on this system.) Read all it prints. This printout is your only source of facts. Open no file under knowledge/.
3. Read artifacts/subject-areas/<area-folder>/to-be-model.notes.md from its first line to its last: the identifiers given so far, the gold table of each database table and which views read it, the questions already asked.
4. Read the as-is part(s) of the same unit: <asis-parts> in artifacts/subject-areas/<area-folder>/as-is.parts/. Take only its points to note and the numbers of its questions and findings. Copy no marker from it.
5. If artifacts/subject-areas/<area-folder>/to-be-model.parts/<part-name> exists, read it: it is the part written before. An item that cites the same row of the printout keeps its identifier. An item whose row the printout no longer has goes on a line "No longer in the export: <identifier> <name>" at the end of the part.
6. Write the part for this unit, following the entry for its kind in document-structure.md.
   - Every statement of fact ends with the marker in square brackets of the printout line it came from, copied character for character. Cite no marker the printout does not print; name another unit's item by its identifier from the notes.
   - The marker of every line that ends with REQUIRED (also "REQUIRED, not used by any tab") must be in the part, or the row is listed under NOT DESCRIBED below with a reason. Every T, M, H and S heading has the line "Used by a tab: yes" (any of its lines ends with plain REQUIRED) or "Used by a tab: no".
   - Every measure and security rule has its DAX, as power-bi-practices.md shows, under "DAX (proposal, to be signed):" or "DAX row filter (proposal, to be signed):", or "DAX: none until Q<n> is answered."; a measure has its Format, Display folder and Description lines. Gold names: GOLD: <paste the rows of gold-names.csv for this unit's tables, or "none">; a gold name not there is "gold name: missing".
   - Text between backticks or in a fenced block is copied from the printout character for character. Your own words, types, names and proposals never stand between backticks.
   - Every suggestion starts with "Proposal (not from OBIEE; to be signed):". A type is one of the platform-neutral words, unless the rules below set the type words. Every new name follows the naming rules below where they are set. RULES: <paste here the rules of custom_instructions/to-be-design.md that are set, word for word; or "none set">. What the printout does not hold is "missing". Do not guess.
   - Each feature of obiee-features.md that a REQUIRED line shows is a decision: a question with an Options: line, and no proposal that presumes the answer.
7. Identifiers: a new item is called NEW-T1, NEW-M1, NEW-M2, NEW-R1, NEW-H1, NEW-S1 and so on, by kind, in the order you write them; the columns of a new table are NEW-T1.C01, NEW-T1.C02 in the printout's order. A kept identifier stays as it was. New questions are NEW1, NEW2 in the heading and wherever the part points to them: "(open question NEW1)"; a doubt a question in the notes already covers points to that question's number. The numbers are given later.
8. Return exactly this, and nothing before or after it:

UNIT: <unit-id> part <n>
REQUIRED IN PRINTOUT: <the number of rows to cover that the printout's third line gives; a number only, 0 when there are none>
REQUIRED CITED: <how many of those rows your part cites>
=== PART
<the part, as it goes into the design>
=== QUESTIONS
<each new question in the form of document-structure.md, "Questions", its heading as "### NEW1. <question>", its "Raised in:" line naming <unit-id>; or the one word: none>
=== NOT DESCRIBED
<one line per required row you did not carry: "- " + its marker + " — " + the reason; or the one word: none>
=== NOTES
<one to three lines "- <what a later unit or the summary needs, with its marker>"; "- Items: <each identifier with its name>"; "- Decision: <what OBIEE does, with its marker>; NEW<k>" for each decision; a last line "- Questions: NEW1 <a few words>; ..." or "- Questions: none">
=== END
```

## Taking in what a helper returned

Take the units of a batch one at a time, in the writing order. Finish 1 to 6 for one unit before the next.

1. **The form.** The answer has the lines `UNIT:`, `REQUIRED IN PRINTOUT:`, `REQUIRED CITED:` and the five lines that begin `===`, and its `UNIT:` line names the unit you gave. If not, the helper failed.
2. **One count, confirmed by running one command again.** Run `python tools/kb.py units --area "<area>" --used` and find the unit's line. Its `to cover` number must equal `REQUIRED IN PRINTOUT` (for a unit in parts, the helpers' numbers add up to at least it), and `REQUIRED CITED` plus the lines under `=== NOT DESCRIBED` must equal `REQUIRED IN PRINTOUT`. If not, it failed.
3. **Identifiers and questions.** Read the whole notes file and the last progress line. Replace each `NEW-T1`, `NEW-M1` … by the next number of its kind after the highest so far (step 2 of the skill), in the order they appear, everywhere: in the part, the notes lines, the questions (replace a longer placeholder before a shorter one: `NEW-M10` before `NEW-M1`). A `NEW` question that a question of the notes already covers is dropped and its number put in its place; the others get the next question numbers.
4. **Write the part file** `<doc>.parts/<part-name>` with the text under `=== PART`.
5. **Every marker is one the unit printed.** Run `python tools/kb.py check-doc <doc>.md --unit <unit-id>`. It passes when it prints `findings:   0` and `warnings:   0`, or only `not_covered` for rows the helper listed under `=== NOT DESCRIBED` (you add those in step 6). It fails on `unknown_citation`, `citation_from_other_unit`, `quote_not_in_unit`, or any other `not_covered`.
6. **Record it.** Only for a part that passed: the questions to `9900-open-questions.md`, the NOT DESCRIBED lines to `9800-not-described.md`, the notes lines to `<doc>.notes.md` under `## <unit-id>: <the part's heading>`, and last the progress line `<unit-id>,written,<highest question number>,items: …` (step 4h of the skill). Tell the user in one line.

## When it fails

A helper that returns nothing, an error or the wrong form has failed; so has a part that fails step 2 or 5. **A failed part is not used and not repaired**: write the unit again yourself, steps a to h of the skill. The identifiers and question numbers you gave it were not recorded, so they are free again. Say in your final report which units a helper wrote and which you wrote yourself. If you cannot start helpers, do every unit yourself, one at a time; the design and the result of `check-doc` are the same.
