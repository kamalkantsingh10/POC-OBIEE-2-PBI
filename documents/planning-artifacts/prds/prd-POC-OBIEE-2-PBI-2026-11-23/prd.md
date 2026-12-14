---
title: PRD — OBIEE to Power BI Migration Assistant (reboot), phase 1
status: draft
created: 2026-11-23
updated: 2026-12-11
---

# PRD — OBIEE to Power BI Migration Assistant (reboot), phase 1

## 0. Purpose of this document

This PRD says what phase 1 must do. It is for Kamal, who owns and builds it, and for whoever reads the architecture next. It builds on the product brief at `../../briefs/brief-POC-OBIEE-2-PBI-2026-11-22/brief.md`.

It was rewritten on 2026-12-11 and states only the current design. The version of 2026-11-23 is in `documents/archive/2026-11-23/`; section 10 says what was built from it and what replaces each part.

The stages are set out in `../../migration-plan.md`. Requirements are numbered FR-1 to FR-34 and keep their numbers from the earlier version, so they do not appear in number order. Lines marked `[ASSUMPTION]` are inferences and are listed again in section 9.

## 1. Vision

A whole OBIEE estate, in the order of 55 subject areas, 51 dashboards and 400 tabs, is moved to Power BI, most of it like for like. At the end of phase 1 the Operator has, for each subject area, a description of today's model and a design of the shared model that replaces it; and for each tab, a short design that ties its fields to that shared model. Every statement in these can be traced back to what OBIEE holds today.

Three parts do the work:

- **A jar** reads the OBIEE export into a Knowledge Base, with no AI involved. That is all it does with it.
- **Tools**, in Python and SQL, load the Knowledge Base into one database, fetch rows from it, cut it into pieces a Skill can work on, and check what a Skill wrote. They decide nothing.
- **Skills**, running in GitHub Copilot or Claude, do the reasoning and write the documents.

The rule between them: code fetches and checks; the AI reasons. No program works out an answer.

As soon as the Knowledge Base exists, the Operator can also ask any question about the estate and get a research report with its evidence.

Phase 1 is finished when one subject area and two of its tabs have been taken through the whole chain.

## 2. User

One user: **the Operator**, today Kamal. The Operator knows OBIEE and Power BI, runs the jar, starts the Skills from the menus of the BMad agents (analyst, architect, product manager, developer), answers their questions, and confirms what they propose.

**UJ-1. The Operator migrates the estate, like for like.**

1. The Operator runs the jar on the OBIEE export. It writes the Knowledge Base and two lists: errors, and content it did not read. The tools load the Knowledge Base into its database.
2. The Operator asks for the stocktake. It shows which Tabs use which subject areas, how many Tabs depend on each, and what no dashboard uses. It proposes an order.
3. The Operator picks a subject area. The as-is Skill describes it, once, with open questions where OBIEE gives no answer. The Operator answers them in the chat.
4. The to-be Skill writes the subject area's Shared design: the new tables and views and one Power BI semantic model, sized to what the Tabs on it use today. The test-plan Skill writes how that model will be tested. On request, dummy data is created for the new tables, so that the model can be tried before real data exists.
5. For each Tab on that subject area, the tools write the Match table from the reports the Tab shows today. The Operator confirms it.
6. The to-be Skill writes the Tab's design: its fields, each tied to an item of the Shared design. A Tab that needs something the Shared design lacks adds it there. The test-plan Skill writes how the Tab will be tested.
7. The review Skill goes through each document before it is handed to anyone.
8. The subject area and the Tabs it frees are one wave of the migration, written up as one MEPIC. The product manager agent writes the MEPIC with its stories, for the people who build and test.
9. The Operator moves to the next MEPIC. The status table shows where everything stands.

The first subject area and one or two of its Tabs are taken to the end before the second is started.

**Edge case:** a Tab draws on several subject areas. It is designed when the last of them has its Shared design.

**UJ-2. A Tab that is to change comes with an FSD.**

1. The Operator runs the jar on the FSD. It writes the FSD as plain text.
2. The trace Skill writes the Match table: each item the FSD asks for, the OBIEE column it proposes, and a confidence score.
3. The match check reports which Matches fail and why. The Operator corrects and confirms.
4. From there the Tab continues at UJ-1 step 6.

**Edge case:** an FSD item has no plausible OBIEE column. The trace Skill lists it as unmatched; it does not pick the nearest name.

**UJ-3. The Operator asks a question about the estate.**

1. The Operator starts the agent and asks in plain words, for example "which dashboards are affected if the table SAMP_REVENUE_F changes?".
2. The ask Skill reads the Knowledge Base's Schema: the tables, what each column means, which column points at which table, and the Watch-outs.
3. It gathers data with SQL queries. Where the client allows it, helpers fetch in parallel.
4. It analyses what it has, and fetches more when the analysis shows a gap.
5. Before it reports, it confirms the answer a second time by another route, goes through the Watch-outs, and has the citations checked.
6. It writes the Research report and gives the answer in the chat.

**Edge case:** the Knowledge Base cannot answer (no catalog was exported, or report columns could not be linked). The report says so, with the counts that show it; it does not answer from general knowledge of OBIEE.

## 3. Glossary

- **Estate** — one OBIEE export: a repository, a Web Catalog, or both, under one name the Operator chooses. One project holds one Estate.
- **Knowledge Base** — what the jar extracts from an Estate: a folder of CSV files, and the one SQLite database loaded from them, which is what everything after extraction reads.
- **Row identifier** — the stable name of one Knowledge Base row, prefixed with the Estate name.
- **Schema** — the tables inside the Knowledge Base that describe it: each table, each column, what a column points at, and the Watch-outs.
- **Watch-out** — a known trap in reading the Knowledge Base, written in the Schema where a reader will meet it (for example: a table can be reached through its aliases).
- **Tools** — the Python programs that work on the database: load it, run a query, give a Slice as Units, and run the checks.
- **Query tool** — the one of them a Skill uses to fetch rows. It runs a read-only SQL query and prints the rows with their citations.
- **Predefined query** — a SQL query kept in a file of the project, with a name and a stated purpose, tested, and run unchanged by the tools.
- **Slice** — the part of the Knowledge Base that belongs to one subject area, kept as a small database of its own, built from the full one by Predefined queries.
- **Unit** — one small piece of a Slice that a Skill works on at a time (one logical table, one hierarchy, one report).
- **Tab** — a single tab in a dashboard; the unit of work for what is particular to one report.
- **MEPIC** — a migration epic: one wave of the migration, which is one subject area and the Tabs that can be done once it is, written as an epic with stories. Called MEPIC to keep it apart from the epics that build this assistant.
- **Test plan** — a document written with a design that says how the built thing will be proven: one for a subject area's semantic model and tables, one for a Tab.
- **Dummy data** — made-up rows for the new tables of a Shared design, generated from a written specification. It holds nothing from OBIEE's database.
- **Stocktake** — the map of the Estate drawn from the Knowledge Base: Tabs, the subject areas each uses, and what is used by nothing.
- **As-is document** — the description of today's semantic model for one subject area. Written once.
- **Shared design** — for one subject area: the new tables and views and the Power BI semantic model that every Tab on that subject area uses. Written once and added to as Tabs need more.
- **Tab's design** — for one Tab: its fields, each tied to an item of a Shared design.
- **Match** — a link between one field of a Tab (or one FSD item) and one OBIEE presentation column, with a confidence score and a status (proposed, confirmed, rejected, unmatched).
- **Match table** — the CSV file holding all Matches for one Tab.
- **FSD** — a functional specification document, a `.docx`, describing a Tab that is to change.
- **Research report** — the document that answers one question about the Estate, with the evidence, the queries that were run, and what could not be established.
- **Skill** — a markdown instruction file that GitHub Copilot or Claude follows.

## 4. Features

### 4.1 Extract

The jar reads an Estate and writes the Knowledge Base as CSV files. Realizes UJ-1 step 1. Built.

**FR-1: Read the repository.** The jar reads a repository exported as MDS XML and writes tables, columns, formulas, joins, hierarchies, variables and security rules.
- Physical, logical and presentation layers each have their own tables.
- An Estate with no Web Catalog still extracts.

**FR-2: Read the Web Catalog.** The jar reads a Web Catalog folder and writes dashboards, dashboard pages and what is placed on them, reports (OBIEE calls them analyses), report columns, views, filters, prompts and saved filters.
- An Estate with no repository still extracts.
- A file that is not a catalog object is listed as such, not as an error.

**FR-3: Keep formulas exactly.** Every formula and expression is written character for character as the source holds it.
- A test compares extracted text with source text for at least one formula with leading spaces and one starting with `-` or `=`.

**FR-4: Record lineage.** For each presentation column, the Knowledge Base holds the chain to its logical column, logical table source, and physical table and column.
- A presentation column that reaches no physical column still has a row, with the reason.

**FR-5: Link report columns to the repository.** For each report column, the Knowledge Base records the presentation column it uses, or why none was found.
- The link is made only inside one Estate. The jar never pairs a repository and a catalog by itself.

**FR-6: List what was not read.** Each run writes an errors list and a list of content present in the source that no table carries.
- The jar exits with a non-zero code when the errors list is not empty.
- Nothing is dropped silently: an unknown object type appears in the second list with a count.

**FR-7: Stable row identifiers.** Every row has a Row identifier that is the same on every run of the same Estate.
- Two runs on the same input produce identical files.
- A Row identifier that would name two rows is reported as an error.

**FR-21: The Knowledge Base describes itself.** The Knowledge Base contains its Schema: every table with what it holds, and every column with its meaning and the table and column it refers to.
- Every table and every column written appears in the Schema with a description.
- Every reference the Schema declares resolves on the test fixtures.
- The Schema is produced by the jar from the same definitions it writes the tables from.
- A column whose cells hold a list of Row identifiers is marked as such, with the table the identifiers belong to.
- The Schema holds the Watch-outs: those of one column, those of one table, and those that apply across tables.
- The Schema is the one place Watch-outs are kept. When a run goes wrong because of a trap, the trap is added to the Schema, not to a Skill.

### 4.2 One database, queried with SQL

Realizes UJ-1 step 1 and UJ-3.

**FR-26: The Knowledge Base is one SQLite database.** After the jar has extracted an Estate, the tools load its CSV files into one SQLite file. Every query and check reads that database, or a subject area's database made from it.
- The database holds every table of the Knowledge Base, the Schema tables, and one extra table for each column that holds a list, with one identifier to a row.
- The jar's CSV files are what it is loaded from and are read by nothing else. Nothing writes from the database back to them.
- The database is never out of date silently: a tool that finds the CSV files changed since the database was loaded loads it again before it does anything, and says so.
- The Operator can load it from the agent's menu, and open it with any SQLite program.
- A readable copy of the Schema is written for people. The tools and Skills read the Schema from the database.

**FR-22: Query the Knowledge Base.** One Query tool runs a read-only SQL query against the database and prints the result.
- It accepts a single `SELECT` and refuses anything else. It never changes the database.
- It knows no table and no column by name. The Schema tables are loaded like any other, so a Skill learns the tables, columns, links and Watch-outs by querying.
- A column marked in the Schema as holding a list can be joined on, through its extra table.
- It prints the number of rows the query gave, the rows up to a limit, and every Row identifier as a citation ready to paste.
- A wrong query ends with the database's message and a pointer to the Schema, not with a stack trace.

### 4.3 Slice

**FR-8: Cut a Slice.** Given a subject area, the tools give the Knowledge Base rows that belong to it. Realizes UJ-1 steps 3 and 4.
- A Slice is defined by Predefined queries: they give the Row identifier of every row that belongs to the subject area.
- It contains every row reachable through lineage from the subject area's columns, including joins, variables, hierarchies and security rules that apply, and the reports built on the subject area.
- It lists the errors and unread content that fall inside it.
- It is kept as a database of its own: the same tables as the full database with only that subject area's rows, and the Schema. It is built from the full database only, never edited, and built again by itself when the full database has changed.
- A Skill that works on a subject area queries that subject area's database, so every row it can find belongs in its document.
- The Slice is offered as Units: a list of them in a fixed order, and for each Unit its content, already joined, from Predefined queries. A Unit's content is at most 400 lines a part.
- A Tab has no database of its own. What a Tab needs is small and is given by Predefined queries on the full database, starting from the reports placed on the Tab or from its confirmed Matches.
- On the sample Estates the Predefined queries give exactly the rows the earlier Java slicer gave, row for row.

### 4.4 Take stock and keep track

Realizes UJ-1 steps 2 and 8.

**FR-27: Take stock of the Estate.** From the Knowledge Base, the tools write the Stocktake: every dashboard and Tab with the reports placed on it and the subject areas they use; for each subject area, how many Tabs and reports depend on it; subject areas, presentation tables and columns that no report uses; reports that no dashboard places; and Tabs that draw on more than one subject area.
- It is made of Predefined queries and can be run again at any time.
- It states how many report columns could be linked to the repository and how many could not, because everything in it rests on that link.
- It proposes an order of subject areas: most Tabs first, and so that Tabs spanning several subject areas are freed early.

**FR-32: Each wave of the migration is a MEPIC.** The work is planned and delivered in waves, and each wave is one MEPIC (migration epic) with stories. The product manager agent writes it, from the Stocktake, the designs and the Test plans, using BMad's own skill for epics and stories.
- A MEPIC is one subject area and the Tabs that need only subject areas already done.
- Its stories cover, in order: describe the subject area; design the shared model; write its Test plan; build the tables and views; build the semantic model; test the model; and for each Tab: trace and confirm, design, write its Test plan, build the report, test, sign off.
- Each story names the document it works from and the check that says it is done.
- MEPIC 1 is the pilot: one subject area and one or two Tabs.
- MEPICs are kept with what they build (amended, Story 8.14): `artifacts/subject-areas/<area>/mepic.md` or `artifacts/dashboards/<dashboard>/mepic.md`, their story files in `mepic/` beside it; there is no index.
- *Amended by the owner on 12 December 2026 (Story 8.14), overriding the lines above where they differ:* a MEPIC is development only, split into stories so a big build is done in chunks: one per subject area (building its semantic layer) and one per dashboard (building its screens). The views, documents, deploying and sign-off are not MEPICs or stories. The MEPIC is written by `obiee-mepic`, this project's copy of BMad's create-epics-and-stories, from the reviewed design and test plan; its stories are decided with the user, not fixed in advance. Each MEPIC is a file in the folder of what it builds (`artifacts/subject-areas/<area>/mepic.md`, `artifacts/dashboards/<dashboard>/mepic.md`), its story files in `mepic/` beside it; `status` finds it there, with no index. The developer agent (Baahubali) does each story ("Do a MEPIC story"), writing the story's own file when it starts, as BMad's developer does; only a person marks a story done.

**FR-30: Show where everything stands.** One status table lists every subject area (described, designed, built, checked) and every Tab (traced, confirmed, designed, built, signed off), worked out from the files that exist and their status lines.
- Nobody edits it by hand.

### 4.5 Describe today's model

**FR-13: Write the As-is document.** The as-is Skill reads the Slice for a subject area, one Unit at a time, and writes the As-is document for it. Realizes UJ-1 step 3.
- It covers measures and how each is summarised, dimensions and hierarchies, how tables join, where the data comes from, and what differs per user.
- Every factual statement cites a Row identifier.
- It is complete: every presentation table and column, measure, logical table and source, join, hierarchy, variable and security rule in the Slice is covered, or listed as not described with the reason. This holds whether or not a dashboard uses the item.
- Wherever the Slice does not answer something, or the AI is unsure, the document has a numbered open question that says how to get the answer.
- The Operator answers open questions in the chat. The Skill records each answer in the document itself, in an "Answered questions" section, with the question, the answer as given and the date. Recorded answers are applied on every later run, survive regeneration, and are never changed or removed by a Skill. A statement that rests on an answer says so.
- Wherever the Slice shows something that looks wrong or that someone should look at before the migration (two names that differ by one letter, a variable that is used and not defined, a join between columns of different types, a measure defined twice in different ways), the document has a numbered finding. A finding says what the export shows on each side, with the citations, why it may matter, and how to check it. It says "possible": the Skill does not decide that something is a fault. The Operator closes a finding in the chat with what was decided (it is a fault and will be corrected, it is intended, it does not matter for the migration); the Skill records that in the document, in a "Closed findings" section, with the date. A closed finding keeps its number, survives regeneration, is never changed or removed by a Skill, and is not raised again.

### 4.6 Trace a Tab

**FR-28: The existing report is the specification.** For a Tab that is migrated as it is, the tools write the Match table from the reports placed on the Tab: each report column, the presentation column it uses, and the report's own formula where it has one. Realizes UJ-1 step 5.
- No FSD is needed.
- A report column that could not be linked to the repository is a row with status unmatched and the reason; it is not guessed.

**FR-9: Turn the FSD into text.** For a Tab that is to change, the jar reads its `.docx` FSD and writes its text, keeping headings, lists and tables. Realizes UJ-2 step 1. Built.
- Tables come out with rows and cells intact.
- An old-style `.doc` is refused with a message saying to save it as `.docx`.

**FR-10: Propose Matches from an FSD.** The trace Skill reads the FSD text and the Knowledge Base and writes the Match table. Realizes UJ-2 step 2.
- Every FSD item that needs data has a row: matched, or unmatched.
- Each Match carries a confidence score and one line saying what the score rests on (exact name, similar name, same formula in an existing report, and so on).
- Each Match cites the Row identifier it points to.

**FR-11: Check Matches automatically.** A check reads the Match table and reports failures. Realizes UJ-1 step 5 and UJ-2 step 3.
- It fails a Match whose Row identifier does not exist.
- It fails a Match whose lineage does not reach a database table.
- It fails the table if a field of the Tab, or an FSD item, has no row.
- For a Tab with an FSD, it flags Matches that disagree with the columns of the existing report.
- It does not compare data values.

**FR-12: The Operator confirms Matches.** The Operator sets each Match to confirmed or rejected.
- Later steps use confirmed Matches only.
- A low score never blocks and a high score never confirms; only the Operator does.

### 4.7 Design and test plan

**FR-29: Shared things once per subject area, particular things per Tab.** The As-is document, the new tables and views, and the semantic model belong to the subject area. The FSD, the Matches, the decisions, the Tab's fields and the report belong to the Tab.
- A Tab's design never repeats or redefines what a Shared design holds.
- An addition a Tab makes to a Shared design is recorded there with the Tab that asked for it.

**FR-14: Design the new tables and views.** The to-be Skill lists each new table and view a subject area's Tabs need, with columns and types, and the old column each new column comes from. Part of the Shared design. Realizes UJ-1 step 4.
- It covers the whole subject area, each item marked as used by a migrated Tab or not, because users will build their own reports on the new model (decided 2026-12-12; until then it covered only what the Tabs use).
- Each new table is a reporting view over one table of the gold layer, named by the team's rules; each view and column names the OBIEE table or column it replaces and the gold one it reads (FR-35).
- The old-to-new column list is a proposal until a person signs it.
- What the Knowledge Base cannot supply (keys, decimal places, whether a column may be empty) is marked as missing, not guessed.

`[ASSUMPTION]` The design is platform-neutral until the target platform is chosen (open question 2). Partly answered 2026-12-11: Azure, medallion, gold filled by PySpark (not Databricks). The team's rules for the design (platform, naming, types, views) are kept in `custom_instructions/to-be-design.md`; the design follows what is set there and stays neutral where nothing is.

**FR-15: Design the Power BI semantic model.** The to-be Skill lists the tables, relationships, measures, hierarchies and security rules a subject area's Tabs need, each tied to the As-is document. One semantic model per subject area, shared by every report on it. Part of the Shared design.
- Each measure shows the OBIEE formula it replaces, exactly as extracted.
- A measure is defined once. A second Tab that needs it uses it; a Tab that needs a new one adds it to the Shared design and nowhere else.
- An OBIEE feature with no direct Power BI equivalent is flagged for a decision, not silently translated.
- Each measure has its DAX expression, and each security rule its DAX row filter, as proposals to be signed; the model states its storage mode (FR-37).

**FR-16: List the Tab's fields.** The Tab's design lists each field on the Tab, the item of a Shared design that supplies it, and the confirmed Match behind it. Realizes UJ-1 step 6.
- Every field appears. One without a confirmed Match, or whose item is not yet in a Shared design, is listed as unresolved.
- The Tab's design defines no table and no measure of its own.

**FR-31: Write a test plan with each design.** A test-plan Skill writes, as a document of its own, how a design will be tested once it is built: one Test plan per subject area for its tables and semantic model, and one per Tab for the report. Realizes UJ-1 steps 4 and 6.
- The subject area's Test plan has at least one test for every measure, relationship, hierarchy and security rule of the Shared design, and for every new table: what is compared with what (the OBIEE figure and the new one), at which level of detail, with which filters, and what counts as equal.
- It covers the data as well as the model: row counts, keys, empty values, and each old column against its new one.
- The Tab's Test plan has at least one test for every field of the Tab's design, and for its filters, prompts and drill paths: the existing report and the new one, opened with the same choices, must show the same figures. It does not repeat the tests of the model; it refers to them.
- Each test says what is needed to run it (database access old and new, Power BI Desktop, a user of a given role) and how its result is recorded.
- Every test cites the item of the design it tests, and through it the Knowledge Base rows.
- A test whose expected result cannot be stated from what OBIEE holds is an open question, not a guess.
- Writing the plan is in phase 1. Running it is not.

**FR-34: Create dummy data for a subject area's new model.** On request, made-up data is created for the new tables of a Shared design, so that the semantic model can be built and tried before real data has been loaded. Realizes UJ-1 step 4.
- A Skill writes a specification from the Shared design and the As-is document: for each new table its number of rows, and for each column its type, whether it is a key or points at another table, and the rule its values follow. The specification cites what it rests on.
- A tool generates the data from the specification, one CSV file per table. The Skill decides what the data should look like; the tool only produces it.
- The data is consistent: keys are unique, every reference resolves, hierarchies roll up, no table is empty, and a security rule has rows on both sides of it.
- The same specification always gives the same files.
- It is plainly labelled as dummy data, and contains nothing real: the Knowledge Base holds no data values, and names are invented.
- It proves that the model holds together, not that its numbers match OBIEE. The Test plan says which tests can be tried on it.

### 4.7a Build the semantic layer

Added 2026-12-12 (Epic 8). The semantic layer of a subject area is built, deployed, compared with legacy OBIEE and signed off **before** any dashboard is designed: dashboards come next (Epic 9), on the signed-off model. Users may build their own reports on the model once it is signed off. Look and feel belongs to the dashboards, not to this section.

**FR-35: Reporting views over gold, with gold names.** The gold layer is assumed always available: like-for-like tables and columns of the database tables OBIEE reads, under gold names. The semantic model reads only reporting views over gold, one per OBIEE database table, owned by the reporting team and named by the rules of `custom_instructions/to-be-design.md`. Realizes UJ-1 step 4.
- "Prepare the subject areas" writes, for each subject area, `gold-names.csv`: every database table and column of the subject area, with whether a Tab uses it; Data Engineering fills in the gold table and column. A rerun keeps what was filled in; a gold name given in one subject area is reused in the others.
- A gold name that is not filled in is "missing" in the design, and all of them are one open question.

**FR-36: Heavy logic is proposed to Data Engineering.** Logic that the team's rules call heavy is not built in a view or in DAX: the design proposes it to Data Engineering, with what OBIEE does, the rule that makes it heavy and what reporting would then read from gold. The architects (people) settle each proposal.

**FR-37: DAX in the shared design.** Every measure of the Shared design has its DAX expression beside the OBIEE formula it replaces, every security rule its DAX row filter, and the design states the model's storage mode; all are proposals to be signed. The design follows the Power BI modelling practices of the project's reference and the team's own rules.

**FR-38: Generate the view scripts.** From a reviewed Shared design and `gold-names.csv`, a tool writes one view script per reporting view, in the SQL of the platform that holds gold (set in `custom_instructions/`; a marked placeholder until it is). The same design always gives the same scripts.

**FR-39: Generate the semantic model project.** From a reviewed Shared design, a tool writes the semantic model as a Power BI project (PBIP, with the model in TMDL text files): tables reading the views, columns with types, relationships, DAX measures, hierarchies, security roles with their filters, names, display folders and formats. Every item of the design has its object and every object cites its item. The tool checks the model against the modelling practices and reports every break. The project opens in Power BI Desktop and can be published, or deployed through a workspace's Git integration.

**FR-40: Compare the model with legacy.** From the subject area's Test plan, a tool writes the comparison kit: for each test, the query to run in OBIEE and the DAX query to run on the deployed model. A `compare` command reads the two exported results and reports every difference; figures count as equal only when exactly equal, and both sides read the same data.

**FR-41: The deployment checklist.** For each subject area, the steps from the generated files to a model in use: run the view scripts, publish the model, connect and refresh it, put the Entra ID groups into its roles, give Build permission to the users who build their own reports, endorse it. Filled in from `custom_instructions/` where the answers are known.

**FR-42: The developer's menu builds the semantic layer.** The BMad developer agent's menu offers building the semantic layer, preparing the comparison with legacy, comparing the results and the deployment checklist, each named as being for the semantic layer. The order of the work is: deploy the semantic layer, compare it with legacy and sign it off, then build the dashboards; the MEPICs and the status table follow that order.

**FR-43: One reporting view per OBIEE logical table, shared by the subject areas.** Gold is exposed to the reporting team through lakehouse shortcuts, and Power BI reads it in Direct Lake. Over it, the design proposes one reporting view per OBIEE logical table (business model table), not per database table: the view combines the tables of the logical table's detail source with the joins OBIEE prints, its columns named after the logical columns, each with the OBIEE table and column it comes from and its gold name. It is the star-schema table the semantic model reads, one to one. A view is written once, in its own file in `artifacts/shared-views/` beside the subject areas, with its own questions and review; every subject area that uses the logical table points to it and never copies it. The presentation layer becomes the model's field names and display folders, not views. A tool lists every view with the subject areas that read it, so that the next subject area chosen (one at a time) can be one that reads the most-shared views not yet written. Whether views stay views under Direct Lake (they fall back to DirectQuery) or are materialised by Data Engineering is a question for the architects; the design is the same.

**FR-44: Compare layer by layer.** The layers map one to one (physical layer to gold, logical table sources to views, business model to semantic model, presentation layer to names and folders), so each is compared on its own, and a difference is found in the layer that causes it. Gold: for each database table a view reads, a tool writes a profile query (one row per column: rows, empty values, distinct values, smallest, largest and, for numbers, sum) on the OBIEE database and the same on its gold table. Views: the test plan of the subject area that wrote a view holds one test for it: logical SQL in OBIEE selecting the business table's columns that are not measures, by their presentation names, so that OBIEE runs its own source, joins and filter, and `SELECT DISTINCT` of the same columns on the view; another subject area that reads the view points to that test. Semantic model: the measure tests, as FR-40 has them. The presentation layer needs no comparison of its own: `check-doc` refuses a design that leaves out a presentation column, and the build writes every field under its shown name. The existing `compare` compares each pair of exports.

**FR-45: Views first, one view at a time.** After Data Engineering has filled in the gold names and before any subject area is designed, every reporting view the subject areas in scope need is written, one per OBIEE business table, each by a helper of its own (two or three at once), in a fresh context, as four files in `artifacts/shared-views/`: the description `vw_<name>.md` (what it replaces; the mapping of each view column to its logical column and gold column; no SQL), the CREATE VIEW `vw_<name>.sql` over gold with comments (what it replaces, each column's logical column and old source, each join's kind, its open questions), its data test `vw_<name>.test.sql` (OBIEE's query on the business table and `SELECT DISTINCT` on the view) and its questions `open-questions/vw_<name>.md`. Names and every other rule of the views follow `custom_instructions/create-logical-layer.md` (2026-12-13; it replaced `naming-conventions.md`). A view whose gold names are missing is not written: it is blocked until they are filled in. Each view is reviewed by another helper. Nobody signs a view's design: the gate is its data; when its test matches, the description says `Data confirmed:`, and a semantic model is built only on confirmed views. A subject area's design then only points to views.

### 4.8 Ask a question

Realizes UJ-3.

**FR-23: Answer a question with a Research report.** The ask Skill takes a question about the Estate and writes a Research report.
- It reads the Schema before it writes any query, and again for each table it has not used yet. It takes no table, column or link from memory.
- It gathers first, then analyses. It fetches through the Query tool, from the full database, and fetches more when the analysis shows a gap.
- It joins two tables only along a link the Schema declares. A join the Schema does not declare is named in the report with the reason for it.
- Every fact in the report cites a Row identifier. A count states what was counted.
- The report holds: the answer; how it was researched; what was found; how far it can be trusted; every query as it was run, so that anyone can run it again; and open points.
- Where the Knowledge Base cannot answer, the report says so and gives the numbers that show it.
- An earlier report is never overwritten.

**FR-24: Confirm twice before reporting.** Before a Research report is given to the Operator, its answer is confirmed.
- **A second derivation.** The answer is worked out again by a route that does not reuse the first one's queries: by a helper that is given only the question and the Schema, or, where the client has no helpers, by the same Skill starting from the other end of the path. The counts of the two must agree; a difference is resolved, or reported as an open point.
- **The Watch-out pass.** The Skill goes through the Watch-outs of every table its queries touched, and the report says how each was dealt with.
- **The citation check** (FR-25) passes.
- The report's status line says which of the three were done and their result.

`[ASSUMPTION]` The second derivation is required when the answer is a list or a count reached over more than one link (an impact question). A question answered from one table may skip it, and the report then says so.

**FR-25: Check the citations of any document.** A check reads a document and the Knowledge Base and reports every citation that names no row.
- It exits with code 3 when a citation names no row, when a citation is not closed, or when the document has no citation at all.
- Text inside a fenced block is not read as citations.
- It does not judge whether a statement is true.

**No program answers a question.** There is no command that works out "where is this used" or "what is this built from" by itself. A fixed walk breaks silently when the Knowledge Base gains a table, and it invites the AI to copy an answer instead of reasoning to one. The only fixed paths through the tables are Predefined queries (the Slice, the Units, the Stocktake, a Tab's reports): each has a stated purpose and a test, and can be read and run by hand.

### 4.9 Skills

**FR-17: Skills run in both clients.** The Skills (as-is, trace, to-be, test-plan, review, ask) work in GitHub Copilot and in Claude.
- Each Skill is plain markdown and needs only the ability to read files, write files and run a local command. Because the context window is small, a Skill hands work to helpers (sub-agents) wherever that makes sense and the client offers them, and gives the same result without them (NFR-7).
- Each Skill states what input files it needs and stops with a clear message if one is missing.
- Whichever agent starts a Skill may run the jar's and the tools' commands for the Operator.
- Every Skill writes open questions and records answers in the way FR-13 describes.
- Each Skill is its own workflow, run on its own.

**FR-33: The Skills are on the BMad agents' menus.** The Operator starts each Skill from the BMad agent whose work it is, and uses BMad's own skills alongside them.

| Agent | This project's Skills on the menu | BMad skills used with them |
| --- | --- | --- |
| Analyst | Take stock of the Estate; describe a subject area; ask a question | Research |
| Architect | Design a subject area (the Shared design); write a Test plan, for a subject area or a Tab; create dummy data for a subject area | Architecture decisions |
| Product manager | Trace a Tab, from its reports or an FSD; design a Tab; show where everything stands | Write a MEPIC with its stories |
| Developer | After phase 1: build the tables, the model and the reports from the stories | Build from a story with tests; code review |

- The menus are added through BMad's own customization files, so a BMad update does not remove them.
- Every Skill still runs without BMad. This project's own agent, `obiee-migration-agent`, stays as a fallback with the same menu items, until BMad's agents are proven on the target system and in the production client.
- The review Skill is on every agent's menu that writes a document.

### 4.10 Check and review

**FR-18: Check that a document is complete.** A check reads a Skill-written document and takes the rows it must cover from the Knowledge Base itself: for an As-is document, the subject area's Slice; for a Shared design, the part of that Slice the Tabs use; for a Tab's design, the Tab's fields and the Shared designs it cites; for a Test plan, the items of the design it tests. It does not use anything the Skill fetched.
- It reports every required row the document neither cites nor lists as not described.
- It reports every citation that names a row or an answer that does not exist.
- It reports a field of a Tab's design that names an item no Shared design holds.
- It reports a measure, relationship, hierarchy, security rule, table or field that no test of the Test plan covers.
- It does not judge whether a statement is true.

**FR-19: Review every AI-written output.** A review Skill goes through each output of the as-is, trace, to-be and test-plan Skills again, against the inputs it was written from, before the output is given to users.
- Each output is marked as a draft until its review has finished and the document check passes.
- Findings are logged. Clear errors are corrected; what cannot be settled becomes an open question.
- The agent does not present a draft as ready.

### 4.11 Where the files are

Fixed by the owner on 2026-12-11.

```text
knowledge/
  input/                        # the OBIEE export, as it was handed over
    rpd/                        # the repository export (MDS XML)
    catalog/                    # the Web Catalog
  full/
    csv/                        # what the jar writes
    kb.sqlite                   # everything, loaded from csv/
  areas/
    sample-sales.sqlite         # one file per subject area
  schema.md                     # the Schema in readable form, for people
artifacts/
  stocktake.md  status.csv      # the map of the Estate, and where everything stands
  subject-areas/
    sample-sales/
      as-is.md                  # today's model, written once
      to-be-model.md            # the Shared design
      test-plan.md              # how the tables and the model will be tested
      code/                     # table and view scripts, the semantic model
        dummy-data/             # the specification and one CSV per new table
  dashboards/
    sales-overview/
      monthly/                  # one folder per Tab
        fsd.docx  fsd.md        # only where the Tab is to change
        matches.csv  decisions.csv
        to-be-tab.md            # the Tab's design
        test-plan.md            # how the report will be tested
        code/                   # the report
  research/
    2026-12-11/                 # one folder per day
      where-samp-revenue-f-is-used.md
```

- One project holds one Estate; there is no folder level for it.
- A subject area's folder holds what is shared; a Tab's folder holds what is particular to the Tab; research is filed by the day it was written.
- `code/` folders are for the stages after phase 1. In phase 1 the only thing in them is a subject area's dummy data.

### 4.12 Confirm the port

**FR-20: The Knowledge Base matches the first attempt's.** Run on the same sample input, the jar's Knowledge Base is compared table by table with the one the first attempt produced. Built; waiting for the Operator's confirmation.
- Every difference is on the list of deliberate differences, or is fixed.
- The Operator confirms the comparison report before the Knowledge Base work is called done.

## 5. Requirements that apply everywhere

- **NFR-1.** The jar runs on Java 11 and uses nothing outside the Java standard library.
- **NFR-2.** The jar is one file, copied to the target system. No installer, no network access.
- **NFR-3.** No AI takes part in anything the jar or the tools do.
- **NFR-4.** Any step can be run again without manual clean-up, and gives the same result on the same input (wording of Skill output excepted).
- **NFR-5.** Documents are markdown. The jar's output is CSV; the working form of the Knowledge Base is SQLite.
- **NFR-6.** Nothing needs database access to OBIEE or a running OBIEE server.
- **NFR-7.** In production the Skills run in GitHub Copilot with a short-context model. Every Skill works one small Unit at a time, can stop and resume, and never needs a whole Slice or a whole document in context. The tools prepare the small inputs. A Skill that queries asks for counts first and for rows with a limit, and never reads a table whole.
  - **Helpers are encouraged where they make sense.** A helper (sub-agent) starts with an empty context, so the main Skill's context stays small. A Skill uses one when a piece of work is self-contained, reads much and returns little: writing one Unit's section, reviewing one Unit, fetching one branch of a question, deriving an answer a second time.
  - A Skill does not use one for a quick lookup, for anything that needs the Operator's answer, or where the pieces depend on each other's results.
  - A helper gets a fixed, written brief and returns text and counts. Only the main Skill writes the output file and records progress, and it checks what a helper returned before using it.
  - Every such step also says how to do the same work without a helper, and the result must be the same.
- **NFR-8.** Everything that reads the Knowledge Base is Python 3.8 or later, using only the Python standard library, and SQL. Nothing is installed with `pip` or any other installer. Reading the OBIEE export and reading the FSD stay in the jar. The reason: the target system has Java and Python and cannot install libraries; Java reads XML without a library, and Python has SQLite built in.

## 6. Scope

**In phase 1:** everything in section 4 (with 4.7a, the semantic layer, added 2026-12-12), proven on the sample Estate: one subject area and two of its Tabs through UJ-1, one Tab through UJ-2, and a set of questions through UJ-3.

**Out of phase 1:**

- Building the reports (dashboards): their design beyond the fields, look and feel, and report files. Next, in Epic 9. The semantic layer (view scripts and the model project) is in scope since 2026-12-12 (section 4.7a).
- Building the gold layer: Data Engineering's work. The design only proposes what goes to it.
- Running the Test plans is done by people. The comparison kit and the `compare` command of FR-40 are in scope; the sign-off report is not.
- Challenging a single statement and having it re-derived on its own. (Answers to open questions are in scope and are kept through regeneration.)
- BI Publisher reports (`.xdo`) and their data models (`.xdm`): pixel-perfect documents for printing or sending (invoices, statements, letters), often scheduled, often with SQL of their own instead of a subject area. Their move is to Power BI paginated reports, a separate piece of work with its own tool. The jar counts and lists each one, and the Stocktake gives the count, so that the move can be planned; nothing in them is read. Decided by the owner on 2026-12-13 (dry run).
- Catalog content the first attempt's extractor did not read: prompts saved as separate view objects, Visual Analyzer projects, scorecards, KPIs, actions and agents. They are counted, not modelled.
- Accuracy reports and benchmark tiers. Ordinary tests stand in for them.
- More than one Operator, and any user interface.

## 7. How we know it works

- **SM-0.** One subject area has an As-is document produced from the Knowledge Base alone. Validates FR-1 to FR-8 and FR-13. Met in the earlier form; to be met again on the database.
- **SM-1.** One Tab with an FSD has been taken from `.docx` to a Tab's design using only the jar, the tools and the Skills. Validates UJ-2.
- **SM-2.** Someone who knows OBIEE has read one As-is document, one Shared design and one Tab's design and found them correct enough to work from. Validates FR-13 to FR-16.
- **SM-3.** A spot check of twenty statements in the As-is document finds each one supported by the row it cites. Validates FR-13.
- **SM-4.** Five questions of different kinds about the sample Estate (where a table is used, what a change affects, what a measure is calculated from, what a dashboard uses, a count) each end in a Research report whose two derivations agree and whose citations all check. For at least two of them the answer is also confirmed by hand. Validates FR-21 to FR-26.
- **SM-5.** One subject area of the sample Estate and two Tabs on it have been taken through UJ-1 without an FSD: stocktake, as-is, Shared design, both Tabs' designs, the three Test plans, dummy data for the subject area, and MEPIC 1 with its stories, all checks passing, started from the BMad agents' menus. Validates FR-27 to FR-34.

**Do not optimise:** the number of Matches confirmed without change. A trace Skill that always sounds confident would score well on that and be worse.

## 8. Open questions

1. **Do report columns link to the repository on the real export?** The Stocktake and FR-28 rest on it. It is proven on hand-made test data only; the public sample has a catalog and a repository from different systems. The first real extract answers it.
2. **Which platform are the new tables and views for, and whose naming rules apply?** Blocks FR-14 from being specific.
3. **When will a repository and catalog from one real OBIEE instance be available?** Until then everything is proven on sample data. Answered 2026-12-12: both halves will come from the same instance, the repository saved as MDS XML.
4. **Does the Python on the target system include `sqlite3`?** It is part of the standard Windows installer, but a cut-down install can leave it out. Check with `python -c "import sqlite3"`. Everything after extraction depends on it. Answered 2026-12-12: yes.
5. **Is GitHub Copilot with a short-context model still the production client, and can it start helpers?** The Skills are written to work without helpers; with them the work is faster and the second derivation is more independent.
8. **Do the BMad agents start on the target system and fit the production client?** Their start-up runs scripts through `uv`, one of which needs Python 3.11; each agent can fall back to reading the files itself. Their workflows are much longer than this project's Skills, which matters for a short-context model. Until this is known, this project's own agent stays as the fallback.
6. **Which Tabs are to change, and so need an FSD?** The rest are migrated as they are.
7. **Does an FSD name OBIEE columns or only business terms?** This decides how much FR-10 can do by lookup. Needs a sample FSD.

None of these blocks the build. Questions 1 and 4 decide whether it works on the target system and are checked as early as possible.

## 9. Assumptions

- §4.7 — the design is platform-neutral for now.
- §4.8 — the second derivation is required for impact questions and may be skipped for a question answered from one table.
- §2 — the Operator runs each step by hand; nothing chains the steps automatically.
- §4.6 — a Tab is migrated as it is unless the Operator says it is to change.
- §4.7 — one Power BI semantic model per OBIEE subject area. Whether several subject areas should share one model is decided when the Stocktake of the real Estate is seen.

## 10. What was built from the earlier version, and what replaces it

| Built between 2026-11-23 and 2026-12-11 | State | In this design |
| --- | --- | --- |
| The extractor (FR-1 to FR-7, FR-20, FR-21) | Built, tested, compared with the first attempt | Stays. The Schema gains list markers and Watch-outs |
| FSD to text (FR-9) | Built | Stays |
| The jar's slicer, with packets written to folders | Built, tested | Replaced by Predefined queries and a database per subject area. Its output on the sample Estates is the yardstick |
| The jar's checks (`check-doc`, `check-matches`), `assemble-doc`, `find-columns`, `find-pages` | Built, tested | Rebuilt in the tools; each must give the same result on the sample Estates before the Java one is removed |
| The as-is, trace, to-be and review Skills | Built and run on sample data | Moved onto the tools. The to-be Skill is split into Shared design and Tab's design |
| Answers kept in a file beside the document | Built | Replaced: answers are given in the chat and recorded in the document |
| A to-be design per Tab, holding its own tables and model | Run on test decisions only | Replaced by FR-29 |
| A jar command `lookup` with fixed walks, and a Python query library | Built 2026-12-10 and 11, not committed | Removed; replaced by the Query tool and the ask Skill |
| Folders `kb/<estate>/`, `slices/<estate>/`, `as-is/<estate>/`, `work/<tab>/` | In use | Replaced by `knowledge/` and `artifacts/` |
