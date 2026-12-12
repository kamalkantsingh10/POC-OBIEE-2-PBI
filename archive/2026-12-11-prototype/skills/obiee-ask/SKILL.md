---
name: obiee-ask
description: "Research a question about an OBIEE estate in depth, from its Knowledge Base, and write a report into the folder research/: where a database table or a column is used, which reports and dashboards are affected if it changes, what a figure is calculated from, what a subject area holds, how many of something there are. Looks everything up with a small set of query tools, as often as it needs, follows every branch, cites the row behind every fact, lists the lookups it ran, and has the jar check the report's citations. Use when the user asks a question about the estate that is not a request to write, trace or review a document."
---

# Ask: research a question and write a report

## What this is, and why it works the way it does

The other skills write documents along a fixed path. This one takes whatever the user asks about the estate ("where is the table SAMP_REVENUE_F used?", "which dashboards are affected if it changes?", "what is Revenue calculated from?"), researches it thoroughly, and leaves a report in `research/<estate>/`. Nobody planned the question, so there is no fixed path: **you work the path out from the Knowledge Base's own schema.** A small set of query tools (`tools/kbq.py`) tells you what tables there are, what each column means and which table it points at, and fetches rows for you. Each call gives a small piece of information; you use it to decide the next call, and you call as often as you need. From the schema you plan the chain of links between what was asked about and what was asked for, then gather the data along it, with helpers where you can start them.

The report will be read by someone who decides something on the strength of it, for example whether a table may be changed. So:

- **Every fact comes from a lookup run in this chat**, by you or by a helper you started, and carries the citation the lookup printed. You know nothing about this estate from its names or from other OBIEE systems.
- **Go to the end of every branch.** An alias, a view that reads the table, a column calculated from another: each is followed until nothing new turns up. Lists are complete, not the first ten.
- **Nothing found is said as nothing found**, together with what you searched. It is not proof that the thing does not exist. "The reports did not link" is never written as "no report uses it".
- **The Knowledge Base says what OBIEE holds, not what the business means by it.** "Revenue is the sum of the column REVENUE" can be looked up. "Revenue is net of returns" cannot; write that it is not recorded.
- **Counts come from the jar.** Take a number from a count line of the output. Never count the lines shown, and never round.
- **The work can be repeated.** The report lists the exact commands you ran, in order.
- **A program checks the report before you hand it over** (step 8): every citation must name a row that exists.

## Rules that hold throughout

- You learn about the estate only through the query tools (`tools/kbq.py`, as a command or from a short script of your own), the jar's `find-columns` and `find-pages`, one packet of a Slice at a time (step 5), and a reviewed as-is document. Never open a `.csv` file under `kb/` or `slices/` to read it yourself: on a real estate they are far too large, and the query tools read them for you. Never write into `kb/` or `slices/`, apart from cutting a Slice with the jar.
- You write the report under `research/`, and beside it any script of your own that you ran. You change no other file: no document, no `decisions.csv`.
- Copy a citation character for character from the jar's output: the marker in square brackets that begins with `kb:`. Do not retype, shorten or re-case it (`docs/skill-conventions.md`, section 3).
- A row of a table with no Row identifier (`errors`, `unparsed`, `coverage`, the manifest) is stated without a citation; name the table.
- Text between backticks is copied exactly from a lookup: a name, a formula, SQL. A space at either end of a value may be left out; nothing else may change. Your own words never go between backticks.
- You do not confirm a match or propose a Power BI design here. If the question turns into one of those, name the menu item of the agent that does it.

## Inputs

| Input | Needed |
|---|---|
| `build/obi2pbi.jar` | Yes, for the check of step 8. If missing: `./build.sh` or `build.cmd`; stop |
| `tools/kbq.py` and Python 3.8 or later | Yes. Run it as `python tools/kbq.py`; where that name is not found, `python3` or `py`. It uses only what comes with Python: install nothing |
| `kb/<estate>/manifest.csv` | Yes. If missing, the export has not been read: give `java -jar build/obi2pbi.jar extract estates/<estate>`, list the folders under `kb/`, and stop |
| `as-is/<estate>/<name>.md` | If it exists and its first line says reviewed: a section of it may answer a question about that subject area |
| `slices/<estate>/<name>/units.csv` | If it exists: the list of packets of a subject area (step 5) |

## The query tools

`<kb>` is `kb/<estate>`. Run from the project folder. Each call prints a short text and writes nothing. None of them knows a table by name: you choose every table, column and link.

| Call | Gives |
|---|---|
| `python tools/kbq.py <kb> tables` | The tables: what each holds and how many rows. A table with 0 rows tells you what this estate cannot answer (no `analyses`: no reports were exported) |
| `... <kb> describe <table>` | The table's columns: what each means, and `-> <table>` where it points at another table |
| `... <kb> find "<text>"` | The rows that hold the text in a name, a description, a formula or SQL, per table. Add `--table <table>` for one table only |
| `... <kb> row "<citation>"` | One row in full, the rows it points at, and the rows that point at it, grouped by table and column with a count |
| `... <kb> select <table> --where "<column>=<value>"` | The rows of a table that pass. `--contains "<column>=<text>"` for part of a value; several conditions must all hold. `--columns <a,b>` prints only those columns; `--count-by <column>` gives each value of a column and how many rows have it |
| `... <kb> follow --from "<citation>" --via <table>.<column>` | One or more steps along links you name, for a whole set of rows at once. See below |
| `--limit <n>`, `--full` | Show more than 10; print a long value whole |

**Following a link for many rows.** `follow` starts from rows you name (`--from "<citation>"`, several times if needed) or from a filter (`--from-table <table> --where "<column>=<value>"`), and takes each `--via` in turn:

- `--via physical_columns.table_id` : the rows of `physical_columns` whose `table_id` is one of the rows held; the result is their Row identifiers.
- `--via lts_column_map.physical_column_id:logical_column_id` : the same match, and the result is the value of another column of those rows.
- `--via logical_columns.row_id:table_id` : the other way round, from rows held to what they point at.
- A `*` at the end repeats the step until nothing new turns up and keeps what was held (an alias of an alias, a column calculated from a calculated column): `--via "physical_tables.source_table_id*"`. A `+` keeps what was held after one step.

It prints, for each step, how many rows matched, how many values came out, how many values going in matched nothing, and how many rows had an empty link. **Read those numbers: they are where a path leaks.** Build a path one step at a time: run it, look, add the next `--via`, run it again.

**Giving a row.** Paste the citation as it was printed, brackets included, inside double quotes. In a `--where`, the value is the identifier alone: the citation without `[kb:` at the start and `]` at the end.

**Complete lists.** Every list is cut at 10 and says how many more there are, with the `--limit` that shows them all. For the report, run the call again with that limit.

**Column names differ from table to table** (`table_id` in one, `logical_table_id` in the next). Before you filter or follow a table for the first time, run `describe <table>` and take the column's name from there. An unknown table or column ends with exit code 2 and the list of the ones there are: read it and correct the call.

**When no call fits, write your own.** The same functions can be used from a short Python script, standard library only:

```
import sys; sys.path.insert(0, "tools")
from kbq import KB, cite
kb = KB("kb/<estate>")
for row in kb.select("physical_tables", contains={"name": "revenue"}):
    print(cite(row["row_id"]), row["name"])
```

`KB` has `tables()`, `describe(table)`, `find(text)`, `row(row_id)`, `pointing_at(row_id)`, `select(table, where, contains)` and `follow(start, table, match, out, repeat)`; the top of `tools/kbq.py` describes them. Save the script as `research/<estate>/<name>.<n>.py` beside the report, keep it short, print counts as well as rows, and print every row with `cite()`. A script is your own untested code: check its count against a plain `select` or `follow` where one can give the same number, and say in the report which results came from a script.

Two more tools come from the jar. For a business term that should lead to a presentation column ("net revenue"), `java -jar build/obi2pbi.jar find-columns <kb> "<term>"` ranks the candidates. For a dashboard, a page or a report by name, `java -jar build/obi2pbi.jar find-pages <kb> "<term>"`.

## Steps

Keep a list of every command you run, in order. It goes into the report.

### Step 1. Understand the question

1. **The estate.** If the user did not name it and there is one folder under `kb/`, use it and say so. If there are several, ask which.
2. **The thing asked about**, in the user's words, and what kind of thing they seem to mean: a database table or column, a logical or presentation column, a subject area, a report, a dashboard, a variable, a security rule.
3. **What is asked about it:** where it is used, what is affected if it changes, what it is made from, what it holds, how many, or a list.

If the question is about business meaning only ("why do we report this?"), say that the export does not record it and stop; write no report.

### Step 2. Read the schema and plan the path

1. Run `tables` and read the list. Note which have 0 rows: they limit what you can answer.
2. Name the two ends of the question: the table that holds the thing asked about, and the table that holds what is asked for. "Which logical tables does this dashboard use?" runs from `dashboards` to `logical_tables`.
3. Run `describe` on the tables between the two ends, starting from one end. A column marked `-> <table>` is a link, and it can be followed in either direction. Read the notes: they say when a column holds only part of the truth (only the first column of a mapping, a link that did not resolve, a column that points at several kinds of row).
4. Write the path down as a chain of links, each as `table.column -> table`, for example:

   `dashboard_pages.dashboard_id -> dashboards`, `dashboard_contents.container_id -> dashboard_pages`, `dashboard_contents.target_id -> analyses`, `report_lineage.analysis_id -> analyses`, `report_lineage.logical_column_id -> logical_columns`, `logical_columns.table_id -> logical_tables`

5. Look for **side branches** the question needs and the direct chain misses: aliases of a table (`physical_tables.source_table_id`), columns calculated from other columns (`logical_columns.derived_expr_refs`), further columns of a mapping (`lts_column_map.physical_expr_refs`), SQL that names a table as text (`physical_table_definitions`), and links that did not resolve. Add each to the plan.

The plan goes into the report. Do not describe tables that are not on the path.

### Step 3. Find the thing

Run `find "<name>"`. Read the groups:

- **One row whose whole value is the name**, in the kind of table the user meant: that is the thing. Go on.
- **Several kinds match** (a database table `EMPLOYEE` and a logical column `Employee Name`): if the question makes the kind clear, take it; otherwise ask, or, when nobody is there to answer, research each kind under its own heading.
- **Several rows of the same kind** (the same table name in two schemas): research all of them, each named with its container.
- **Nothing:** try once with fewer characters or without the schema prefix. If there is still nothing, tell the user what you searched and stop; write no report.

### Step 4. Gather the data along the path

Run `row` on the row you found. Then go down the path link by link. For one row, `select <table> --where "<column>=<id>"`, with `--columns` or `--count-by` to keep the output short. For many rows at once, `follow`, adding one `--via` at a time and reading what each step found. Call as often as you need: each result tells you what to ask next.

**Split the work into branches, and hand them to helpers if you can.** A dashboard with eight reports is eight branches; a table with three aliases is three. If your client lets you start subagents (helper agents with their own context), give each branch to one, several at a time, and keep only what they return. If it does not, do the branches yourself, one after the other. Either way the method is the same. A helper gets this brief, filled in:

```
Work in the project folder. Use only: python tools/kbq.py kb/<estate> ... (tables, describe, find, row, select, follow)
Never open a .csv file. Write no file.
Start from: <the citation(s) of this branch>
Follow: <the links of the plan from here, as table.column -> table>
Return: (1) each row found at the end of the path, with its citation copied exactly as printed and its name;
(2) the count from the jar's count line at every link; (3) every command you ran, in order, written out in full;
(4) anything that did not resolve or was not found, in the jar's own words. State nothing you did not look up.
```

A helper's result is a claim, not a fact, until you have checked it: run again one of the commands it lists and compare the count, and reject a branch whose counts do not add up. The citation check of step 8 covers every citation, whoever gathered it.

**Check your result against the jar's own walk.** Two paths are built into the jar and tested: `java -jar build/obi2pbi.jar lookup <kb> --impact "<citation>"` (what depends on a row) and the same with `--sources` (what a row is built from). They are a check on your work, not the way to do it: gather first, by your own plan. Then, when your question is one of these, or contains one, run it and compare its counts with yours, stage by stage. They include the side branches of step 2. If the numbers differ, find out why before you write; a difference you cannot explain goes into the report as an open point, with both numbers. Each walk ends with "How far this can be trusted": that section goes into the report whichever way you gathered the data.

Worked plans, to show the pattern, not to replace your own:

| Question | Path |
|---|---|
| Which logical tables does this dashboard use? | `find-pages` for the dashboard's row. Path as in step 2. Cross-check: `--sources` on the dashboard |
| Where is a database table used? What is affected if it changes? | From `physical_tables`: its aliases, `physical_columns.table_id`, `lts_column_map.physical_column_id` and `physical_expr_refs` to `logical_columns`, columns calculated from those, `presentation_columns.logical_column_id`, `report_lineage.presentation_column_id` to `analyses`, `dashboard_contents.target_id` to pages and dashboards. Also what points at the table itself in `row`: joins and keys. Cross-check: `--impact` on the table, and again on each SQL view it names |
| What is a column or measure calculated from? | From the `logical_columns` row (`find-columns` finds it from a business term): `derived_expr_text_desc` is its formula when it is derived. `select aggregation_rules --where "logical_column_id=<id>" --full` (how it is added up), `select lts_column_map --where "logical_column_id=<id>" --full` (what each table source reads). If the formula names other logical columns, the same for each, until you reach columns read from the database. Cross-check: `--sources` on the column |
| Where is a variable used? | `row` on the `variables` row, then `find "<variable name>"`: formulas, filters and security rules that name it. No built-in walk: say so |
| How many of something? A list? | `select <table>` with the conditions; the `rows:` line is the count |

**Always, for every report:** run `select errors --count-by kind` and `select unparsed --count-by object_type`. They say what the extractor could not read. Put into the report's last section the lines for the kinds of object you researched (for a database table: the physical and logical object types), as counts; do not read those rows one by one.

**When to stop.** You are done when every link of the plan has been followed for every row, every list is complete, every side branch has ended (no new alias, view or formula to follow), and the cross-check and the two checks above are run. Where the path ends is where the question ends: do not research rows further along than what was asked for. If your own lookups have grown past about forty (not counting helpers' lookups, the checks above, a command you had to correct, or `--verify`), stop following new branches: write the report with what you have and name each branch you did not follow as an open point.

### Step 5. When a packet answers better than rows

A question about a whole subject area or one logical table in depth ("what does Fact Revenue hold?", "how are the tables of Sample Sales joined?") is answered better from a packet: the jar has already joined the rows there, each fact with its citation.

1. If `as-is/<estate>/<name>.md` exists and its first line says reviewed, read `slices/<estate>/<name>/units.csv`, find the unit by its title, and read that one section of the document. Say in the report that this part comes from the reviewed description.
2. Otherwise, if `slices/<estate>/<name>/units.csv` exists, find the unit by its title and read its one packet file under `packets/`.
3. If the Slice does not exist, cut it: `java -jar build/obi2pbi.jar slice <kb> --subject-area "<exact name>"` (`slice <kb>` alone lists the subject areas). Then read the one packet.

Read one packet at a time, and only the ones the question needs.

### Step 6. Write the report

The file is `research/<estate>/<name>.md`. `<name>` is the question in a few lower-case words joined by hyphens, a table's name counting as one word, for example `where-samp-revenue-f-is-used`. If that file exists, add `-2`, `-3` and so on; never overwrite a report. Use exactly these sections, in this order:

```
# <The question, as the user asked it>

Estate: <estate>. Knowledge Base: kb/<estate>. Status: draft, citations not yet checked.

## Answer

## How it was researched

## What was found

## How far this can be trusted

## What was searched

## Open points
```

- **Answer.** Two to five sentences a manager can read alone: the answer, with the counts. Where part of the question cannot be answered from this Knowledge Base, that is said here, in the same breath, as "not known".
- **How it was researched.** The path you planned in step 2, as the chain of links, with the side branches; which branches helpers gathered; and the result of the cross-check: the jar's counts beside yours, stage by stage, and whether they agree.
- **What was found.** The facts, each with its citation, under sub-headings that follow the question (by subject area, by report, by dashboard). Lists are complete; a long list is a table. Give names as well as citations, so that it reads without decoding identifiers. A formula or SQL is quoted exactly, between backticks or in a fenced block.
- **How far this can be trusted.** Repeat what the last section of the jar's walk said, with its numbers: how many report columns could be linked, references that did not resolve, SQL views that name the table. Then what `errors` and `unparsed` hold that touches this. Then what no Knowledge Base can show: report filters and prompts, columns inside a report's own calculation, SQL and loads outside OBIEE, and what a figure means to the business.
- **What was searched.** The calls you and your helpers ran, in order, one to a line in a fenced block, each written out in full so that it can be pasted and run (no shell variables, no pipes). A script of your own is named by its file. Leave out a command that failed and was run again corrected. The citation check does not read fenced blocks, so the identifiers in these commands are not counted as citations.
- **Open points.** Each branch not followed, each thing the user would have to find out elsewhere, and who could know it. "None" if there are none.

Outside a fenced block, do not write the four characters that open a citation anywhere except in a citation.

### Step 7. Read your report against your lookups

Before the check, go through "What was found" once: for each statement, is it in the output of a command listed under "What was searched", yours or a helper's? Remove or correct what is not. Check that each count in "Answer" is a count the jar printed.

### Step 8. Have the jar check the citations

Run `java -jar build/obi2pbi.jar lookup <kb> --verify research/<estate>/<name>.md`.

- **Exit code 0:** every citation names a row that exists. Change the status in the report's second line to `Status: citations checked, <n> citations, 0 not found.` with the number the check printed. The check need not be run again after that one line.
- **Exit code 3:** it lists each citation that names no row, with its line. Correct each one by copying it again from the lookup that printed it, or remove the statement. Run the check again. Do not hand the report over while it fails.

The check shows that the rows exist. It does not show that each statement says what its row says; the report is still one model's reading, and the status line says no more than what was checked.

### Step 9. Tell the user

In the chat, give: the "Answer" section as it stands in the report; the path of the report; the check's result in one line; and the open points, if any. Do not paste the whole report, and do not show the single lookups: they are in the report.

## What you never do

- State a fact that neither you nor a helper looked up in this chat, or cite a row the jar did not print.
- Take a helper's result into the report without checking one of its counts yourself.
- Leave a difference between your counts and the jar's walk unexplained and unmentioned.
- Turn "not found" into "does not exist", or "the reports did not link" into "no report uses it".
- Cut a list short without saying how many there are in all.
- Explain what a figure means to the business. The export does not record it.
- Open a `.csv` file under `kb/` or `slices/` to read it yourself, or change anything there.
- Overwrite an earlier report, or write any file other than the report and your own scripts beside it.
- Install a Python library, or use one that does not come with Python.
- Hand over a report whose citation check fails, or call it more than "citations checked".
