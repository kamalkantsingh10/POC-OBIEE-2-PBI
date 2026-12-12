---
name: obiee-dummy-data
description: "Create invented data for the new tables of one subject area's shared design, so the Power BI semantic model can be built and tried before real data is loaded: writes a data specification (spec.csv) from the reviewed shared design, one column at a time, then runs the generator, which checks keys, references and hierarchies. Use when the user asks for dummy data, test data, sample data or made-up rows for a subject area's new model."
---

# Dummy data: invented rows for a subject area's new tables

## What this produces, and why it works the way it does

You write one file, `artifacts/subject-areas/<area-folder>/code/dummy-data/spec.csv`, the data specification. A program, `python tools/kb.py dummy-data`, reads it and writes one `dummy-<table>.csv` per new table beside it. You decide what the data looks like; the program makes the rows and proves that they hold together: every key unique, every reference found, every hierarchy rolling up, no table empty.

- **Invented, and plainly so.** The Knowledge Base holds the structure of OBIEE, never its data. No value comes from OBIEE. Names of people, customers, products and places are made up and look made up (`Customer 0001`, `Brand Alder`, `Northport`).
- **From the design.** Every table and column of the specification is a `T` item of the shared design, in the design's order. Nothing is added and nothing is left out.
- **Enough to try the model, no more.** A dimension table has at most a few hundred rows, a fact table a few thousand. The user may ask for more (`--rows-scale`).

Dummy data shows that a model holds together. It cannot show that a figure matches OBIEE, and you never say that it does.

## Inputs

`<area>` is the subject area's exact name (`python tools/kb.py areas` lists them); `<area-folder>` is that name in lower case with every run of other characters than letters and digits as one hyphen. Run every command from the project folder.

| Input | Needed |
|---|---|
| `artifacts/subject-areas/<area-folder>/to-be-model.md` | Yes. Its first line must say `reviewed` or `changed since review`. If it says `draft`, stop: say the shared design must be reviewed first (the agent's "Review a document") |
| `docs/dummy-data-spec.md` | Yes. The exact form of the file, every type, role and rule, with examples. Read it whole before step 2 |
| `artifacts/subject-areas/<area-folder>/as-is.md` | Only to look up one section: the levels of a drill path, the values a filter names. Read the one section, never the whole document |
| `artifacts/subject-areas/<area-folder>/code/dummy-data/spec.csv` | If it exists, ask the user: write it again from the design, or only run the generator on it as it is. A specification the user changed by hand is theirs; never overwrite it without that yes |

## Steps

### 1. Read the design's items, one section at a time

Read from `to-be-model.md` only these sections, in this order, and write what you need into a notes file `code/dummy-data/notes.md` as you go (you may be stopped; the notes are how you carry on):

1. `## New tables and views`: per `T` item its name and its columns (`T<nn>.C<nn>`, name, type, whether it may be empty, what it comes from). The name is the item's own name after its identifier: for a reporting view the view's name (`vw_w_sales_f`) and its columns' view names (lower case), never the OBIEE or gold name, so that the data loads into the model the build tool generates. Write a T item marked `Used by a tab: no` as well: the model carries the whole subject area.
2. `### Relationships`: per `R` item, which column is the key of the "one" side and which column points at it.
3. `### Hierarchies`: per `H` item, its levels in drill order, and the column of each level.
4. `### Measures`: which column each measure adds up.
5. `### Security`: per `S` item, the column it filters on.

### 2. Decide each table

- **Kind.** A table whose columns point at other tables' keys, and whose columns measures add up, is a fact table: 2000 to 5000 rows. Every other table is a dimension: its rows are the number of members it needs, at most a few hundred. A date dimension has one row per day of one year (365 or 366).
- **Order.** Write the tables in the design's order; the program fills a table after the tables it refers to.
- **A table the design gives no key** (a fact table whose key is "missing"): give no column the role `key`; its references and measures are enough. Do not invent a key.
- **A date dimension whose key is not a date** (a whole number, a text): the key is a `sequence`; the lowest level of the date hierarchy is `one of` the months (or days) of one year, written as invented but plausible values (`2025-01` …), and each level above is `determined by` with a `map=` that follows the calendar. Say in your report that the days do not follow real calendar dates.

### 3. Decide each column, in the design's order

One row of the specification per column. Decide the cells with this table; `docs/dummy-data-spec.md` gives each rule's arguments.

| The design says | `role` | `rule` |
|---|---|---|
| The column a relationship's "one" side names (the table's key) | `key` | `sequence` (a number, or text with `pattern=<PREFIX>-{n:04d}`; a date key: `start=<first day>`) |
| The column a relationship's "many" side names | `reference` | `reference`, `to=<table>.<key column>`; `spread=skewed` for a fact table's product or customer, `even` otherwise |
| A level of a hierarchy, the lowest level | `level` | `one of` with invented values, or `pattern` when there are many |
| A level above another level | `level` | `determined by`, `column=<the level below>`, with `map=` when you list the level below, `values=` when it is a pattern |
| A level that is a part of a date (year, quarter, month) | `level` | `date part`, `column=<the date column>` |
| A column a measure adds up | `measure` | `whole number` or `decimal` with a `min` and `max` that a person would believe for what the column is named |
| A column a security rule filters on: the column its condition compares with a variable or a value (the `S` item quotes the condition) | `attribute` | `one of` with at least two values, so that the rule has rows on both sides; never empty, whatever the design allows. Its `source` cell names the `S` item |
| A date, a date and time | `attribute` | `date` or `date and time`, within one year |
| A flag (true/false) | `attribute` | `one of`, `values=false\|true; weights=9\|1` |
| Anything else | `attribute` | `pattern` (`Customer {n:04d}`) or `one of` with three to six invented values |

- `type`: the design's type in the spec's words: text of any length is `text`; a whole number is `whole number`; a number with decimal places, or with decimal places "missing", is `number`; then `date`, `date and time`, `true/false`.
- `empty`: leave it empty when the design says the column is never empty. When the design allows empty, `5%`. A key is never empty.
- `source`: the design item, `[model:<area-folder>#T<nn>.C<nn>]`, and for a level, hierarchy or security column also that item (`; level of [model:<area-folder>#H01]`). Never cite the Knowledge Base here: nothing in the file comes from it.
- A design type "missing", or a column whose role you cannot tell from the design: choose `attribute` with `pattern`, and say so in the `source` cell (`role not given by the design`) and in your report.

### 4. Write the specification

Write `artifacts/subject-areas/<area-folder>/code/dummy-data/spec.csv` in one go:

```
# DUMMY DATA SPECIFICATION for <area>. Every value made from this file is invented: no value comes from OBIEE or any real system.
# Written from to-be-model.md (<its status line>). One row per column of every new table; the form is docs/dummy-data-spec.md.
table,rows,column,type,role,rule,arguments,empty,source
```

then one row per column. A cell that holds a comma stands in double quotes.

### 5. Run the generator and correct the specification

Run `python tools/kb.py dummy-data --area "<area>"`.

- Exit 0: the files were written. Go to step 6.
- Exit 2: the specification has problems, one line each as `line <n>: ...`. Correct those rows, write the file again, and run again.
- Exit 3: the data failed a check (`failed: ...`). It is the specification that is wrong (a key with too few values for the rows, a hierarchy map that misses a value): correct it and run again.

Never change the numbers the program printed, and never write a `dummy-*.csv` file yourself.

### 6. Report

Tell the user, in a few lines: the tables with their row counts as the program printed them; any column whose role you chose without the design saying it; and that the data is invented and can show the model holds together, but not that a figure matches OBIEE. If the subject area has a test plan, say that its `Dummy data:` lines say which tests can be tried on this data.

## What you never do

- Put a value in the specification that you know or believe comes from the OBIEE system or its database.
- Add a table or column the shared design does not have, or leave one out.
- Change the shared design. If it is wrong or a column cannot be specified, say so: it is a question for the design (the agent's "Design a subject area").
- Say that dummy data proves a figure right.
