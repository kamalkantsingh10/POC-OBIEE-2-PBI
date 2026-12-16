# The shared design (`to-be-model.md`): what each part holds

Read this once before you write the first part of a shared design. The steps are in `../SKILL.md`; the OBIEE features that need a decision are in `obiee-features.md`. The exact form is fixed by section 14 of `docs/skill-conventions.md`; a program (`check-doc`) checks it.

## Who reads it, and the three kinds of sentence

Data engineers and the reporting team who will build the views, the person who will build the Power BI semantic model, and the people who must sign both off. It is a like-for-like design of the whole subject area: users will build their own reports on the new model, so nothing is left out because today's dashboards do not use it. Every item says whether a migrated tab uses it. A tool generates the view scripts and the Power BI model from it, so names, types and DAX must be complete or marked missing. The reader must always be able to tell three kinds of sentence apart:

- **What OBIEE holds**: a fact from a printout, ending with its marker. Logic is quoted exactly.
- **A proposal**: what you suggest building. It starts with `Proposal (not from OBIEE; to be signed):`. A definition under it is written in plain words, as an indented block (four spaces), never between backticks and never as code for a platform. The one exception is DAX: under a measure or a security rule the plain-words proposal is followed by its DAX, also an indented block, also a proposal (see "DAX" below). The words "Proposal" and "to be signed" are never left out, except on the `Format:`, `Display folder:` and `Description:` lines of a measure, which are proposals by their place.
- **Missing**: what the export does not hold and you may not guess: a key, decimal places, whether a column may be empty, indexes, volumes, how a table is loaded. Write "missing", say what is missing, and ask where it matters.

## Rules for every part

- **Markers.** A fact ends with the marker of the printout line it came from, copied character for character. A fact on an indented line without a marker of its own takes the marker of the line above it that has one. In a unit's part, cite only that unit's printout; to speak of another unit's item, name it by its identifier (`T03.C05`, `M02`), which needs no marker. A statement resting on an answer to this document's question ends with `[answer:Q<n>]`. Outside a marker, never write the four characters that open a Knowledge Base marker.
- **Lines marked `REQUIRED`** are the rows the design must cover: each marker must be in the part, or the row in `9800-not-described.md` with a reason. A line that ends `REQUIRED, not used by any tab` is covered the same way; it only tells you that no migrated tab uses the row.
- **Used by a tab.** Every heading item `T`, `M`, `H` and `S` has, on the line right under its heading (after `Added for:` if it has one), `Used by a tab: yes` when any line it cites ends with plain `REQUIRED`, and `Used by a tab: no` when all of them end `not used by any tab`. `check-doc` reports a missing one. Columns and relationships carry no such line.
- **DAX.** Every `M` item has a line `DAX (proposal, to be signed):` and every `S` item a line `DAX row filter (proposal, to be signed):`, each followed by an empty line and the DAX as an indented block, in the form `power-bi-practices.md` gives; or the one line `DAX: none until Q<n> is answered.` `check-doc` reports an M or S item without a line that starts `DAX`. Hold the DAX back only when the formula itself cannot be written without the answer (a factor or a mapping that differs per source, a session variable, a value users type in). A question about where the rows come from (several sources at different levels of detail, a key, which tables are kept) does not hold back the DAX of an aggregate: write it over the detail table the design proposes (option (a) of `obiee-features.md`, "Several sources at different levels of detail"), and say in the question whether the DAX stays the same whichever option is chosen. A name that clashes (`power-bi-practices.md`, "Names") or a constant in the formula whose meaning is not recorded does not hold it back either: the DAX does what the OBIEE formula does, constant included, and the question asks about the name or the meaning.
- **Backticks and fenced blocks** only for text copied exactly from a printout: a formula, an SQL text, a condition, a name the printout prints between back quotes. Never a type, a new name, a proposal or a file name.
- **Identifiers.** An item is a heading that begins with its identifier and a full stop (`### T01. SAMP_REVENUE_F`, `#### M01. Revenue`), or a table row whose first cell is exactly its identifier (`| T01.C03 | ... |`). Nothing else may start like one: a heading or row that is no item does not begin with T, R, M, H or S followed by digits, and a table that holds no items has `#` (a running number) as its first column.
- **Pointing to the as-is document**: "As-is: section "<heading>"", once per table, measure, hierarchy or rule. No marker from it. Its own questions and findings are named as "as-is document, question Q4" or "as-is document, finding F1", in plain text and never in square brackets.
- **Nothing decided silently.** Where a REQUIRED line shows a feature of `obiee-features.md`, or the design has two reasonable shapes, state what OBIEE holds, ask an open question with its options, and propose no definition that presumes the answer: write `Proposal: none until Q<n> is answered.`
- **Absent and missing.** Where the printout says "not recorded" or "not stated", keep its words; never sharpen them ("nullable: not stated" is not "may not be empty").

## Platform-neutral types

Used for every type that `custom_instructions/to-be-design.md` does not set (its "Types" rules say `Not set yet`, or the file is missing). Where it sets the type words, use those instead, with the length, precision and scale as printed, and "missing" where not printed.

| The printout says | Write |
|---|---|
| VARCHAR, CHAR, with precision n | text, length n (no precision: "text, length: missing") |
| INT, INTEGER, SMALLINT, BIGINT | whole number |
| DOUBLE, FLOAT, DECIMAL, NUMERIC | number, precision p, scale s, as recorded; where scale is not printed: "number, precision p, decimal places: missing" |
| DATE | date |
| DATETIME, TIMESTAMP | date and time |
| BIT, BOOLEAN | true/false |
| anything else | the printout's word, and "type to be decided" |

Empty allowed: "yes, as recorded" where the printout says nullable true; otherwise "missing (not stated in the export)".

## The parts

`<doc>` is `artifacts/subject-areas/<area-folder>/to-be-model`. Every part is a file in `<doc>.parts/`, joined in file-name order. A unit's part is named `<b><nnn>-<unit-id>.md`: the block digit `<b>` of its kind, then the unit's position in the list `units` prints, as three digits. `check-doc` compares the part with the unit whose identifier follows the number.

| Part | Holds | Written |
|---|---|---|
| `0000-summary.md` | Status line, title, opening table, `## The design in one page` | last, from the notes |
| `0<nnn>-overview.md` | `## What this design covers` | from the unit `overview` |
| `1000-new-tables.md` | `## New tables and views` and its introduction | at the start |
| `1<nnn>-table-….md` | One `### T<nn>. vw_<logical table>`: the pointer to the business table's view in `artifacts/shared-views/vw_<name>/` | from each business table unit (with the `3<nnn>` part; the view itself is written before the design, `write-a-view.md`) |
| `2000-semantic-model.md` | `## Semantic model` and its introduction | at the start |
| `2<nnn>-joins.md` | `### Relationships` | from the unit `joins` |
| `3000-measures.md` | `### Measures` and its introduction | at the start |
| `3<nnn>-table-….md` | `#### Model table <name>`, then its `#### M<nn>.` measures | from each business table unit |
| `3<nnn>-reports….md` | `#### M<nn>.` measures from report calculations | from each reports unit |
| `3900-added-for-tabs.md` | Measures a tab's FSD defines (`design-a-tab.md`) | only when a tab adds one |
| `4<nnn>-hierarchies.md` | `### Hierarchies` | from the unit `hierarchies` |
| `5<nnn>-security.md` | `### Security` | from the unit `security` |
| `6<nnn>-variables.md` | `### Values set per user or for the whole system` | from the unit `variables` |
| `7<nnn>-gaps.md` | `## What this design could not see` | from the unit `gaps` |
| `8000-gold-tables.md` | `## Gold tables the views read` and its introduction | at the start |
| `8<nnn>-dbtable-….md` | One `### Gold table <NAME>` | from each database table unit |
| `7900-for-data-engineering.md` | `## Proposed for Data Engineering (to be settled with the architects)` | at the start, when the team's rules have that section; added to |
| `9700-not-used.md` | `## Not used by any tab today` | after the last unit, from `used` |
| `9800-not-described.md` | `## Not described` | at the start; added to |
| `9900-open-questions.md`, `9910-answered-questions.md` | `## Open questions`, `## Answered questions` | at the start; questions added to |

Example: `dbtable-11-samp-targets-f` at position 19 goes to `8019-dbtable-11-samp-targets-f.md`; `table-02-fact-target` at position 3 to `1003-table-02-fact-target.md` (its view) and `3003-table-02-fact-target.md` (its model table); `joins` at position 22 to `2022-joins.md`.

**Fixed parts**, created at the start with these texts:

- `1000-new-tables.md`: `## New tables and views`, an empty line, `The reporting views this subject area reads, one per business table (an OBIEE logical table). Each view was written once, before this design, in artifacts/shared-views/, for every subject area that uses it, and proven by its data: it joins the gold tables of the table's detail source as OBIEE does, one column per column the table maps, each with the old column it comes from and the gold column it reads. Each is a proposal to be signed. Names and types follow the team's rules where they are set (see the opening); what the export does not hold is "missing".`
- `8000-gold-tables.md`: `## Gold tables the views read`, an empty line, `Every database table of the subject area, with its gold table (through the lakehouse shortcut), its key and the views that read it. They are not designed here: gold holds them like for like.`
- `2000-semantic-model.md`: `## Semantic model`, an empty line, `One semantic model for the subject area, shared by every report on it: its relationships, measures, hierarchies and security rules, each tied to what OBIEE holds and to the as-is document. Every definition is a proposal to be signed. Where OBIEE behaves in a way the model does not reproduce by itself, no definition is proposed: an open question sets out the options.`
- `3000-measures.md`: `### Measures`, an empty line, `Each model table is followed by its measures. Each measure is defined once, here; a tab that shows it points to it.`
- `7900-for-data-engineering.md` (only when `custom_instructions/to-be-design.md` has a section "What goes to Data Engineering"): `## Proposed for Data Engineering (to be settled with the architects)`, an empty line, `Logic that the team's rules call heavy: it would be built into gold by Data Engineering, and the view would read the result. Each is a proposal; the architects settle it.` Then one entry per candidate: `### DE<n>. <what, in a few words>`, then the lines `OBIEE today:` (quoted exactly, with its marker), `Heavy because:` (the number and words of the rule), `Reporting would then read:` (what the view reads from gold instead), `Depends on it:` (the items, `T03`, `M02` …), and `Settled: open question Q<n>`. No candidate: `None proposed.`
- `9800-not-described.md`: `## Not described`, an empty line, `Rows of the subject area that this design deliberately does not carry, each with the reason.`
- `9900-open-questions.md`: `## Open questions`, an empty line, `Each says how to find the answer and ends with an empty answer line. Write the answer there, or tell the agent.`
- `9910-answered-questions.md`: `## Answered questions`. You never write to it again: answers are kept in the document.

## Each kind of unit

### overview: `## What this design covers`

The subject area and its business model, with markers; a table of every presentation table (`| # | Table report authors see | Columns | Used by a tab | Evidence |`), from the REQUIRED lines; any display name that is a formula, quoted; the measure OBIEE uses when a query names none, if printed (a decision, `obiee-features.md`); what the printout says was not examined. Counts are copied, never added up.

### physical_table: `### Gold table <NAME>` (part `8<nnn>`)

A database table is not designed: gold holds it like for like. Its section records what the views need and covers the unit's rows:

````
### Gold table SAMP_TARGETS_F
Gold table: gold_samp_targets_f (from gold-names.csv) [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F]
Used by a tab: yes

| # | Column | Type | Empty allowed | Gold column | Evidence |
|---|---|---|---|---|---|
| 1 | BILL_MTH_KEY | number, precision 15, decimal places: missing | yes, as recorded | bill_mth_key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.BILL_MTH_KEY] |

Key: missing. The export records no key for this table (open question Q3).
Links: BILL_MTH_KEY to SAMP_TIME_MTH_D (MTH_KEY); see Relationships.
Read by: the view of Fact Target (T03).
````

- One row per column of the printout, in its order, with its marker; the gold column from `gold-names.csv`, or `gold name: missing`. No item identifier: the views are the items.
- Key: the printout's key with its marker, or "missing" and an open question. Links and Read by only point; they carry no marker.
- A table that is a query (its definition is an SQL text): quote the SQL exactly in a fenced block with its marker; the view that reads it carries that logic as a proposal, or it goes to Data Engineering (the team's rules).
- An alias of another table: say which table it stands for (a decision, `obiee-features.md`, "Alias").
- A database table no business table reads: say so; it gets no view.
- Notes line: `- Gold table SAMP_TARGETS_F: gold_samp_targets_f; key: missing; read by Fact Target`.

The gold names come from `artifacts/subject-areas/<area-folder>/gold-names.csv` (`obiee_table`, `obiee_column`, `used_by_tab`, `gold_table`, `gold_column`; the row of a table has an empty `obiee_column`). Every gold name that is missing, from that file or because the file is not there, is listed in one open question, "Gold names to fill in", in the file's own form, so that Data Engineering fills them in one go. Logic that the rules call heavy is not put in a view: it goes to `7900-for-data-engineering.md`.

Write the database tables before the business tables (the writing order does): their notes lines give the views the gold names and keys.

### logical_table: the view (in `artifacts/shared-views/vw_<name>/`), its pointer `### T<nn>. vw_<name>` (part `1<nnn>`), then `#### Model table <name>` and its measures (part `3<nnn>`)

**The view is written first, not here.** Every reporting view is written, reviewed and proven by its data before any subject area is designed ("Write the views of a subject area", AD-38), one folder per business table in `artifacts/shared-views/` (`vw_<name>/`), by `write-a-view.md` (beside this file). Your design only points to it.

1. **Find it.** In `artifacts/shared-views/shared-views.csv`, the row whose `subject` is the business table's marker; its `view_file` names the view (`vw_<name>`). Read `artifacts/shared-views/vw_<name>/vw_<name>.md` and its questions, `artifacts/shared-views/vw_<name>/open-questions.md`.
2. **No view, or a view not reviewed: stop the design.** Record nothing for this unit and tell the user that the views must be written first ("Write the views of a subject area"), naming the business table. A design is not built on a missing or draft view.
3. **Check it against your printout:** its columns (`C01`, `C02` …), source, joins and filter. A difference is an open question of **your** design ("The view vw_<name> differs from this subject area's printout: …"); nothing in the view's files changes. A question the view asks is not asked again: point to it ("asked in [view:vw_<name>], Q<n>").

**The pointer, in your design** (part `1<nnn>-<unit-id>.md`): the view's item, with no columns of its own. `T<nn>.C<nn>` in your design means that column of the view (`T03.C04` is `C04` of vw_fact_target).

````
### T03. vw_fact_target
Used by a tab: yes
View: [view:vw_fact_target]
````

The rows the view cites count as covered for your design: `check-doc` reads the view files your design names. It reports `unknown_view` (no such file), `unknown_view_column` (a column number the view does not have) and `view_not_shared` (a `vw_` item without its `View:` line).

**The model table.**


1. `#### Model table <name>`, then the line `Reads: T<nn>` (its own view, written just above; `Reads: none until Q<n> is answered` only when the view itself waits for an answer), the line `Date table: no`, or on the one model table that holds the calendar (`power-bi-practices.md` rule 3) `Date table: yes, key T<nn>.C<nn>`, naming the date column it is marked on (a proposal by its place; `Date table: yes, key none until Q<n> is answered` while a question settles it), then `Proposal (not from OBIEE; to be signed): a table of the semantic model named "<name>", read from its view <T<nn> vw_...>.` and the business table's marker. `As-is: section "<name>".` The build tool reads `Reads:` and `Date table:` (its key too) as they stand.
2. Keys: the printout's keys with markers, or its words that none is recorded.
3. Sources: `| # | Source | Active; priority group | Level of detail | Reads | Evidence |`, the level of detail quoted, one row per source; its content filter quoted under the table; each join inside a source as printed. The view above says which source it reads and where the others go.
4. Every column of the view, a field or not, used by a tab or not (the new tables carry every column), one row each: `| # | Field | Shown to report authors as | From new column | Name in the model | Hidden | Sort by | Display folder | Summarise | Evidence |`. `Field` is the logical column's name (`-` for a column OBIEE has no field for, such as a key the view carries for a relationship). `Shown to report authors as` is OBIEE's presentation name with its marker, or "not shown". `From new column` is the identifier of the column of this table's view that carries it, written in full: the T identifier of the view's pointer and the view's column, `T03.C04` (not `C04` alone). The next five cells are proposals by their place, read by the build tool as they stand (`power-bi-practices.md`, rules 7, 12, 14, 15 and 17): `Name in the model`, the column's name in the model (OBIEE's presentation name, or the view's name for a key or where the team's rules say so); `Hidden`, `yes`, `no`, or `open: Q<n>` while a question decides it; `Sort by`, the T column the field sorts by (month name by month number), or `-`; `Display folder`, or `-`; `Summarise`, `none`, `sum`, `average`, `minimum`, `maximum`, `count` or `distinct count`, or `-`. A cell that says `-` leaves Power BI's default: the build writes nothing for it. Evidence: the logical column's marker, the marker of each presentation column that shows it, and the mapping's marker.

````
| # | Field | Shown to report authors as | From new column | Name in the model | Hidden | Sort by | Display folder | Summarise | Evidence |
|---|---|---|---|---|---|---|---|---|---|
| 1 | - | not shown | T03.C01 (bill_mth_key) | bill_mth_key | yes | - | - | none | the many side of R01 |
| 2 | - | not shown | T03.C04 (revenue) | revenue_value | yes | - | - | none | the column M01 sums |
| 3 | Month Name | "Month Name" in "Time" [kb:...] | T05.C03 (month_name) | Month Name | no | T05.C04 | Time | - | [kb:...] |
````
5. One `#### M<nn>. <name>` per measure, and per column whose formula is calculated from other columns:

````
#### M01. Revenue
Used by a tab: yes
Replaces: the measure "Revenue" of the business table "Fact Target" [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Revenue]; shown to report authors as "Revenue" in "Fact Target" [kb:sampleapp::pres::Sample Sales.Fact Target.Revenue].
OBIEE formula, exactly as extracted [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Revenue#aggr0]:
```
SUM("SAMPLESALES"."Fact Target"."Revenue")
```
Aggregation: sum, the default rule.
Read from: T03.C04, mapped from SAMP_TARGETS_F.REVENUE [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#map3].
Writeable in OBIEE: yes, as recorded; a decision (Q4).
As-is: section "Fact Target".
Home table: Fact Target
Format: #,0.00
Display folder: Fact Target
Description: The revenue of the targets; replaces OBIEE's Revenue of Fact Target.
Proposal (not from OBIEE; to be signed):

    Revenue = the sum of T03.C04.

DAX (proposal, to be signed):

    Revenue = SUM ( 'Fact Target'[revenue] )
````

The formula is the printout's, character for character, in a fenced block. `Home table:` names the model table the measure lives in (its business table; for a measure from a report calculation, the model table of the fact it reads). `Format:` (the format string alone, no full stop after it), `Display folder:` and `Description:` are proposals (`power-bi-practices.md`, rules 8 and 12), each on its own line; a format the export holds is quoted with its marker on the line after. The build tool reads these four lines as they stand. One `Read from` line per source that maps it. A formula that uses a feature of `obiee-features.md` gets `Proposal: none until Q<n> is answered.` and `DAX: none until Q<n> is answered.` A measure is defined once: before you add one, look in the notes for an `M` with the same formula and name it instead.

### reports: measures from report calculations

For each REQUIRED report column that is a calculation: `#### M<nn>. <the caption the report shows, or the report's name and column>`, `Replaces: the column <n> of the report "<name>"` with its marker, the formula quoted exactly in a fenced block, its `Used by a tab:` line (yes when the report is placed on a tab), and the proposal with its DAX (or `Proposal: none until Q<n> is answered.` and `DAX: none until Q<n> is answered.`). The rest of a report (its filters and prompts) belongs to the design of its tab.

### joins: `### Relationships`

`| Item | From | To | Cardinality | Direction | Replaces |`, one row per REQUIRED physical join that pairs columns, used by a tab or not: From is the many side and To the one side, each as `T03.C01 (SAMP_TARGETS_F.BILL_MTH_KEY)`, Cardinality as printed, or, where the export prints none, `missing in the export; many to one (proposal, to be signed)` (the proposal in the row itself, so that the build reads it; "missing" alone only when no cardinality can be proposed, with a question), Direction "single, from the one side to the many side" or "missing", Replaces the join's marker. Under the table: `Proposal (not from OBIEE; to be signed): each relationship above, with its cardinality and direction.` A join with a condition (`1=1`), or one that is not a plain one-to-many, gets no R item: quote its condition, cite it in a sentence, and ask (`obiee-features.md`). Then the business-model joins: `| # | Business-model join | Sides as printed | Join type | Carried by | Evidence |`, Carried by naming the R items between the new tables of the two business tables (from the notes), or "none: Q<n>".

### hierarchies: `### Hierarchies`

One `#### H<nn>. <drill path>` per REQUIRED drill path: its `Used by a tab:` line, its kind as printed, its marker, then `| # | Level | Key field | From new column | Evidence |` in drill order from the top, each level with its marker, and `Proposal (not from OBIEE; to be signed): a hierarchy of these levels in the model table <name>.` A parent-child drill path, or a level whose key column is not recorded, is a decision.

### security: `### Security`

One `#### S<nn>. <name>` per REQUIRED row filter or object permission: its `Used by a tab:` line; `Role:` the roles as printed; `Filters:` the condition quoted exactly, or what the permission restricts; `Replaces:` the marker; `As-is: section "Security".`; then the proposal with its `DAX row filter (proposal, to be signed):` on the dimension table (`power-bi-practices.md`, rules 19 and 20), or `Proposal: none until Q<n> is answered.` and `DAX: none until Q<n> is answered.` until the decision of `obiee-features.md` ("Row filter", "Permissions") is taken. An object permission (who may see a table or column) gets `DAX row filter: none; the permission is carried as Q<n> decides`, with the options of `obiee-features.md`, "Permissions on fields or tables".

### variables: `### Values set per user or for the whole system`

Each REQUIRED variable with its default and the query that sets it, quoted, and which M or S items use it (by identifier). A variable that a measure or a rule depends on is a decision. A name used and not defined in the repository is stated without a marker.

### gaps: `## What this design could not see`

Errors, each one; the printout's totals, copied; what was not read, named as printed. Never explain what an unread attribute might hold.

## Not used by any tab today (`9700-not-used.md`)

From `python tools/kb.py used --area "<area>"`: `## Not used by any tab today`, an empty line, `Designed above all the same, and marked "Used by a tab: no": users may build their own reports on them.`, then one line with the counts (presentation tables no tab uses, presentation columns no tab uses out of how many, reports that no dashboard page places); then each presentation table no tab uses with its number of columns, and the columns no tab uses grouped by table, by name only. No markers: the items above cite them. Where `used` says its list was cut, say so and give the whole count. Add the figures `used` gives for what could not be counted in (columns named only inside a formula, a filter or a prompt), so a reader knows a left-out column may still be used that way.

## Questions

The form of `../obiee-as-is/references/questions.md`, "The form", with one more line when the question is a decision:

```
### Q4. Target revenue can be typed in by users in OBIEE. Should that stay possible, and where would typed values be stored?
Raised in: table-02-fact-target
Why it matters: the measure "Revenue" of "Fact Target" is recorded as writeable. A measure of the semantic model cannot be typed into.
Options: (a) read-only, loaded into T03 by a process to be named; (b) a separate entry form writes to T03; (c) writing back is no longer needed. Like for like would be (b).
Assumed meanwhile: nothing. M01 is read from T03; no write-back is designed.
How to get the answer: find out whether any report placed on a tab is used to enter targets, and bring back which option applies and, for (a), the process that loads SAMP_TARGETS_F.
Answer:
```

The lines start exactly with `Raised in:`, `Why it matters:`, `Options:` (decisions only), `Assumed meanwhile:`, `How to get the answer:`, `Answer:`; `Answer:` is the last line and stays empty. "Assumed meanwhile" never takes the decision. "How to get the answer" says what to look at, run or decide, where, and what to bring back; no menu paths, no backticks, no "ask the developer".

## The opening (`0000-summary.md`)

```
Status: draft, not reviewed

# <Subject area> — shared design: new tables and the semantic model

**What this is.** A design of the reporting views (one per business table, shared across subject areas) and of one semantic model for the subject area "<name>", covering the whole subject area; each item says whether a migrated tab uses it. Every report on the subject area uses these items. Everything marked "Proposal" is a suggestion to be signed; nothing here has been agreed.

**How to read it.** A statement that ends with a marker in square brackets is a fact from the OBIEE export; the marker names its row. Text shown as code is copied from OBIEE exactly. "Missing" means the export does not hold it. Each item has an identifier (T01, T01.C03, R01, M01, H01, S01) that a tab's design cites and that never changes once reviewed. Names and types follow `custom_instructions/to-be-design.md` (last changed <date>) where its rules are set: <the rules applied, in a few words, or "none set yet">; elsewhere names are OBIEE's and types platform-neutral.

| | |
|---|---|
| Subject area | <exact name> |
| As-is document | as-is.md, <its status line, as read in step 1> |
| Tabs that use it | <the figure tabs of used> |
| Storage mode | <from the team's rules, or "missing (open question Q<n>)"> |
| Gold names | <filled in> of <all> in gold-names.csv; <missing> missing (open question Q<n>), or "the file is not there yet" |
| Knowledge Base extracted | <extracted_at> |

## The design in one page
```

Under it, from the notes only: the items in numbers by kind; a table of the views (`| # | View | Columns | Gold tables it joins | Data confirmed |`, the T identifier in the second cell; `Data confirmed` is the view file's line, or `not yet`); the model tables and their measures by identifier; the decisions open, with the three that matter most; what is missing most often; how many items a tab uses and how many not; the proposals for Data Engineering; the number of open questions. Each fact keeps the marker its note carries.
