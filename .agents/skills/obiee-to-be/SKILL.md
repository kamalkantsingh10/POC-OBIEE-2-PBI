---
name: obiee-to-be
description: "Design the move to Power BI in two workflows. Design a subject area: the shared design (to-be-model.md) of the new tables and views, each column with the old column it comes from, and one semantic model with its relationships, measures (each with the OBIEE formula it replaces), hierarchies and security, each measure and security rule with its DAX, the new tables as reporting views over gold with old, new and gold names, covering the whole subject area with every item marked as used by a tab or not, and heavy logic proposed to Data Engineering. Design a tab: the tab's design (to-be-tab.md), each field tied to its confirmed match and to the item of a shared design that supplies it, with the tab's filters and prompts. Use when the user asks to design a subject area or a tab, write or regenerate a to-be design, or take in answers to its open questions."
---

# To-be: the shared design of a subject area, and the design of a tab

## What this produces, and why it works the way it does

Two documents, by two workflows of this one skill:

- **Design a subject area** writes `artifacts/subject-areas/<area-folder>/to-be-model.md`, the **shared design**: one reporting view per business table (an OBIEE logical table; items `T01`, columns `T01.C01`), combining the gold tables of its source as OBIEE joins them, written once in `artifacts/shared-views/vw_<name>/` **before** any design ("Write the views of a subject area", `references/write-a-view.md`) and read by every subject area that uses the same business table: this design only points to it, and one semantic model with its relationships (`R01`), measures (`M01`), hierarchies (`H01`) and security rules (`S01`). It covers the whole subject area, because users will build their own reports on the new model; every item says whether a migrated tab uses it. Every report on the subject area uses these items, so each is defined once. A tool later generates the view scripts and the Power BI model from this design, so the design holds everything they need: names, types, keys, relationships and the DAX of every measure and security rule. The steps are below.
- **Design a tab** writes `artifacts/dashboards/<dashboard>/<tab>/to-be-tab.md`: each field of the tab, the confirmed match behind it, and the items of the shared designs that supply it. It defines no table and no measure. Read `references/design-a-tab.md` and follow it instead of the steps below.

Four things matter more than anything else:

- **Tied to the old.** Every new column names the old column it comes from, and every measure quotes the OBIEE formula it replaces exactly, each with the marker of its row.
- **A proposal, and marked as one.** You suggest; people sign. What you suggest starts with `Proposal (not from OBIEE; to be signed):`, so nobody mistakes it for a fact from OBIEE or for something agreed.
- **Nothing guessed, nothing decided silently.** What the export does not hold (a key, decimal places, whether a column may be empty) is "missing". Where OBIEE does something Power BI does not do the same way (`references/obiee-features.md`), you set out the options and ask.
- **Small steps.** You may be running with a short memory. You print one unit, write one part, record it, and move on. Everything you need later is in a file, and the run can stop anywhere and be picked up.

You design like for like. You do not redesign the model, and you do not describe today's model again: the as-is document does that, and you point to it by section.

## Rules that hold throughout

- What `python tools/kb.py unit <unit-id> --area "<area>" --used` prints (the unit's **printout**) is your only source of facts. Never open a file under `knowledge/`, and never write there. A single lookup with `find` or `sql --area "<area>"` is allowed where a step names it; a fact still goes into the design only with a marker that a printout prints.
- The as-is document is read one part at a time, the part of the unit you are writing, never whole. Refer to it as "as-is document, section <heading>" with the heading exactly as that part has it (for example `Business table Fact Sales`). Never copy a marker from it.
- Read every printout whole, as the command prints it: never through `grep`, `cut`, `head` or any other filter. A unit too long to read at once is printed part by part with `--part <n>`.
- Never read `<doc>.md` whole and never edit it: `assemble-doc` builds it from the parts. Never delete it: it holds the users' answers.
- Backticks and fenced blocks are only for text copied character for character from a printout. A proposal, a type, a new name or a query you suggest is never between them.
- **The team's rules come first.** `custom_instructions/to-be-design.md` holds the team's rules for the design: the target platform, naming conventions, types, and how views and stored-procedure logic are carried. Follow every rule there that is set, for every new name and type you write. A rule that says `Not set yet` is not applied: keep OBIEE's name, and for types the platform-neutral words of `references/document-structure.md`. A rule you cannot apply to one item (a name that would clash, a type the rule does not cover) is an open question, never a silent exception. You write no view script and no Power BI file: `build-model` generates them from the reviewed design.
- **Power BI practices.** Follow `references/power-bi-practices.md` in every item. Every measure gets its DAX and every security rule its DAX row filter, as proposals, in the form that page gives; a measure gets its format and a description. Where like for like would break a practice, ask; do not break it silently.
- An identifier (`T01`, `T01.C03`, `M01` …) is given once, in writing order, and never used again for anything else; it never changes once the design has been reviewed. An item that is gone leaves its number unused.
- An answer is recorded with the command `answer` and in no other way, and never changed. If the user asks you to take in answers, read `references/answers.md` and follow that.
- The status line: you write `Status: draft, not reviewed`. Only the review skill sets reviewed. The one other change, `Status: changed since review …`, is made by "Design a tab" when it adds an item for a tab, as `references/design-a-tab.md` says. No other step of this skill touches a status line.

## Inputs for "Design a subject area"

`<area>` is the subject area's exact name; `<area-folder>` is that name in lower case with every run of other characters than letters and digits as one hyphen ("Sample Sales" gives `sample-sales`). Write `<doc>` for `artifacts/subject-areas/<area-folder>/to-be-model` and `<asis>` for `artifacts/subject-areas/<area-folder>/as-is`. Run every command from the project folder; if the user names other folders, add `--knowledge <folder>` to every command.

| Input | Needed |
|---|---|
| Python 3.8 or later | Yes. Run the tool as `python tools/kb.py`; where that name is not found, use the name Python has on this system. Install nothing |
| The Knowledge Base | Yes. If the tool says there is none, the export has not been read: give the user `java -jar build/obi2pbi.jar extract knowledge/input --out knowledge/full/csv`, and stop |
| `<asis>.md`, reviewed | Yes. Its line 1 must start `Status: reviewed`. If the file is missing, say the subject area must first be described ("Describe a subject area") and stop. If it is a draft, say it must first be reviewed ("Review a document") and stop: a design is not built on a draft. **No open question either:** if its section "Open questions" holds a question (a heading `### Q<n>. …`), list their numbers and titles, say they must first be answered and taken in ("Take in answers to open questions, and closings of findings"), and stop: a design is not built on what is still unknown about OBIEE (owner, 2026-12-13) |
| `custom_instructions/to-be-design.md` | If it exists: the team's rules (see "The team's rules come first" above). Missing: every rule is "not set yet", and the opening says so |
| `custom_instructions/semantic-layer.md` | If it exists: its "Modelling conventions" that are set override the practice of `power-bi-practices.md` with the same number; its "Build settings" give the storage mode for the opening. Missing: the general practices hold |
| `references/document-structure.md`, `references/obiee-features.md`, `references/power-bi-practices.md` | Yes. The layout of every part, the types, how a proposal and a question look; the OBIEE features that need a decision; the modelling practices and the form of the DAX |
| `artifacts/subject-areas/<area-folder>/gold-names.csv` | If it exists: the gold table and column of each OBIEE database table and column, filled in by Data Engineering. Missing, or a name empty: "gold name: missing", and one open question lists them all. "Prepare the subject areas" writes the file |
| `references/helper.md` | Only when you can start helpers (step 4) |
| `<doc>.md`, `<doc>.progress.csv` | If they exist: the answers given earlier, and where an earlier run stopped |

## Steps for "Design a subject area"

### Step 1. Settle the subject area

1. If the user has not named one, run `python tools/kb.py areas`, show the names, and ask.
2. Check `<asis>.md` as the table above says. Note its line 1: it goes into the opening.
3. Read `references/document-structure.md`, `references/obiee-features.md` and `references/power-bi-practices.md`, and `custom_instructions/to-be-design.md` whole if it exists. Read `gold-names.csv` once if it exists and note in `<doc>.notes.md` how many gold names are filled in and how many are empty. Keep its `Last changed:` date and which of its rules are set: they go into the notes when the notes file is made (step 3, or at once when it exists), and into the opening.
4. Run `python tools/kb.py used --area "<area>"`. Read its first block, the figures. Note `tabs` (how many tabs use the subject area) and `used_rows`. If `used_rows` is 0, no tab uses anything of the subject area: tell the user the reason the line `why_nothing` gives, and go on: the design covers the whole subject area, every item marked `Used by a tab: no`.
5. Run `python tools/kb.py units --area "<area>" --used`: the list of units, `position. identifier (kind; parts; rows to cover, N used) title`. "Rows to cover" counts every row the design must cite; "used" how many of them a tab uses.
6. Run `python tools/kb.py sql "SELECT value FROM manifest WHERE key = 'extracted_at'" --area "<area>"`: the value is `<extracted_at>`.

**The writing order** is not the order of the list, because the semantic model is built on the new tables: `overview`; the database tables (`dbtable-…`); the business tables (`table-…`); `joins`; `hierarchies`; `security`; `variables`; the reports units (`reports…`); `gaps`. Every unit is written; none is skipped for being used by no tab.

### Step 2. Decide: new run, resume, or regenerate

Read `<doc>.progress.csv` if it exists: columns `unit_id,status,last_question,note`. Only the lines after its last line whose `unit_id` is `_run` count; that line's note is the `<extracted_at>` the run started from. A unit is done when it has a line `written`, `skipped` (or `reviewed`). **The highest identifiers used so far** are on the last line whose note has `items:` (`items: T03 M05 R00 H00 S00`); with no such line, all are 00.

| What you find | Do |
|---|---|
| No progress file, no `<doc>.md` | A new run: step 3 |
| The same `<extracted_at>`, some unit not done | Resume at the first unit, in the writing order, that is not done. Read `<doc>.parts/9900-open-questions.md` once: questions whose `Raised in:` names that unit come from an attempt cut short; reuse them and their numbers. Step 4 |
| The same, every unit done | If there is no `_document,assembled` line, step 5. Otherwise say it is written, and offer the review or taking in answers |
| Another `<extracted_at>`, or a `<doc>.md` with no progress file | The Knowledge Base changed: read `references/answers.md`, "Regenerating", and follow it |

### Step 3. Start a new run

Create, all in `<doc>.parts/`, each part with its heading and the text `references/document-structure.md` gives it ("Fixed parts"): `1000-new-tables.md`, `2000-semantic-model.md`, `3000-measures.md`, `7900-for-data-engineering.md` (when the team's rules have a section "What goes to Data Engineering"), `9800-not-described.md`, `9900-open-questions.md`, `9910-answered-questions.md`. Then `<doc>.notes.md` with the one line `# Notes`, and `<doc>.progress.csv`:

```
unit_id,status,last_question,note
_run,start,0,<extracted_at>
```

### Step 4. Write the units, one at a time

Take the units in the writing order. **With helpers** (sub-agents), read `references/helper.md` and follow it: `overview` first, alone; then the database tables, at most four at once; when all are taken in, the business tables, four at once; then `joins`, `hierarchies`, `security`, `variables` and the reports units, four at once; `gaps` last, alone. A helper writes no file: you check what it returns, give the identifiers and question numbers, write the part, and record. No helper for a single lookup, for steps 1 to 3 and 5 to 7, or for anything that needs the user. **Without helpers, or when one failed**, do a to h yourself for each unit before you look at the next; do not read ahead.

**Batches when you write yourself.** One chat that writes many units one after the other writes the last ones less carefully than the first (in trials on subject areas of 27 units, the last two units were left unrecorded). So without helpers, one chat writes at most 8 units, counted from the first unit with no `written` line. Then stop: say how many units are written and how many remain, and that the writing goes on in a new chat (the same request), which resumes from the progress file. The steps after the units run in the chat that writes the last batch.

**a. Print the unit**: `python tools/kb.py unit <unit-id> --area "<area>" --used`, all of it (a unit in several parts: each part with `--part <n>`, each written as a part file of its own, `-p<n>` before `.md`). A line that ends with `REQUIRED` states a row the design must cite. When it ends `REQUIRED, not used by any tab`, no migrated tab uses the row: it is designed and cited all the same, and the item it belongs to says `Used by a tab: no` unless another of its rows is used.

**b. Read the whole notes file**, `<doc>.notes.md`, from its first line to its last, every time: it holds the identifiers given so far, the gold table of each database table, the views given so far, and the questions already asked.

**c. Read the as-is section of the same unit**: the file(s) in `<asis>.parts/` whose name, after the leading number and hyphen, is `<unit-id>.md` or `<unit-id>-p<n>.md`. Take from it only its "Points to note" and the numbers of the as-is questions and findings it points to. Do not copy its markers; cite the printout.

**d. Decide the questions.** Go through the printout with `obiee-features.md` beside you: each feature on that page that a REQUIRED line shows is a decision (used by a tab or not), asked as an open question with an `Options:` line. Ask also where something a builder needs is missing (the key of a table). A doubt a question in the notes already covers is not asked again. The next number is one more than `last_question` on the last progress line.

**e. Give the identifiers.** Each new item of a kind takes the next number after the highest of that kind (step 2): `T04`, then `T05`; the columns of a view are `C01`, `C02` … in the printout's order of its mappings. A view written by another subject area still takes your own T identifier for its pointer; its columns keep the view's `C01`, `C02` …. In a regeneration, keep the identifiers of the old part (`answers.md`).

**f. Write the part** to `<doc>.parts/<b><nnn>-<unit-id>.md`: `<b>` is the block digit of the unit's kind and `<nnn>` its position in the list, three digits (`document-structure.md`, "The parts"); a business table writes its view's pointer as `1<nnn>-<unit-id>.md` and its model table as `3<nnn>-<unit-id>.md`, (never the view file: a missing or draft view stops the design, `document-structure.md`), and a database table writes `8<nnn>-<unit-id>.md`. Follow the layout for the unit's kind. Before you save, check against the printout: the marker of every `REQUIRED` line is in the part (count them against the number on the printout's third line); every formula, filter and query is quoted exactly, and nothing else is between backticks; every suggestion starts with `Proposal (not from OBIEE; to be signed):` (the `Format:`, `Display folder:` and `Description:` lines of a measure, the `Date table:` line with its key, the cells `Name in the model`, `Hidden`, `Sort by`, `Display folder` and `Summarise` of a field row, and a cardinality proposed in a relationship row are proposals by their place, without the prefix); every column of a model table's view has its field row, each of those cells filled or `-`, and a visibility a question decides is `open: Q<n>`; every marker is one this printout prints; every T, M, H and S heading has its `Used by a tab:` line; a `vw_` item has its `View: [view:vw_<name>]` line; every M and S has its DAX line (`power-bi-practices.md`). A required row you deliberately do not carry goes now to `9800-not-described.md` (`- ` + marker + ` — ` + reason). If the part exists from an attempt cut short, write it anew; in a regeneration, read it first for its identifiers (`answers.md`).

**g. Check the part**: `python tools/kb.py check-doc <doc>.md --unit <unit-id>`. It must print `findings:   0`; correct the part until it does. A `citation_from_other_unit` warning means a sentence speaks about another unit's row: name that unit's item by its identifier instead of citing its row.

**h. Record.** Append the new questions to `9900-open-questions.md`, then to the notes:

```
## <unit-id>: <the part's heading>
- <one to three lines a later unit or the summary needs, each with its marker>
- Items: <each identifier given, with its name: T03 SAMP_REVENUE_F (14 columns), or M01 Revenue, M02 Units>
- Decision: <what OBIEE does, with its marker>; Q<n>
- Questions: Q7 <a few words>; … (or "Questions: none")
```

and last the progress line `<unit-id>,written,<highest question number>,items: T03 M05 R00 H00 S00` (the highest of each kind so far, two digits). This line makes the unit done. Tell the user in one line which unit is done and how many remain.

### Step 5. After the last unit

1. **Not used by any tab today.** Run `python tools/kb.py used --area "<area>"` and write `9700-not-used.md` from it as `document-structure.md` lays out.
2. **Gold names.** If any gold name is missing, write the one open question "Gold names to fill in" (`document-structure.md`), unless the notes show it is already asked.
3. **The opening.** Read the notes once and write `0000-summary.md` as laid out there. Line 1 is exactly `Status: draft, not reviewed`.
4. If `9800-not-described.md` has no line starting `- `, append `Nothing was left out: every row of the subject area is carried above.`

### Step 6. Assemble and check

Run `python tools/kb.py assemble-doc <doc>.md`, then `python tools/kb.py check-doc <doc>.md`. `assemble-doc` writes nothing (exit code 3) while the document holds an answer typed after `Answer:`: take it in first (`references/answers.md`). Fix every finding of `check-doc` in the parts, one unit at a time, and repeat until its exit code is 0. What each finding of section 8 means and what to do is in `../obiee-as-is/references/assemble.md`, "Fixing findings" (the as-is skill's folder is beside this one). Two more:

- `duplicate_item`: an identifier stands twice. Keep it on the item written first; give the other the next free number, and correct the notes.
- `malformed_item`: a heading or table row starts with something like an identifier that is not of the form `T01`, `T01.C03`, `R01`, `M01`, `H01`, `S01`. Correct the identifier; a heading or row that is no item must not start like one.
- `item_without_used_mark`: a T, M, H or S heading has no line `Used by a tab: yes` or `Used by a tab: no`. Add it from the printout: yes when any of the item's lines ends with plain `REQUIRED`.
- `item_not_a_heading`: a measure, hierarchy or security rule is defined only in a table row. Give it its heading `#### M<nn>. <name>` (or H, S) and its lines, as `references/document-structure.md` lays them out; a summary table may stay after the headings.
- `hierarchy_without_levels`: the hierarchy's level table names no new column. Give each level its `From new column` (T..C..), or write `none until Q<n> is answered.`
- `reads_more_than_one`: a model table names two views on its `Reads:` line. It reads its own table's view; the other view becomes a model table of its own with a relationship, or, when the join must stay flat, a question for Data Engineering.
- `unit_without_progress`: a unit of the subject area has no line `written` or `skipped` in `<doc>.progress.csv`. Do that unit now (step 4), even when it has no row to cover, and record its line; then assemble again.
- `item_without_dax`: an M or S item has no line starting `DAX`. Add the DAX as `power-bi-practices.md` shows, or `DAX: none until Q<n> is answered.`

A note that the fixed parts belong to no unit is expected. Then append `_document,assembled,<last question number>,` to the progress file.

### Step 7. Hand over

The design is a draft until it has been reviewed. Tell the user: the path and that its status is "draft, not reviewed"; the last output of `check-doc`; how many items of each kind (T, R, M, H, S) and how many of them a tab uses; how many gold names are missing; how many proposals went to Data Engineering; how many decisions are open as questions; that everything marked "Proposal" waits for a signature; and that the review comes next, best in a new chat. Do not call the design ready, complete or final.

## If something is missing or goes wrong

- An input is missing: name it, say how to produce it, and stop. Never design from memory, or from the as-is document alone.
- A command ends with exit code 2: read its `error:` line, correct the command; do not work round it.
- A printout shows something the layout has no place for: state it in the part under `#### Also in this unit`, with its marker, and say so in your report.
- You notice that an earlier part is wrong: correct it from its printout (identifiers stay), append `- Correction (<unit-id>): <what it says now, with its marker>` to the notes and a `written` line for the unit to the progress file.
