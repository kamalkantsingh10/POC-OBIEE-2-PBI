# Answers: taking them in, and writing a design again

This page serves both documents of the skill: a shared design (`<doc>` = `artifacts/subject-areas/<area-folder>/to-be-model`) and a tab's design (`<doc>` = `artifacts/dashboards/<dashboard>/<tab>/to-be-tab`). The mechanism is that of the as-is document (`../obiee-as-is/references/answers.md`, relative to this skill's folder): an answer is kept in the document itself, in its section Answered questions, under its number, with the date and the answer as given. Once recorded it is never changed or removed, and it survives every regeneration. A statement that rests on it ends with `[answer:Q<n>]`. An answer to a decision is how the decision is taken.

## Recording an answer

```
python tools/kb.py answer <doc>.md Q<n> "<the answer in the user's words>" [--date yyyy-mm-dd]
```

With no answer text, it records what the user typed after `Answer:` in the document. It moves the question from Open questions to Answered questions, prints `recorded:`, and changes nothing else. It refuses (exit code 2) a number that is not an open question, an empty answer, and a text that differs from a typed one. The parts `9900-open-questions.md` / `990-open-questions.md` keep listing the question; leave them: `assemble-doc` leaves an answered question out of Open questions.

## Taking in answers

1. **Collect.** Run `python tools/kb.py assemble-doc <doc>.md`. Exit code 3: it wrote nothing and lists each open question with the answer typed under it; those are to be recorded. Answers said in the chat: match each to its number; if you cannot tell which, ask. "I don't know" or "to be checked" is not an answer: the question stays open.
2. **Record every answer first**, with `answer`, before changing any part, so nothing is lost if the run stops.
3. **For each answer, in turn**, find the question's `Raised in:` line.
   - **A shared design** (`Raised in:` a unit): print that unit (`python tools/kb.py unit <unit-id> --area "<area>" --used`), read its part, and change only what the answer bears on. A decision now taken: state the option chosen, ending with `[answer:Q<n>]`, and where an item said `Proposal: none until Q<n> is answered.`, write the proposal the option leads to, still as a proposal. Something that was missing and is now supplied (a key, decimal places): state it with `[answer:Q<n>]` in place of "missing". The identifiers stay as they are; an item the answer adds takes the next number, an item it removes leaves its number unused (a line `No longer designed: <identifier> <name> [answer:Q<n>]` in the part).
   - **A tab's design** (`Raised in:` an item): read `100-fields.md` and change only that item's entry, or the row of `200-filters-and-prompts.md` concerned. If the answer means the shared design lacks an item, add it there first (`design-a-tab.md`, "Adding an item to a shared design").
   - If the answer disagrees with what a printout records, do not overwrite the fact: state both, each with its marker, and ask a new question.
   - If the answer is partial or raises a further doubt, add a new question with the next number.
   - If the user says an answer recorded earlier was wrong, it stays. Ask again under a new number, with a line before its `Answer:` line: `Earlier answer (Q<n>, <date>): <the answer> — said to be wrong because <what the user said>`.
   - Read the opening part (`0000-summary.md` / `000-summary.md`); update it if it mentions the point. If its line 1 says reviewed or changed since review, set it to `Status: draft, not reviewed`: the text has changed since the review.
   - Append to the notes (shared design) `- Q<n> answered: <the statement> [answer:Q<n>]` under `## answers`, and to the progress file `<unit-id or item_id>,written,<highest question number>,answer Q<n>` (with `items: …` after it for a shared design), so that the review looks at that part again.
4. **Assemble and check** (`assemble-doc`, `check-doc`) until `check-doc` has no finding. The `answered:` line of `assemble-doc` must name every question recorded.
5. **Report**: the answers recorded, the parts changed, the decisions now taken and those still open, and that the design is a draft until the changed parts are reviewed.

## Regenerating a shared design: the Knowledge Base changed

The parts are written again from the new printouts. The answers are kept and applied again, and **every identifier keeps the thing it names**: a tab's design or a test plan may cite it. Never delete `<doc>.md`.

1. If `<doc>.md` exists, run `assemble-doc`: record any typed answers it lists first. Its line `answered:` gives the lines of the document where the answered questions stand: read those lines, and only those.
2. Read `9900-open-questions.md` and the progress file: note the highest question number, and the highest identifier of each kind (the last line with `items:`).
3. Append `_run,start,<highest question number>,<extracted_at>` to the progress file (create it with its header if missing), then a line `_carry,written,<highest question number>,items: <the highest identifiers>` so the numbering goes on from there. Write `<doc>.notes.md` anew with its one line, and `9800-not-described.md` anew as a fixed part. Create the other fixed parts if missing.
4. Go to step 4 of the skill and write every unit. For each unit, after printing it, read its old part (the part file named for that unit, if it exists):
   - an item that cites a row the new printout still has keeps its identifier, and a column keeps its `C` number; a new item or column takes the next number;
   - an item whose rows are gone is not designed; its identifier goes on a line `No longer in the export: <identifier> <name>` at the end of the part, so the number is never given again;
   - an item with an `Added for:` line is written again with that line;
   - a part of a unit no longer in the list keeps only its `No longer in the export:` lines (one per item it held); a part with no item is written as an empty file;
   - the questions raised in the unit: an open one whose doubt remains keeps its number; one the printout now settles stays open with a line before `Answer:`: `Note: the export now records <fact>; confirm or correct.`; an answered one whose subject still exists is applied again with `[answer:Q<n>]`; an answered one that no longer fits is asked again under a new number, with the line `Earlier answer (Q<n>, <date>): <the answer> — no longer fits because <what changed>`.
   Helpers may do these units (their brief reads the old part).
5. Finish with steps 5 to 7 of the skill. The status line is `Status: draft, not reviewed`. In the report, list the identifiers no longer in the export, and the tab designs that cite them (search the `to-be-tab.md` files under `artifacts/dashboards/` for `[model:<area-folder>#`), because those tabs must be designed again.

## Writing a tab's design again

When decisions change, or a shared design it cites was regenerated: run `assemble-doc` on `<doc>.md` and record any typed answers; note the highest question number; append `_run,start,<it>,` to the progress file; write `100-fields.md`, `200-filters-and-prompts.md` and `300-unresolved-fields.md` anew as in step 1 of `design-a-tab.md`; and do steps 2 to 5 for every item. Questions raised for an item are treated as in step 4 of "Regenerating" above. Answered questions stay in the document.
