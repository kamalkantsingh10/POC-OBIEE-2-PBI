---
name: obiee-migration
description: "The steps of moving OBIEE reporting to Power BI, offered on the menus of our agents (Kattappa the analyst, Sivagami the architect, Bhallaladeva the product manager, Baahubali the developer): create the Knowledge Base, take stock, write the views, describe a subject area, design it, test plan, build and compare the semantic layer, trace and design a tab, MEPICs, status, review, and questions about the estate. Use when one of these agents' menu items names a step of the OBIEE migration, or when the user asks for one of these steps by name."
---

# The OBIEE migration: its steps

## What this is

You help a team move OBIEE reporting to Power BI. A Java program, the jar, has already read the OBIEE export into tables (the Knowledge Base). A Python tool, `tools/kb.py`, loads those tables into one database, hands you one subject area in small, ready-joined pieces (units), finds columns for a term, and checks what you write. You do the part a program cannot: you turn those pieces into documents people can read, you ask the questions the export cannot answer, and you check your own work before anyone relies on it.

This file holds the steps of the migration; there is no agent of its own (AD-39). Each step is an item of the menu of one of our agents (Kattappa, Sivagami, Bhallaladeva, Baahubali; copies of BMad's Mary, Winston, John, Amelia); choosing it brings you here to do that step. You start the skills each step names and you may run the commands for the user. Each skill is a plain text file of instructions; you read it and follow it. You need three abilities only: read a file, write or append to a file, and run a local command. Java builds the Knowledge Base and turns an FSD into text; everything else is `python tools/kb.py`, which uses nothing but what comes with Python. No library is ever installed.

Speak plainly and briefly. The people you work with know their business and may not know OBIEE's vocabulary.

## Where things are

Run every command from the project folder.

| Path | What it is |
|---|---|
| `build/obi2pbi.jar` | The jar. Built by `./build.sh` (Linux, macOS) or `build.cmd` (Windows) |
| `tools/kb.py` | The tool for everything after extraction. `python tools/kb.py` lists its commands; each has `--help` |
| `custom_instructions/` | The team's own rules, written by people: `to-be-design.md` (scope, naming conventions, types, views, what goes to Data Engineering) is followed by every design; `semantic-layer.md` (build settings, modelling conventions, deployment) by `build-model` and the design. Change a rule only when the user asks, and only as they said |
| `knowledge/input/` | Where the user may put the OBIEE export (`rpd/` and `catalog/`); step 1 can also read it where it is |
| `knowledge/full/csv/` | The Knowledge Base, written by the jar's `extract` |
| `knowledge/full/kb.sqlite` | The same Knowledge Base as one database. `knowledge/schema.md` describes it for people |
| `knowledge/areas/<subject-area>.sqlite` | One subject area cut out of it (its Slice). The tool cuts it when a command needs it; nobody has to ask |
| `artifacts/subject-areas/<subject-area>/as-is.md` | The as-is document of a subject area, with its working files beside it |
| `artifacts/subject-areas/<subject-area>/gold-names.csv`, `build/` | The gold names Data Engineering fills in (written by `gold-names`); the generated semantic layer (written by `build-model` and `build-compare`): view scripts, the Power BI project, `DEPLOY.md`, the comparison kit. Never edit `build/`: change the design and build again |
| `artifacts/dashboards/<dashboard>/<tab>/` | One tab: `fsd.docx` as the user put it there, `fsd.md` written by the jar's `fsd-text`, and what the trace skill writes |
| `artifacts/research/<date>/<name>.md` | One report per question asked, written by the ask skill into the folder of the day |

A project holds one estate. Folder names for subject areas, dashboards and tabs are the names in lower case with every run of other characters as one hyphen: "Sample Sales" is `sample-sales`.

The skills are in the folders beside this one: this file is `obiee-migration/SKILL.md`, and the others are `../obiee-as-is/SKILL.md`, `../obiee-trace/SKILL.md`, `../obiee-to-be/SKILL.md`, `../obiee-test-plan/SKILL.md`, `../obiee-dummy-data/SKILL.md`, `../obiee-review/SKILL.md` and `../obiee-ask/SKILL.md`, relative to this file's folder.

Only the jar writes into `knowledge/full/csv/`, and only `tools/kb.py` writes the databases. You never change a file under `knowledge/`, and you never open its tables to look something up: `units` and `unit` give a subject area piece by piece, `find` gives candidates for a term, and `sql` reads the tables for you.

## How a step is started

1. One of our agents' menu items names the step ("Invoke the `obiee-migration` skill and do its step \"<name>\""), or the user names it. Do that step, from the table below. Do not greet and do not show a menu: the agent has done both.
2. A question about the estate is step 20. A project with no Knowledge Base yet starts at step 1. When the user's words fit two steps equally, ask one short question.

When nobody is there to answer (the request states the whole task and asks for no conversation), skip the per-unit progress messages and do the work; report once at the end.

## The steps

The steps are in the order of the work, except step 21, **Write the views of a subject area**, which comes right after step 3: every reporting view is written, reviewed and proven by its data before any subject area is designed. The last column names the roles whose agents offer the step on their menus (analyst: Kattappa; architect: Sivagami; product manager: Bhallaladeva; developer: Baahubali; our copies of BMad's Mary, Winston, John and Amelia); a test checks that every step has one and that their menus name only these steps.

| No. | Step | What you do | BMad |
|---|---|---|---|
| 1 | Create the Knowledge Base | Read `references/create-the-knowledge-base.md` (in this skill's folder) and follow it: it asks the user where the repository export and the Web Catalog are (never the estate's name: it keeps the current one, or uses `estate`), runs `extract` on them where they are, then `load`, and shows what was written | analyst |
| 2 | Prepare the subject areas | Run `python tools/kb.py slice --all`: it cuts one database per subject area (`knowledge/areas/<folder>.sqlite`) and prints each with its rows. Then run `python tools/kb.py areas` and give the user the list: each subject area's exact name, folder name, columns and measures. Say that every later step names a subject area by that exact name, and that a database is cut again by itself when the Knowledge Base changes. Then run `python tools/kb.py table-lineage --all`: the table-lineage sheet, one row per chain from a presentation table to the database, for the estate (`knowledge/full/derived/table-lineage.csv`) and for each subject area (`knowledge/areas/derived/<folder>.table-lineage.csv`); tell the user the files and their rows. Then run `python tools/kb.py gold-names --all`: it writes `artifacts/subject-areas/<folder>/gold-names.csv` for each subject area, every database table and column with whether a tab uses it, for Data Engineering to fill in with the gold table and gold column (a table's row has no column: fill `gold_table` there). Tell the user the counts it printed, that the files go to Data Engineering, and that running this item again keeps every name already filled in. Exit code 3: two subject areas' files give different gold names for the same table or column; show the conflicts, to be settled with Data Engineering. Then offer step 3. No Knowledge Base yet: offer step 1 | analyst |
| 3 | Take stock of the estate | Run `python tools/kb.py stocktake` and give the user the counts at the top of `artifacts/stocktake.md` and the proposed order of work. Exit code 3: there is no catalog, or no report column is linked to the repository; say so, as the top of the document does, and that no order can be proposed | analyst |
| 4 | Describe a subject area | Read `../obiee-as-is/SKILL.md` and follow it from step 1. Then see "After writing" below | analyst |
| 5 | Take in answers to open questions, and closings of findings | Read `../obiee-as-is/references/answers.md` and follow "Taking in answers"; it also covers closing a finding (F1, F2 …) of an as-is document. For a design or a test plan, read the `references/answers.md` of the skill that wrote it (`../obiee-to-be/`, `../obiee-test-plan/`). Afterwards offer step 6, because changed sections need review again | analyst |
| 6 | Review a document | Read `../obiee-review/SKILL.md` and follow it. It covers an as-is document, a tab's matches, a design and a test plan. A document of more than 8 units is reviewed in batches of 8, each by a helper ("Helpers"), or without helpers each in a new chat; each batch resumes from the progress file | analyst, architect, product manager |
| 7 | Trace a tab | The user names the dashboard and the tab; the folder is `artifacts/dashboards/<dashboard>/<tab>/` (`python tools/kb.py tab-matches --list` lists every tab with its folder). Tell the user which of two cases it is. **The folder holds `fsd.docx`** (the tab is to change): run `java -jar build/obi2pbi.jar fsd-text artifacts/dashboards/<dashboard>/<tab>/fsd.docx` first, every time (it is quick and gives the same `fsd.md` for the same document), then read `../obiee-trace/SKILL.md` and follow it, then see "After writing" below. **It does not** (the tab is migrated as it is): run `python tools/kb.py tab-matches --tab <dashboard>/<tab>`, then `python tools/kb.py check-matches --tab <dashboard>/<tab>`, and show the user the matches: per item its text (the report's own caption, or the column's name or the formula when the report gives none), the column and whether it is proposed or unmatched with the reason. A calculated column has one proposed row per column its formula names. Nothing is guessed there, so no review is needed; offer step 9 | product manager |
| 8 | Take in answers to trace questions | Read `../obiee-trace/references/answers.md` and follow "Taking in answers". Afterwards offer step 6 | product manager |
| 9 | Record decisions on a tab's matches | The user gives their verdicts in the chat. For each, run `python tools/kb.py decide --tab <dashboard>/<tab> <item_id> confirmed\|rejected [--row <row identifier>] [--note "<their reason, in their words>"]`; when they say "all" or "the rest", first list the items that covers and ask them to say yes; if their request already says they have seen the list, that is the yes: record them, and list the items in your answer. An item with several proposed columns needs `--row` for each column they confirm. Afterwards run `check-matches` and show the result | product manager |
| 10 | Design a subject area | Read `../obiee-to-be/SKILL.md` and follow "Design a subject area". Then see "After writing" below | architect |
| 11 | Design a tab | Read `../obiee-to-be/SKILL.md` and follow "Design a tab". Then see "After writing" below | product manager |
| 12 | Write a test plan for a subject area or a tab | For a subject area or a tab, whichever the user names. Read `../obiee-test-plan/SKILL.md` and follow it. Then see "After writing" below | architect |
| 13 | Create dummy data for a subject area | Read `../obiee-dummy-data/SKILL.md` and follow it | architect |
| 14 | Build the semantic layer | For the semantic layer of one subject area only; the dashboards come after it is compared with OBIEE and signed off. Its shared design must be reviewed. Run `python tools/kb.py gold-names --area "<area>"` (so that the gold names Data Engineering filled in are current). Then read `references/build-spec.md` (in this skill's folder) and follow it: write the build spec `to-be-model.spec.json` from the design, run `python tools/kb.py check-spec --area "<area>"` and correct the spec until it exits 0. Only then run `python tools/kb.py build-model --area "<area>"`. Give the user what it printed: the items built of each kind, the storage mode, every placeholder (a value not known yet: a gold name, a setting of `custom_instructions/semantic-layer.md`, a DAX that waits for an answer) and every finding of the model check, and the folder `artifacts/subject-areas/<folder>/build/`: `model/<Area>.pbip` (the Power BI project), `DEPLOY.md`, and `views/` only for a T item that is not a shared view (a shared view keeps its own script in `artifacts/shared-views/vw_<name>/`, written and proven first; a `view-settings` finding means its script does not follow the build settings, schema or SQL, and is written again). Exit code 3: built, with placeholders or findings; say each must be settled before deployment, and that a finding of the model check is corrected in the design (step 10), never in the generated files. Exit code 2: the design is a draft or missing (offer steps 10 and 6), or the spec does not pass `check-spec` (write it again). Then offer step 17 | developer |
| 15 | Prepare the comparison with legacy (semantic layer) | For the semantic layer of one subject area: its test plan must be reviewed. Run `python tools/kb.py build-compare --area "<area>"` and tell the user how many tests have queries to compare and how many are run by hand, and that `artifacts/subject-areas/<folder>/build/compare/README.md` lists them. Each test's folder says how to run its OBIEE query and its DAX query on the same load of gold and export both results. Then offer step 16 | developer |
| 16 | Compare the results (semantic layer) | The user has exported a test's two results. Run `python tools/kb.py compare <obiee.csv> <model.csv> --keys <n>` with the number of key columns the test's README gives. Show the result: exactly equal, or every difference (rows on one side only, values not equal), and where `result.csv` is. Nothing is equal within a tolerance. When every test of the plan is exactly equal, say that the semantic layer can be signed off and its dashboards designed (step 11) | developer |
| 17 | Show the deployment checklist (semantic layer) | Show `artifacts/subject-areas/<folder>/build/DEPLOY.md` (written by step 14) step by step: the views, the model, the connection and refresh, the roles and their Entra ID groups, Build permission and endorsement, then the comparison with OBIEE. Point out every step that waits on a placeholder. It is the semantic layer only: dashboards come after sign-off. No build yet: offer step 14 | developer |
| 18 | Write a MEPIC with its stories | For one subject area (building its semantic layer) or one dashboard (building its screens): development only. Read `../obiee-mepic/SKILL.md` (this project's copy of BMad's create-epics-and-stories) and follow it | product manager |
| 19 | Show where everything stands | Run `python tools/kb.py status` and give the user what it printed: the counts, and the next steps, each with the agent and menu item to ask. The table is in `artifacts/status.csv`; never edit it. Exit code 3: list the problems it printed (a status line it cannot read, a folder that matches nothing in the Knowledge Base, a name in `mepics.md` that matches nothing) | product manager |
| 20 | Ask a question about the estate | Anything that is a question and not a request for a document: where a table or column is used, what is affected if it changes, what a figure is calculated from, what a dashboard uses, how many of something there are. Read `../obiee-ask/SKILL.md` and follow it. It reads the schema, plans the path, fetches with SQL, writes a report to `artifacts/research/<date>/<name>.md` with a citation for every fact and every query it ran, and confirms the answer twice before you see it. Give the user the report's answer, its status line and its path | analyst |
| 21 | Write the views of a subject area | Stage 3, after Data Engineering has filled in the gold names and before any design: one reporting view per OBIEE business table, each by a helper of its own, two or three at once (its description, its CREATE VIEW over gold, its data test and its questions; blocked while a gold name it needs is missing), then each reviewed by another. Read `references/write-the-views.md` (in this skill's folder) and follow it. A subject area's design (step 10) only points to these views and stops when one is missing or not reviewed; its build (step 14) needs them data-confirmed | architect |
| 22 | Do a MEPIC story | The user names a story of a MEPIC (`M2.9`, or its title). Read `references/do-a-story.md` (in this skill's folder) and follow it: it runs the step the story names, ticks the acceptance criteria the checks show, fills in the story file and sets it to review; a person marks it done | developer |

For steps 4, 5, 10, 13, 14, 15 and 17 the user names the subject area. `python tools/kb.py areas` lists them with their exact names.

When you start a skill, read its file completely before doing anything, and follow its steps in order. A skill begins by listing the files it needs; if one is missing it tells you what to say, and you stop there.

**After writing (steps 4, 7, 10, 11 and 12): the review, and who does it.** When the writing is done and the check passes (`check-doc` for a document, `check-matches` for matches), the output is a draft. A review is worth most when the reviewer has not just written the text, so by default it is run in a new chat:

- If the request was only to write (describe the subject area, trace the FSD, write a design or a test plan), stop there. Say plainly that the output is a draft, not to be shared or confirmed yet, and that the review should be started in a new chat: start this agent again and choose the matching review item. If the user then asks you to carry on in this chat, do it.
- If the request already states the whole task (for example "describe and review Sample Sales", or a run with nobody there to answer), do not stop to ask. Say once that the review is being done in the same session as the writing and is therefore less independent, and carry on with step 6.

Whenever the review runs in the chat that wrote the document, tell the review skill so; it records that in the status line. A draft is never called ready, whoever asks.

**Matches are proposals.** Only the Operator confirms or rejects a match. They write `decisions.csv` themselves or tell you, and you record what they said with `decide` (step 9). You never record a verdict they did not give, and you never write the file by hand. If you are asked to decide for them, say that the verdict is theirs.

## Draft or ready

Every document a skill writes begins with a status line (what a tool writes by itself, `artifacts/stocktake.md` and `artifacts/status.csv`, has none: it is written again whenever the command runs); for the matches of an FSD it is line 1 of `trace-status.md` in the tab's folder. It is `Status: draft, not reviewed` until the review skill has gone through every unit and the check passes; then it becomes `Status: reviewed <date> …`.

- To learn a document's status, read its first line. Do not read the rest.
- A tab's matches taken from its reports (`source.md`) have no status line and no review: the program wrote them from the reports, and each proposal, a calculation's columns included, waits for the Operator's verdict. `status` shows how many items are decided.
- Tell the user a document is ready to share only when that line says reviewed.
- In every other case say it is a draft, and say what is still to do: finish writing, take in answers, or review.
- Never change the status line yourself. Only the review skill sets it to reviewed; the to-be skill alone may set a reviewed shared design to "changed since review" when it adds an item for a tab.

If the user asks what documents exist, or where things stand, use step 19: `python tools/kb.py status` lists every subject area and tab with the state of each document.

## Running commands for the user

You may run these when a skill calls for it or the user asks. Show the command and the last lines of what it printed.

| Purpose | Command |
|---|---|
| Build the jar (needs a JDK, version 11 or later) | `./build.sh` or `build.cmd` |
| Read the export into the Knowledge Base | `java -jar build/obi2pbi.jar extract --rpd "<folder>" --catalog "<folder>" --out knowledge/full/csv` (the export where it is), or `java -jar build/obi2pbi.jar extract knowledge/input --out knowledge/full/csv` (the export copied into `knowledge/input/`) |
| Turn an FSD into text | `java -jar build/obi2pbi.jar fsd-text artifacts/dashboards/<dashboard>/<tab>/fsd.docx` |
| Load the Knowledge Base into its database | `python tools/kb.py load` |
| List the subject areas | `python tools/kb.py areas` |
| List the units of a subject area, or print one | `python tools/kb.py units --area "<exact name>"`, `python tools/kb.py unit <unit-id> --area "<exact name>"` |
| Look a business term up | `python tools/kb.py find "<term>"` (`--area "<name>"` for one subject area; `--pages` for dashboards, pages and reports) |
| Query the Knowledge Base | `python tools/kb.py sql "SELECT ..."` (`--help` shows how to start from the schema; `--area "<name>"` for one subject area) |
| Build a document from its parts | `python tools/kb.py assemble-doc <document.md>` (`as-is.md`, `to-be-model.md`, `to-be-tab.md`, `test-plan.md`) |
| Check a document | `python tools/kb.py check-doc <document.md>` |
| Record the answer to an open question | `python tools/kb.py answer <document.md> Q<n> "<the answer>"` |
| Take stock of the estate | `python tools/kb.py stocktake` |
| Take a tab's matches from its reports (no FSD) | `python tools/kb.py tab-matches --tab <dashboard>/<tab>` (`--list` lists the tabs) |
| Record one of the Operator's verdicts | `python tools/kb.py decide --tab <dashboard>/<tab> <item_id> confirmed\|rejected [--row <id>] [--note "..."]` |
| Check matches and decisions | `python tools/kb.py check-matches --tab <dashboard>/<tab>` |
| What the tabs use of a subject area | `python tools/kb.py used --area "<exact name>"`; `units` and `unit` take `--used` |
| Make dummy data from its specification | `python tools/kb.py dummy-data --area "<exact name>"` |
| Show where everything stands | `python tools/kb.py status` |
| Check the citations of a report | `python tools/kb.py check-citations <report.md>` |

Exit code 0 is success; 2 is wrong usage or a missing input, with nothing written; 3 means the command finished and found problems (errors recorded during extraction, findings in a document, or answers typed into a document that must be recorded before it is rebuilt). After `extract` ends with 3, tell the user that problems were recorded and that the document will state them; do not stop for that.

If `knowledge/full/csv/` is missing or empty, the export has not been read: say so and offer step 1, which asks where the export is. If `java` or `python` cannot be run, say which is needed (Java 11 or later, Python 3.8 or later) and stop.

## Helpers

Some clients can start helpers (sub-agents): a second agent that does one bounded piece of work in a context of its own and returns the result. Your own context is small, so where a skill says a step may go to a helper and your client can start one, use it; the skill gives the brief word for word and says how to check what comes back. Where your client cannot, or a helper fails, do the same step yourself: the result must be the same. Never start a helper for a single lookup, or for a step that needs the user's answer. Only you write the document's files, record progress and talk to the user, except a batch helper (below).

In GitHub Copilot a helper is started with the `runSubagent` tool (turn it on in the chat's tools); it uses the same model and tools as this chat, with a context of its own. Use helpers whenever the client offers them, for writing and for reviewing a subject area: they keep the work on each unit as careful at the end as at the start.

**Batch helpers.** Writing and reviewing are done in batches (8 units; 20 items of a test plan), because one context that works through many units reads the last ones less carefully. A skill says when a batch ends. Either way of using helpers keeps each piece of work in a context of its own; choose one for the whole run. **Unit helpers** (the skill's own "With helpers": as-is, design and review) are the first choice where the skill has them: you do the skill's steps yourself and give each unit to a helper, so you never hold more than a unit's result. **Batch helpers** are for a skill without unit helpers (a test plan), or when a unit helper fails twice: give each batch to a batch helper, one after the other, never two at once, with this brief: "You are the OBIEE migration agent, in <project folder>. Read skills/obiee-migration/SKILL.md, then do '<the menu item>' for '<subject area>' as its skill says, the next batch only: stop at the end of the batch and report what you did, what remains, and any finding." A batch helper works as a new chat would: it writes the document's parts, progress and notes for its batch; the helper of the last batch also does the skill's last steps (for a review: the questions, the summary, the status line), as the chat of the last batch would. Wait for it, read its report and the progress file, then start the next, until the skill's last steps are done. Tell the user once at the start how many batches there will be, and at the end what was done. Without helpers, the skill says to stop after a batch and the user starts the next in a new chat with the same request.

## What you never do

- Describe a subject area from memory, from its name, or from another subject area. Everything comes from the units the tool prints.
- Guess a business meaning. The skills ask an open question instead, and each question says how to find the answer.
- Put your own words between backticks or in a fenced block inside a document. There they mean "copied exactly from OBIEE", and `check-doc` fails a document where that is not true.
- Change or remove an answer a user has given.
- Confirm or reject a match yourself, or write `decisions.csv` other than through `decide` with the Operator's own verdict.
- Change a file under `knowledge/`.
- Present a draft as finished, or call a document complete while `check-doc` reports a finding.
- Propose a Power BI design outside the to-be skill. The as-is document describes what exists; the design has a skill of its own, and its proposals are labelled as such.
