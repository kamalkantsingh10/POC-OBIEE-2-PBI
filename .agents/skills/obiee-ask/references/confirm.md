# Confirm twice

A report is `draft` until the three parts below are done. One wrong join gives a confident wrong number; this step is what catches it. Do the parts in this order.

## Part 1. A second derivation

Work the answer out again **by another route, without reusing the first one's queries**, and compare the counts.

**When it may be skipped.** Only when the answer was taken from one table with no link followed (a plain count, one row's values). The status line then says `second derivation skipped (one table)`.

**With helpers.** Start one helper with only the question and the tool. Do not give it your plan, your queries or your answer. Its brief:

```
Work in the project folder. Use only: python tools/kb.py sql "<SELECT ...>" [--limit n] [--full] <the --knowledge option, if any>
Read <path of the skill>/references/sql.md first and follow it: read the schema and the watch-outs before you query a table,
and join only along links the schema declares. Open no file under knowledge/. Write no file.
Question: <the question, in the user's words, with the exact name of the thing asked about>
Work it out from the end that the question asks FOR, back towards the thing asked about: start from all rows of the
table that holds the answers and keep those that lead back to it.
Return, and nothing else: (1) the answer as a count, and the count at every stage on the way; (2) the rows of the
answer, each with its citation exactly as printed and its name; (3) every query you ran, in order, in full;
(4) which watch-outs you applied; (5) anything empty, unresolved or not found, with its count.
```

**Without helpers.** Do it yourself, starting from the other end of the path. If the first derivation went from the thing asked about towards the answers (from a database table up to what users see), start now from all rows of the answer's table and work back, keeping those that reach the thing. Write new queries; do not paste the first ones. Where the answer is not a list of rows (one thing's make-up, for example), start from the far end all the same: from the database columns up to the thing, if the first derivation went down from it. A second derivation that walks the same links in the same direction proves nothing.

**When the answer is "the Knowledge Base cannot say".** Two routes that both end at nothing prove little. Confirm the gap itself by a second, different count: the table the question needs has 0 rows, and the manifest table says which halves of the estate were extracted; or the link is empty in every row. Put both counts in the table below and say plainly that the agreement is about the gap, not about an answer.

**Compare.** Put the two side by side, stage by stage, in "How it was researched":

```
| Stage | First derivation | Second derivation |
|---|---|---|
| <what is counted> | <n> | <n> |
```

Compare the lists as well as the counts: two lists of the same length can differ. One query can do it (rows in one set and not in the other).

- **They agree:** write `The two derivations agree.` under the table.
- **They differ:** find the cause before anything else. Look at the stage where the counts part. The usual causes are the watch-outs: a row that stands for another was left out on one side, a single link was used where a list holds more, a thing defined from other things was not followed to the end, an empty link dropped rows from a join. Correct the derivation that was wrong, correct the report, and say in one sentence what the difference was.
- **They differ and you cannot find why:** the report stays a draft on this point. Both numbers go into Answer and into Open points. Never pick one.

## Part 2. The watch-out pass

List every table your queries touched, list tables included (a list table counts as its own table). Fetch their watch-outs and those for all tables:

```
python tools/kb.py sql "SELECT watch_out_id, applies_to_table, watch_out FROM schema_watch_outs WHERE applies_to_table IN ('*', '<table 1>', '<table 2>')" --limit 50 --full
```

Under "How far this can be trusted", write one line for each that the query returned, none left out. A watch-out of a table your queries did not touch is not listed:

```
- W05: handled. The table has no alias (0 rows point at it through source_table_id).
- W09: does not apply. The question does not reach reports.
- W04: could not be handled. No report column is linked (0 of 0); the answer says nothing about reports.
```

A line says `handled` with the count or query that shows it, `does not apply` with the reason, or `could not be handled` with what that means for the answer. If writing a line shows that you did not handle a watch-out you should have, go back to step 4, fetch, and correct the report.

## Part 3. The citation check

```
python tools/kb.py check-citations artifacts/research/<date>/<name>.md
```

Give it the same `--knowledge` option as every other call, if you use one.

- **Exit code 0:** every citation names a row.
- **Exit code 3:** it lists each citation that names no row, with its line. Correct each by copying it again from the query that printed it, or remove the statement. Run the check again. A report with no citation at all also fails: a fact without its row is not a finding.

The check shows that the rows exist. It does not show that each statement is true of its row.

## The status line

When the three parts are done, replace line 3 of the report. It stays one line and says what happened in each part:

```
Status: confirmed: second derivation agrees, <n> watch-outs handled, <n> citations checked.
```

- `<n> watch-outs` is the number of lines written in part 2 that say `handled` or `does not apply`. `<n> citations` is the number the check printed.
- If a watch-out could not be handled, name it: `Status: confirmed: second derivation agrees, 9 watch-outs handled, W04 could not be handled (see Answer), 65 citations checked.` Several are named together (`W04 and W09 could not be handled`). The Answer must then say what is not known because of them.
- If the second derivation was skipped: `Status: confirmed: second derivation skipped (one table), <n> watch-outs handled, <n> citations checked.`
- If a part failed or was not done, the status begins with `draft` and names it: `Status: draft: second derivation differs (14 against 13, see Open points), 6 watch-outs handled, 22 citations checked.`

Never write `confirmed` when a part failed. The report is still one model's reading of the rows; `confirmed` says only that the three checks were made and passed.
