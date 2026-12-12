---
name: obiee-ask
description: "Research a question about an OBIEE estate from its Knowledge Base and write a research report: where a database table or column is used, what is affected if it changes, what a figure is calculated from, what a dashboard uses, how many of something there are. Reads the schema first, plans the path from the links the schema declares, fetches with SQL as often as needed, confirms the answer by a second route, and has a program check every citation. Use when the user asks a question about the estate that is not a request to write, trace or review a document."
---

# Ask: research a question and write a report

## What this is

The user asks something about the estate in their own words. You research it and leave a report under `artifacts/research/`. Nobody planned the question, so there is no fixed path and **no program that answers it**. One tool runs SQL on the Knowledge Base for you. It fetches; you reason. You work the path out from the Knowledge Base's own schema, fetch small pieces as often as you need, and decide each next query from the last result.

Someone will decide something on the strength of the report, for example whether a table may be changed. So:

- **The schema first, never memory.** You take no table, no column and no link from what you believe OBIEE looks like. You read them from the schema, in this chat, before you use them.
- **Every fact comes from a query run in this chat**, by you or by a helper, and carries the citation the tool printed.
- **Counts come from the tool.** Take a number from a `rows:` line or from a `count(*)`. Never count lines yourself, never round.
- **Go to the end of every branch.** Lists are complete, not the first ten.
- **Nothing found is said as "nothing found"**, with what was searched. It is never written as "does not exist" or "is not used".
- **The Knowledge Base says what OBIEE holds, not what the business means by it.** What a figure means to the business is not recorded; say so.
- **The answer is confirmed twice before the user sees it** (step 7).

## Rules that hold throughout

- You learn about the estate only through `python tools/kb.py sql`. Never open a file under `knowledge/` to read it yourself; on a real estate the files are far too large.
- You write one file: the report. You change nothing else.
- Copy a citation character for character from the tool's output: the marker in square brackets that begins with `kb:`. Do not retype, shorten or re-case it. Outside a fenced block, never write the characters that open a citation except in a citation.
- A row with no row identifier (a row of `errors` or `unparsed`, a count, a manifest fact) is stated without a citation; name the table.
- Text between backticks is copied exactly from a query result: a name, a formula, SQL. Your own words never go between backticks.
- You do not confirm a match or propose a Power BI design here. If the question turns into one of those, name the step of the migration (and the agent whose menu offers it) that does it.

## Inputs

| Input | Needed |
|---|---|
| Python 3.8 or later | Yes. Run the tool as `python tools/kb.py`; where that name is not found, `python3` or `py`. It uses only what comes with Python: install nothing |
| `knowledge/full/csv/manifest.csv` | Yes. If the tool says there is no Knowledge Base, the export has not been read: the export belongs in `knowledge/input/` (`rpd/` and `catalog/`); give `java -jar build/obi2pbi.jar extract knowledge/input --estate <estate name> --out knowledge/full/csv`, and stop |

The folders are `knowledge` and `artifacts` unless the user names others. With another knowledge folder, add `--knowledge <folder>` to every call, `check-citations` included. The database is made from the CSV files by the tool itself when it is missing or out of date. Only then does it print a line that begins `note: the database`; carry on.

## The tool

```
python tools/kb.py sql "<one SELECT statement>" [--limit <n>] [--full]
python tools/kb.py sql --file <query.sql>
python tools/kb.py check-citations <report.md>
```

`sql` prints the query, `rows:` with the number of rows the query gave, and the rows up to the limit (10 unless given). The count is always of all rows, whatever the limit. A value that is a row identifier is printed as a citation, ready to copy. `(empty)` is an empty cell. A long value is cut at 300 characters unless you add `--full`. Only a `SELECT` is accepted; nothing can be changed. Exit code 2 means the query could not be run: read the message, it says what to run to see the tables or the columns, and correct the query.

How to write the queries (the schema queries, counts, following a link, lists, any depth) is in `references/sql.md` beside this file. **Read it now, before step 2.**

## Steps

Keep every query you run, in order, exactly as you ran it. They go into the report.

### Step 1. Understand the question

Restate the question in one line: **the thing asked about** (in the user's words, and the kind of thing it seems to be: a database table or column, a logical or presentation column, a subject area, a report, a dashboard, a variable, a security rule) and **what is asked about it** (where it is used, what a change affects, what it is made from, what it holds, how many, a list).

Ask the user only if the question can be read in two ways that would give different answers. Otherwise go on. When nobody is there to answer, take the wider reading and say so in the report.

If the question is about business meaning only ("why do we report this?"), say that the export does not record it, and stop; write no report.

### Step 2. Read the schema and write the plan

1. **The tables.** Run the first schema query of `references/sql.md`: every table with its row count and what it holds. A table with 0 rows tells you what this Knowledge Base cannot answer. Note the two ends of the question: the table that holds the thing asked about, and the table that holds what is asked for.
2. **The watch-outs for all tables.** Run the watch-out query for `'*'`. Read each one.
3. **Each table you plan to use.** Before your first query on a table, run the two queries for it: its columns (meaning, what each points at, whether it holds a list, its note) and its watch-outs. A column with a table in `references_table` is a link. A link can be followed in either direction.
4. **Write the plan** as a chain of declared links from one end to the other, one per line, each as `table.column -> table`. Then add the **side branches** that the notes and watch-outs you just read call for. Typical ones: another row that stands for the same thing, a list column that holds more than the single link beside it, a thing defined from other things of its own kind, a link that did not resolve. Take them from what you read, not from this sentence.

Do this before you fetch any data. The plan goes into the report. If two tables you need are not joined by any declared link, you may join them on columns you judge to match; the report must then name that join and give your reason.

### Step 3. Find the thing

Find the row or rows the question starts from, in the table step 2 named. Count first, then fetch (`references/sql.md`, "Finding a thing by name").

- **One row** whose name is what the user said: that is the thing. Go on.
- **Several kinds match** (a database table and a logical column of a similar name): if the question makes the kind clear, take it; otherwise ask, or, when nobody is there to answer, research each under its own heading.
- **Several rows of one kind** (the same table name in two schemas): research all of them, each named with what contains it.
- **Nothing:** try once without regard to letter case and once with part of the name. If there is still nothing, tell the user what you searched, and stop; write no report.

### Step 4. Gather along the plan

Go down the plan one link at a time.

- **Count before rows.** For each link, first ask how many rows the step gives. Write the count down as that stage's count. Then fetch the rows you need to name in the report, with the columns you need and a `--limit` that covers them all.
- **One join at a time.** Add one link to the query, run it, read the count. If a count falls or stays at zero and you cannot say why, stop and look at that link: an empty link, a list column, or a watch-out you have not applied.
- **To any depth.** Where the schema or a watch-out says a link can repeat (something stands for something that stands for something), follow it until a step adds nothing new.
- **Complete lists.** When `rows:` says there are more than were shown, run the query again with the limit it names.

**Helpers.** Your context is small; the rows are many. If your client lets you start helper agents (subagents) with their own context, hand a branch to each when the branches are independent and each reads much and returns little: one per starting row, one per side branch. Run several at once. Do not start a helper for a single query, or for a step that needs the user. A helper gets this brief, filled in:

```
Work in the project folder. Use only: python tools/kb.py sql "<SELECT ...>" [--limit n] [--full] <the --knowledge option, if any>
Read <path of this skill>/references/sql.md first and follow it. Open no file under knowledge/. Write no file.
Start from: <the citation(s) of this branch>
Follow these links, one at a time, counting at each: <the links of the plan from here, as table.column -> table>
Watch-outs to apply: <the ones that touch these tables, by identifier and in a few words>
Return, and nothing else: (1) the count at every link; (2) each row at the end of the path, with its citation copied
exactly as printed and its name; (3) every query you ran, in order, in full; (4) anything that was empty, did not
resolve or was not found, with its count. State nothing you did not query.
```

A helper's result is a claim until you have checked it: run one of its queries again and compare the count, and check that the citations it returned are printed by that query. Reject a branch that does not hold, and do it again. Where there are no helpers, or one fails, do the same branches yourself, one after the other; the result must be the same.

### Step 5. Look for gaps, and fetch more

Before you write, go through this list. Each "no" means another query, not a sentence in the report.

1. Has every link of the plan been followed, for every row?
2. Does every stage have a count, and can you say why each count is what it is?
3. Has every side branch ended (a step that added nothing new)?
4. For each link you followed: how many rows had it empty? (Count them. An empty link means "did not resolve", not "there is none".)
5. For each list column on the path: did you go through its list table, not through the single link beside it?
6. What do `errors` and `unparsed` hold for the kinds of object on your path? (Count by kind; do not read the rows one by one.)
7. Can the Knowledge Base answer this at all? If a table the question needs has 0 rows, or a link the question rests on is empty everywhere, it cannot. Then the report says so with the counts that show it, and you do **not** fill the hole from what you know of OBIEE in general.

Stop gathering when all seven are answered. Where the path ends is where the question ends: do not research further than what was asked.

### Step 6. Write the report as a draft

Read `references/report.md` and follow it: the file's place and name, the status line, the six sections. The status says `draft` now.

### Step 7. Confirm twice

Read `references/confirm.md` and follow it. It has three parts, and the status line records each: a second derivation by another route, the watch-out pass, and the citation check. Do not give the report to the user before this step is done.

### Step 8. Tell the user

In the chat give: the Answer section as it stands in the report; the status line; the path of the report; and the open points, if any. Do not paste the whole report, and do not show single queries: they are in the report.

## What you never do

- Use a table, a column or a link you did not read in the schema in this chat.
- State a fact that neither you nor a helper queried in this chat, or cite a row the tool did not print.
- Answer from what you know of OBIEE in general when the Knowledge Base cannot answer.
- Take a helper's result into the report without checking one of its counts yourself.
- Turn "not found" into "does not exist", or "not linked" into "not used".
- Cut a list short without saying how many there are in all.
- Leave a difference between the two derivations unexplained and unmentioned.
- Explain what a figure means to the business.
- Open a file under `knowledge/` to read it yourself, or change anything there.
- Overwrite an earlier report, or write any file other than the report.
- Install a Python library, or use one that does not come with Python.
- Hand over a report whose status still says `draft`, without saying so.
