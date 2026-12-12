# The report

## Where it goes

`artifacts/research/<date>/<name>.md`

- `<date>` is today's date as `YYYY-MM-DD`: the folder of the day the report is written. If you do not know today's date for certain, run `python -c "import datetime; print(datetime.date.today())"`.
- `<name>` is the question in a few lower-case words joined by hyphens, a table's name counting as one word: `where-samp-revenue-f-is-used`.
- If that file exists, add `-2`, `-3` and so on. Never overwrite a report.
- If the user named another artifacts folder, the report goes under that folder's `research/`.
- Create the folder if it is not there. Other reports in it are not yours: do not open or change them.

## Its form

Use exactly these sections, in this order.

```
# <The question, as the user asked it>

Status: draft. Second derivation: not done. Watch-outs: not done. Citations: not checked.

Knowledge Base: <the knowledge folder>. Estate: <the value of rpd_ids in the manifest table>. Written: <date>.

## Answer

## How it was researched

## What was found

## How far this can be trusted

## Queries

## Open points
```

The status line is line 3 and stays one line. Step 7 changes it.

- **Answer.** Two to five sentences that can be read alone: the answer, with its counts. It needs no citations; they are under What was found. If you had to choose between two readings of the question, the first sentence says which you took. Where part of the question cannot be answered from this Knowledge Base, say so here, in the same breath, as "not known", with the count that shows it.
- **How it was researched.** The plan of step 2: the chain of links, one per line, as `table.column -> table`, then the side branches. Then the count at each stage. Name every join the schema does not declare, with your reason. Say which branches helpers gathered. Step 7 adds the second derivation here.
- **What was found.** The facts, each with its citation, under sub-headings that follow the question. Lists are complete; a long list is a table with a name column and a citation column. Give names as well as citations, so that it reads without decoding identifiers. A formula or SQL is quoted exactly, between backticks or in a fenced block.
- **How far this can be trusted.** In this order: the links that were empty, with counts; what `errors` and `unparsed` hold for the kinds of object on the path, as counts; the watch-out list of step 7; and what no Knowledge Base can show (what a figure means to the business, SQL and data loads outside OBIEE, who actually uses a report).
- **Queries.** Every query you and your helpers ran, in order, inside fenced blocks, one complete command to a line so that it can be pasted and run. A block may hold the queries of one step. Leave out only a query that failed and was run again corrected. A statement run from a file is written out in full. Never write a query outside a fenced block: the citation check does not read fenced blocks, and it reads everything else.
- **Open points.** Each branch not followed, each difference not explained, each thing the user must find out elsewhere and who could know it. "None" if there are none.

## Before you save it

Go through "What was found" once. For each statement: is it in the result of a query listed under Queries? Remove or correct what is not. Check that each number in Answer is one the tool printed.
