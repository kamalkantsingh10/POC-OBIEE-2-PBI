# Design a tab: `to-be-tab.md`, each field tied to the shared design

Follow this instead of the steps of `../SKILL.md` when the user asks to design a tab. Its "Rules that hold throughout" still hold. The exact form is section 14.3 of `docs/skill-conventions.md`.

## What it produces

`artifacts/dashboards/<dashboard>/<tab>/to-be-tab.md`: short, and pointing at the shared designs. For each field of the tab: the confirmed match behind it, and the items of the shared designs that supply it, cited as `[model:<area-folder>#<identifier>]`. Then the tab's own filters and prompts, and the fields that cannot be designed yet, each with its reason. **It defines no table and no measure**: it has no heading or table row that starts with a `T`, `R`, `M`, `H` or `S` identifier. What the shared design lacks is added there first, and only then cited.

## Inputs

`<dashboard>/<tab>` are the folder names of the tab (`python tools/kb.py tab-matches --list` lists them). Write `<tab-folder>` for `artifacts/dashboards/<dashboard>/<tab>` and `<tdoc>` for `<tab-folder>/to-be-tab`.

| Input | Needed |
|---|---|
| `<tab-folder>/fsd_items.csv`, `matches.csv` | Yes. Without them the tab has not been traced: `python tools/kb.py tab-matches --tab <dashboard>/<tab>` for a tab with no FSD, the trace skill for one with an FSD. Stop |
| `<tab-folder>/decisions.csv` with a `confirmed` row | Yes. Without one, the Operator has not decided: show the matches and ask for the verdicts (they are recorded with `decide`). Stop |
| `python tools/kb.py check-matches --tab <dashboard>/<tab>` ending with exit code 0 | Yes. Exit code 3: show the failures from `<tab-folder>/check.csv` and stop; the matches or the decisions are corrected first |
| `<tab-folder>/source.md` or `fsd.md` | One of them: `source.md` means the matches come from the reports placed on the tab; `fsd.md` that they come from an FSD |
| The shared design of each subject area the tab draws on | Found in step 2. One that is missing leaves its fields unresolved. One that is not reviewed is used, and you say so |
| `references/document-structure.md` | Yes, to add an item to a shared design |
| `<tdoc>.md`, `<tdoc>.progress.csv` | If they exist: the answers given earlier, and where an earlier run stopped |

## Steps

### Step 1. Check the inputs, and decide: new run or resume

1. Check the inputs above, in order; stop at the first that fails.
2. Read `<tdoc>.progress.csv` if it exists (`item_id,status,last_question,note`; only the lines after the last `_run` line count). An item is done when it has a `written` or `unresolved` line. Some item not done: resume at the first item of `fsd_items.csv` that is not done (step 3). Every item done and no `_document,assembled` line: step 5. Otherwise, or with no progress file: a new run. A new run when `<tdoc>.md` exists keeps its answers: read `answers.md` (beside this page), "Writing a tab's design again", first.
3. A new run creates, in `<tdoc>.parts/`: `100-fields.md` (`## Fields`, an empty line, `Each field of the tab: the confirmed match behind it, and the items of the shared designs that supply it.`); `200-filters-and-prompts.md` (`## Filters and prompts`, an empty line, the header `| Item | What | Condition or prompt, as the report holds it | Evidence |` and its separator line); `300-unresolved-fields.md` (`## Unresolved fields`, an empty line, `Fields of the tab that cannot be designed yet, each with the reason.`); `990-open-questions.md` and `991-answered-questions.md` as in the fixed parts of `document-structure.md`; and `<tdoc>.progress.csv` with `item_id,status,last_question,note` and `_run,start,<highest question number so far, or 0>,`.

### Step 2. The confirmed columns and their subject areas

Read `fsd_items.csv`, `matches.csv` and `decisions.csv` (they are the tab's own files, and short). **The confirmed columns of an item** are the `row_id` of each of its `confirmed` rows in `decisions.csv`; an empty `row_id` means the item's one row in `matches.csv` with status `proposed`. Only confirmed rows count; you never write `decisions.csv`.

For each confirmed column, find its subject area with one `sql` query, by the kind its identifier shows after the estate's name (put the identifier in place of `<id>`):

- `::pres::`, a presentation column: `python tools/kb.py sql "SELECT sa.name AS subject_area, lt.name AS logical_table, lc.name AS logical_column, lc.is_measure FROM presentation_columns pc JOIN presentation_tables pt ON pt.row_id = pc.table_id JOIN presentation_subject_areas sa ON sa.row_id = pt.subject_area_id JOIN logical_columns lc ON lc.row_id = pc.logical_column_id JOIN logical_tables lt ON lt.row_id = lc.table_id WHERE pc.row_id = '<id>'"`
- `::cat::`, a report column: `python tools/kb.py sql "SELECT sa.name AS subject_area FROM report_lineage rl JOIN presentation_subject_areas sa ON sa.row_id = rl.subject_area_id WHERE rl.analysis_column_id = '<id>'"`
- `::bmm::`, a logical column: `python tools/kb.py sql "SELECT sa.name AS subject_area, lt.name AS logical_table FROM logical_columns lc JOIN logical_tables lt ON lt.row_id = lc.table_id JOIN presentation_subject_areas sa ON sa.business_model = lt.business_model WHERE lc.row_id = '<id>'"`; when it names several subject areas, take the one the tab's other columns are in, or ask.

A quote in an identifier is written twice inside the query (`O''Brien`). For each subject area found, look at `artifacts/subject-areas/<area-folder>/to-be-model.md`: missing, or its line 1. Append to the progress file one line per subject area: `_area:<area-folder>,found,<last question>,<its line 1, or "no shared design">`. Tell the user which shared designs the tab draws on and their status. A shared design that is not reviewed (a draft, or "changed since review") is used, but its identifiers can still change, so this tab's design must be checked again once that design has been reviewed: say so now and in the hand-over.

### Step 3. The fields, one item at a time

Take the items of `fsd_items.csv` in order, leaving out the row of kind `replaces`. For each, do a to e before the next.

**a. No confirmed column**: append to `300-unresolved-fields.md` the line `- <item_id>: <the reason>`: "no confirmed verdict", "rejected, and nothing confirmed", or "unmatched: <the reason in matches.csv basis>, and nothing confirmed". Progress line `<item_id>,unresolved,<last question>,`. Next item.

**b. A subject area with no shared design**: the item is unresolved with the reason `the subject area "<name>" has no shared design yet (Design a subject area)`. Same progress line.

**c. Find the item of the shared design that supplies each confirmed column.** Never guess one from a name. Look in `artifacts/subject-areas/<area-folder>/to-be-model.parts/` for the identifier: search the text of those files for it, if you can; otherwise read the one part of the business table the query of step 2 named: `units --area "<area>" --used` gives the unit `table-<nn>-<name>` whose title names that logical table, and its part is `3<nnn>-table-<nn>-<name>.md`. A report column is in the part of a reports unit (`3<nnn>-reports….md`). What you find:

- the identifier on a line of an item `#### M<nn>.`: that measure supplies it, `M<nn>`;
- the identifier in a row of a model table's fields: that row's `From new column` cell names the T column(s), `T<nn>.C<nn>`;
- nothing: the shared design lacks it. Add it ("Adding an item to a shared design", below), then cite what you added.

A calculation of the tab's existing report (a tab without an FSD) is supplied by the M item the shared design made of it (it quotes the same formula); cite that M item first, then the items of its columns. A field computed by the FSD from several columns (kind `calculation`) is supplied by the items of its columns, and by an M item for the combination: look for one under `3900-added-for-tabs.md` with the same definition; if there is none, add it.

**d. Write the entry**: append to `100-fields.md`:

```
### <item_id>. <the item's caption: fsd_text of its row in matches.csv, as written there>
Match: [kb:<the confirmed column>]
From: [model:<area-folder>#<identifier>]
Note: <the Operator's note in decisions.csv, and anything a builder must know; leave the line out when there is nothing>
```

One `Match:` line per confirmed column, and one `From:` line per item that supplies it. A tab that draws on two subject areas has `From:` lines into both shared designs. Copy every marker exactly; write the caption as plain text, not between backticks.

**e. Record**: progress line `<item_id>,written,<last question>,<the identifiers cited, separated by spaces>`.

A question raised about a filter or prompt names its `P` item on its `Raised in:` line; one about a field, the field's item id. A doubt for the Operator (a confirmed column the shared design carries with an open decision; a calculation whose FSD text does not say how its columns combine) is an open question in `990-open-questions.md`, in the form of `document-structure.md`, "Questions", with `Raised in: <item_id>`; the next number is one more than `last_question` on the last progress line.

### Step 4. Filters and prompts

Each is a row of `200-filters-and-prompts.md`: `| P<nn> | <what it restricts, in words> | <the condition or prompt> | <its marker> |`, numbered P01, P02 … in the order you write them.

- **A tab with `source.md`**: it lists the reports placed on the tab, each with its marker. For each report, find the subject area's reports unit whose title names the folder of the report's catalog path (`units --area "<area>" --used`), print it with `unit <unit-id> --area "<area>" --used`, and find the report's line by its marker. Each filter line and each prompt line under it is one row: the condition or the prompt copied exactly from the printout, between backticks, and that line's marker. If `source.md` counts dashboard prompts on the page, add the line `Dashboard prompts on the page: <n>. The prompt object is not read, so what they ask about is not known (open question Q<n>).` under the table, and ask which column each prompt sets and with which choices.
- **A tab with an FSD**: one row per item of kind `filter`: what is the item's caption; the condition is the FSD's words for it (`fsd_text`), between backticks; the evidence is the marker of its confirmed column, or `unresolved` when it has none.
- With nothing to list, replace the table header by the sentence `The reports placed on this tab hold no filter and no prompt.` (or `The FSD names no filter.`).

**The team's rules.** Read `custom_instructions/to-be-design.md` once, if it exists, before writing. A tab's design defines no table, but a name it gives (a field as report authors see it, a new item it adds to the shared design for the tab) follows the naming rules that are set there.

### Step 5. The opening, assembling, checking

1. Write `<tdoc>.parts/000-summary.md`:

```
Status: draft, not reviewed

# <dashboard> / <tab> — the tab's design

**What this is.** The fields of the tab, each tied to its confirmed match and to the items of the shared designs that supply it. Tables and measures are defined in the shared designs, not here. Nothing here has been agreed.

| | |
|---|---|
| Tab | <dashboard>/<tab> |
| Matches | <from the reports placed on the tab, or: from an FSD> |
| Subject areas | <exact name>; <exact name> |
| Shared designs | <area-folder>: <its line 1>; … |

## The tab in one page
```

The `Matches` row holds one of the two wordings, as section 14.3 gives them. Under "The tab in one page", from the progress file: fields written and unresolved, in numbers; the items added to a shared design for this tab; the filters and prompts in numbers; the open questions.

2. If `300-unresolved-fields.md` has no line starting `- `, append `Every field of the tab is designed.`
3. Run `python tools/kb.py assemble-doc <tdoc>.md` and `python tools/kb.py check-doc <tdoc>.md`. Fix in the parts and repeat until the exit code is 0. Besides the findings of section 8 (`../obiee-as-is/references/assemble.md`, relative to this skill's folder, "Fixing findings"): `field_not_covered` (an item is in neither section: write it, step 3), `match_not_cited` (a confirmed column is on no `Match:` line of its item: add the line), `unknown_model_item` (a `From:` names an item its shared design does not hold: find the item again, step 3c; never invent one), `item_in_tab_design` (a heading or row starts with a T, R, M, H or S identifier: an item belongs in the shared design; take it out, and if it was a definition, add it there instead). Then append `_document,assembled,<last question>,`.
4. **Hand over**: the path and that its status is "draft, not reviewed"; the fields designed and unresolved, by name for the unresolved; the shared designs cited and their status; the items added to a shared design and that those designs now say "changed since review" and need their review again; and that the review of this tab comes next, best in a new chat.

## Adding an item to a shared design

A confirmed column the shared design does not carry (a column a tab with an FSD needs and no report uses, or a column of a table no tab used before) is added there, with the tab's name against it, before the tab's design cites it. `<doc>` is `artifacts/subject-areas/<area-folder>/to-be-model`.

1. **Which unit prints it.** A presentation or logical column: the business table's unit (step 3c). The new column it is read from: the unit `dbtable-<nn>-<name>` of the database table its mapping reads (in the business table's printout). A report column: its reports unit.
2. **Print the unit** with `--used`: the row is there. The shared design covers the whole subject area, so the item is usually there already: find it and cite it, and add only what the design does not carry (a combination an FSD defines). Read the unit's part in `<doc>.parts/` if it has one, and the last line of `<doc>.progress.csv` that has `items:`: the next identifier of each kind is one more than the highest there.
3. **Write the item** into that unit's part, as `document-structure.md` lays out for the unit's kind, with `Added for: <dashboard>/<tab>`: for a heading item on its own line under the heading; for a table row as one more last cell. A database table with no T item yet gets its whole `### T<nn>.` block, in a new part named as step 4f of the skill says, with the line under its heading. A measure is an `#### M<nn>.` item in the business table's part, with its field row or measure carrying the presentation column's marker, so the next tab finds it. A combination an FSD defines goes to `3900-added-for-tabs.md` (create it with the one line `#### Measures added for tabs` if missing): `#### M<nn>. <name>`, `Added for:`, `Defined by: the FSD of <dashboard>/<tab>, item <item_id>; OBIEE holds no formula for it.`, the M items it combines, and the proposal. A feature of `obiee-features.md` is a decision: a question in `<doc>.parts/9900-open-questions.md` with the shared design's next question number.
4. **Record** in the shared design's files: the progress line `<unit-id>,written,<highest question number>,added for <dashboard>/<tab>; items: …`, and in its notes `## added for <dashboard>/<tab>` with a `- Items:` line.
5. **The status line.** This is the only step of any skill, besides the review, that changes a status line, and only this way. Read line 1 of `<doc>.parts/0000-summary.md`. If it is `Status: reviewed <date> …`, change it to `Status: changed since review <date> (added for <dashboard>/<tab>)`, keeping the review's date. If it already says `changed since review`, add `, <dashboard>/<tab>` before the closing bracket. A draft stays a draft.
6. **Assemble and check the shared design**: `python tools/kb.py assemble-doc <doc>.md`, then `python tools/kb.py check-doc <doc>.md`, until its exit code is 0. Only then cite the item in the tab's design. Tell the user in one line what was added, and to which design.
