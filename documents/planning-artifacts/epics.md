---
status: draft
updated: 2026-12-11
inputDocuments:
  - documents/planning-artifacts/prds/prd-POC-OBIEE-2-PBI-2026-11-23/prd.md
  - documents/planning-artifacts/architecture/architecture-POC-OBIEE-2-PBI-2026-11-23/ARCHITECTURE-SPINE.md
  - documents/planning-artifacts/migration-plan.md
---

# POC-OBIEE-2-PBI - Epic Breakdown

## Overview

This document breaks phase 1 of POC-OBIEE-2-PBI into epics and stories. It was rewritten on 2026-12-11 to match the PRD and the Architecture Spine of that day; the earlier version, with the full text of the stories of Epics 1 to 4, is in `documents/archive/2026-11-23/`.

Epics 1 to 4 are built. They are summarised here with what stays and what is replaced. Epics 5 to 7 are the work ahead, in build order:

- **Epic 5** puts the Knowledge Base into one SQLite database and adds asking a question. It changes nothing that works.
- **Epic 6** moves slicing, the units of work, the checks and the describing and tracing skills onto that database and onto the new folders. Nothing is removed from the jar yet.
- **Epic 7** adds what a whole estate needs: the stocktake, a tab's matches from its reports, the shared design per subject area and the short design per tab, a test plan with each, the skills on the BMad agents' menus, each wave as a MEPIC, and the status table. It ends with MEPIC 1 as a pilot, and only then cuts the jar back.
- **Epic 8** builds the semantic layer of a subject area from its design: reporting views over gold, the Power BI model project, the comparison with legacy OBIEE and the deployment checklist, on the developer's menu. The semantic layer is deployed, compared and signed off before any dashboard; the dashboards are Epic 9.

There is no UX design, because the product has no user interface.

## Requirements

The requirements are in the PRD, FR-1 to FR-34 and NFR-1 to NFR-8, and are not repeated here. The decisions that bind the build are AD-1 to AD-28 in the Architecture Spine.

### FR Coverage Map

| Requirement | Epic |
| --- | --- |
| FR-1 to FR-7, FR-20 Extract; confirm the port | Epic 1 (built) |
| FR-21 The Knowledge Base describes itself | Epic 1 (built); Epic 5 adds list markers and watch-outs |
| FR-26 One SQLite database; FR-22 Query | Epic 5 |
| FR-23, FR-24, FR-25 Ask, confirm twice, check citations | Epic 5 |
| FR-8 Slice and units | Epic 2 (built in Java); Epic 6 |
| FR-13 As-is document | Epic 2 (built); Epic 6 moves it and changes how answers are recorded |
| FR-18 Check a document; FR-19 Review | Epic 2 (built); Epic 6; Epic 7 for the two designs |
| FR-9 FSD to text | Epic 3 (built) |
| FR-10, FR-11, FR-12 Matches from an FSD, checked and confirmed | Epic 3 (built); Epic 6 |
| FR-17 One agent, skills in both clients | Epics 2 to 4 (built); Epics 5 to 7 |
| FR-27 Stocktake; FR-30 Status | Epic 7 |
| FR-28 The existing report is the specification | Epic 7 |
| FR-29, FR-14, FR-15, FR-16 Shared design and tab's design | Epic 4 (built per tab, replaced); Epic 7 |
| FR-31 Test plans | Epic 7 |
| FR-32 Each wave of the migration is a MEPIC | Epic 7 |
| FR-33 The skills on the BMad agents' menus | Epic 7 |
| FR-34 Dummy data for a subject area's new model | Epic 7 |
| FR-35 to FR-42 Build the semantic layer | Epic 8 |
| NFR-8 Python and SQL after extraction | Epics 5 to 7 |

## Epic List

| Epic | State | What the Operator gets |
| --- | --- | --- |
| 1 A Knowledge Base from the repository and the Web Catalog | Built | One command turns an OBIEE export into a Knowledge Base, with a list of what was not read |
| 2 Today's semantic model | Built; moved in Epic 6 | A complete, cited description of one subject area as it is today |
| 3 From an FSD to confirmed matches | Built; moved in Epic 6 | For a tab with an FSD: which OBIEE column stands behind each item |
| 4 The to-be design | Built per tab; replaced in Epic 7 | A design for one tab |
| 5 Ask the estate a question | To build | Any question about the estate answered with a research report; the Knowledge Base as one database |
| 6 Everything after extraction runs on the one database | To build | The same results as before, from SQL and Python, in the fixed folders |
| 8 Build the semantic layer | To build | View scripts and a Power BI model project generated from the reviewed design, a kit to compare the deployed model with OBIEE, and the deployment checklist, from the developer's menu |
| 10 The dry run, to iron out issues | In progress | The workflow run from a clean project as a user would, each issue fixed as it is found, and a guide to executing the workflow |
| 7 Migrate the estate | To build | The stocktake, a design and a test plan per subject area and per tab without FSDs, each wave as a MEPIC with stories, the skills on the BMad agents' menus, and a status table |

## Epics 1 to 4: built

The story files, with completion notes, are in `documents/archive/2026-11-23/stories/`. The build report and the comparison report stay in `documents/implementation-artifacts/`.

### Epic 1: A Knowledge Base from the repository and the Web Catalog

Stories 1.1 to 1.11: the jar; the physical, logical and presentation layers; formulas exactly as written; lineage; joins, hierarchies, variables and security; dashboards, pages, reports, filters and prompts; report columns linked to the repository; the errors and not-read lists; the schema; the comparison with the first attempt's Knowledge Base.

- **Stays:** all of it.
- **Open:** story 1.11 waits for the owner's confirmation of the comparison report (`documents/implementation-artifacts/kb-comparison-report.md`).
- **Changes ahead:** story 5.1 adds list markers and watch-outs to the schema.

### Epic 2: Today's semantic model

Stories 2.1 to 2.4: the Java slicer with units and packets; the as-is skill; `check-doc`; the review skill.

- **Stays:** the method (one unit at a time, every statement cited, draft until reviewed), the skills' structure, and the sample documents, which become the yardstick.
- **Replaced in Epic 6:** the slicer and packets (by predefined queries and a database per subject area), `check-doc` and `assemble-doc` (by the tools), and answers files (by answers recorded in the document).

### Epic 3: From an FSD to confirmed matches

Stories 3.1 to 3.3: `fsd-text` with anchors; the trace skill; `check-matches`.

- **Stays:** `fsd-text`; the trace skill's method; the match table and decisions contract.
- **Replaced in Epic 6:** `check-matches` and `find-columns` (by the tools).
- **Changed in Epic 7:** this route is now for a tab that is to change. A tab migrated as it is gets its matches from its reports.

### Epic 4: The to-be design

Stories 4.1 to 4.4: the tab Slice; the to-be skill writing tables, model and fields for one tab; one FSD taken from start to finish on fixture data.

- **Stays:** the rules for a design (old column behind every new one, formulas quoted exactly, what OBIEE cannot supply marked as missing, features with no Power BI equivalent flagged).
- **Replaced in Epic 7:** the design per tab, by a shared design per subject area and a short design per tab; the tab Slice, by predefined queries on the full database.

## Epic 5: Ask the estate a question

The Operator asks a question in plain words and gets a research report with its evidence. The Knowledge Base is one SQLite database; programs fetch and check; the skill reasons from the schema.

Order: 5.1 and 5.2 first, in either order. 5.3 needs 5.2. 5.4 needs 5.1 to 5.3. 5.5 needs 5.4. 5.6 is last. Nothing in this epic changes or removes what Epics 1 to 4 built, except the uncommitted `lookup` command. The sample estates are extracted into `samples/<name>/knowledge/full/csv/` for the tests.

### Story 5.1: Put the watch-outs and the list markers into the schema

As an Operator,
I want the Knowledge Base to say where its traps are and which cells hold lists,
So that an agent writing a query is warned in the place it is already reading.

**Acceptance Criteria:**

**Given** a Knowledge Base written by the jar
**When** I read `schema.csv`
**Then** it has a column `holds_list`, `true` for every column whose cells can hold several row identifiers one to a line; such a column names the table its identifiers belong to in `references_table` when every entry is of one table, and leaves it empty when the entries can be rows of different tables (the reference lists of expressions)

**Given** the sample estates
**When** a test reads every table
**Then** every column in which any cell holds more than one row identifier is marked `holds_list`, and every column marked so has a note that says how to read it

**Given** the same folder
**When** I read `schema_watch_outs.csv`
**Then** each row has an identifier, the table it applies to (or `*` for one that applies across tables) and the watch-out in one or two plain sentences; `manifest.csv` and `schema_tables.csv` list the new table

**Given** the first set of watch-outs
**When** I read them
**Then** they include at least: a table can be reached through its aliases; a calculated logical column reads nothing from the database itself and is reached through the columns it is calculated from; `lineage` does not hold calculated columns; `lts_column_map.physical_column_id` is only the first column of a mapping and the list column holds them all; a report column that is a formula is not linked to the repository; an empty link means it did not resolve, not that there is none; `errors` and `unparsed` say what the extractor could not read

**Given** a table named in `schema_watch_outs.csv`
**When** a test checks it
**Then** it is a table of the Knowledge Base or `*`

**Given** two extracts of the same estate
**When** I compare the schema files
**Then** they are identical, and the new column and table are on the list of deliberate differences from the reference Knowledge Base (FR-20)

### Story 5.2: Load the Knowledge Base into one SQLite database and query it

As an agent working for the Operator,
I want the Knowledge Base in one database that I can query with SQL,
So that I can fetch exactly what my reasoning needs, as often as I need, without a program deciding for me.

**Acceptance Criteria:**

**Given** an export put into `knowledge/input/` and extracted with `extract knowledge/input --estate <name> --out knowledge/full/csv`
**When** I run `python tools/kb.py load`, or pick "Load the Knowledge Base into its database" from the agent's menu
**Then** `knowledge/full/kb.sqlite` holds every table `knowledge/full/csv/manifest.csv` lists, every column as text, `knowledge/schema.md` is written, and I am told the file, its size, and the number of tables and rows; nothing is written into `knowledge/full/csv/`

**Given** a column the schema marks `holds_list`
**When** the database is loaded
**Then** a table `<table>__<column>` exists with `row_id`, `position`, `value` and `value_table` (the table the entry is a row of), one row per entry; and the database has `kb_tables` (every table with its number of rows) and `kb_ids` (every row identifier with its table)

**Given** the database
**When** I run `python tools/kb.py sql "<select ...>"`
**Then** I see the query, the number of rows it gave, the rows up to `--limit` (10 unless given) with a line saying how many more there are, and every value that is a row identifier as `[kb:...]`; a long value is cut at 300 characters unless `--full` is given, and a line break inside a value is shown as `\n`

**Given** the sample question "which presentation columns depend on SAMP_REVENUE_F, calculated columns included"
**When** it is written as joins over the tables and the list tables
**Then** it gives 14

**Given** the Knowledge Base was extracted again, or the database file is missing
**When** I run any tool command
**Then** it loads the database again first and says so in one line; it never answers from a database that does not match the CSV files

**Given** a load that fails half way
**When** I look at `knowledge/full/`
**Then** the previous database is still there and whole

**Given** anything that is not one `SELECT` (or `WITH ... SELECT`): an `INSERT`, a `DROP`, an `ATTACH`, a `PRAGMA`, two statements
**When** I pass it to `sql`
**Then** it is refused with exit code 2 and the database is unchanged

**Given** a query that names a table or column that does not exist
**When** I run it
**Then** I get the database's message, the query to run to see the tables or that table's columns, and exit code 2; no stack trace

**Given** a query that gives no rows
**When** it ends
**Then** the exit code is 0 and the output says 0 rows and that this is not proof the thing does not exist

**Given** the tools' source
**When** a test reads it
**Then** it imports only standard-library modules and holds no Knowledge Base table or column name other than `manifest`, the schema tables and `row_id`

**Given** `./build.sh` or `build.cmd`
**When** it runs
**Then** the tools' `unittest` tests run after the Java tests, and the build fails if Python is missing; `knowledge/` is git-ignored

**Given** `tools/kbq.py` and its tests from 2026-12-11
**When** this story is done
**Then** they are deleted

### Story 5.3: Check the citations of any document, and take the answers out of the jar

As an Operator,
I want a check that confirms a report's citations, and no program that answers a question itself,
So that the examiner is independent and no agent can copy an answer from a program.

**Acceptance Criteria:**

**Given** any markdown document and an estate
**When** I run `python tools/kb.py check-citations <document.md>`
**Then** it prints how many citations it found and how many different rows they name, and lists each citation that names no row, with its line

**Given** a citation that names no row, a citation that is not closed, or a document with no citation
**When** the check ends
**Then** the exit code is 3; otherwise 0

**Given** text inside a fenced block
**When** the check runs
**Then** it is not read as citations

**Given** a row identifier containing `]` or `\`
**When** it is cited with the escapes the query tool printed
**Then** the check finds its row

**Given** the jar
**When** I list its commands
**Then** `lookup` is gone with all its modes, and `KbLookup`, `LookupCommand` and `LookupTest` are deleted

### Story 5.4: Ask a question and get a research report

As an Operator,
I want to ask the agent a question about the estate in my own words,
So that I get an answer with its evidence without knowing the tables myself.

**Acceptance Criteria:**

**Given** the agent's menu
**When** I pick "Ask a question about the estate", or simply ask one
**Then** the ask skill starts, restates the question in one line, and asks me only if the question can be read in two ways that give different answers

**Given** a question
**When** the skill begins
**Then** its first queries read the schema: the tables with their row counts, then the columns, links and watch-outs of each table it plans to use; it writes its plan as a chain of declared links before it fetches any data

**Given** the plan
**When** the skill gathers
**Then** it asks for a count before it asks for rows, uses a limit, adds one join at a time and reads the count after each; where the client has helpers it hands them branches with a fixed brief, and where it has none it does the same work itself

**Given** the analysis shows a gap (a count that drops without a reason, a branch not followed, an alias or a calculated column not yet covered)
**When** the skill finds it
**Then** it fetches more before it writes, and stops only when every link of the plan has been followed

**Given** a join between two columns the schema does not link
**When** the skill uses it
**Then** the report names the join and gives the reason

**Given** the work is done
**When** the report is written
**Then** it is `artifacts/research/<date>/<name>.md`, in the folder of the day it was written, with a status line and the sections Answer, How it was researched, What was found, How far this can be trusted, Queries (each in full, inside fenced blocks, one command to a line, in the order run), and Open points; every fact cites a row; an existing file is never overwritten

**Given** the Knowledge Base cannot answer (no catalog, or report columns not linked)
**When** the skill reports
**Then** it says so with the counts that show it, and does not answer from general knowledge of OBIEE

**Given** the skill files
**When** the skill tests run
**Then** the copies under `.agents/skills/` and `.claude/skills/` match, the skill is under 300 lines, and it names no installer and no library that does not come with Python

### Story 5.5: Confirm the answer twice before reporting

As an Operator,
I want the agent to confirm its answer by a second route before it tells me,
So that one wrong join does not reach me as a confident number.

**Acceptance Criteria:**

**Given** an answer that is a list or a count reached over more than one link
**When** the first derivation is finished
**Then** a second one is made that does not reuse its queries: by a helper given only the question and the schema, or, without helpers, by the skill starting from the other end of the path

**Given** the two derivations
**When** their counts are compared stage by stage
**Then** agreement is recorded in the report; a difference is traced to its cause and resolved, or stated as an open point with both numbers

**Given** the tables the queries touched
**When** the watch-out pass runs
**Then** the report lists each watch-out of those tables, and of `*`, with one line on how it was dealt with or why it does not apply

**Given** the written report
**When** `check-citations` runs
**Then** it passes before the report is given to me; a citation that names no row is corrected from the query that printed it, or the statement is removed

**Given** all three
**When** the report is finished
**Then** its status line says `confirmed: second derivation agrees, <n> watch-outs handled, <n> citations checked`, or says which of the three was skipped or failed; until then it says `draft`

**Given** an answer taken from one table
**When** the second derivation is skipped
**Then** the status line says so

**Given** a report with a planted error (one alias left out of an impact question on the sample estate)
**When** the second derivation runs
**Then** the difference is found, and the result is written into the story's completion notes as the measure of whether confirming twice works

### Story 5.6: Prove it on five questions and on the target system

As an Operator,
I want the feature shown to work on real questions and on the machine I will use,
So that I know it holds before everything else is moved onto the same database.

**Acceptance Criteria:**

**Given** the sample estate
**When** five questions of different kinds are asked in fresh chats (where a table is used; what a change to a table affects; what a measure is calculated from; what a dashboard uses; a count)
**Then** each ends in a research report whose two derivations agree and whose citations all check, and for two of them the answer is also confirmed by hand (PRD SM-4)

**Given** those runs
**When** something went wrong because of a trap
**Then** a watch-out was added to the schema (story 5.1's list), not a special case to the skill, and the run was repeated

**Given** a Windows machine with the Python that Infosys has
**When** I run `python -c "import sqlite3"`, `load` and `sql` on the sample Knowledge Base, and `build.cmd`
**Then** all work, or the completion notes say exactly what failed (PRD open question 5). **Epic 6 does not start until this is known.**

**Given** GitHub Copilot
**When** I start the agent and ask one question
**Then** the completion notes say whether helpers could be started, how the skill behaved without them, and whether the short-context model finished the report (PRD open question 6)

**Given** the README and `docs/skill-conventions.md`
**When** this story is done
**Then** they describe asking a question, the database, `sql` and `check-citations`, and no longer mention `lookup` or `tools/kbq.py`

## Epic 6: Everything after extraction runs on the one database

Slices, units, the checks and the skills that describe and trace move from the jar onto the SQLite database, and the files move to `knowledge/` and `artifacts/`. What the Operator sees does not change; the sample documents are the yardstick.

The rule for the whole epic: nothing is removed from the jar here. Each replacement must give the same result as the Java version on the sample estates; the Java parts are removed in story 7.11, after the owner has seen those comparisons.

The to-be skill is not moved in this epic: Epic 7 rewrites it as two documents, so it is ported once, there.

Order: 6.1, then 6.2, then 6.3. 6.4 and 6.5 are independent of those and of each other. 6.6 needs 6.1 to 6.5.

### Story 6.1: Define a Slice as predefined queries

As an Operator,
I want "everything in this subject area" written down as queries I can read and run,
So that it means the same every time, and I can see for myself what it includes.

**Acceptance Criteria:**

**Given** `tools/queries/`
**When** I open a scope query
**Then** it is one `.sql` file whose header gives its name, its purpose in one sentence and its parameters, and it can be pasted into any SQLite program

**Given** a subject area
**When** the scope queries run
**Then** together they give the `(table, row_id)` of every row of its Slice: presentation tables and columns; the logical columns behind them, also those reached only through a formula; logical tables whole with their sources; the physical tables whole with every column and key; aliases followed to the end; joins with both ends inside; hierarchies; variables named in an expression and the init blocks that set them; security rules about any row inside; the reports built on it with their filters and the pages that place them; and every reference inside the Slice resolves inside it

**Given** each subject area of each sample estate
**When** a test compares the scope queries' rows with the Slice the jar wrote (kept as a fixture)
**Then** they are the same rows, table by table; any difference is fixed, or listed as deliberate with its reason and confirmed by the owner

**Given** `python tools/kb.py areas`
**When** I run it
**Then** I see every subject area with its number of presentation columns and measures, and whether its database exists and is current

**Given** a subject area
**When** I run `python tools/kb.py slice --area "<name>"`, or any command needs its Slice and it is missing
**Then** `knowledge/areas/<subject-area>.sqlite` holds the same tables and schema as the full database with only the rows the scope queries select, every reference inside it resolves inside it, and no CSV files are written for it

**Given** the full database was loaded again
**When** any command opens a subject area's database
**Then** it is built again first, and the command says so in one line

### Story 6.2: Give a Slice as units of work

As an agent working for the Operator,
I want a Slice handed to me one small unit at a time,
So that I can write a long document in a short context and resume after a stop.

**Acceptance Criteria:**

**Given** a subject area
**When** I run `python tools/kb.py units --area "<name>"`
**Then** I get the units in a fixed order, each with its identifier, kind, title, number of parts and the number of rows it must cover; the list equals the jar's `units.csv` for that Slice on the sample estates

**Given** a unit
**When** I run `python tools/kb.py unit <unit-id> --area "<name>"`
**Then** I get everything about that unit already joined, each block under the purpose of the predefined query that gave it, every row with its citation, formulas character for character

**Given** a unit whose printout would pass 400 lines
**When** I ask for it
**Then** it comes in numbered parts, `--part <n>`, each at most 400 lines, and no row is split or lost between parts

**Given** every unit of every sample Slice
**When** a test compares the row identifiers in the printout with those cited in the jar's packet for that unit
**Then** they are the same set

**Given** the tools' source
**When** a test reads it
**Then** there is no formatting code per kind of unit: what a kind of unit contains is decided only by the list of predefined queries for that kind

**Given** the same unit asked for twice
**When** I compare the two printouts
**Then** they are identical

### Story 6.3: Check a document against a Slice the check cuts itself

As an Operator,
I want the document check to work out for itself what the document must cover,
So that the examiner does not rely on what the agent chose to fetch.

**Acceptance Criteria:**

**Given** an as-is document
**When** I run `python tools/kb.py check-doc <document.md>`
**Then** it makes sure the subject area's database is current, takes from it the rows the document must cover, and reports every required row the document neither cites nor lists as not described, and every citation that names a row or an answer that does not exist

**Given** the sample as-is documents (Sample Sales, and the subject area with row-level security)
**When** the check runs
**Then** its result is the same as the jar's `check-doc` on the same document: the same counts and the same findings

**Given** a copy of a sample document with one required row's citation removed and one citation changed to a row that does not exist
**When** the check runs
**Then** it reports both and ends with exit code 3

**Given** `matches.csv`, `fsd_items.csv` and `fsd.md` of a tab
**When** I run `python tools/kb.py check-matches --tab <dashboard>/<tab>`
**Then** it writes `check.csv` with the same rows as the jar's `check-matches` on the sample tab and on the planted fixture

**Given** section files written by a skill
**When** I run `python tools/kb.py assemble-doc`
**Then** the document is byte for byte what the jar's `assemble-doc` gives from the same files, on Linux and on Windows

### Story 6.4: Record answers in the document itself

As an Operator,
I want to answer an open question by telling the agent,
So that I do not have to edit a file, and the answer stays with the document it belongs to.

**Acceptance Criteria:**

**Given** a document with open questions (an as-is document, or a tab's matches)
**When** I give the agent an answer in the chat
**Then** the skill moves that question, under its number, from Open questions to an Answered questions section of the same document, with my answer as I gave it and the date

**Given** an entry in Answered questions
**When** any skill runs afterwards
**Then** it never changes or removes the entry, reads the section before it writes, and a statement that rests on it cites `[answer:Q<n>]`

**Given** a document that is regenerated
**When** `assemble-doc` writes it
**Then** the Answered questions section of the existing document is carried over unchanged, and no answered question is asked again

**Given** `check-doc`
**When** it meets `[answer:Q<n>]`
**Then** it checks it against the document's own Answered questions section

**Given** the existing `<name>.answers.md` files
**When** this story is done
**Then** each has been folded into its document, the files are gone, and no skill mentions an answers file or an `Answer:` line

### Story 6.5: Find candidates for a business term

As an agent working for the Operator,
I want ranked candidates for a business term or a dashboard name,
So that I can propose a match without reading whole tables.

**Acceptance Criteria:**

**Given** a term such as "net revenue"
**When** I run `python tools/kb.py find "<term>"`
**Then** I get the presentation columns that fit, ranked, each with its citation and the reason for its rank, at most 10 unless `--limit` is given

**Given** `--pages`
**When** I search for a dashboard, page or report by name
**Then** I get the candidates in the same form

**Given** the terms used in the tests of the jar's `find-columns` and `find-pages`
**When** the same terms are run through `find`
**Then** the same candidates come back in the same order

**Given** a term nothing fits
**When** I search
**Then** it says so, and that this is not proof the thing does not exist; exit code 0

### Story 6.6: Move the skills onto the tools

As an Operator,
I want the agent's menu to work as before,
So that the change underneath costs me nothing.

**Acceptance Criteria:**

**Given** the as-is, trace and review skills
**When** I read them
**Then** each gets its units with `units` and `unit`, looks things up with `find` and `sql` (the as-is skill with `--area`, so that it stays inside its Slice), and checks with the tools; none names a jar command other than `extract` and `fsd-text`, a packet file or a `slices/` folder

**Given** the agent's menu
**When** I read it
**Then** "Load the Knowledge Base into its database" is added, "cut a Slice" is no longer a step the Operator takes, and the to-be item says it is being rebuilt (Epic 7)

**Given** the Sample Sales subject area
**When** the as-is skill is run from the start in a fresh chat, then reviewed
**Then** `check-doc` passes with every required row covered, as it did for the document written from packets; the run is recorded under `documents/implementation-artifacts/skill-runs/`

**Given** the sample tab with its invented FSD
**When** trace and the match check are run from the start
**Then** the matches and `check.csv` agree with those of story 3.2 and 3.3, and the review still finds the planted wrong matches

**Given** the files of the sample estates
**When** this story is done
**Then** each sample has `samples/<name>/knowledge/` and `samples/<name>/artifacts/` in the layout of AD-24, the existing sample documents have been moved there with their checks passing, and no skill names `kb/`, `slices/`, `as-is/<estate>/` or `work/`

**Given** a run that is stopped half way
**When** the skill is started again
**Then** it resumes at the next unit from `progress.csv`

**Given** a client that can start helpers (sub-agents)
**When** the as-is skill writes units, or the review skill reviews them
**Then** each unit goes to a helper with the fixed brief of the skill, units that do not depend on each other go to several helpers at once, and the main skill alone appends to the document, records progress and asks me questions

**Given** what a helper returned
**When** the main skill takes it
**Then** it first checks that every row identifier cited is one the unit printed, and confirms one count by running one command again; a section that fails is written again, not used

**Given** a client without helpers, or a helper that fails
**When** the skill runs
**Then** it does the same units itself, one at a time, and `check-doc` gives the same result as with helpers

**Given** a step that is a single lookup, or that needs my answer
**When** the skill reaches it
**Then** it does not start a helper for it

**Given** the skill tests
**When** the build runs
**Then** the copies match, the length limits hold, and no skill mentions an installer or a library that does not come with Python

### Story 6.7: Findings in the as-is document, which the user closes

Added on 11 December 2026 at the owner's request, after stories 6.1 to 6.6.

As an Operator,
I want the as-is document to point at what looks wrong in the subject area, and to close each point myself,
So that a possible fault in OBIEE is not copied into Power BI unseen, and nothing stays open without a decision.

**Acceptance Criteria:**

**Given** a unit whose printout, alone or beside the notes of earlier units, shows something that looks wrong (a name that differs by one letter from another, a variable used and not defined, a join between columns of different types, a measure defined twice in different ways, a column nothing maps)
**When** the as-is skill writes the document
**Then** the document has a section "Findings" with one numbered entry `F<n>` for it: what the export shows on each side with its citations, the kind of finding, why it may matter for the migration, and how to check; the wording is "possible", and no entry says that something is a fault

**Given** a finding
**When** I tell the agent what was decided
**Then** `python tools/kb.py answer <document.md> F<n> "<resolution>"` moves it, under its number, to "Closed findings" with my words and the date; a second closing of the same finding is refused

**Given** a document that is regenerated
**When** `assemble-doc` writes it
**Then** the Closed findings section is carried over unchanged, and the skill raises no finding again that is closed

**Given** `check-doc`
**When** it reads the document
**Then** it reports a finding whose form is wrong, checks the citations inside findings like any other, and prints how many findings are open and closed; open findings do not fail the check, as open questions do not

**Given** the review skill
**When** it reviews an as-is document
**Then** it checks each finding against the printouts of the units it cites: both sides are what the printouts say, and nothing is concluded; a finding that does not hold is removed and logged

**Given** the neutral "Observations across sections"
**When** this story is done
**Then** they stay as they are; an observation that looks wrong is written as a finding and not as an observation

**Given** the Sample Sales subject area
**When** the skill is run by a small model
**Then** the misspelt variable name in the init block (`PREFERED_CURRENCY` beside `PREFERRED_CURRENCY`) is among the findings, and `check-doc` passes

## Epic 7: Migrate the estate

What a whole estate needs: a map of it, a tab's matches without an FSD, the design split into what is shared and what is particular, a test plan with each design, the skills on the BMad agents' menus, each wave as a MEPIC with stories, and a view of where everything stands. It ends with MEPIC 1 as a pilot on the sample estate, and then the jar is cut back.

**Helpers.** The context window is small, so every skill written or rewritten in this epic (shared design, tab's design, test plan, dummy data) hands self-contained pieces to helpers where the client has them and it makes sense, by the rules of AD-17 and with the same acceptance criteria as story 6.6: a fixed brief, only the main skill writes, a helper's text is checked before use, and the result is the same without helpers.

Two words kept apart: an epic, in this document, is a piece of building the assistant. A MEPIC is a migration epic: one wave of the migration, written with stories for the people who build and test (story 7.9). MEPICs are kept in `mepics.md` beside this file.

Order: 7.1 and 7.2 first, in either order. 7.3 needs 7.1. 7.4 needs 7.2 and 7.3. 7.5 needs 7.3 and 7.4. 7.6 needs 7.3. 7.7 and 7.8 are independent. 7.9 needs 7.1 and 7.5. 7.10 needs all of them. 7.11 is last.

### Story 7.1: Take stock of the estate

As an Operator,
I want a map of the whole estate before I start,
So that I know what depends on what, what nothing uses, and in which order to work.

**Acceptance Criteria:**

**Given** a loaded Knowledge Base
**When** I run `python tools/kb.py stocktake`, or pick "Take stock of the estate" from the agent's menu
**Then** `artifacts/stocktake.md` is written, from predefined queries only

**Given** the stocktake
**When** I read it
**Then** it begins with the counts: subject areas, dashboards, tabs, reports, report columns, and how many report columns are linked to the repository and how many are not, with the reasons counted

**Given** the stocktake
**When** I read on
**Then** it lists every dashboard and tab with the reports placed on it and the subject areas they use; for each subject area the number of tabs and reports that depend on it; the tabs that draw on more than one subject area; subject areas, presentation tables and columns no report uses; and reports no dashboard places

**Given** the stocktake
**When** I look for the order of work
**Then** it proposes one: subject areas by the number of tabs that depend on them, with the tabs each one frees, and it says how the order was worked out

**Given** an estate with no catalog, or one where no report column is linked
**When** I run it
**Then** it says so at the top, lists the subject areas, and says the order cannot be proposed; exit code 3

**Given** each stocktake query
**When** its test runs on a hand-made estate where the answer is known
**Then** it gives that answer; and running the stocktake twice gives the same file

### Story 7.2: Take a tab's matches from its reports

As an Operator,
I want the fields of an existing tab listed with the OBIEE column behind each,
So that a tab migrated as it is needs no FSD and no guessing.

**Acceptance Criteria:**

**Given** a tab of a dashboard
**When** I run `python tools/kb.py tab-matches --tab <dashboard>/<tab>`
**Then** `artifacts/dashboards/<dashboard>/<tab>/matches.csv` has one row per column of every report placed on the tab, with the caption the report shows, the presentation column it uses, the report's own formula where it has one, `basis` saying it comes from the existing report, and status `proposed`

**Given** a report column the jar could not link to the repository
**When** the matches are written
**Then** its row has status `unmatched` and the reason from the Knowledge Base; nothing is guessed

**Given** the matches
**When** I run `check-matches`
**Then** it works without an FSD: it fails a match whose row does not exist or whose lineage reaches no database table, and it fails the table if a report column of the tab has no row

**Given** the same tab
**When** `tab-matches` is run again
**Then** `matches.csv` is the same, and `decisions.csv`, which is mine, is not touched

**Given** a tab that has an `fsd.md`
**When** I run `tab-matches`
**Then** it refuses, and says the trace skill writes this tab's matches

**Given** the agent's menu
**When** I pick a tab
**Then** the agent tells me whether it has an FSD, runs the right one of the two, shows me the matches, and records my decisions in `decisions.csv` as I give them in the chat

### Story 7.3: Write the shared design for a subject area

As an Operator,
I want the new tables and the Power BI model designed once per subject area,
So that every report on it uses the same definitions.

**Acceptance Criteria:**

**Given** a subject area with a reviewed as-is document
**When** the to-be skill is started for it
**Then** it writes `artifacts/subject-areas/<area>/to-be-model.md`, one unit at a time, and can stop and resume

**Given** the shared design
**When** I read it
**Then** it has: the new tables and views with columns and types, and the old column each new column comes from; and one semantic model with its tables, relationships, measures, hierarchies and security rules, each tied to the as-is document and citing its rows

**Given** a measure
**When** it is designed
**Then** the OBIEE formula it replaces is quoted exactly as extracted, and it is defined once

**Given** what the subject area holds that no tab uses
**When** the design is written
**Then** it is listed as left out, with the count, and not designed

**Given** something the Knowledge Base cannot supply (a key, decimal places, whether a column may be empty), or an OBIEE feature with no direct Power BI equivalent
**When** the skill meets it
**Then** it is marked as missing or flagged for a decision, as an open question; it is not guessed or silently translated

**Given** the finished design
**When** `check-doc` runs
**Then** every row of the Slice that a tab uses is cited or listed as not described, and every citation names a row

**Given** the review skill
**When** it is run on the shared design
**Then** it goes through it against the units and the as-is document, and the status becomes reviewed only when `check-doc` passes afterwards

### Story 7.4: Write a tab's design, tied to the shared design

As an Operator,
I want each tab's design to be short and to point at the shared design,
So that four hundred tabs do not each define their own tables and measures.

**Acceptance Criteria:**

**Given** a tab with confirmed decisions, and a reviewed shared design for each subject area it draws on
**When** the to-be skill is started for the tab
**Then** it writes `to-be-tab.md` in the tab's folder: each field, the item of a shared design that supplies it as `[model:<subject-area>#<item>]`, and the confirmed match behind it

**Given** the tab's design
**When** I read it
**Then** it defines no table and no measure of its own, and it carries the tab's own filters and prompts as the reports hold them

**Given** a field whose item is not in the shared design
**When** the skill meets it
**Then** it adds the item to that subject area's `to-be-model.md`, with the tab's name against the addition, marks the shared design as changed since its review, and only then cites it

**Given** a field without a confirmed match, or a subject area whose shared design does not exist yet
**When** the design is written
**Then** the field is listed as unresolved with the reason, and the skill says which shared design is missing

**Given** a tab that draws on two subject areas
**When** it is designed
**Then** its fields cite both shared designs

**Given** the finished design
**When** `check-doc` runs
**Then** every field of the tab is covered or listed as unresolved, and a field that cites an item no shared design holds is a finding

**Given** the earlier to-be skill
**When** this story is done
**Then** it is replaced by these two workflows in one skill, and the agent's menu offers "Design a subject area" and "Design a tab"

### Story 7.5: Write a test plan with each design

As an Operator,
I want a separate test plan for every shared model and every tab, written when it is designed,
So that how a thing will be proven is settled before anyone builds it.

**Acceptance Criteria:**

**Given** a subject area with a reviewed shared design
**When** the test-plan skill is started for it
**Then** it writes `artifacts/subject-areas/<area>/test-plan.md`, one section at a time, and can stop and resume

**Given** the subject area's test plan
**When** I read it
**Then** it has numbered tests for the data (row counts, keys, empty values, each old column against its new one, per new table) and for the model (every measure, relationship, hierarchy and security rule)

**Given** a test of a measure
**When** I read it
**Then** it says what is compared (the OBIEE figure, with the formula as extracted, and the new measure), at which level of detail, with which filters, what counts as equal, what is needed to run it, and where the result is recorded; it cites the item as `[model:<subject-area>#<item>]`

**Given** a security rule
**When** it is tested
**Then** the test names the role, and compares what a user of that role sees on both sides

**Given** a tab with a reviewed design
**When** the test-plan skill is started for it
**Then** it writes `test-plan.md` in the tab's folder, with at least one test for every field, filter, prompt and drill path: the existing report and the new one opened with the same choices must show the same figures

**Given** a tab's test plan
**When** I read it
**Then** it refers to the model's tests by number and does not repeat them

**Given** an expected result that cannot be stated from what the Knowledge Base holds
**When** the skill meets it
**Then** it is an open question that says how to get the answer, not a guess

**Given** a finished test plan
**When** `check-doc` runs
**Then** it reports every measure, relationship, hierarchy, security rule, table or field of the design that no test cites, and every citation that names nothing

**Given** the plan
**When** it is first written
**Then** its status is draft, the review skill takes it to reviewed, and every test's result is empty: running the tests is after phase 1

### Story 7.6: Create dummy data for a subject area's new model

As an Operator,
I want made-up data for the new tables of a subject area,
So that the semantic model can be built and tried before any real data has been loaded.

**Acceptance Criteria:**

**Given** a subject area with a reviewed shared design
**When** I pick "Create dummy data for a subject area" from the architect's menu
**Then** the skill writes a data specification, `artifacts/subject-areas/<area>/code/dummy-data/spec.csv`: for every new table its number of rows, and for every column its type, whether it is a key or points at another table's key, and the rule its values follow

**Given** the specification
**When** I read a column's rule
**Then** it comes from the shared design and the as-is document and cites them: a level of a hierarchy gives a small fixed set of values with parents that agree; a date column gives a range of days; a measure column gives numbers in a stated range; a column the design marks as never empty is never empty

**Given** the specification
**When** I run `python tools/kb.py dummy-data --area "<name>"`, or the agent runs it for me
**Then** one CSV file per new table is written beside the specification, with the columns of the shared design in its order, and I am told the tables and row counts

**Given** the generated files
**When** a test checks them
**Then** every key is unique, every value that points at another table exists there, every hierarchy rolls up without orphans, and no table is empty

**Given** the same specification
**When** the data is generated twice
**Then** the files are identical: the generator uses a fixed seed and no clock

**Given** the sizes
**When** nothing else is asked
**Then** a dimension table has at most a few hundred rows and a fact table a few thousand, enough to try every relationship and hierarchy; I can ask for more

**Given** the data
**When** anyone opens it
**Then** the specification and every file's name say it is dummy data; no value comes from OBIEE's database, which the Knowledge Base does not hold; names of people, customers and products are plainly invented

**Given** a security rule of the shared design
**When** the data is specified
**Then** it holds rows for at least two values of what the rule filters on, so that the rule can be seen to work

**Given** the subject area's test plan
**When** dummy data exists
**Then** the plan says which of its tests can be tried on dummy data (relationships, hierarchies, security, that a measure calculates) and which cannot (any comparison with OBIEE's figures)

### Story 7.7: Show where everything stands

As an Operator,
I want one table that shows the state of every subject area and every tab,
So that I can run four hundred tabs without losing track.

**Acceptance Criteria:**

**Given** the artifacts folder
**When** I run `python tools/kb.py status`, or ask the agent where things stand
**Then** `artifacts/status.csv` is written and a summary is printed

**Given** the status table
**When** I read it
**Then** it has one row per subject area and one per tab of the estate, taken from the Knowledge Base, so that work not yet started is listed too

**Given** a subject area
**When** its row is worked out
**Then** it says, from the files and their status lines: as-is document (none, draft, reviewed), shared design (none, draft, reviewed, changed since review), test plan (none, draft, reviewed), open questions, its MEPIC, and how many of its tabs are designed

**Given** a tab
**When** its row is worked out
**Then** it says: matches (none, from reports, from an FSD), decisions (none, some, all), design (none, draft, reviewed), test plan (none, draft, reviewed), unresolved fields, its MEPIC, and the subject areas it waits for; and for each row the next step and the agent to ask for it

**Given** the table
**When** anyone wants to change it
**Then** there is nothing to edit: it is worked out again on every run, and the same files give the same table

### Story 7.8: Put the skills on the BMad agents' menus

As an Operator,
I want to start each step from the BMad agent whose work it is,
So that I use one set of agents for the migration and for planning and building.

**Acceptance Criteria:**

**Given** the BMad analyst
**When** I open the menu
**Then** it offers: take stock of the estate, describe a subject area, ask a question about the estate, review a document

**Given** the BMad architect
**When** I open the menu
**Then** it offers: design a subject area, write a test plan (for a subject area or a tab), create dummy data for a subject area, review a document

**Given** the BMad product manager
**When** I open the menu
**Then** it offers: trace a tab, design a tab, write a MEPIC with its stories, show where everything stands, review a document

**Given** the menus
**When** I look at how they were added
**Then** each is an entry in `_bmad/custom/<agent-skill>.toml` that names one of this project's skills; no file of BMad's own is edited, and updating BMad keeps them

**Given** any skill of this project
**When** it is started without BMad present
**Then** it runs the same: no skill names a BMad script, `uv`, or BMad's configuration

**Given** this project's own agent, `obiee-migration-agent`
**When** I open its menu
**Then** it offers every item the three BMad menus offer; a test fails if an item is on one side and missing from the other

**Given** the target system
**When** a BMad agent is started there
**Then** the completion notes say whether its start-up scripts ran (they need `uv`, and one needs Python 3.11), whether the fallback of reading the files worked, and whether the production client finished a skill started from a BMad menu; on that evidence the owner decides whether the fallback agent is retired

### Story 7.9: Write each wave of the migration as a MEPIC

As an Operator,
I want each wave of the migration written as a MEPIC with stories,
So that the people who build and test know what to do, in what order, and when each piece is done.

**Acceptance Criteria:**

**Given** the stocktake
**When** I fix the waves with the product manager
**Then** each is one subject area and the tabs that need only subject areas already done, the first is the pilot, and each is listed as a MEPIC in `mepics/mepics.md`, numbered MEPIC-1 onwards

**Given** a MEPIC
**When** the product manager's "write a MEPIC with its stories" is run
**Then** BMad's own skill for epics and stories writes its stories into `mepics.md`, from the stocktake, the designs and the test plans that exist; nothing is added to the `artifacts/` folder

**Given** a MEPIC
**When** I read its stories
**Then** they are in this order: describe the subject area; design the shared model; write its test plan; build the tables and views; build the semantic model; test the model; then for each tab: trace and confirm, design, write its test plan, build the report, test, sign off

**Given** a story
**When** I read it
**Then** it names the document it works from, the agent and menu item that does it, and the check or test numbers that close it

**Given** a MEPIC whose designs are not written yet
**When** its stories are written
**Then** the stories for building and testing are listed and marked as waiting for the design, not filled with guesses

**Given** the status table and a MEPIC
**When** I compare them
**Then** every subject area and tab of the MEPIC appears in both, and the status table names the MEPIC each belongs to

**Given** `epics.md` and `mepics.md`
**When** I read either
**Then** neither holds the other's content: the first builds the assistant, the second is the migration

### Story 7.10: Take MEPIC 1 to the end

As an Operator,
I want the whole route proven once on the sample estate,
So that the method is corrected before it is repeated fifty-five times.

**Acceptance Criteria:**

**Given** the sample estate
**When** MEPIC 1 is followed in fresh chats, each step started from its BMad agent's menu: stocktake, as-is for one subject area, its shared design, test plan and dummy data, the matches of two of its tabs from their reports, my decisions, both tabs' designs and test plans, the reviews, and MEPIC 1 written with its stories
**Then** every check passes and the status table shows the subject area and both tabs as designed and reviewed, with test plans (PRD SM-5)

**Given** the public sample, where the catalog and the repository come from different systems
**When** this story is worked
**Then** it runs on the hand-made estate in which they are linked, extended as far as needed to hold one subject area with two tabs; the completion notes say so, and say what was not exercised

**Given** one tab of the same subject area with the invented FSD
**When** it is taken through trace, check, decisions and the tab's design
**Then** it ends in a tab's design tied to the same shared design (PRD SM-1)

**Given** twenty statements of the as-is document and ten items of the shared design
**When** each is checked by hand against the rows it cites
**Then** the result is in the completion notes (PRD SM-3)

**Given** the run
**When** it is finished
**Then** the completion notes say what failed or needed a manual fix, which watch-outs were added to the schema because of it, and how long each step took in the client used

**Given** GitHub Copilot on the target system
**When** the same route is tried there
**Then** the notes say what worked, or that it could not be tried and why

### Story 7.11: Cut the jar back to building the Knowledge Base

As an Operator,
I want the jar to do one job,
So that there is one way to do each thing and less code to carry.

**Acceptance Criteria:**

**Given** Epics 5 and 6 and stories 7.1 to 7.10 are done and their comparisons with the Java versions passed
**When** this story starts
**Then** the owner has seen the comparison results and said yes to removing the Java parts

**Given** the jar
**When** I list its commands
**Then** there are two, `extract` and `fsd-text`; the code of `slice`, the packets, `assemble-doc`, `check-doc`, `check-matches`, `find-columns`, `find-pages` and the reader `in.kb` is deleted with its tests, and the layering test still passes

**Given** the developer test of an as-is document (`quiz`, `quiz-score`)
**When** this story is worked
**Then** the owner has decided whether it is rebuilt in the tools or dropped, and the decision is recorded (decided 2026-12-11: dropped, with its tests and its section of the conventions)

**Given** the Slices the Java slicer wrote for the sample estates
**When** the slicer is gone
**Then** they stay as the yardstick for the scope queries: as a digest of each table of each Slice (`tools/fixtures/slice-rows.csv`), which the tools' `slice` must give, since the repository is public and the samples' rows stay out of it

**Given** the folders `kb/`, `slices/`, `as-is/`, `work/` and `research/` at the top of the project
**When** this story is done
**Then** they are gone; everything is under `knowledge/`, `artifacts/` and `samples/`

**Given** `./build.sh` and `build.cmd`
**When** they run
**Then** the Java tests and the Python tests pass, and `kb-extract.jar` and `table-lineage.jar` still build

**Given** the README, `docs/skill-conventions.md` and the migration plan's "Where we are today"
**When** this story is done
**Then** they describe the jar, the database, the tools, the predefined queries and the folders as they now are

**Given** the `handover` branch
**When** the owner asks for it
**Then** it is rebuilt with the smaller jar, `tools/`, the skills, BMad with its agents and the menu entries, and one sample estate, and unzips and runs on Windows with Java and Python and nothing else

### Story 7.12: Start a project from the agent's menu

As an Operator,
I want the agent to build the Knowledge Base from wherever my export is, and to prepare every subject area,
So that a new project starts from the menu, without my copying the export into place or typing the commands.

**Acceptance Criteria:**

**Given** the menu item "Create the Knowledge Base"
**When** I choose it
**Then** the agent asks where the repository export (MDS XML) and the Web Catalog are, in one message; either half may be missing, but not both
**And** it never asks the estate's name: it keeps the name of the Knowledge Base already there, so that citations stay valid, or uses `estate` (owner, 2026-12-11)
**And** a path that does not exist, or a repository given as a binary `.rpd` file, is refused with what to do (the `.rpd` must first be exported as MDS XML), before anything runs

**Given** the two folders I named
**When** the agent builds the Knowledge Base
**Then** it runs `extract` with `--rpd <folder>` and `--catalog <folder>` (new options: the halves are read where they are, nothing is copied; the estate is still one run, so AD-7 holds) and `--out knowledge/full/csv`, then `python tools/kb.py load`, and shows the tables and rows written and any recorded problems
**And** the repository folder may be the one holding `oracle/bi/server/base/` or that `base` folder itself
**And** an existing Knowledge Base is replaced only after I say yes

**Given** the menu item "Prepare the subject areas"
**When** I choose it
**Then** the agent runs `python tools/kb.py slice --all`, which cuts one database per subject area under `knowledge/areas/`, then `python tools/kb.py areas`, and shows each subject area with its folder name and size, and offers "Take stock of the estate" next

**Given** the menu, the BMad menus and the test that keeps them in step
**When** the two items are added at the top, in the order of the work
**Then** "Load the Knowledge Base" is folded into "Create the Knowledge Base", every item number the agent's file refers to is renumbered, and the parity test passes

### Story 7.13: The team's own rules for the design

As an Operator,
I want to write down our target platform, naming conventions and type rules once, in a place the agent reads,
So that every design follows them, and nobody has to repeat them in each request.

**Acceptance Criteria:**

**Given** the folder `custom_instructions/` at the top of the project, with a README saying which skill reads which file
**When** the team edits `custom_instructions/to-be-design.md` (target platform; naming conventions; types; views and stored-procedure logic)
**Then** "Design a subject area" and "Design a tab" read it before writing, follow every rule that is set, and keep their platform-neutral behaviour, OBIEE's names and the neutral types, for every rule marked "not set yet"
**And** the design's opening names the file and says which of its sections were applied

**Given** a design written with those rules
**When** it is reviewed
**Then** the review checks each new name and type against the rules that were set, and logs a departure as a finding

**Given** what is known on 2026-12-11 (Azure, medallion, gold filled by PySpark, not Databricks)
**When** the folder is created
**Then** that is written in, and every other rule is "not set yet", naming the question sent to Data Engineering

**Given** the owner's rules of 2026-12-12, written into `custom_instructions/to-be-design.md`
**When** a subject area is designed
**Then** each new table is a reporting view over one gold table, named `vw_` and the OBIEE table's name in lower case, its columns the OBIEE column names in lower case; each view and column names the OBIEE table or column it replaces and the gold one it reads (`gold-names.csv`, or "gold name: missing", all listed in one open question)
**And** logic that the rules call heavy is not put in a view or a measure: it is listed under "Proposed for Data Engineering (to be settled with the architects)", each with what OBIEE does, the rule that makes it heavy, what reporting would then read from gold, and an open question; the architects (people) settle each

**Given** the agent
**When** a user asks it to change a rule
**Then** it edits only `custom_instructions/` and only what the user said; an existing reviewed design is not changed by it until it is designed again

### Story 7.14: moved to Epic 8

Its to-do became Story 8.1 (2026-12-12).

## Epic 8: Build the semantic layer

The semantic layer of a subject area is designed, generated, deployed, compared with legacy OBIEE and signed off before any of its dashboards is designed (AD-34). Dashboards, with their look and feel, are Epic 9. Built on Architecture AD-31 to AD-34 and PRD section 4.7a.

**Decided by the owner (2026-12-11 and 2026-12-12):**

- Reporting only, not data engineering. The gold layer is assumed always there: like-for-like tables and columns of OBIEE's database tables, under gold names.
- Users will build their own reports on the new models, so the design covers the whole subject area, each item marked as used by a migrated tab or not.
- A dashboard reads only the semantic model; the model reads only reporting views; a view reads one gold table. Views are reporting's, named by `custom_instructions/to-be-design.md`; the design names old, new and gold.
- Heavy logic goes to Data Engineering, settled with the architects; the design only proposes.
- No separate technical design document: DAX goes into the shared design.
- Figures are equal only when exactly equal; both sides read the same data.
- Order: deploy the semantic layer, compare it with legacy and sign it off, then build the dashboards.
- Power BI best practices are followed and checked.
- The developer's menu has the semantic-layer items, each named as being for the semantic layer.

### Story 8.1: A design to build from

As an architect,
I want the shared design to cover the whole subject area, with reporting views over gold, DAX for every measure and security rule, and the heavy logic proposed to Data Engineering,
So that a tool can generate the semantic layer from it without guessing.

**Acceptance Criteria:**

**Given** a subject area
**When** its shared design is written
**Then** it covers every row of the subject area, not only the used rows: `check-doc` takes every row as required, no unit is skipped for having 0 used rows, and every item carries `Used by a tab: yes` or `no`
**And** each new table is a reporting view (rules of `custom_instructions/to-be-design.md`), naming the OBIEE table or column, its own name and the gold one from `gold-names.csv` ("gold name: missing" otherwise, all in one open question)

**Given** a measure (`M`) or a security rule (`S`)
**When** it is written
**Then** it carries its DAX expression (a measure) or DAX row filter (a rule) as an indented block under its proposal, following `references/power-bi-practices.md`; the opening states the storage mode, or an open question; `check-doc` reports an `M` or `S` without one

**Given** logic the team's rules call heavy
**When** the design meets it
**Then** it is a proposal under "Proposed for Data Engineering (to be settled with the architects)", not a view or a measure, and the review logs one that is missing

**Given** the dummy-data skill
**When** it reads a design with views
**Then** it uses the view names and view column names

### Story 8.2: Gold names

As Data Engineering,
I want one list per subject area of every OBIEE table and column the semantic layer needs, to fill in with its gold name,
So that the design and the view scripts can name what they read.

**Acceptance Criteria:**

**Given** "Prepare the subject areas"
**When** it runs
**Then** `python tools/kb.py gold-names --all` writes `artifacts/subject-areas/<area>/gold-names.csv` for each subject area: `obiee_table`, `obiee_column`, `used_by_tab`, `gold_table`, `gold_column`, one row per database table and column of the subject area, sorted
**And** a rerun keeps every gold name already filled in, adds new rows, and marks rows that are gone (`used_by_tab` = `gone`) without deleting them
**And** a gold name filled in for a table and column in one subject area's file is copied into every other file that lists it, and two different names for the same column are reported as a conflict (exit 3), never chosen between

### Story 8.3: The view scripts

As a Power BI developer,
I want one view script per reporting view,
So that the reporting views can be created on gold as designed.

**Acceptance Criteria:**

**Given** a reviewed shared design and its `gold-names.csv`
**When** I choose "Build the semantic layer"
**Then** `python tools/kb.py build-model --area <name>` (from the checked spec of Story 8.9) writes `build/views/<view>.sql`: `CREATE VIEW` with an explicit column list, each column `<gold column> AS <view column>`, a comment naming the design item and the OBIEE table, and the light filter the design gives
**And** the SQL dialect and the schema come from `custom_instructions/semantic-layer.md` (the team's rules for building the semantic layer, asked for by the owner on 2026-12-12); until they are set, and wherever a gold name is missing, the script carries a marked placeholder (`<<gold name missing: W_SALES_F.SALES_AMT>>`) and the tool lists every placeholder and exits 3
**And** a design that is not reviewed is refused (exit 2), and the same inputs always give the same bytes

### Story 8.4: The semantic model project

As a Power BI developer,
I want the semantic model as a Power BI project I can open and publish,
So that the model is built exactly as designed.

**Acceptance Criteria:**

**Given** a reviewed shared design
**When** `build-model` runs
**Then** it writes `build/model/<Area>.pbip` and `build/model/<Area>.SemanticModel/` (`definition.pbism`, `definition/model.tmdl`, `definition/database.tmdl`, `definition/relationships.tmdl`, `definition/tables/<table>.tmdl`, `definition/roles/<role>.tmdl`): one table per view, reading it in the storage mode the design gives; columns with data types; relationships; every measure with its DAX, format and description; hierarchies; every role with its row filter; display names as the design gives them
**And** every object's description names its design item, and every item of the design has its object (a count is printed, and a missing one is a finding)

**Given** the model it wrote
**When** the tool checks it against `references/power-bi-practices.md`
**Then** it reports each break (a measure without a format, a key column not hidden, a relationship in both directions without a reason, more than one date table, a numeric column that sums by itself, a view with `SELECT *`) in `build/model-check.csv`, and exits 3 when there is one

**Given** the generated folder
**When** a person opens the `.pbip` in Power BI Desktop
**Then** it opens without error; this is checked by hand in the pilot (Story 8.8), and the tool's own test checks the files' structure

### Story 8.5: The comparison with legacy

As a tester,
I want, for each test of the model's test plan, a query for OBIEE and the matching query for the deployed model, and a command that compares their results,
So that the semantic layer is proven against OBIEE before any dashboard is built.

**Acceptance Criteria:**

**Given** the subject area's reviewed test plan and its shared design
**When** I choose "Prepare the comparison with legacy (semantic layer)"
**Then** `python tools/kb.py build-compare --area <name>` writes `build/compare/TEST-<nnn>/` for each test that compares figures: `obiee.sql` (the logical SQL to run in OBIEE) and `model.dax` (an `EVALUATE SUMMARIZECOLUMNS` over the same level of detail and filters), both written by the test-plan skill into the test (`OBIEE query:`, `DAX query:`, `Keys:`) and reviewed with the plan, the tool only collecting them (changed when built, 2026-12-12: a tool cannot derive queries from the free text of a test without guessing), and `README.md` (how to run each and export the result as CSV)
**And** a test that cannot be expressed so (a security test, a row count) gets a `README.md` with the steps for a person instead

**Given** the two exported results of a test
**When** I choose "Compare the results (semantic layer)"
**Then** `python tools/kb.py compare <obiee.csv> <model.csv> --keys <columns>` matches the rows on the keys and reports every row missing on one side and every figure that is not exactly equal; exit 0 only when there is none, 3 otherwise; the result is written to `result.csv` beside them

### Story 8.6: The deployment checklist

As a Power BI developer,
I want the steps from the generated files to a model in use, for my subject area,
So that nothing is forgotten when the semantic layer is deployed.

**Acceptance Criteria:**

**Given** a built subject area
**When** I choose "Show the deployment checklist (semantic layer)"
**Then** `build-model` has written `build/DEPLOY.md`: run the view scripts; open the `.pbip` and publish it, or commit it to the workspace's Git integration; connect the model to the views and set refresh by its storage mode; put the Entra ID groups into each role (one line per role, the group from `custom_instructions/` or "to be given"); give Build permission to the users who build their own reports; endorse the model; then run the comparison
**And** what `custom_instructions/` does not yet say is marked as an open point, not guessed

### Story 8.7: The developer's menu and the order of the work

As an Operator,
I want the semantic-layer steps on the developer agent's menu, and the MEPICs and the status table in the order deploy, compare, sign off, then dashboards,
So that each person finds their step and nobody builds a dashboard on an unproven model.

**Acceptance Criteria:**

**Given** the migration agent's menu and the BMad developer agent's menu
**When** this story is done
**Then** both offer "Build the semantic layer", "Prepare the comparison with legacy (semantic layer)", "Compare the results (semantic layer)" and "Show the deployment checklist (semantic layer)", each description saying it is for the semantic layer and that dashboards come next; the parity test covers the developer's menu

**Given** `status` and `references/mepic.md`
**When** a subject area's model is built
**Then** the status table shows its build files (`build: none | built | placeholders`) and the next step follows the order of AD-34; a MEPIC's stories are: describe, design, test plan, build the semantic layer, deploy it, compare it with legacy, sign it off, then for each tab its design and its report

### Story 8.8: The pilot, end to end

As the owner,
I want Pilot Sales taken through Epic 8 by Haiku as the agent,
So that the steps are proven before they are used on the real estate.

**Acceptance Criteria:**

**Given** the pilot estate
**When** the story is done
**Then** Pilot Sales has a shared design in the new form (whole area, views, DAX, gold names partly filled in by hand as Data Engineering would), reviewed in a new chat, its test plan, its build files with every placeholder listed, its comparison kit, and a `compare` run on two hand-made results (one equal, one with a difference)
**And** the trials are recorded, and the steps a person must do (opening the `.pbip` in Power BI Desktop, publishing) are listed for the owner

### Story 8.9: The AI writes the build spec, Python checks it

As a Power BI developer,
I want the build to work from a spec the AI writes from the design and Python checks against it,
So that a design edited by hand still builds, and nothing the AI reads wrong reaches the generated files.

Decided by the owner on 2026-12-12, after Stories 8.3 and 8.4 were built reading fixed lines of the design (Architecture AD-35).

**Acceptance Criteria:**

**Given** a reviewed shared design
**When** I choose "Build the semantic layer"
**Then** the agent first writes `to-be-model.spec.json` beside the design (the form in `docs/skill-conventions.md`, section 15), reading the design as a person would, then runs `python tools/kb.py check-spec --area <name>`, corrects the spec until it passes, and only then runs `build-model`

**Given** a spec
**When** `check-spec` runs
**Then** it reports (exit 3, written to `to-be-model.spec.check.csv`): an item of the design with no entry, an entry for no item, a value not found in its item's text, a value given where the design leaves it open, an open question named that the item does not name, a reference to a view, column or model table the spec lacks, a spec whose checksum or status line is not the design's; exit 0 when there is none

**Given** a spec that does not pass, or none
**When** `build-model` runs
**Then** it builds nothing (exit 2) and says to write or correct the spec; with a spec that passes, it builds from the spec alone, and the same spec always gives the same files

**Given** the pilot's reviewed design and a copy damaged as a person might (fixed lines reworded, a table's columns reordered)
**When** Haiku writes the spec for each
**Then** both specs pass `check-spec` and give the same build; a spec with one value changed by hand is refused

### Story 8.10: One shared view per logical table

As an architect designing many subject areas over the same business model,
I want one reporting view per OBIEE logical table, defined once and reused by every subject area,
So that the model reads a star schema straight from the views and the same view is never designed two ways.

Decided by the owner on 2026-12-12 (PRD FR-43, Architecture AD-36): gold through lakehouse shortcuts, Direct Lake, views on top; about 270 tables in 50 to 60 subject areas of one estate.

**Acceptance Criteria:**

**Given** a business table unit
**When** the to-be skill writes it
**Then** it writes the view, if `artifacts/shared-views/vw_<logical table>.md` does not exist yet: the gold tables of the detail source and their joins as printed, one row per mapped logical column (`| Item | Column | Type | Empty allowed | Comes from | Reads from gold |`, C01…, Comes from = OBIEE TABLE.COLUMN with the mapping's marker), the view filter if any, its own questions; in the design, the pointer `### T<nn>. vw_<name>` with `View: [view:vw_<name>]` (part `1<nnn>`) and the model table (part `3<nnn>`) with `Reads:` that one view

**Given** a database table unit
**When** the to-be skill writes it
**Then** it writes `### Gold table <NAME>` (part `8<nnn>-dbtable-….md`, under `## Gold tables the views read`): the gold table, the key, the views that read it, every column's row covered, no item identifier

**Given** a view file that already exists
**When** another subject area's design needs the same logical table
**Then** it writes only the pointer, asks no question the view file asks, and asks a difference with its printout as its own question; `check-doc` counts the view's citations as covered and reports `unknown_view`, `unknown_view_column`, `view_not_shared`, and on a view file `malformed_view`; the review reviews a view with the design it was written for

**Given** a reviewed design in the new form
**When** the agent writes the build spec and builds
**Then** each view joins its gold tables (`check-spec` checks the joins and each column's OBIEE table), and the model reads the views as before

**Given** `python tools/kb.py shared-views`
**When** it runs
**Then** it writes `artifacts/shared-views/shared-views.csv`: every view (one per business table, the table it replaces), the subject areas that read it, whether its file is written and reviewed; most shared first; and prints the suggested order of the subject areas, one at a time

**Progress, 2026-12-12:** done: the team's view rule (`custom_instructions/to-be-design.md`), the to-be layout (views per business table in `1<nnn>`, gold tables in `8<nnn>`, pointers), the view files in `artifacts/shared-views/`, the to-be skill and helper, the review checks, and `check-doc` on view files and view pointers (tested). Done since: `check-spec` and `build-model` read view files and write joined views once (`artifacts/shared-views/build/`); `shared-views` (tested). To do: the stocktake's suggestion of the next subject area, the trial.

**Given** the pilot and one larger area
**When** Haiku designs, reviews, specs and builds them in the new form
**Then** each step passes its check, and a second subject area on the same business model points to the first one's view files and writes none of them again

### Story 8.11: Compare layer by layer

As the reporting team proving the new semantic layer against OBIEE,
I want gold, the views and the semantic model compared each on its own, in order,
So that a difference is found in the layer that causes it, not as a wrong total at the end.

Decided by the owner on 2026-12-12 (PRD FR-44, Architecture AD-37). Builds on Story 8.5 (the comparison kit) and Story 8.10 (shared views).

**Acceptance Criteria:**

**Given** a subject area with a checked build spec and `gold-names.csv`
**When** I run `python tools/kb.py build-compare --area "<area>"`
**Then** it writes, for each database table its views read, `build/compare/gold/<TABLE>/profile-obiee.sql` and `profile-gold.sql` (one row per column: column, rows, empty, distinct, smallest, largest, sum for numbers) with a README saying how to run and compare them (`compare --keys 1`); a missing gold name is a marked placeholder

**Given** a design that wrote a view
**When** the test-plan skill writes the plan
**Then** the plan has one test for that view (`Compares:` names it): an `OBIEE query:` in logical SQL selecting the business table's non-measure columns shown to report authors, and an `SQL query:` selecting the same columns DISTINCT from the view, in the same order; a plan whose design only points to a view names the test that the other plan holds; `build-compare` writes `obiee.sql`, `view.sql` and a README with `compare --keys <all columns>`

**Given** the comparison README
**When** a person reads it
**Then** it lists the layers in order (gold, views, semantic model) and says to compare a layer once the one below matches

**Given** hand-made exports for the pilot
**When** they are compared
**Then** a profile that differs shows at gold, rows that a join drops show at the view test, a measure that differs shows only at its measure test

### Story 8.12: Views first, one view at a time

As the reporting team,
I want every reporting view written, reviewed and proven by its data before any subject area is designed, one view per helper,
So that designs only point to views, can run in parallel, and nobody has to sign two hundred views by hand.

Decided by the owner on 2026-12-12 (PRD FR-45, Architecture AD-38), after the shared-views trial on VY and VY-Actual.

**Acceptance Criteria:**

**Given** the Knowledge Base and the subject areas in scope
**When** the agent runs "Write the views"
**Then** it starts one helper per view not yet written, two or three at once, each writing `artifacts/shared-views/vw_<name>.md`, and `open-questions/vw_<name>.md`; the view file's column table maps each view column to its logical column; names follow `custom_instructions/naming-conventions.md`; each view passes `check-doc`; an interrupted run resumes from `views.progress.csv`

**Given** written views
**When** the agent reviews them
**Then** one helper per view, in a fresh context, corrects and logs it and sets its status line; no person signs the design

**Given** a reviewed view whose blocking questions are answered
**When** the helper writes a view
**Then** it writes four files, `vw_<name>.md` (the description, no SQL), `vw_<name>.sql` (the CREATE VIEW over gold with comments: what it replaces, each column's logical column and old source, each join's kind, its open questions), `vw_<name>.test.sql` (OBIEE's query and the view's) and `open-questions/vw_<name>.md`; a view whose gold names are missing is not written but recorded as blocked

**Given** both layers of a view match
**When** the result is recorded
**Then** the view file says `Data confirmed: <date>`, and `build-model` builds a subject area only on confirmed views

**Given** a subject area's design
**When** a business table has a reviewed view
**Then** the design only points to it; when it has none, the design stops and says to write the views first

**Given** the trial's findings
**When** this story is done
**Then** a view of a table defined by SQL carries the query in the view file, and the naming rules apply to view columns, so a measure and a view column cannot share a name

**Progress (2026-12-12):** amended twice by the owner after the trial (AD-38, amendment): the helper writes the description, the SQL with the real gold names, the test and the questions; no gold name, no view (blocked); no mapping CSV, no `build-views`, no `gold-names --views`. Tools: `tools/kb_views.py` (the check of the four files, as `malformed_view` of `check-doc`), `check-spec`'s `view_not_confirmed`, `build-model` no longer writes shared views. Skills: `obiee-to-be/references/write-a-view.md`, `obiee-migration-agent/references/write-the-views.md` (menu item 21, architect `OI`), `obiee-review/references/view.md`; the design only points; the test plan does not test views. Team rules: `naming-conventions.md` (new), `to-be-design.md`; pilot copies updated. First trial (VY-Actual, the earlier form): 3 of 4 views written and reviewed by helpers, one checker bug found. To do: trial of the final form.

### Story 8.13: Our own agents, copies of BMad's

As the reporting team,
I want our own agents, each a copy of one of BMad's with all its skills and our migration steps for its role, named after Baahubali characters,
So that there is one way in, the agents are ours to shape, and BMad's own files stay untouched.

Decided by the owner on 2026-12-12 (Architecture AD-39).

**Acceptance Criteria:**

**Given** the project
**When** I open Kattappa (analyst), Sivagami (architect), Bhallaladeva (product manager) or Baahubali (developer), in Copilot or Claude
**Then** it greets me by its name, and its menu has everything its BMad original's menu has and the migration's steps for its role; choosing a step runs it from the skill `obiee-migration`

**Given** the repository
**When** this story is done
**Then** there is no `obiee-migration-agent` and BMad's agents carry none of our steps; every step is on one of our agents' menus (a test); the README, the status tool and the plan name our agents

### Story 8.14: MEPICs for development only, written by BMad's method

As the reporting team,
I want a MEPIC only for development (one per subject area's semantic layer, one per dashboard's screens), written by a copy of BMad's create-epics-and-stories, and Baahubali to do its stories,
So that a big build is split into chunks the way BMad splits any development, and each story leaves a story file with what was done and proven.

Decided by the owner on 2026-12-12 (PRD FR-32, amended).

**Acceptance Criteria:**

**Given** a subject area whose design and test plan are reviewed (or a dashboard whose subject areas are signed off and tabs designed)
**When** Bhallaladeva writes its MEPIC
**Then** the skill `obiee-mepic` (BMad's create-epics-and-stories copied whole, with a section mapping its inputs: design items as requirements, the team's rules as NFRs, the build as architecture, FSDs as UX, test-plan tests in the acceptance criteria) writes `mepic.md` in the subject area's (or dashboard's) folder, beside the design, test plan and generated code, with the stories (S1, S2…) decided with the user, none fixed in advance; `status` finds it there and shows "stories done"; views, documents, deploying and sign-off are not stories

**Given** a MEPIC's story
**When** I ask Baahubali "Do a MEPIC story"
**Then** he writes its story file when he starts it, builds only what it covers, ticks only what a check or test shows, fills in notes, questions, review log and verification, and sets it to review; he never sets done

**Given** the menus
**When** this story is done
**Then** CE is off Bhallaladeva's menu, BMad's code items off Baahubali's, and "Do a MEPIC story" on Baahubali's (a test)

**To do inherited from Story 7.14**, all part of the stories above:

1. **Whole subject area.** The shared design covers every row of the subject area, not only the used rows: `check-doc`'s required rows, the to-be skill's steps (no unit skipped for 0 used rows), "Left out" reduced to what is deliberately not carried; every item carries `Used by a tab: yes | no`. Change AD-30 and conventions section 14.
2. **`gold-names.csv` from "Prepare the subject areas".** One file per subject area, `artifacts/subject-areas/<area>/gold-names.csv`: `obiee_table`, `obiee_column`, `used_by_tab`, `gold_table`, `gold_column`; the tool fills the first three for every database table and column of the subject area, Data Engineering the last two. A rerun adds new lines and keeps every gold name filled in; a gold name given for a table and column in one subject area's file is copied into the others. A Python command (`gold-names`) with tests; the agent's item 2 runs it.
3. **Reporting views in the design** (rules done in `custom_instructions/` and in the to-be skill's layout): check them in a trial; one open question "Gold names to fill in" listing every missing gold name in the CSV's form.
4. **"Proposed for Data Engineering"** (part `7900`, done in the layout and the review): check it in a trial on logic the rules call heavy.
5. **DAX in the shared design.** Each measure (`M`) gets its DAX expression, a proposal to be signed, beside the OBIEE formula it replaces; each security rule (`S`) its DAX row filter; the opening a line for the storage mode (from `custom_instructions/`, or an open question). Decide the form: a proposal is never between backticks, so DAX is an indented block under its proposal; `check-doc` checks that every `M` and `S` has one.
6. **The report half of a tab's design.** After the fields: pages, and per visual its type, fields (by the tab's field ids and the model's items), sort and interactions; slicers and filters replacing OBIEE's prompts and filters (by `P` items); drill-through. Layout and formatting are left to the style guide. `check-doc` checks that every field appears in a visual or is listed as not shown, with a reason.
7. **Test plans** test the DAX measures and the visuals against OBIEE's figures, exactly equal, both reports reading the same data (question 21 of the list of questions to ask).
8. **Dummy data** uses the view names and view column names.
9. **Docs:** conventions section 14, README, the agent's menu descriptions, ARCHITECTURE-SPINE (AD-30, the target), PRD open question 2.
10. **The order of the work follows.** A MEPIC's stories put the model first: design, build, deploy, test and sign off the subject area's model, then its tabs. The model's test plan proves it against OBIEE without any Power BI report: each measure, hierarchy and security rule against the figures of OBIEE's own analyses (the existing reports, or a query of the same columns), so that it can be signed off before the dashboards. `status` and `references/mepic.md` change to match.
11. **The pilot**, designed again end to end with Haiku as the agent: Pilot Sales (whole area, views, DAX, gold names missing), both tabs with their report half, the test plans; reviews in a new chat; the trials recorded.

**Waits on the answers** to the list of questions to ask (kept out of git): the platform that holds gold (the views' SQL), the storage mode, where views live, the gold names, the Entra ID groups. Until then the generated files carry marked placeholders.

## Epic 10: The dry run, to iron out issues

The owner runs the whole workflow from a clean project, as a user would, following `docs/how-to-execute-the-workflow.md`, and every issue found is fixed as it is found. The stories are added as the run goes; none is planned ahead. The findings, with what was done about each, are in `documents/implementation-artifacts/dry-run-2026-12-13.md`.

The estate is the `bi-analytics-2013` repository with the sample Web Catalog (`sampleapp-v607`), on Linux. The two parts come from different OBIEE systems, so no report column links to the repository: they are put together to show that a Knowledge Base is built from both, not to try the dashboards.

### Story 10.1: The guide to executing the workflow

As the reporting team,
I want one page that takes a person through the workflow step by step, with the commands to type,
So that someone who did not build the tools can run a migration.

**Acceptance Criteria:**

**Given** `docs/how-to-execute-the-workflow.md`
**When** a step of the dry run is done
**Then** the guide has that step for Windows (the Command Prompt, `python`, the jars already built): what to do, the commands, what they print and what it means, with the real output of the dry run

### Story 10.2: Small fixes found in the dry run

As the reporting team,
I want each small issue the dry run finds fixed straight away, without a story of its own,
So that the run keeps moving and every fix is still recorded.

A fix is small when it changes a few lines and no table, document layout or step. Each is listed here, with its finding in `documents/implementation-artifacts/dry-run-2026-12-13.md`; a bigger one gets a story of its own.

**Acceptance Criteria:**

**Given** a small fix
**When** it is made
**Then** it is listed below, the build passes, and the guide and the README say the same as the tools

**The fixes:**

1. **The skill tests follow AD-39** (finding 1, done 2026-12-13). `SkillCopiesTest` expects our four agents, `obiee-migration` and `obiee-mepic` and no `obiee-migration-agent`, and a Copilot agent file for each of our agents. The copies of BMad skills may keep BMad's activation (`uv run` of BMad's resolver, which has its fallback); no other skill may.
2. **The estate name is never asked for** (finding 3, done 2026-12-13). With no `--estate`, `extract knowledge/input` and `extract --rpd ... --catalog ...` name the estate `estate` (not `input`, and not refused); an estate folder still takes its own name. `--estate` is gone from the README, the skills and the guide.
3. **One file of rules for the views, open to the team's own sections** (finding 11, done 2026-12-13). `custom_instructions/naming-conventions.md` is replaced by `create-logical-layer.md`: what a view is (moved from `to-be-design.md`, "Reporting views", which now points to it), where the views are created, the naming conventions of views and their columns, and "More rules" for sections the team adds (a schema to create in, say). The view helpers read it in full. The names of the semantic model moved to `semantic-layer.md`, "Names in the semantic model". The skills, the README, the PRD (FR-45) and AD-38 follow; the pilot estate's copy too.
4. **Sivagami's menu says what each item is for** (owner, 2026-12-13). Two steps are renamed so that their scope shows: "Write the views" is "Write the views of a subject area", "Write a test plan" is "Write a test plan for a subject area or a tab"; the skills, `status`, the README, `custom_instructions/` and the guides follow.
5. **No design while the as-is document has an open question** (owner, 2026-12-13). "Design a subject area" stops, as it does for a draft, while `as-is.md` holds a question under "Open questions", and lists them; they are answered and taken in first (steps 6b of the guide).

### Story 10.3: Read what the dry run found missing from the repository

As the reporting team,
I want the parts of the repository a migration needs, and that `unparsed.csv` showed the jar leaving out, in the Knowledge Base,
So that the variables, hierarchies, sort orders, roles and report links are complete before a subject area is described or designed.

Finding 6 of the dry run. Asked for by the owner on 2026-12-13.

**Acceptance Criteria:**

**Given** an init block with queries for several database types (`DBMapItem`)
**When** the estate is extracted
**Then** a new table `init_block_queries` has one row per database type: the init block, the database type as written, and the query exactly as written; `init_blocks` gains `predecessor_ids` (the blocks that must run first, a list) and `description`

**Given** a dimension
**When** it is extracted
**Then** `logical_levels` gains `column_ids` (every logical column the level holds, a list, in source order) and `preferred_drill_level_ids` (the levels of other dimensions a drill goes to, a list)

**Given** a logical column with a custom sort order
**When** it is extracted
**Then** `logical_columns` gains `sort_column_id`, the logical column it is sorted by

**Given** a presentation column or hierarchy renamed in OBIEE, with its old name kept as an alias
**When** it is extracted
**Then** `presentation_columns` and `presentation_hierarchies` gain `aliases`, as subject areas and presentation tables have; and a report column that names a subject area, table or column by an alias links in `report_lineage` as it does by the name

**Given** a role (`Group`)
**When** it is extracted
**Then** a new table `roles` has one row per role: name, display name, description and `child_role_ids` (the roles nested inside it, a list)

**Given** a variable
**When** it is extracted
**Then** `variables` gains `description`

**Given** the change
**When** it is done
**Then** each new table and column has its meaning in the schema; `unparsed.csv` no longer lists what is now read; the comparison with the first attempt lists the additions as deliberate differences; every test passes, with a test for each addition

### Story 10.4: A clean slate for a new export

As the Operator,
I want one command that empties the project of the last export and what was made from it,
So that a new export is never mixed with files of the old one, and I need not know which folders to clear.

Asked for by the owner on 2026-12-13 (finding 7 of the dry run).

**Acceptance Criteria:**

**Given** `python tools/kb.py reset`
**When** it runs without `--yes`
**Then** it lists what it would delete, folder by folder with the number of files, deletes nothing, and says how to go on

**Given** `python tools/kb.py reset --yes`
**When** it runs
**Then** it deletes everything in `knowledge/input/rpd/` and `knowledge/input/catalog/` except the notes `PUT-THE-EXPORT-HERE.md`, and the folders `knowledge/full/` and `knowledge/areas/`; it keeps `knowledge/schema.md` (the same for every estate), `custom_instructions/` and `artifacts/`

**Given** `--artifacts` as well
**When** it runs
**Then** `artifacts/` is listed too, and deleted only with `--yes`: it holds people's work (answers, reviews, gold names from Data Engineering)

**Given** a project that is already clean
**When** `reset` runs
**Then** it says there is nothing to delete and exits 0

### Story 10.5: BI Publisher reports counted, out of scope

As the reporting team,
I want every BI Publisher report and data model in the catalog listed and counted, and nothing else done with them,
So that the customer sees how many there are and plans their move to paginated reports separately (PRD section 6, decided 2026-12-13).

Finding 9 of the dry run: the sample catalog holds 79 reports (`.xdo`) and 118 data models (`.xdm`), whose files today show up in `unparsed.csv` as about 150 rows of unmodelled types, templates and images.

**Acceptance Criteria:**

**Given** a catalog folder whose decoded name ends in `.xdo` (a BI Publisher report) or `.xdm` (a data model)
**When** the estate is extracted
**Then** it is one row of `unparsed.csv` with the kind `out_of_scope`, the type `BI Publisher report` or `BI Publisher data model`, its catalog path as the detail and the number of its files as the occurrences; the files inside it are not reported again as unmodelled types or as files that are not catalog objects

**Given** the stocktake
**When** it is written
**Then** it has a section "Out of scope: BI Publisher" with the number of reports and data models, by top-level catalog folder, saying they move to Power BI paginated reports as a separate piece of work; an estate with none says so

**Given** the change
**When** it is done
**Then** the schema's meaning of `unparsed.kind` names `out_of_scope`; the comparison with the first attempt explains the changed rows; every test passes

### Story 10.6: The table-lineage sheet, for the estate and for each subject area

As the people planning the migration,
I want the table-lineage sheet (subject area, presentation table, logical table, its source, physical alias and original, intermediate view, final table) for the whole estate and for each subject area, as part of preparing the subject areas,
So that each subject area's chain to the database is one file.

Asked for by the owner on 2026-12-13, after the POC-RPD handout `estate/analysis/table-lineage.csv`. The sheet is derived from the Knowledge Base, so it is a file, written again each time, never a table of the database. It is one predefined query, `tools/queries/table-lineage.sql`, run by the Python tool; the jar `table-lineage.jar` stays for handing over, and the two give the same bytes.

**Acceptance Criteria:**

**Given** `python tools/kb.py table-lineage --all`
**When** it runs
**Then** it writes the whole sheet to `knowledge/full/derived/table-lineage.csv` and one sheet per subject area to `knowledge/areas/derived/<area folder>.table-lineage.csv`, each with that subject area's rows only, in a folder of their own beside the Knowledge Base's CSV files and databases (the owner: not mixed with them); `--area "<name>"` writes that subject area's sheet only

**Given** the same Knowledge Base
**When** the sheet is written by the tool and by `table-lineage.jar`
**Then** the two files are the same bytes (a test, on the hand-made estates and on the public samples when present)

**Given** the guide and Kattappa's "Prepare the subject areas"
**When** the subject areas are prepared
**Then** the guide has it as step 3a, and the agent's step runs it after `slice --all`

### Story 10.7: What becomes of the physical layer, and the decisions deferred to Data Engineering

As the reporting team and Data Engineering,
I want the migration to say what becomes of each kind of OBIEE physical table (database table, database view, opaque view, alias), and the "Write the views" step to hand Data Engineering one list of what it must decide or build,
So that nothing in the physical layer is missed or named twice, and Data Engineering gets one list instead of notes buried in each view.

Found in the dry run (finding 10), 2026-12-13. **A to-do while the owner decides (not built yet).**

**What each kind becomes (proposed, for AD-40):**

| OBIEE physical layer | After the migration |
|---|---|
| Database table | A gold table, like-for-like |
| Database view (a view in the source database; to OBIEE an ordinary table) | A gold table (its result landed) or a gold view: Data Engineering's choice |
| Opaque view (SQL in the repository, `table_type` `select`) | Its SQL rewritten over gold in the reporting view; when heavy (`to-be-design.md` rules), a candidate for Data Engineering to build as a gold table |
| Alias | Nothing of its own: the view reads the original's gold table; a table playing two roles is settled in the design |

**To do:**

1. **Architecture:** AD-40, "What becomes of the physical layer", with the table above; AD-31 corrected to AD-36 (a view per logical table, reading its detail source's gold tables, joined; not "one gold table", not "per database table").
2. **Team rules** (`custom_instructions/to-be-design.md`, "What goes to Data Engineering"): opaque views, database views and aliases as above; candidates are collected by "Write the views" and handed over once, when every view is written.
3. **"Write the views"** (`skills/obiee-migration/references/write-the-views.md`, `skills/obiee-to-be/references/write-a-view.md`): the helper applies the heavy-logic rules to an opaque view's SQL; a candidate makes the view provisional (it reads the detail tables meanwhile, with the logic in the view, or is blocked when that cannot be done) and is written to one list, `artifacts/shared-views/deferred-decisions-data-engineering.md`: per entry the view, the OBIEE source with its marker, what OBIEE does (quoted exactly), the rule, what the view reads meanwhile, and the decision (empty until settled). Entries also for aggregate sources, for missing gold names (the blocked views) and the question on database views. The step's report gives the list and its counts.
4. **The to-be design** points to that list, as it points to the views, and shows the entries that touch its subject area; it does not make the list.
5. **Gold names:** a column `kind` (`table`, `alias of <table>`, `view: SQL in the repository`, with the view's SQL); an alias takes its original's gold name by itself; the tables an opaque view reads are listed as far as the Knowledge Base names them; the guide asks Data Engineering which tables are views in their database.
6. **The guide and the README** follow.

### Story 10.8: One folder per view

As the reporting team,
I want each reporting view's files in a folder of its own,
So that `artifacts/shared-views/` stays readable with hundreds of views, and everything about one view is together.

Found in the dry run (finding 12), 2026-12-13: seven views of `SH - SALES` left 38 entries in `artifacts/shared-views/` (five files a view at the top, a sixth in `open-questions/`). Asked for by the owner.

**The layout:**

```
artifacts/shared-views/
  shared-views.csv, views.progress.csv
  vw_<name>/
    vw_<name>.md, vw_<name>.sql, vw_<name>.test.sql
    open-questions.md
    vw_<name>.md.review.csv, vw_<name>.md.check.csv
```

**Acceptance Criteria:**

**Given** "Write the views of a subject area" writes or reviews a view
**When** it is done
**Then** the view's files are in `artifacts/shared-views/vw_<name>/`, its questions in `open-questions.md` there, and nothing of it at the top of `artifacts/shared-views/`

**Given** the tools that read views (`check-doc`, `shared-views`, the design's check, `check-spec`, `build-model`, `status`)
**When** they look for a view
**Then** they read it from its folder; a design's `[view:vw_<name>]` still names the view

**Given** views written in the old layout
**When** `python tools/kb.py shared-views` runs
**Then** it moves them into the new one (each file to its folder, `open-questions/vw_<name>.md` to `vw_<name>/open-questions.md`), says what it moved, and changes no content

The skills, the README, the guide, the architecture (AD-36, AD-38) and the tests follow.

### Story 10.9: Missing or repeated rows of a fact are caught

As the reporting team, I want a view's data test to catch rows lost or repeated, so that a wrong join or a fact with no key cannot pass the comparison.

From the dry run, findings 40 and 42: `vw_sales.test.sql` compares distinct rows on the view side only, SALES has no key and may repeat rows, and no test counts rows. To do: the view test of a fact compares counts of rows per combination (or no `DISTINCT` on either side); the test plan has a row-count test for a fact with no key; the write-a-view and test-plan skills say so.

### Story 10.10: The build reads every choice from the spec and decides none

As the developer, I want the build to take the date key, sort-by columns, display folders, summarising and visibility from the checked spec, so that the model is what the design says, and a question left open stays open.

From the dry run, findings 54, 58, 59, 60 and 53. To do: the spec form carries the date table's key, sort-by column, display folder, summarise and an open visibility (`null`), and the model column's name apart from the name report authors see; `build-model` writes them and hides nothing by its own rule; the design writes the proposed cardinality in the relationship row, as a proposal; the model check reports a relationship whose two sides differ in type; a shared view's script follows the build settings (schema, SQL).

### Story 10.11: The stories of a MEPIC can be built before the comparison

As the developer, I want a story to reach review when it is built and checked, with its comparison a criterion of sign-off, so that a MEPIC is not done one deploy at a time.

From the dry run, findings 45, 51, 52, 56, 61. To do: `do-a-story.md` lets a story reach review on its build and checks, the comparisons gathered before sign-off; `build-compare --partial` (never overwrites the partial check, writes the gold profiles); the build settings asked for before a MEPIC; who reviews a story; `DEPLOY.md` without roles or views that do not exist; when `build-compare` runs again.

### Story 10.12: `status` follows the subject area's own work

As the product manager, I want "Show where everything stands" to count views, gold names, the as-is, the design, the test plan and the MEPIC of each subject area, and to suggest those steps before its tabs, so that the next step it names is the right one.

From the dry run, findings 14, 47, 48. To do: `status` reads the views (written, reviewed, data-confirmed) and the gold names; a subject area no tab uses is still designed; `shared-views` shows `data_confirmed`.

### Story 10.13: Helpers that cost less and agree with each other

As the reporting team, I want the helpers of the as-is, the design and their reviews to write their own part, cost less, and settle a recurring question once, so that a subject area costs a fraction of today's tokens and reads as one document.

From the dry run, findings 15, 16, 17, 22, 30, 33. To do: a helper writes its own part file, checked by the coordinator with `check-doc --unit`; a result missing only its end line is accepted when the part checks; units with nothing to cover are written by the coordinator; a shorter brief; a list of recurring corrections and questions handed to every helper of a run; the review's steps 4 and 5 with a helper.

### Story 10.14: Answers, findings and reviews follow one rule in every document

As an analyst, I want taking in answers, closing findings and reviewing to work the same for an as-is, a design and a test plan, so that nothing is left saying "open question" after its answer.

From the dry run, findings 13, 21, 23, 24, 25, 26, 27, 35, 41. To do: an as-is with answers becomes "changed since review", and the answer changes every section it bears on, the summary included; where a finding's closing is stated; a marker for an as-is answer in the design; a way in for a change the leads ask that no question covers; one rule for batches with helpers; the review reference of a design and of a plan says which mechanics apply.

### Story 10.15: The skills' rules brought in line with what they write

As the reporting team, I want the skills, the conventions and the checks to describe the same documents, so that no agent works from an out-of-date rule.

From the dry run, findings 18, 19, 20, 28, 29, 31, 32, 34, 36, 37, 38, 39, 43, 49 (small, gathered in one story). To do: the joins printout gives types or the layout drops them; one wording for what a document could not see; a rule for a subject area with no OBIEE measure, and for a test of a measure that replaces a field; the helper brief allows two parts; one place for the storage mode, and the to-be inputs list `create-logical-layer.md`; `used` without the 100-row stop; `docs/skill-conventions.md` section 14, review check 10 and the `build-compare` README brought up to date; leftovers of the old MEPIC model removed.
