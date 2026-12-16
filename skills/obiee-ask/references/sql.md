# How to write the queries

Everything is one command: `python tools/kb.py sql "<one SELECT>"`. Put the statement in double quotes and text values in single quotes. If the quoting gets awkward, write the statement into a file and run `python tools/kb.py sql --file <file>`.

Four things to know about this database:

- **Every column is text.** To compare or sort as a number: `CAST(position AS INTEGER)`.
- **Two column names of the schema tables are words of SQL.** Write them `[table]` and `[column]`.
- **`=` compares exactly, letter case included. `LIKE` ignores the case of plain letters**, and `%` stands for any text: `name LIKE '%revenue%'`.
- **An empty cell is `''`**, never NULL: `WHERE x = ''` finds the empty ones, `WHERE x <> ''` the others.

`<table>`, `<column>` and the like below are placeholders. Take the real names from the schema, never from this file and never from memory.

## The schema queries

**1. The tables, with their row counts.** Run this first, once.

```
python tools/kb.py sql "SELECT k.[table], k.rows, t.description FROM kb_tables k JOIN schema_tables t ON t.[table] = k.[table] WHERE k.kind = 'table' ORDER BY t.layer, k.[table]" --limit 100
```

`layer` says where a table's content comes from: `phys`, `bmm` and `pres` are the three layers of the repository (database, business model, what users see), `var` variables, `sec` security, `cat` the Web Catalog (dashboards and reports), `run` the extraction itself. A table with 0 rows holds nothing in this estate.

**2. The watch-outs for all tables.** Run this once, and read each.

```
python tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = '*'" --limit 50 --full
```

**3. One table's columns.** Run this before your first query on that table.

```
python tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = '<table>' ORDER BY CAST(position AS INTEGER)" --limit 80 --full
```

- `references_table` not empty: the column is a **link**. Its values are row identifiers of that table (its `row_id`).
- `holds_list` is `true`: a cell holds **several** row identifiers. Do not join on the column. Use its list table (below).
- `note`: read it. It says when a column holds only part of the truth.

For a wide table, fetch first only the names and links, then the notes of the columns you will use:

```
python tools/kb.py sql "SELECT [column], references_table, holds_list FROM schema WHERE [table] = '<table>'" --limit 80
```

**4. One table's watch-outs.** Run this before your first query on that table.

```
python tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = '<table>'" --full
```

**5. What points at a table.** Every link into it, from any table: this is how you find the way onward.

```
python tools/kb.py sql "SELECT [table], [column], holds_list FROM schema WHERE references_table = '<table>'" --limit 50
```

A list column whose entries can be rows of different tables has no `references_table`. To see those too:

```
python tools/kb.py sql "SELECT [table], [column] FROM schema WHERE holds_list = 'true' AND references_table = ''" --limit 50
```

## Finding a thing by name

Count first, then look.

```
python tools/kb.py sql "SELECT count(*) FROM <table> WHERE name = '<name>'"
python tools/kb.py sql "SELECT row_id, name FROM <table> WHERE name LIKE '%<part of the name>%'" --limit 20
```

Which column holds the name is in the table's schema; it is not always called `name`. The row's identifier is then the value of its `row_id`: that is what links point at, and what you use in the next query.

## Following one link

From rows of `<a>` to the rows of `<b>` that point at them through `<b>.<link>`:

```
python tools/kb.py sql "SELECT count(*) FROM <b> WHERE <link> = '<row identifier>'"
python tools/kb.py sql "SELECT b.row_id, b.name FROM <b> b JOIN <a> a ON a.row_id = b.<link> WHERE a.name = '<name>'" --limit 50
```

**A row identifier in a `WHERE` is the citation without `[kb:` at the start and `]` at the end.** With the brackets it matches nothing, and the query gives 0 rows without an error. If the identifier itself holds a single quote, write the quote twice.

**Count the empty links of every link you follow:**

```
python tools/kb.py sql "SELECT count(*) AS all_rows, sum(<link> = '') AS link_is_empty FROM <b>"
```

## A list column

For every column with `holds_list` `true` the database has a table named `<table>__<column>` (two underscores). It has one entry to a row:

| Column | Holds |
|---|---|
| the key of the row that holds the list (`row_id`) | which row of `<table>` the list belongs to |
| `position` | the entry's place in the list, counting from 1 |
| `value` | one row identifier; empty for an entry that did not resolve |
| `value_table` | the table that `value` is a row of |

Rows of `<table>` whose list names a given row:

```
python tools/kb.py sql "SELECT count(DISTINCT row_id) FROM <table>__<column> WHERE value = '<row identifier>'"
```

Joined onward to the table the entries are rows of:

```
python tools/kb.py sql "SELECT count(DISTINCT l.row_id) FROM <table>__<column> l JOIN <other> o ON o.row_id = l.value WHERE o.<link> = '<row identifier>'"
```

Count the entries that did not resolve on the list table alone, never after a join: a join drops them, and the count is then always 0.

```
python tools/kb.py sql "SELECT count(*) AS entries, sum(value = '') AS entries_empty FROM <table>__<column>"
```

Often a table has both a single link and a list for the same thing, the single link being only the first entry. The note says so. Use the list.

## Counting by a value

```
python tools/kb.py sql "SELECT <column>, count(*) AS n FROM <table> GROUP BY <column> ORDER BY n DESC" --limit 30
```

Use it for `errors` and `unparsed` (by their kind or object type; take the column names from their schema), and to see which values a column takes before you filter on it.

## Following a link to any depth

When a row can point at a row of its own kind, which points at another (the schema or a watch-out says so), one step is not enough. This form repeats the step until nothing new turns up:

```
WITH RECURSIVE found(id) AS (
    SELECT row_id FROM <table> WHERE name = '<name>'
  UNION
    SELECT t.row_id FROM <table> t JOIN found f ON t.<link to its own kind> = f.id
)
SELECT count(*) FROM found
```

Through a list table it is the same, with the list table in the second part:

```
WITH RECURSIVE found(id) AS (
    SELECT '<row identifier>'
  UNION
    SELECT l.row_id FROM <table>__<column> l JOIN found f ON l.value = f.id
)
SELECT count(*) FROM found
```

Write `UNION`, not `UNION ALL`: it is what stops the repeat. Put a statement of several lines in a file and run it with `--file`.

## Several stages in one query

Once each link has been tried alone, the stages can be chained, each a named set, and counted together. The counts are your stage counts.

```
WITH
 a(id) AS (SELECT row_id FROM <table 1> WHERE name = '<name>'),
 b(id) AS (SELECT row_id FROM <table 2> WHERE <link> IN (SELECT id FROM a)),
 c(id) AS (SELECT DISTINCT row_id FROM <table 3>__<list column> WHERE value IN (SELECT id FROM b))
SELECT (SELECT count(*) FROM a) AS stage_a, (SELECT count(*) FROM b) AS stage_b, (SELECT count(*) FROM c) AS stage_c
```

Replace the last line by `SELECT row_id, name FROM <table> WHERE row_id IN (SELECT id FROM c)` to list the rows of a stage. A set that repeats to any depth needs the word `RECURSIVE` after `WITH`.

## When a query fails

| The tool says | Do |
|---|---|
| `no such table` | Run schema query 1 and take the name from there |
| `no such column` | Run schema query 3 for that table. Check also that text is in single quotes |
| `syntax error` near `table` or `column` | Write `[table]`, `[column]` |
| `refused` | Only one `SELECT` is run. Nothing was changed |
| `rows: 0` | Not proof of anything. Check the spelling and the letter case, try `LIKE`, check the watch-outs |
| stopped after 60 seconds | Narrow the query: filter first, join one table at a time |
