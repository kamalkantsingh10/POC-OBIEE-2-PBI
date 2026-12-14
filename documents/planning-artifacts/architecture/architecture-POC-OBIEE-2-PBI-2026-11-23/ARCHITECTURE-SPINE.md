---
name: 'POC-OBIEE-2-PBI phase 1'
type: architecture-spine
purpose: build-substrate
altitude: feature
paradigm: 'pipes and filters over files and one database; code fetches and checks, the AI reasons'
scope: 'The jar (extract, fsd-text), the Python tools over one SQLite Knowledge Base (load, query, slice, checks), and the skills (as-is, trace, to-be, test-plan, review, ask), started from the BMad agents'' menus, that describe an estate, design its replacement, plan its testing and answer questions about it'
status: draft
created: '2026-11-23'
updated: '2026-12-11'
binds: [FR-1, FR-2, FR-3, FR-4, FR-5, FR-6, FR-7, FR-8, FR-9, FR-10, FR-11, FR-12, FR-13, FR-14, FR-15, FR-16, FR-17, FR-18, FR-19, FR-20, FR-21, FR-22, FR-23, FR-24, FR-25, FR-26, FR-27, FR-28, FR-29, FR-30, FR-31, FR-32, FR-33, FR-34, NFR-1, NFR-2, NFR-3, NFR-4, NFR-5, NFR-6, NFR-7, NFR-8]
sources:
  - documents/planning-artifacts/prds/prd-POC-OBIEE-2-PBI-2026-11-23/prd.md
  - documents/planning-artifacts/migration-plan.md
  - documents/planning-artifacts/briefs/brief-POC-OBIEE-2-PBI-2026-11-22/brief.md
companions: []
---

# Architecture Spine — POC-OBIEE-2-PBI phase 1

Rewritten on 2026-12-11. It states only the current design. The version of 2026-11-23 is in `documents/archive/2026-11-23/`. Decisions keep their numbers, AD-1 to AD-28, because code and tests refer to them; where a decision's rule changed, the rule here is the one that holds, and the last section lists what that means for code already built.

Lines marked `[ASSUMPTION]` need Kamal's yes or no.

**Reference implementation.** The extractor is a port of the first attempt's Python extractor. `docs/port-guide/` records what that program reads, the tables and columns it writes, and its rules. Where this spine and the port guide differ, this spine wins.

## Design Paradigm

**Three parts, one direction.** The jar builds the Knowledge Base. The tools load it into one database and work on that. The skills reason and write. Each stage reads files or the database and writes files; no stage calls another, and the operator, through the agent, runs them in order.

**Code fetches and checks; the AI reasons.** No program works out an answer. A program builds, fetches what it was asked for, or checks what a skill wrote. Which tables to read, which links to follow and what the rows mean is decided by a skill, from the Knowledge Base's own schema.

**Shared once, particular per tab.** What every report on a subject area needs is described and designed once, under the subject area. A tab holds only its own fields.

```mermaid
flowchart LR
    subgraph inputs[Inputs]
        E[knowledge/input: rpd + catalog]
        F[FSD .docx, for a tab that changes]
    end
    subgraph jar[The jar - Java, no AI]
        X[extract]
        T[fsd-text]
    end
    subgraph tools[The tools - Python and SQL, no AI]
        L[load]
        SL[slice]
        Q[sql, find]
        U[units, unit]
        ST[stocktake, status, tab-matches]
        C[checks]
    end
    subgraph skills[Skills - Copilot or Claude]
        AI[as-is]
        TR[trace]
        TB[to-be]
        RV[review]
        AK[ask]
    end
    E --> X --> CSV[(knowledge/full/csv)] --> L --> DB[(knowledge/full/kb.sqlite)]
    DB --> SL --> AR[(knowledge/areas/AREA.sqlite)]
    DB --> Q
    DB --> ST
    AR --> U
    U --> AI --> AD[as-is.md]
    AD --> TB
    U --> TB --> TM[to-be-model.md]
    ST --> M[matches.csv]
    F --> T --> TR --> M
    Q --> TR
    M --> OP{{Operator confirms}} --> D[decisions.csv]
    D --> TB --> TT[to-be-tab.md]
    OQ{{Operator asks}} --> AK
    Q --> AK --> RR[research report]
    AD --> C
    TM --> C
    TT --> C
    RR --> C
    C --> RV
```

| Part | Where | May depend on |
| --- | --- | --- |
| Jar: command line | `obi2pbi.cli` | everything below it in the jar |
| Jar: inbound adapters | `obi2pbi.in.mds`, `obi2pbi.in.catalog`, `obi2pbi.in.docx` | `core` |
| Jar: outbound adapters | `obi2pbi.out` | `core` |
| Jar: core | `obi2pbi.core` | Java standard library only |
| Tools | `tools/` | Python standard library only, `sqlite3` included. Share no code with the jar |
| Predefined queries | `tools/queries/` | SQLite's SQL only |
| Skills | `skills/` | the tools' and the jar's commands; nothing else |

## Invariants & Rules

### AD-1 — The file system is the boundary, and each side writes only its own

- **Binds:** all FRs, NFR-3
- **Prevents:** a skill correcting extracted data in place, and the correction vanishing on the next extract.
- **Rule:** the jar and the tools never call an AI service. A skill never writes into `knowledge/`. A skill reaches the database only through the tools, which open it read-only for everything except loading and slicing. A skill that finds the Knowledge Base wrong says so in its output; the fix goes into the jar, the schema or the export.

### AD-2 — Every file has exactly one writer

- **Binds:** FR-8 to FR-16, FR-27 to FR-30
- **Prevents:** two stages overwriting each other's output.
- **Rule:** the writer of each file is fixed by the table under *Structural Seed*. A stage that needs to add to another stage's file writes its own file instead. The one shared document is a subject area's `to-be-model.md`: only the to-be skill writes it, and an addition made for a tab is recorded with that tab's name.

### AD-3 — The jar never guesses, and it finds unread content by observation

- **Binds:** FR-1, FR-2, FR-6
- **Prevents:** a file reported as fully read while some of its content was dropped.
- **Rule:** adapters read XML only through one recording wrapper. After each source file, the wrapper reports every attribute, element and text node that was present and not read; those go to `unparsed.csv`. No hand-kept list of "what we read" exists. Anything that should have been captured and was not (bad XML, a reference that does not resolve, a duplicate identifier) goes to `errors.csv`. The two files are never merged.

### AD-4 — Row identifiers are built one way

- **Binds:** FR-7, FR-10, FR-13 to FR-16
- **Prevents:** the jar and a skill naming the same row differently.
- **Rule:** `<estate>::<layer>::<qualified name>`, with layer one of `phys`, `bmm`, `pres`, `cat`. The qualified name is built from object names, parent first, joined by `.`. It is never built from a GUID, a file name, a timestamp or a hash. `<estate>` is the name given to `extract`, lower-case with hyphens. If two objects produce the same identifier, both are written and an `errors.csv` row of kind `duplicate_identifier` is added.

### AD-5 — Source text is kept exactly, in every form the source holds

- **Binds:** FR-3, FR-15
- **Prevents:** a builder keeping only the readable form of a formula and discarding the form that is authoritative.
- **Rule:** an expression is written character for character, with no trimming, by the jar, and loaded and printed unchanged by the tools. Where the source holds several forms (in MDS XML: the template, the rendered text, and the reference list), each form gets its own column.

### AD-6 — Formats are understood only in inbound adapters

- **Binds:** FR-1, FR-2, FR-9
- **Prevents:** XML or zip details spreading into lineage.
- **Rule:** `core` holds no XML, zip or file-path types. Each source format has one adapter package. A new format is a new adapter and does not change `core`.

### AD-7 — A repository and a catalog are paired only by being extracted together

- **Binds:** FR-5, FR-27, FR-28
- **Prevents:** two halves from different OBIEE instances being joined because names happen to match.
- **Rule:** the jar links report columns to presentation columns only within one estate. The link is written to its own table, `report_lineage.csv`, with a `resolution` column giving the outcome or the reason for none. `lineage.csv` holds repository lineage only. The tools never make this link themselves: the stocktake and a tab's matches read it, and state how many report columns have none. The two halves of one run are given either as `rpd/` and `catalog/` of one estate folder, or by `--rpd <folder>` and `--catalog <folder>` with `--estate <name>` (Story 7.12): the pairing is still the one run, never a match of names.

### AD-8 — One CSV contract, and a schema that travels with the data

- **Binds:** FR-1 to FR-7, FR-21, NFR-4, NFR-5
- **Prevents:** two writers producing CSV that differs in quoting, order or encoding; and a reader having to know the tables from somewhere other than the data.
- **Rule:** all CSV is written by one writer class in the jar: UTF-8 without a byte-order mark, RFC 4180 quoting, `\n` line ends, a header row, columns in a fixed declared order, rows sorted by row identifier. The output folder has a `manifest.csv` listing its tables; `load` takes the table list from the manifest, not from the directory. No time stamp appears in any table except `manifest.csv`. The Knowledge Base describes itself in three tables, generated from the same definitions the writer uses, so they cannot drift from the data: `schema_tables` (one row per table: what it is, what one row means, its key, its layer), `schema` (one row per column: its meaning, the table and column it refers to, `holds_list` set to `true` where a cell holds several row identifiers one to a line (with the table named in `references_table` when every entry is of one table), and a `note` on anything to know before joining), and `schema_watch_outs` (one row per watch-out, with the table it applies to, or `*` for one that applies across tables).

### AD-9 — A Slice is a database of its own, built from the full one

- **Binds:** FR-8, FR-13 to FR-15, FR-18
- **Prevents:** a skill wandering outside the subject area it is describing, a Slice that differs from the Knowledge Base it came from, and one reader for the Knowledge Base and another for a Slice.
- **Rule:** a Slice is a SQLite file with the tables and columns of the full database, the schema tables included, and only the rows the predefined scope queries select (AD-23): `knowledge/areas/<subject-area>.sqlite`. Only a subject area has one. It is built only from `knowledge/full/kb.sqlite`, never edited, and never built from another Slice. It records the fingerprint of the full database it was built from, and any command that opens it builds it again first when that no longer matches. The same query works on a Slice and on the full database. No CSV files are kept per Slice. What a tab needs is small (the reports on it, their columns and filters, and the columns behind them) and is given by predefined queries on the full database. A skill that writes about a subject area queries its Slice; a tab's design and the ask skill query the full database.

### AD-10 — The jar gives every part of an FSD an anchor

- **Binds:** FR-9, FR-10, FR-11, FR-16
- **Prevents:** the trace skill and the check disagreeing about which part of the FSD a Match refers to.
- **Rule:** `fsd-text` writes `fsd.md` with an anchor on every paragraph (`[p12]`) and every table cell (`[t3.r2.c1]`), numbered in document order. `fsd_items.csv` and `matches.csv` refer to the FSD only by anchor. This applies only to a tab that has an FSD.

### AD-11 — The Match table is a fixed contract, and only the operator confirms

- **Binds:** FR-10, FR-11, FR-12, FR-28
- **Prevents:** a skill or a tool confirming its own proposal, and stages reading different columns.
- **Rule:** `matches.csv` has the columns `item_id, fsd_anchor, fsd_text, row_id, confidence, basis, status`. It has one writer per tab: `tab-matches` for a tab migrated as it is (then `fsd_anchor` is empty, `fsd_text` is the field's caption on the report, `basis` is `existing report` with the report column's row identifier, and `confidence` is 100 where the jar linked the column and 0 where it did not), or the trace skill for a tab with an FSD. `status` is `proposed` or `unmatched`. `confidence` is a whole number from 0 to 100. The operator's verdicts go in `decisions.csv`, with columns `item_id, decision, row_id, note`; `decision` is `confirmed` or `rejected`, and `row_id` lets the operator correct the column. Everything after reads `decisions.csv` and uses confirmed rows only. The operator writes the file, or gives each verdict in the chat and the agent records it with `python tools/kb.py decide`, which keeps the contract and refuses what the check would fail (changed on 11 December 2026 for story 7.2: a verdict the operator speaks is still the operator's; the agent never records one of its own).

### AD-12 — One citation form

- **Binds:** FR-13 to FR-16, FR-23, FR-25
- **Prevents:** each skill citing rows its own way, which would rule out checking citations by program.
- **Rule:** a skill-written document cites a Knowledge Base row as `[kb:<row identifier>]`, placed at the end of the statement it supports, with `]` and `\` in the identifier escaped by `\`. A statement that rests on a user's answer cites `[answer:Q<n>]`, where `Q<n>` is the question's number in the document's own Answered questions section (AD-16). A tab's design cites an item of a shared design as `[model:<subject-area>#<item>]`. The tools print every row identifier already in citation form.

### AD-13 — Skills stand alone, are started from the BMad agents' menus, need three abilities, and live in both clients' folders

- **Binds:** FR-17, FR-33
- **Prevents:** a skill that works in one client and is missing or broken in the other; a skill that stops working when BMad is absent or changes; and a second set of agents doing what BMad's already do.
- **Rule:** a skill of this project is a plain skill: it depends on nothing of BMad's, not its scripts, not `uv`, not its configuration, and it installs nothing. It is put on the menu of the BMad agent whose work it is, as FR-33 lists, by an entry in `_bmad/custom/<agent-skill>.toml` that names the skill; BMad's own files are never edited, so an update of BMad keeps the menus. BMad's skills (epics and stories, building from a story, code review, architecture) are used as they are. This project's own agent, `obiee-migration-agent`, wired like the BMad developer agent (`.github/agents/obiee-migration-agent.agent.md` for GitHub Copilot, the same skill under `.claude/skills/` for Claude), carries the same menu items and stays as the fallback until BMad's agents are proven on the target system; a test fails if a skill is on one menu and missing from the other. A skill may only read a file, write a file, and run a local command. It names no client-specific tool. It hands work to helpers (sub-agents) where that makes sense and the client has them (AD-17), and every step that does so also says how to do the same work without one. Each skill is authored once under `skills/<name>/` and copied unchanged to `.agents/skills/<name>/` and `.claude/skills/<name>/`. A test fails if the copies differ, or if a skill mentions an installer or a library that does not come with Python. Each skill begins by listing its inputs and stops with a message if one is missing.

### AD-14 — A fixed set of commands, shared behaviour

- **Binds:** FR-1 to FR-9, FR-11, FR-18, FR-22, FR-25 to FR-28, FR-30, NFR-2, NFR-4
- **Prevents:** each command inventing its own flags, exit codes and clean-up rules, and a command being added that answers a question (AD-19).
- **Rule:** the jar has two commands, `extract` and `fsd-text`: the two that read a source format. Everything else is a command of the tools, run as `python tools/kb.py <command>`:

| Kind | Commands |
| --- | --- |
| Build | `load` (the database and `schema.md`), `slice` (a subject area's database), `assemble-doc`, `dummy-data` (made-up rows from a specification) |
| Fetch | `sql` (the query tool), `find` (candidates for a business term, ranked; the choice stays with the skill), `areas`, `units`, `unit` (a Slice as units of work), `tab-matches` (a tab's match table from its reports) |
| Report | `stocktake`, `status` |
| Check | `check-doc`, `check-matches`, `check-citations` |

Exit codes are the same everywhere: `0` success, `2` wrong usage, `3` the run finished and found problems (`errors.csv` not empty, a Match failed, a citation names no row). `extract` rewrites its whole output folder on each run and refuses to empty a folder that has no `manifest.csv` written by this jar. `assemble-doc` joins the section files a skill has written into the document, the same way on every operating system, and carries the Answered questions section over unchanged (AD-16). Every command prints a short summary: counts, problems, and the file it wrote.

### AD-15 — No build tool, no test library, nothing installed

- **Binds:** NFR-1, NFR-2, NFR-8
- **Prevents:** a builder adding a dependency that the target system cannot fetch.
- **Rule:** the jar is built by `build.sh` or `build.cmd`, which call `javac --release 11` and `jar`. The jar's code uses only `java.base` and `java.xml`; its tests are plain Java classes run by a small runner kept in this repository. The tools use only the Python standard library; their tests are `unittest` classes. The same build scripts run both sets of tests, and the build fails if Python is missing. The target system is Windows; both build scripts are kept working.

### AD-16 — Open questions and answers have one shape, inside the document

- **Binds:** FR-13 to FR-17
- **Prevents:** each skill asking and remembering in its own way, and a user's answer being lost or rewritten when a document is regenerated.
- **Rule:** every skill-written document ends with two sections. **Open questions:** numbered questions, each with why it matters and how to get the answer. "How to get the answer" is a concrete step the user can take: what to look at or run and where (for example a screen in the OBIEE Administration Tool, a query against a named table, a named database object's definition, or a specific document), and what to bring back. **Answered questions:** each question that has an answer, under its original number, with the answer as the user gave it and the date. The user answers in the chat; the skill moves the question from the first section to the second and writes the answer there. A question keeps its number for good. A skill never changes or removes an entry of the Answered questions section, and a regeneration carries the section over unchanged before anything else is written. Every run reads it before writing. There is no answers file. **Findings (as-is document, added 11 December 2026):** the same mechanism serves things a person must look at and close. A finding is numbered `F<n>`, stands under **Findings** until the user closes it, and then moves, under its number, to **Closed findings** with the resolution as the user gave it and the date. One command records an answer or a closing (`answer <document> Q<n>|F<n>`); `assemble-doc` carries both closed sections over; `check-doc` checks the form of both and counts them. A question asks for something the export does not hold; a finding points at something the export does hold and that looks wrong. A skill never states that a finding is a fault.

### AD-17 — Skills work in a small context, one unit at a time

- **Binds:** FR-8, FR-10, FR-13 to FR-17, NFR-7
- **Prevents:** a skill that works on a small sample and fails, or silently drops content, on a real subject area because the model's context filled up.
- **Rule:** no skill step reads a whole Knowledge Base, a whole Slice, or a whole document. The tools do the joining and cutting, from predefined queries (AD-23): `units` lists the work units of a Slice in order, and `unit <id>` prints one unit, everything about it already joined. A skill takes one unit, reads what `unit` prints, writes that unit's section by appending to the output file, and records the unit as done in `progress.csv` beside the output. It can stop and resume at any unit. Questions raised along the way are appended to the document's Open questions, never held in memory. To look something up, a skill runs `find` or `sql`, which print the total and at most a limit of rows; it never opens a CSV file or the database itself. A unit's printout is at most 400 lines; a larger unit is given in numbered parts. Skill files are short: the agent file under 150 lines, each skill under 300.
- **Helpers:** because the context is small, a skill is written to hand work to helpers (sub-agents) wherever it makes sense, and the skill text says so at each such step. It makes sense when the piece is self-contained, reads much and returns little, and does not need the operator: writing the section for one unit; reviewing one unit against its input; fetching one branch of a question's plan; the second derivation of AD-22; a test plan's section for one table or one group of measures. Pieces that do not depend on each other go to several helpers at once. It does not make sense for a single lookup, for a step that needs the operator's answer, or for pieces that need each other's results; there the skill works itself. A helper gets a fixed brief written into the skill: the one unit or branch, the commands it may run, the rules on citing and on not guessing, and the exact form of what to return. It returns text and counts and writes no file. The main skill alone appends to the output, records the unit in `progress.csv`, and asks the operator. Before it uses a helper's text it checks it: the row identifiers cited are among those the unit printed, and one count is confirmed by running one command again. Where the client has no helpers, or one fails, the skill does the same piece itself, one unit at a time, and the result is the same.

`[ASSUMPTION]` The 400-line limit and the file-length limits are working figures, to be tuned on the first real run in GitHub Copilot.

### AD-18 — Nothing an AI wrote goes to users unreviewed

- **Binds:** FR-10, FR-13 to FR-17, FR-19
- **Prevents:** a fluent, wrong document being handed to people who will build from it, and each skill inventing its own idea of "checked".
- **Rule:** every skill output starts with a status line, `Status: draft, not reviewed`. One review skill goes through the output again against its inputs, one unit at a time, reading the input before the output; it logs each finding to `<output>.review.csv`, corrects clear errors, and turns what it cannot settle into an open question. The status becomes `Status: reviewed <date>` only when every unit has been reviewed and `check-doc` passes afterwards. The agent presents an output as ready for users only when its status is reviewed. The review never changes a user's recorded answer. A research report has its own confirmation (AD-22) in place of the review skill.

### AD-19 — Code fetches and checks; the AI reasons

- **Binds:** FR-22 to FR-25, NFR-3
- **Prevents:** reasoning hidden in a program. A fixed walk through the tables ("everything that depends on this table") breaks silently when the Knowledge Base gains a table or a link, cannot be read by the person who trusts its answer, and lets a skill copy an answer instead of working it out.
- **Rule:** a program in this project builds, fetches, reports or checks, as AD-14 lists. No command answers a class of question. The only fixed paths through the tables are the predefined queries of AD-23, which are data in a file, each with a stated purpose and a test, and which a person can read and run. A fetch is small and may be called any number of times; the skill decides the next call from the last result.

### AD-20 — The jar builds the Knowledge Base; after that there is one SQLite database, read with SQL and Python

- **Binds:** FR-8, FR-18, FR-22, FR-26, NFR-5, NFR-8
- **Prevents:** two programs in two languages each reading the Knowledge Base their own way; a query library of our own that grows a function per question; and a stored copy that is out of step with what it was made from.
- **Rule:** the jar's work on the Knowledge Base ends when `extract` has written the CSV files. Java cannot write SQLite without an added library (AD-15), and Python has it built in, so the tools take over there. `load` reads `knowledge/full/csv/manifest.csv`, loads every listed table into `knowledge/full/kb.sqlite` with every column as text, and for each column the schema marks `holds_list` adds a table `<table>__<column>` with `row_id`, `position`, `value` and `value_table` (the table the entry is a row of, since the entries of one list can be rows of different tables), one row per entry. It adds three tables of its own, named `kb_` so that they cannot meet a table of the Knowledge Base: `kb_tables` (every table with its number of rows), `kb_ids` (every row identifier with its table, which is how `sql` knows what to print as a citation and what `check-citations` checks against) and, since story 6.1, `kb_links` (every link that resolves, from a column or from a list, as `from_table`, `from_id`, `from_column`, `position`, `value`, `value_table`; `position` is empty for a column). `kb_links` is what lets one query say "what a row points at" or "what points at a row" without knowing which of 73 columns to look in; the scope query that closes references is that one query. It stores a fingerprint of what it loaded: the content of `manifest.csv` and the size of every table file. **Every** tool command begins by comparing that fingerprint with `knowledge/full/csv/`; when they differ, or the database is missing, it loads again first and says so in one line. The database is written whole beside the old one and renamed, so a failed load leaves the old one. Every command but `load` and `slice` opens a database read-only. `sql` accepts one `SELECT` (also one starting with `WITH`), prints the query, the number of rows it gave, the rows up to `--limit` (10 unless given), and a value that is a row identifier as `[kb:...]`. The tools hold no table name and no column name in code: what they know of the Knowledge Base comes from its schema tables and from the predefined queries.

`[ASSUMPTION]` The CSV files stay as the jar's output and as the form in which a Knowledge Base is compared with the reference (FR-20); nothing but `load` reads them. The largest sample Knowledge Base (52,813 rows) loads in 0.2 seconds.

### AD-21 — The schema is read first, and it is where watch-outs live

- **Binds:** FR-21, FR-23
- **Prevents:** a skill writing a query from what it believes OBIEE looks like, a plausible join that silently drops rows, and the same trap being relearned in every chat.
- **Rule:** a skill that queries reads the schema before its first query (the list of tables with their row counts), and before its first use of each table (that table's columns, the links they declare, and its watch-outs). It takes no table, column or link from memory. It joins only along a link the schema declares; a join the schema does not declare is written into the report with the reason. Watch-outs are data, generated by the jar: one column's in `schema` `note`; one table's, and those across tables, in `schema_watch_outs`. A trap found in use is fixed by adding a watch-out there, never by a special case in a skill or in the tools.

### AD-22 — A research report is confirmed twice before it is reported

- **Binds:** FR-24, FR-25, FR-19
- **Prevents:** one wrong join giving a confident wrong number that nothing questions.
- **Rule:** the ask skill does three things before it gives a report to the operator, and the report's status line records each. (1) **A second derivation:** the answer is worked out again without reusing the first derivation's queries, by a helper given only the question and the schema, or, where the client has no helpers, by the skill itself starting from the other end of the path. The counts at each stage must agree; a difference is resolved or becomes an open point. (2) **The watch-out pass:** for every table the queries touched, each watch-out is read and the report says how it was dealt with. (3) **`check-citations`** passes. A report is `draft` until all that apply are done. A second derivation may be skipped only for an answer taken from one table, and the report then says it was skipped.

### AD-23 — Every fixed path through the tables is a predefined query, kept as data

- **Binds:** FR-8, FR-13 to FR-16, FR-18, FR-27, FR-28, NFR-7
- **Prevents:** "everything in this subject area" meaning something different on each run, a skill deciding for itself what its document must cover, and joining logic buried in program code where nobody reads it.
- **Rule:** the queries live in `tools/queries/`, one `.sql` file each, with a header that gives its name, its purpose in one sentence, and its parameters. Five kinds. **Scope queries** take a subject area and together give the `(table, row_id)` of every row of its Slice, references closed. **The unit query** lists the units of a Slice in a fixed order, each with its kind and the rows it must cover. **Unit queries**, a fixed list per kind of unit, give that unit's content already joined; `unit` runs them and prints each result under its purpose, with no formatting code per kind. **Tab queries** give what is placed on a tab: its reports, their columns, formulas and filters, and the presentation column behind each. **Stocktake queries** give the map of the estate. A skill and a check never write these queries themselves and never change them. `check-doc` takes what a document must cover from the Slice and the tab queries, and uses nothing the skill fetched, so the examiner is independent of what it examines. A test shows that the scope queries give, on each sample estate and subject area, exactly the rows of the Slice the earlier Java slicer wrote; those Slices are kept as test fixtures.

How scope queries are run (story 6.1). Each gives `(table, row_id)` and may read the working table `scope`, which holds what the queries before it chose. Its header carries `-- stage: <number>`. The queries of one stage run in their order, each adding its rows at once, and the stage is repeated until a pass adds nothing; stages run in number order; stages that share the number before the point (`7.1`, `7.2`, `7.3`) are repeated together. A row a query names that is not a row of that table is left out. The stages are needed because the Slice is not one closure: a row brought in only so that a reference resolves must not bring its own table whole, so the closing stage runs after the stages that walk. Queries of kind `scope fact` then give the facts about the cut as `(key, value)`, which become the Slice's `manifest`. The Slice also holds `kb_scope`: the rows each query brought, with the query's purpose, so that a person can see why a Slice holds what it holds. The engine (`tools/kb_areas.py`) names no table of the Knowledge Base. The fixtures kept in the project are row counts and digests per table (`tools/fixtures/slice-rows.csv`), not the rows, because the sample estates are not in the repository.

### AD-24 — Two folders, fixed: `knowledge/` and `artifacts/`

- **Binds:** FR-8, FR-26, FR-29, FR-30
- **Prevents:** the Knowledge Base and the documents spread over many top-level folders, an estate level that a one-estate project never needs, and the same shared design written again under every tab.
- **Rule:** fixed by the owner on 2026-12-11.

```text
knowledge/
  input/                        # the OBIEE export, as it was handed over
    rpd/                        # the repository export (MDS XML)
    catalog/                    # the Web Catalog
  full/
    csv/                        # what extract writes
    kb.sqlite                   # everything, loaded from csv/
  areas/
    sample-sales.sqlite         # one file per subject area
  schema.md                     # the schema in readable form, for people
artifacts/
  stocktake.md  status.csv      # the map of the estate, and where every subject area and tab stands
  subject-areas/
    sample-sales/
      as-is.md                  # today's model, written once
      to-be-model.md            # the shared design: new tables and views, the Power BI semantic model
      test-plan.md              # how the tables and the model will be tested
      code/                     # table and view scripts, the semantic model
        dummy-data/             # spec.csv and one dummy-<table>.csv per new table
  dashboards/
    sales-overview/
      monthly/                  # one folder per tab
        fsd.docx  fsd.md        # only where the tab is to change
        matches.csv  decisions.csv
        to-be-tab.md            # the tab's fields, each tied to the shared model
        test-plan.md            # how the report will be tested
        code/                   # the report
  research/
    2026-12-11/                 # one folder per day
      where-samp-revenue-f-is-used.md
```

One project holds one estate. Its export is put into `knowledge/input/` by the operator; nothing else writes there and nothing but `extract` reads it. The estate's name is given once, as `extract knowledge/input --estate <name> --out knowledge/full/csv`, is kept in `manifest.csv`, and stays the first part of every row identifier (AD-4); it is not a folder. (`input/` added by the owner on 2026-12-11, after the layout was first fixed.) The tools take the two folders as `--knowledge <folder>` and `--artifacts <folder>`, `knowledge` and `artifacts` unless given; a subject area as `--area <name>`; a tab as `--tab <dashboard>/<tab>`. Folder names for subject areas, dashboards and tabs are made from their names: lower case, every run of other characters as one hyphen. The sample estates used for development and tests each have both folders under `samples/<name>/`. The project carries `knowledge/` ready to fill: `README.md`, the two empty input folders each with a note `PUT-THE-EXPORT-HERE.md` (which the extractor ignores), and `schema.md`, which holds no row counts and so is the same for every estate. Everything else under `knowledge/` is git-ignored: the export, `full/` and `areas/`. `code/` folders belong to the stages after phase 1; in phase 1 they hold only a subject area's dummy data (AD-28).

### AD-25 — What is shared belongs to the subject area; what is particular belongs to the tab

- **Binds:** FR-14, FR-15, FR-16, FR-27 to FR-30
- **Prevents:** four hundred tabs each defining their own tables and their own "Revenue", which then drift apart; and a whole subject area being designed that no dashboard uses.
- **Rule:** per subject area, once: `as-is.md` and `to-be-model.md` (the new tables and views, and one Power BI semantic model that every report on the subject area connects to). Per tab: the match table, the decisions, and `to-be-tab.md`, which lists the tab's fields and ties each to an item of a `to-be-model.md`; it defines no table and no measure. The as-is document covers everything the subject area holds. The shared design covers what the tabs on the subject area use, found from the catalog, and lists the rest as left out. A tab that needs an item the shared design lacks adds it there, with the tab's name against it, before its own design cites it. A tab that draws on several subject areas cites each of their shared designs. For a tab migrated as it is, the match table comes from the reports placed on it and there is no FSD; the trace skill and `fsd-text` are for a tab that is to change. The order of work comes from the stocktake: a subject area, then the tabs it frees. `check-doc` checks a shared design against the subject area's Slice limited to what its tabs use, and a tab's design against the tab's own fields and the shared designs it cites: a field that names an item no shared design holds is a finding.

### AD-26 — A test plan is written with each design, as a document of its own

- **Binds:** FR-31, FR-18
- **Prevents:** a model or a report being built with nobody having said how it will be proven; tests invented at the end by whoever built it; and a measure that no test ever compares with OBIEE.
- **Rule:** the test-plan skill writes `test-plan.md` beside the design it tests: in a subject area's folder for the tables and the semantic model, in a tab's folder for the report. It is written from the design, the as-is document and the units, one section at a time (AD-17), starts as a draft and is reviewed like any other output (AD-18). Every test has a number, cites the item it tests as `[model:<subject-area>#<item>]` or the field of the tab, and states: what is compared (the OBIEE side and the new side), the level of detail, the filters, what counts as equal, what is needed to run it, and where its result is recorded. A subject area's plan covers the data (row counts, keys, empty values, each old column against its new one) and the model (every measure, relationship, hierarchy and security rule). A tab's plan covers every field, filter, prompt and drill path, opened with the same choices on both sides; it refers to the model's tests and does not repeat them. An expected result that cannot be stated from what the Knowledge Base holds becomes an open question. `check-doc` reports any item of the design that no test cites. The plan is on the architect's menu. Running it belongs to the stages after phase 1; its `Result` column stays empty until then.

### AD-27 — Each wave of the migration is a MEPIC

- **Binds:** FR-32, FR-30
- **Prevents:** four hundred tabs worked on in no agreed order, builders receiving a design with no stories to work from, and migration epics being mixed up with the epics that build this assistant.
- **Rule:** the migration is planned and delivered in waves, and each wave is written as one MEPIC (migration epic). A MEPIC is one subject area and the tabs that need only subject areas already done; the stocktake proposes them and the operator fixes them. MEPICs are written by BMad's own skill for epics and stories, from the product manager's menu, into `mepics/mepics.md`, numbered MEPIC-1 onwards. They live with the planning documents and add nothing to the `artifacts/` folder, whose layout is fixed (AD-24). A MEPIC's stories follow one fixed order: describe; design the shared model; test plan; build tables and views; build the semantic model; test the model; then per tab: trace and confirm, design, test plan, build the report, test, sign off. Each story names the document it works from and the check that closes it. MEPIC-1 is the pilot. `status` works out its table from the files, not from the MEPICs, so the two can be compared. `epics.md` holds the epics that build this assistant; `mepics.md` holds the migration.

### AD-28 — Dummy data is specified by a skill and generated by a tool

- **Binds:** FR-34, NFR-3, NFR-4
- **Prevents:** a model that cannot be tried until real data arrives; made-up data whose keys do not join; an AI writing thousands of rows by hand, differently each time; and made-up data being mistaken for real.
- **Rule:** the skill, on the architect's menu, writes `artifacts/subject-areas/<area>/code/dummy-data/spec.csv` from the shared design and the as-is document: one row per column of every new table, with the table's row count, the column's type, its role (key, reference to another table's key, level of a hierarchy, measure, attribute), and a value rule from a short fixed list (sequence, one of a list of values, whole number or decimal in a range, date in a range, text from a pattern, copy of a parent's value). `python tools/kb.py dummy-data --area <name>` reads only that specification and writes one CSV per table beside it, by the CSV contract of AD-8. The generator holds no knowledge of OBIEE or of any subject area, uses a fixed seed and no clock, fills referenced tables first, and ends with exit code 3 if a key repeats, a reference does not resolve or a table is empty. Every file name begins with `dummy-`, and the specification's first line says the data is invented. Nothing in it comes from OBIEE's data, which the Knowledge Base does not hold. Dummy data shows that the model holds together; it cannot show that a number matches OBIEE, and the test plan (AD-26) marks which of its tests may be tried on it. This is the one thing in a `code/` folder in phase 1.

### AD-29 — What only a parser can find, the extractor writes as rows

- **Binds:** FR-8, FR-18, NFR-7
- **Prevents:** a rule about OBIEE's formula language living in the tools or in a query, a Slice that cannot be cut with SQL alone, and a question such as "where is this variable used" that can be answered only by searching text.
- **Rule:** a formula can use a variable without referring to it: the name stands only inside `VALUEOF(...)` in the text, and no `_refs` list holds the variable. Finding those names takes a parser, and parsing OBIEE's formats is the extractor's work (AD-6). So `extract` writes one more table, `variable_uses`: one row for each such name in each text, with the table, row and column that hold the text, the name as written, and the variable of that name, or none when the estate defines none (a name is matched exactly, else without regard to letter case). The scope queries, the units and the ask skill join it like any other table; watch-out W15 tells a reader that a variable is used in two ways and both must be read. The same holds for any later case: when a fact is in a text and only a parser can get it out, the extractor writes it as rows; the tools and the queries never parse a formula. Added in story 6.1, with the owner's standing rule that Java builds the Knowledge Base; the reference Knowledge Base has no such table (port-guide difference 16). The same rule produced `report_column_uses` in Epic 7 (story 7.3): one row for each reference to a presentation column inside a formula, filter or prompt of the catalog, matched as `report_lineage` matches a plain reference, so that the columns inside a calculation can be joined without parsing it (watch-out W16).

### AD-30 — The designs and test plans are checked by the same means as the as-is document

- **Binds:** FR-14, FR-15, FR-16, FR-18, FR-29, FR-31
- **Prevents:** three new kinds of document each with its own way of numbering, citing and checking; a shared design whose completeness nobody can check because "what the tabs use" is nowhere written down; and a tab's design that points at an item that does not exist.
- **Rule:** added on 11 December 2026, when Epic 7 was built.
  - **What the tabs use is a second walk of the same scope queries.** The rows of a subject area that its tabs use are found by running the scope queries of AD-23 from another start: the presentation columns that the report columns of reports placed on a dashboard page are linked to (queries of kind `use`, `tools/queries/use-*.sql`). The result is kept in the subject area's database as `kb_used(table, row_id)`. `units --area <name> --used` and `unit <id> --area <name> --used` give the same units and printouts as for the as-is document, with `REQUIRED` only on used rows and the others marked `not used by any tab`. A column that a tab with an FSD needs and no report uses is added to the shared design by the tab's design (AD-25), not to `kb_used`.
  - **A document's kind is its file name:** `as-is.md`, `to-be-model.md` and `test-plan.md` in a subject area's folder, `to-be-tab.md` and `test-plan.md` in a tab's folder. `assemble-doc`, `answer` and `check-doc` take any of them; `check-doc` chooses its checks by the name and the folder. All have the status line, Open questions and Answered questions of AD-16.
  - **An item of a shared design has an identifier** that never changes once the design is reviewed: a letter for its kind and a number (`T01` a new table or view, `T01.C03` its third column, `R01` a relationship, `M01` a measure, `H01` a hierarchy, `S01` a security rule). An item is a heading that starts with its identifier, or a table row whose first cell is the identifier. Another document cites it as `[model:<subject-area-folder>#<identifier>]`. An item added for a tab after the review carries the line `Added for: <dashboard>/<tab>`, and the status line then reads `changed since review`.
  - **A tab's design has one entry per field of the tab** (per item of `matches.csv` that needs data), headed by the item's identifier: the confirmed match, cited as a Knowledge Base row, and the items of the shared designs that supply it. A field without a confirmed decision, or whose subject area has no shared design, stands under `Unresolved fields` with the reason.
  - **A test is a heading `### TEST-<nnn>`** with the fixed lines of AD-26, and cites what it tests as `[model:...]` or, in a tab's plan, as the field's identifier.
  - **`check-doc` reports**, for a shared design: a used required row that is neither cited nor listed as left out or not described, a citation that names no row, an identifier used twice, an item of the wrong form; for a tab's design: a field neither covered nor unresolved, a `[model:...]` that names no item of that subject area's shared design, a confirmed match not cited; for a test plan: an item of the design (or a field of the tab) that no test cites, a test without one of its lines, a `[model:...]` that names nothing. The exit codes are those of AD-9.

### AD-31 — The new model reads reporting views over gold; heavy logic is proposed to Data Engineering

- **Binds:** FR-14, FR-35, FR-36
- **Prevents:** a design that names gold tables nobody has agreed; logic hidden in views or DAX that should be built once in the data platform; and a design that only covers what the dashboards use while users build their own reports.
- **Rule:** added on 12 December 2026.
  - **Three layers, each reading only the one below:** a dashboard reads the semantic model; the semantic model reads reporting views; a view reads one gold table. Gold is assumed always there: like-for-like tables and columns of OBIEE's database tables, under gold names. Building gold is Data Engineering's, not this project's.
  - **One view per OBIEE database table** a subject area uses (an item `T<nn>`), owned by reporting, named by `custom_instructions/to-be-design.md`. Each view and column names three things: the OBIEE table or column it replaces (with its marker), its own name, and the gold one it reads. Gold names come from `artifacts/subject-areas/<area>/gold-names.csv` (`obiee_table`, `obiee_column`, `used_by_tab`, `gold_table`, `gold_column`), written by the tool, filled in by Data Engineering, merged on every rerun so nothing filled in is lost.
  - **The shared design covers the whole subject area**, every item marked `Used by a tab: yes | no`; this replaces "what the tabs use" as the measure of completeness in AD-30 for a shared design. The used walk stays: it sets the mark, and the order in which review, gold names and tests proceed.
  - **Heavy logic** by the rules of `custom_instructions/to-be-design.md` goes into the part `7900-for-data-engineering.md`, one proposal each; the architects settle it; until then it is an open question.

### AD-32 — DAX is written in the shared design; best practices are a reference the design, the review and the generator share

- **Binds:** FR-15, FR-37, FR-39
- **Prevents:** a second "technical design" that copies the shared design and drifts from it; and modelling practices that each step applies differently.
- **Rule:** no separate technical design document. Each `M` item carries its DAX expression and each `S` item its DAX row filter, as an indented block under its proposal (a proposal is never between backticks); the opening states the storage mode. The Power BI modelling practices (star shape, single-direction relationships unless a reason is given, explicit measures with format and description, `DIVIDE`, hidden keys, sort-by columns, one marked date table, RLS on dimensions, no `SELECT *` in views) are one reference file, `skills/obiee-to-be/references/power-bi-practices.md`. The design follows it, the review checks it, and the model generator checks the model it writes against the same rules. The team's rules in `custom_instructions/` override a practice where they differ.

### AD-33 — The agent designs; a tool generates the build files from the reviewed design

- **Binds:** FR-38, FR-39, FR-40
- **Prevents:** generated files that differ from what was reviewed; DAX or SQL invented at build time; and files nobody can trace back to OBIEE.
- **Rule:** the view scripts, the semantic model project and the comparison kit are written by `python tools/kb.py build-model`, `build-compare` and `compare` (standard library only), from the reviewed `to-be-model.md`, its `test-plan.md`, `gold-names.csv` and `custom_instructions/semantic-layer.md` (its "Build settings"; the team's modelling conventions are there too). They reason about nothing: every name, expression and filter in them is in the design, and a design or test plan that is not reviewed is refused. Two inputs come from outside the reviewed design, by decision (2026-12-12): the gold names are read from `gold-names.csv` at each build, because Data Engineering fills them in after the review (the design's own `Reads from gold` cells only record what was known then); and the comparison queries are written by the test-plan skill into each figure test (`OBIEE query:`, `DAX query:`, `Keys:`), reviewed with the plan, and only collected by `build-compare`. The generator reads fixed lines of the design: `Reads: T<nn>` and `Date table:` under each model table, `Home table:`, `Format:`, `Display folder:`, `Description:` and the DAX block of each measure, the DAX row filter of each rule, `View filter` of a view. A security rule without DAX gets no role at all (a role without a filter would show every row). The same inputs always give the same bytes. The files go to `artifacts/subject-areas/<area>/build/` (`views/`, `model/<Area>.SemanticModel/` with `definition/*.tmdl` and `<Area>.pbip`, `compare/`). Every generated object carries the design item it comes from (a TMDL `description`, an SQL comment). A value the design marks missing is written as a marked placeholder and listed, never filled.

### AD-35 — The AI writes a build spec from the design; Python checks it against the design and builds only from it

- **Binds:** FR-38, FR-39
- **Prevents:** a build that breaks, or silently builds the wrong thing, because a person edited the design by hand and a line no longer has the form a program looks for; and an AI reading that nobody checks between the signed design and the generated files.
- **Rule:** decided by the owner on 12 December 2026; it replaces the part of AD-33 by which `build-model` read fixed lines of the design. The design stays a document for people. Before a build, the AI (the migration agent's "Build the semantic layer") reads the reviewed design and writes `artifacts/subject-areas/<area-folder>/to-be-model.spec.json`: the views and their columns with the OBIEE table and column each replaces, the model tables, relationships, measures, hierarchies and roles, every entry naming the design item it comes from. `python tools/kb.py check-spec --area <name>` checks it against the design and refuses it unless: every T, T..C.., R, M, H and S item of the design has its one entry and no entry names an item the design lacks; every name, type, DAX expression, format, folder, description and filter in it stands word for word (white space aside) in the text of its item; a value the design leaves open (`none until Q<n>`) is left open in the spec with that question; the spec records the design's checksum and status line, so that a spec older than the design is refused. `build-model` reads only a spec that passes, and builds from it alone (with `gold-names.csv` and the build settings), so the same spec always gives the same files. The AI may misread; it cannot add, drop or change a value without the check saying so.
- **Amended by the owner on 14 December 2026 (Story 10.10):** the build decides nothing the spec does not hold. The spec carries the date table's key (`date_key`, from the line `Date table: yes, key T<nn>.C<nn>`) and, for each field, its name in the model apart from the name OBIEE shows (`model_name`, the view column's name when the design gives none), `shown` (`null` with its question when the design leaves it open, a placeholder), `sort_by`, `display_folder` and `summarize`, each checked against the cells of the field's row. Where the design says nothing, `build-model` writes nothing and Power BI's default holds; it no longer hides key columns or sets every column not to summarise by its own rule: the practices are findings of its model check (a key shown, a numeric column of a fact that adds up, a relationship between two types). A relationship's proposed cardinality is written in its row, marked as a proposal, so the spec copies it.

### AD-36 — One reporting view per OBIEE logical table, shared across subject areas; the presentation layer is names and folders

- **Binds:** FR-14, FR-43; amends AD-31 (which said one view per database table)
- **Prevents:** a view per database table that leaves the star schema to be rebuilt in the model (a snowflaked dimension, a lookup joined in a model table that reads two views); the same view designed in every subject area that uses it, differently; a view per presentation table, which mixes grains and belongs to one subject area.
- **Rule:** decided by the owner on 12 December 2026 (Story 8.10). Gold reaches the reporting team as lakehouse shortcuts; Power BI reads in Direct Lake. **A view per logical table**: `vw_` and the logical table's name in snake case ("Fact Revenue" gives `vw_fact_revenue`); its columns are the logical table's mapped columns, named after the logical column in snake case (a measure's base column too, renamed by the names rule when it clashes); it reads the gold tables of the logical table's detail source, joined as OBIEE prints the source's joins; aggregate sources go to Data Engineering, several sources at the same grain are a question. Each column row gives the OBIEE table and column it comes from and the gold name. The model table reads its one view (`Reads:`). **Shared, in its own folder**: a view is one file, `artifacts/shared-views/vw_<name>.md` (status line, `Replaces:`, the source, joins, column rows `C01`…, its own open questions, its own review log), written by the first subject area that needs it and read by every other. A subject area's design keeps a pointer item `### T<nn>. vw_<name>` with `View: [view:vw_<name>]`; `T<nn>.C<nn>` there means that column of the view. `check-doc` counts the view's citations as covered for the design and reports `unknown_view`, `unknown_view_column` and `view_not_shared`; on a view file, `malformed_view`. The build writes each view's script once and builds a subject area only when every view it reads is reviewed. **Database tables** are no longer items: each gets a short section of the gold table (gold name, key, which views read it) under `## Gold tables the views read`. **Presentation layer**: field names (`Shown to report authors as`) and display folders. Whether a view stays a view under Direct Lake (DirectQuery fallback) or is materialised as a Delta table by Data Engineering is asked of the architects; the design does not change. `shared-views` lists every view (one per business table) with the subject areas that read it and whether its file is written and reviewed (`artifacts/shared-views/shared-views.csv`), most shared first, and suggests the order of the subject areas, migrated one at a time. Database tables are not listed: they are not designed.
- **Amended by the owner on 14 December 2026 (Story 10.10):** a shared view's script follows the build settings: its `CREATE VIEW` names the schema of the reporting views, its line `-- SQL:` the SQL of the view scripts, and its test's view query the same schema. `build-model` writes no script for a shared view; it reports one whose schema or SQL differs from the settings (`view-settings`), and the script and its test's view query are written again.

### AD-37 — The comparison with legacy goes layer by layer: gold by profiles the tool writes, views by a test the plan writes, the model as before

- **Binds:** FR-40, FR-44; extends AD-33 and AD-34
- **Prevents:** a wrong total found at the end of the comparison with no way to tell whether gold, a view's join or filter, or a measure caused it; and a view comparison that passes because both sides were written from the same reading of OBIEE.
- **Rule:** decided by the owner on 12 December 2026 (Story 8.11). Three layers, compared in order; a layer is compared once the one below matches. (1) **Gold**: `build-compare` writes, for each database table the subject area's views read (from the checked build spec and `gold-names.csv`), `profile-obiee.sql` on the OBIEE database and `profile-gold.sql` on the gold table, into `build/compare/gold/<TABLE>/`. Both give one fixed form, one row per column: `column, rows, empty, distinct, smallest, largest, sum` (sum only for numbers), so `compare --keys 1` compares the two exports. Both sides are plain SQL on plain tables, so the tool may write them. (2) **Views**: OBIEE must run its own mapping, so the OBIEE side is logical SQL that the test-plan skill writes from the presentation names (the business table's columns that are not measures, every one shown to report authors), and the other side `SELECT DISTINCT` of the same columns on the view, in the same order; `compare` with every column as a key shows the rows on one side only, which is what a wrong join or filter causes. The test (its `Compares:` names the view; it carries `OBIEE query:` and `SQL query:`) is in the plan of the subject area whose design wrote the view (`Written for:`); a plan that reads a view written for another points to that test. `build-compare` collects `OBIEE query:` with `SQL query:` as it collects `OBIEE query:` with `DAX query:`. (3) **Semantic model**: the measure tests (AD-33, unchanged). **The presentation layer** has no comparison of its own: `check-doc` covers every presentation column, and the build writes each field under its shown name.
- **Amended by the owner on 14 December 2026 (Story 10.9):** a view's data test no longer compares `SELECT DISTINCT` rows, which hide a repeated row of a fact with no key: both sides select the view's columns and `COUNT(*)` (the view side with `GROUP BY` the columns, neither side with `DISTINCT`), and `compare --keys <columns>` shows a lost row on one side only and a repeated row as a count not equal; this is the fact's row-count test, and the test plan points to it; `check-doc` checks that both queries count rows.

### AD-38 — Views first: written one at a time by helpers, gated by their data, not by a signature

- **Binds:** FR-43, FR-44, FR-45; amends AD-36 (a design no longer writes views) and AD-37 (the view test belongs to the view)
- **Prevents:** designs that must run one after another because they write shared views; a person reading two hundred views line by line; questions of many views lost in many designs.
- **Rule:** decided by the owner on 12 December 2026 (Story 8.12). The migration agent's menu item "Write the views" is a coordinator: it takes the views `shared-views` lists as not written, gives each to a helper of its own, two or three at once, records progress in `artifacts/shared-views/views.progress.csv`, and starts the next as one ends. A helper prints the business table's unit from a subject area that has it, reads `custom_instructions/to-be-design.md` and `custom_instructions/naming-conventions.md`, and writes two files no other helper touches: `vw_<name>.md` (as AD-36, each row also naming its logical column exactly, and an `OBIEE query:` through a subject area that shows the business table with the matching `SQL query:` on the view), and `open-questions/vw_<name>.md` (its questions, Q1 onwards, in the fixed form); the view file's column table is the mapping of view columns to logical columns (the owner dropped a separate CSV, 12 December 2026). `check-doc` on the view reads its questions file. The review is the same: one helper per view, a fresh context, its own log. **No design sign-off.** A repeated question is best answered once as a rule of the team's instructions. `python tools/kb.py build-views` writes, for each reviewed view with no open question that blocks its SQL, `artifacts/shared-views/build/vw_<name>.sql` with full comments, and its data tests (the gold profiles of AD-37 layer 1, the view test of layer 2); a missing gold name is a placeholder. When both layers match, the view file gets `Data confirmed: <date>`; `build-model` builds a subject area only on views so marked. The to-be skill only points to views; a business table with no reviewed view stops the design. `naming-conventions.md` holds the rules for view, column, model table, field and measure names (each `Not set yet` until the team sets it, today's rules applying meanwhile); the review and the build's model check apply it.

- **Amended by the owner on 13 December 2026 (the dry run, Story 10.2):** `naming-conventions.md` is replaced by `custom_instructions/create-logical-layer.md`, which holds every rule for creating the views (OBIEE's logical layer): what a view is (moved from `to-be-design.md`), where it is created, the names of views and their columns, and sections the team adds (a schema to create in, say); the view helpers read it in full. The names of the semantic model moved to `semantic-layer.md`, "Names in the semantic model". Where the text above or below says `naming-conventions.md`, read these.
- **Amended by the owner on 12 December 2026, after the trial (this overrides the rule above where they differ):** a tool that reads AI-written prose to make SQL breaks on the odd case, and placeholders are over-engineering. So the helper writes, per view, **four files, each with one purpose**: `vw_<name>.md` (the description: what it replaces, the mapping table of view column to logical column and gold column, joins and filter in words; no SQL), `vw_<name>.sql` (the CREATE VIEW over gold with its comments, written by the AI with the real gold names), `vw_<name>.test.sql` (OBIEE's logical SQL and `SELECT DISTINCT` on the view) and `open-questions/vw_<name>.md`. **No gold name, no view:** the gold names come first (stage 2, `gold-names.csv` filled in by Data Engineering); a view that needs a missing one is not written, it is recorded as blocked with the names missing, and written when they are filled in. There is no `build-views`, no `gold-names --views` and no mapping CSV. `check-doc` checks only what is robust: the files exist, the description's citations and mapping table, that the script creates the view and names each column and holds no placeholder, the test's two comment lines. The review reads the SQL for its meaning; the data test (`compare`) is the gate.
- **Amended by the owner on 13 December 2026 (Story 10.8):** each view has a folder of its own, `artifacts/shared-views/vw_<name>/`, holding `vw_<name>.md`, `vw_<name>.sql`, `vw_<name>.test.sql`, its questions as `open-questions.md`, and its review log and check file; only `shared-views.csv` and `views.progress.csv` stay at the top of `artifacts/shared-views/`. A design still names the view as `[view:vw_<name>]`, and the tools read it from its folder. `shared-views` moves views of the old, flat layout into their folders, changes no content and overwrites no file. Where the text above (and AD-36) names `vw_<name>.md` or `open-questions/vw_<name>.md` in `artifacts/shared-views/`, read the view's folder.

### AD-39 — Our own agents, copies of BMad's, with the migration's steps on their menus

- **Binds:** every step of the migration; replaces the decision of Story 7.8 (one agent of ours, with hand-overs from BMad's menus)
- **Prevents:** two doors into the same work; a persona of ours beside BMad's that users must learn; editing BMad's own files, which BMad does not allow for an agent's name and overwrites on update.
- **Rule:** decided by the owner on 12 December 2026 (Story 8.13). There is no `obiee-migration-agent`. Our team has four agents of its own, each a copy of one of BMad's with its whole menu (the same BMad workflow skills, which stay installed and keep their updates) and the migration's steps for its role added: **Kattappa** (copy of Mary, the analyst), **Sivagami** (Winston, the architect), **Bhallaladeva** (John, the product manager), **Baahubali** (Amelia, the developer), in `skills/<name>/` (`SKILL.md` and `customize.toml`), with a Copilot agent file each. The steps themselves are one skill, `obiee-migration` (a playbook: no greeting, no menu of its own), holding each step, the rules common to all steps and its references; each menu entry of a step invokes it at that step. BMad's own agents are left as BMad ships them, without our steps. A test checks that every step is on the menu of one of our agents and that every entry names a step. A copy does not follow BMad's later changes to its original's persona or menu: copy again when that matters.

### AD-34 — The semantic layer is deployed, compared with legacy and signed off before any dashboard

- **Binds:** FR-40, FR-41, FR-42, FR-32
- **Prevents:** dashboards built on a model whose figures were never proven; and a comparison that differs because the two sides read different data.
- **Rule:** the order of a subject area's work is: design (reviewed), build files (generated), deploy (people, by the checklist), compare with legacy (the kit: OBIEE's figures against the model's, exactly equal, both on the same data), sign off; only then are its dashboards designed (Epic 9). A MEPIC's stories and `status` follow that order. The comparison uses OBIEE's own analyses, never a Power BI report. The developer agent's menu offers the semantic-layer items, each named as being for the semantic layer.

## Consistency Conventions

| Concern | Convention |
| --- | --- |
| Table and column names | `snake_case`; tables are plural nouns (`logical_columns`); the key column is `row_id`; a reference to another table is `<thing>_id` |
| Empty values | An empty cell means "the source had nothing". "Not read" is never an empty cell; it is a row in `unparsed` |
| Booleans and numbers | `true` / `false`; plain digits, no thousands separators. In the database every column is text |
| Java | Package root `obi2pbi`; one class per file; no reflection, no annotation processing |
| Python | One entry point, `tools/kb.py`; one module per kind of command; Python 3.8 syntax; no code that names a Knowledge Base table or column |
| Predefined queries | One statement per file; parameters by name (`:area`); a header comment with name, purpose, parameters |
| Errors | The jar's adapters never throw past the command for a bad source file; they record an `errors.csv` row and continue. A wrong command line is the only thing that stops a run early. The tools end with exit code 2 and one line, never a stack trace |
| Skill documents | Markdown; a status line first; open questions numbered; answered ones move, with their number, to Answered questions |
| Queries in a report | Each query in full, in a fenced block, as it was run. Counts first, rows with a limit |

## Stack

| Name | Version |
| --- | --- |
| Java (language level and runtime on the target system) | 11 |
| JDK used to build on the development machine | OpenJDK 21, with `--release 11` |
| Java modules used | `java.base`, `java.xml` |
| Python, for everything after `extract` and `fsd-text` | 3.8 or later, standard library only |
| Database | SQLite, through Python's `sqlite3` |
| Build | `javac`, `jar` and `python -m unittest`, called from `build.sh` / `build.cmd` |
| Skill format | Markdown `SKILL.md`, for GitHub Copilot and Claude |
| Target system | Windows, with Java and Python and nothing else |
| Production AI client | GitHub Copilot with a short-context model (to be confirmed, PRD open question 5) |

## Structural Seed

```text
POC-OBIEE-2-PBI/
  src/main/java/obi2pbi/
    cli/            # Main and the two commands: extract, fsd-text
    core/           # model, identifiers, lineage, schema; no I/O
    in/mds/         # repository reader (MDS XML)
    in/catalog/     # Web Catalog reader
    in/docx/        # FSD reader
    out/            # CSV writer, Knowledge Base writer, fsd.md writer
  src/test/java/obi2pbi/   # the jar's tests and the small test runner
  src/test/fixtures/       # small repository and catalog fixtures; a hand-made FSD; the Slices the Java slicer wrote, as the yardstick
  tools/            # kb.py and its modules (load, slice, sql, units, find, stocktake, checks), and their tests
  tools/queries/    # the predefined queries
  skills/           # obiee-as-is/, obiee-trace/, obiee-to-be/, obiee-test-plan/, obiee-review/, obiee-ask/, and the fallback obiee-migration-agent/ - the one place skills are edited
  _bmad/custom/     # the menu entries that put these skills on the BMad agents' menus
  .agents/skills/   # copies for GitHub Copilot
  .github/agents/   # obiee-migration-agent.agent.md, which points Copilot at the agent's skill
  .claude/skills/   # copies for Claude
  docs/formats/     # the MDS XML and catalog format notes carried from the first attempt
  docs/port-guide/  # what the Python reference implementation does, for the Java port
  build.sh  build.cmd
  knowledge/        # the Knowledge Base; layout in AD-24
  artifacts/        # everything written from it; layout in AD-24
  samples/<name>/   # a sample estate with both folders, for development and tests
```

Writers of the files:

| File | Written by | Read by |
| --- | --- | --- |
| `knowledge/full/csv/` | `extract` | `load` only |
| `knowledge/full/kb.sqlite`, `knowledge/schema.md` | `load` | `slice`, `sql`, `find`, `stocktake`, `tab-matches`, `check-citations`; the operator, in any SQLite program |
| `knowledge/areas/<area>.sqlite` | `slice` | `units`, `unit`, `sql --area`, `check-doc` |
| `artifacts/stocktake.md` | `stocktake` | operator |
| `artifacts/status.csv` | `status` | operator |
| `artifacts/subject-areas/<area>/as-is.md` | as-is skill | to-be skill, reviewers, `check-doc` |
| `artifacts/subject-areas/<area>/to-be-model.md` | to-be skill | every tab's design on that subject area, reviewers, `check-doc` |
| `progress.csv` beside each skill output | the skill that writes that output | the same skill, to resume |
| `<output>.review.csv` beside each skill output | review skill | users |
| `artifacts/dashboards/<dashboard>/<tab>/fsd.docx` | Operator, for a tab that is to change | `fsd-text` |
| `fsd.md` | `fsd-text` | trace skill, to-be skill |
| `matches.csv` (and `fsd_items.csv` with an FSD) | `tab-matches`, or the trace skill for a tab with an FSD | `check-matches`, operator |
| `check.csv` | `check-matches` | operator |
| `decisions.csv` | Operator (directly, or through `decide` from what the operator says) | to-be skill, `check-doc` |
| `to-be-tab.md` | to-be skill | reviewers, `check-doc` |
| `code/dummy-data/spec.csv` in a subject area's folder | to-be skill's dummy-data workflow, from the architect's menu | `dummy-data` |
| `code/dummy-data/dummy-<table>.csv` | `dummy-data` | whoever builds and tries the semantic model |
| `test-plan.md`, beside each design | test-plan skill | reviewers, `check-doc`; the testers, after phase 1 |
| `mepics/mepics.md` | BMad's epics-and-stories skill, from the product manager's menu | the people who build and test |
| `artifacts/research/<date>/<question>.md` | ask skill | operator, `check-citations` |

Knowledge Base tables; the jar's code owns the list:

```mermaid
erDiagram
    physical_tables ||--o{ physical_columns : has
    logical_tables ||--o{ logical_columns : has
    logical_tables ||--o{ logical_table_sources : "is fed by"
    logical_table_sources ||--o{ lts_column_map : maps
    presentation_subject_areas ||--o{ presentation_tables : has
    presentation_tables ||--o{ presentation_columns : has
    presentation_columns ||--o{ lineage : "traced by"
    lineage }o--|| physical_columns : "ends at"
    dashboards ||--o{ dashboard_pages : has
    dashboard_pages ||--o{ dashboard_contents : holds
    dashboard_contents }o--o| analyses : "points to"
    analyses ||--o{ analysis_criteria : has
    analysis_criteria ||--o{ analysis_columns : has
    analyses ||--o{ analysis_views : has
    analyses ||--o{ analysis_filters : has
    analysis_columns ||--|| report_lineage : "resolved by"
    report_lineage }o--o| presentation_columns : "points to"
```

The full table list and every column are in the Knowledge Base's own schema tables, and in `knowledge/schema.md`. Table and column names are the reference implementation's, so an analysis (OBIEE's word for a report) keeps the name `analyses`, and a dashboard page is what this project calls a tab. Run tables: `manifest`, `errors`, `unparsed`, `coverage`, `coverage_summary`, `catalog_versions`. Schema tables: `schema_tables`, `schema`, `schema_watch_outs`.

## Capability → Architecture Map

| Capability | Lives in | Governed by |
| --- | --- | --- |
| FR-1 to FR-7 Extract | jar: `in.*`, `core`, `out` | AD-3 to AD-8 |
| FR-21 The Knowledge Base describes itself | jar: `core`, `out` | AD-8, AD-21 |
| FR-20 Confirm the port | jar's tests, comparison report | AD-8 |
| FR-26 One SQLite database | `tools/` | AD-1, AD-20, AD-24 |
| FR-22 Query | `tools/` | AD-19, AD-20 |
| FR-8 Slice and units | `tools/`, `tools/queries/` | AD-9, AD-17, AD-23 |
| FR-27 Stocktake, FR-30 Status | `tools/`, `tools/queries/` | AD-7, AD-23, AD-24 |
| FR-13 As-is document | `skills/obiee-as-is` | AD-12, AD-16, AD-17, AD-18 |
| FR-28 The existing report is the specification | `tools/`, `tools/queries/` | AD-7, AD-11, AD-23 |
| FR-9 FSD to text | jar: `in.docx`, `out` | AD-6, AD-10 |
| FR-10 Propose Matches from an FSD | `skills/obiee-trace` | AD-10, AD-11 |
| FR-11 Check Matches | `tools/` | AD-11, AD-14 |
| FR-12 Operator confirms | `decisions.csv` | AD-2, AD-11 |
| FR-29, FR-14 to FR-16 Shared design and tab's design | `skills/obiee-to-be` | AD-12, AD-25 |
| FR-23, FR-24 Ask, and confirm twice | `skills/obiee-ask` | AD-19, AD-21, AD-22 |
| FR-25 Check citations | `tools/` | AD-12, AD-14 |
| FR-17 Skills in both clients; FR-33 on the BMad agents' menus | `skills/`, `.agents/skills/`, `.claude/skills/`, `.github/agents/`, `_bmad/custom/` | AD-13 |
| FR-31 Test plans | `skills/obiee-test-plan` | AD-12, AD-18, AD-26 |
| FR-34 Dummy data | `skills/obiee-to-be`, `tools/` | AD-8, AD-28 |
| FR-32 Each wave is a MEPIC | BMad's epics-and-stories skill; `mepics.md` | AD-27 |
| FR-18 Check a document | `tools/` | AD-12, AD-23, AD-25 |
| FR-19 Review | `skills/obiee-review` | AD-18 |
| FR-35, FR-36 Reporting views over gold, heavy logic to Data Engineering | `skills/obiee-to-be`, `tools/`, `custom_instructions/` | AD-31 |
| FR-37 DAX in the shared design | `skills/obiee-to-be`, `skills/obiee-review` | AD-32 |
| FR-38 to FR-40 View scripts, model project, comparison | `tools/`, `skills/obiee-migration-agent` | AD-33, AD-34, AD-35 |
| FR-41, FR-42 Deployment checklist, the developer's menu, the order of the work | `skills/obiee-migration-agent`, `_bmad/custom/` | AD-34 |
| NFR-1, NFR-2, NFR-8 | `build.sh`, `build.cmd` | AD-15 |
| NFR-7 Small context | `tools/`, every skill | AD-17 |

## Deferred

- **Checking that every statement carries a citation.** `check-doc` checks coverage and that citations exist. It does not check that each sentence has one; that stays a spot check (SM-3).
- **How many helpers at once.** The skills say when to use a helper (AD-17), not how many may run together; that figure waits for the first runs in GitHub Copilot.
- **Letting a writing skill query outside its Slice.** As-is writes from its Slice only. Citing a row from outside it means deciding how that row is checked; not decided.
- **Several subject areas in one semantic model.** One model per subject area for now; revisited when the stocktake of the real estate is seen.
- **Target platform for the reporting views.** Azure, medallion, gold filled by PySpark (not Databricks). The service that holds gold, and so the SQL of the view scripts, and the storage mode are asked of the team; until answered, the generated files carry marked placeholders (AD-33).
- **Chaining the stages.** The operator runs each step, through the agent. A wrapper that runs them in order waits until the stages are stable.
- **Catalog object types the reference implementation does not read** (prompts saved as separate view objects, Visual Analyzer projects, scorecards, KPIs, actions, agents). They are counted in `unparsed` and not modelled.
- **The stages after the semantic layer:** the dashboards' design and report files (Epic 9), and the sign-off report.

## What this means for code already built

Built between 2026-11-23 and 2026-12-11 under the earlier rules. Nothing is removed until its replacement gives the same result on the sample estates. Story 7.11 (2026-12-11) did the removals below, after the 22 tests that compared the tools with the jar passed one last time; those comparisons were deleted with the Java they compared against.

| Built | Decision that now governs it | What happens |
| --- | --- | --- |
| `extract`, `fsd-text`, the adapters, `core` model and lineage, the CSV writer | AD-3 to AD-8, AD-10 | Stays. `extract` gains the schema additions of AD-8 and writes to `knowledge/full/csv/` |
| `slice`, with `units.csv` and packet files (`Slice`, `Packets`) | AD-9, AD-17, AD-23 | Replaced by `slice`, `units` and `unit` in the tools. Its output on the samples stays as a fixture of row digests per table (`tools/fixtures/slice-rows.csv`), not as the Slices themselves: the repository is public and the samples' rows stay out of it |
| `check-doc`, `check-matches`, `assemble-doc`, `find-columns`, `find-pages`, and the reader `in.kb` | AD-14, AD-20 | Rebuilt in the tools; the Java removed afterwards |
| `quiz`, `quiz-score` | Dropped (owner, 2026-12-11) | Deleted with their tests, not rebuilt: more machinery than the check it gives; the review and `check-doc` check a document |
| `lookup` and `KbLookup` (2026-12-10), `tools/kbq.py` (2026-12-11), not committed | AD-19 | Removed |
| Answers files, the `Answer:` line, the guard in `assemble-doc` | AD-16 | Removed; existing answers folded into their documents |
| The to-be skill writing tables and model per tab | AD-25 | Split into shared design and tab's design |
| `kb/<estate>/`, `slices/<estate>/`, `as-is/<estate>/`, `work/<tab>/`, `research/` | AD-24 | Moved to `knowledge/`, `artifacts/` and `samples/` |
| The test that holds skills to Java only | AD-13 | Changed: no installer, no library that does not come with Python |
