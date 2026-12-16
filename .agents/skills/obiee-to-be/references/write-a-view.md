# Write one reporting view

One reporting view per OBIEE business table (a logical table), written **before** any subject area is designed, by a helper of its own, in a fresh context (Story 8.12, AD-38). Every subject area that uses the business table then points to this one view. The coordinator ("Write the views of a subject area", `../../obiee-migration/references/write-the-views.md`) gives you one view; you write it, check it, and report. You touch no other view's files.

## What you are given

- `<view>`: the name to write, `vw_<name>`. It is the name `shared-views.csv` suggests, unless the team's naming conventions give another: then apply those and report the name you used.
- `<subject>`: the business table's marker, `[kb:...]`.
- `<area>`: a subject area that has the business table (any of them prints the same unit).
- The project folder. Run every command there.

## Rules

- What `python tools/kb.py unit <unit-id> --area "<area>" --used` prints (the **printout**) is your only source of facts about OBIEE. Never open a file under `knowledge/`.
- **Gold names come from Data Engineering**, in `artifacts/subject-areas/<area-folder>/gold-names.csv` (`<area-folder>`: the area's name in lower case, every run of other characters than letters and digits as one hyphen): the row of a database table (`obiee_column` empty) gives `gold_table`; the row of a column gives `gold_column`. Match `obiee_schema` and `obiee_table` to the printout's database table (an alias by its own name). For a source defined by an SQL query, the tables the query reads are the ones that need gold names.
- **No gold name, no view.** If a gold table or a gold column the view needs is not filled in (or the file is missing), write nothing and report `blocked`, with the list of the database tables and columns whose gold names are missing. The view is written when Data Engineering has filled them in. Never write a placeholder or a guess.
- **You write four files and nothing else**, all in the view's own folder, `artifacts/shared-views/<view>/` (create it): `<view>.md` (the description), `<view>.sql` (the CREATE VIEW), `<view>.test.sql` (its data test) and `open-questions.md`. Nothing of the view goes at the top of `artifacts/shared-views/`. If `<view>/<view>.md` exists already, stop and report it: it is not yours to write again.
- **Like for like.** The view does what OBIEE's logical table source does: the same tables, the same joins of the same kind, the same filter. You decide nothing that changes a result. Where OBIEE leaves a choice open, write it as OBIEE does it and ask an open question.

## Steps

1. **Read the team's rules:** `custom_instructions/create-logical-layer.md`, all of it, the team's own sections included (every rule that is set; one that says `Not set yet` is not applied: its default holds), the section "What goes to Data Engineering" of `custom_instructions/to-be-design.md`, and the build settings of `custom_instructions/semantic-layer.md` (the schema of the views, the schema of gold, the SQL dialect).
2. **Find and print the unit.** Run `python tools/kb.py units --area "<area>"`; the business table's unit is the line of kind `logical_table` whose title names it. Print it whole: `python tools/kb.py unit <unit-id> --area "<area>" --used` (a unit in parts: each part with `--part <n>`). Read every line.
3. **Gold names.** Look up every database table and column the view reads in `gold-names.csv`. One missing: stop, report `blocked` (rules above).
4. **Write the four files**, in the forms below.
5. **Check:** `python tools/kb.py check-doc artifacts/shared-views/<view>/<view>.md`. It checks the four files together and must print `findings:   0`. Correct them until it does; `malformed_view` says what is wrong.
6. **Report:** `written` or `blocked` (with the missing gold names); the view's name, its number of columns, the tables it reads and how they are joined, its open questions (number and title), the line `findings:` of `check-doc`, and anything in these instructions you found unclear.

## `<view>.md`, the description (no SQL)

````
Status: draft, not reviewed

# vw_customer

Replaces: the business table "Customer" [kb:est::bmm::SALES.Customer]
Business model: SALES
Reads the detail source "DIM_CUSTOMERS" [kb:est::bmm::SALES.Customer.src.DIM_CUSTOMERS], joined left outer to DIM_GEO on COUNTRY_ID = COUNTRY_GEO_ID [kb:est::bmm::SALES.Customer.src.DIM_CUSTOMERS#table0.join0] (question Q1). No filter.
Gold tables: dim_customer (for DIM_CUSTOMERS), dim_geo (for DIM_GEO), from artifacts/subject-areas/sales/gold-names.csv.

| Item | Column | Logical column | Type | Empty allowed | Comes from | Gold column |
|---|---|---|---|---|---|---|
| C01 | customer | Customer | text, length 70 | yes, as recorded | DIM_CUSTOMERS.CUST_DESC [kb:est::bmm::SALES.Customer.src.DIM_CUSTOMERS#map0] | dim_customer.customer_name |
| C02 | country | Country | text, length 200 | not stated | DIM_GEO.COUNTRY_DESC [kb:est::bmm::SALES.Customer.src.DIM_CUSTOMERS#map3] | dim_geo.country_name |
````

- **`Replaces:`** the business table's name in double quotes and its marker; **`Business model:`** its business model.
- **`Reads the detail source`**: the source at the finest level of detail, with its marker; then, in words, the tables it joins (each join's columns and kind as printed, with its marker) and its filter (`No filter.`, or the filter quoted exactly). Every coarser source is listed as `Aggregate source, for Data Engineering: "<name>" [kb:...]`; several sources at the same level are an open question.
- **`Gold tables:`** each gold table and the OBIEE table it stands for, and the `gold-names.csv` they were taken from (the reviewer checks against that file).
- **The mapping table**, one row per column the source maps, every one (a measure's base column too), in the printout's order, `C01`, `C02` …: `Column`, the view column's name by the naming conventions (two columns never share a name, and a column never has the name of a measure of the business table: Power BI refuses it); `Logical column`, the logical column's name exactly as OBIEE has it; `Type` in plain words (`text, length 70`, `number, precision 20, decimal places 2`, `whole number`, `date`; what is not printed is `missing`); `Empty allowed`, `yes, as recorded` or `no, as recorded` where the printout says it, otherwise `not stated`; `Comes from`, the database `TABLE.COLUMN` as the mapping line prints it (an alias by its own name), with the mapping's marker, or for an expression `expression: ` and the expression exactly; `Gold column`, `gold_table.gold_column`.
- **`Data confirmed:`** is not yours: it is added under the status line after the data matched.

## `<view>.sql`, the CREATE VIEW

Written by you, with the gold names, in the team's SQL dialect, and commented so that anyone can read it without the description:

````
-- =====================================================================================
-- View:      reporting.vw_customer
-- SQL:       T-SQL
-- Replaces:  the OBIEE business table "Customer" (business model SALES)
-- Written from the description vw_customer.md. Open questions: Q1 (open-questions.md).
-- =====================================================================================
-- Joins, as OBIEE's source DIM_CUSTOMERS joins them:
--   DIM_CUSTOMERS to DIM_GEO, LeftOuter in OBIEE, so LEFT JOIN: every customer is kept,
--   with empty country values where DIM_GEO has no row (question Q1)
CREATE VIEW reporting.vw_customer AS
SELECT
    -- C01 logical column "Customer", from DIM_CUSTOMERS.CUST_DESC
    c.customer_name AS customer,
    -- C02 logical column "Country", from DIM_GEO.COUNTRY_DESC
    g.country_name AS country
FROM gold.dim_customer AS c
LEFT JOIN gold.dim_geo AS g
    ON c.country_id = g.country_id;
````

`CREATE VIEW <schema of the views>.<view>` (while the schema is `Not set yet`, `CREATE VIEW <view>` without one; the same in the test's view query); the line `-- SQL:` gives the SQL of the view scripts as the build settings say it (`Not set yet` while they do not). The script follows the build settings: when they change, `build-model` reports each shared view whose schema or `-- SQL:` line differs (`view-settings`), and its script and its test's view query are written again with the settings, nothing else of the view changed; every column of the mapping table by its `Column` name; a filter as `WHERE`, as OBIEE has it, through gold names. A source defined by an SQL query (an opaque view) is written over gold from that query, with the query quoted in a comment.

## `<view>.test.sql`, the data test

````
-- Subject area: Sales
-- Keys: 2 (every column; the last, the count of rows, is the figure)
-- OBIEE query (logical SQL, run in OBIEE through the subject area):
SELECT "Customer"."Customer", "Customer"."Country", COUNT(*) FROM "Sales";
-- View query (run on the reporting views, after the same load of gold):
SELECT customer, country, COUNT(*) AS row_count FROM reporting.vw_customer
GROUP BY customer, country;
````

The subject area is one that shows the business table (`shared-views.csv` lists them); the OBIEE query selects the presentation columns of the view's columns, as that subject area's printout names them, then `COUNT(*)`; the view query the same columns in the same order, then `COUNT(*)`, from the view with its schema as the script creates it, `GROUP BY` the same columns and no `DISTINCT`; `Keys:` the number of columns before the count. A view column with no presentation column is left out of both queries, and said so in an open question. A column OBIEE adds up (a measure, with an aggregation rule) is left out of both queries too: OBIEE would total it, and the test plan's measure tests compare it.

Why a count: OBIEE returns each combination of columns once (it groups by every column that is not a measure), so the test compares rows of each combination on both sides. `compare` then shows a row lost by a join or a filter as a row on one side only, and a row repeated (a fact with no key may hold the same row twice) as a count that is not equal; `SELECT DISTINCT` would hide it. If OBIEE refuses `COUNT(*)` in this subject area, count a column that is never empty instead (`COUNT("Customer"."Customer")`, and the same column on the view side), and say so in an open question.

## `open-questions.md`

````
# Open questions of vw_customer

## Open questions

### Q1. Customers with no matching country row: must they stay in the view?
Raised in: the view vw_customer
Why it matters: OBIEE joins DIM_CUSTOMERS to DIM_GEO as LeftOuter [kb:est::bmm::SALES.Customer.src.DIM_CUSTOMERS#table0.join0]; an inner join would drop them.
Options: (a) keep them, as OBIEE does; (b) inner join.
Assumed meanwhile: the join as OBIEE prints it, (a). Nothing is decided.
How to get the answer: count, in gold, the customers whose country key has no row, and ask the reporting team whether reports must show them.
Answer:

## Answered questions
````

Written even when there is no question (the two section headings alone). Ask only what the printout cannot settle and what changes a result or a name. A question the team's rules already answer is not asked: apply the rule.
