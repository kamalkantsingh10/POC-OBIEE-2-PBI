# Rules for the to-be design

Read by "Design a subject area" and "Design a tab" before they write, and by the review of a design. A rule that says `Not set yet` is not applied: the design keeps OBIEE's names and the platform-neutral types for it.

Last changed: 2026-12-12 (views written first; names in naming-conventions.md)

## Scope

- The design covers **reporting only**: the reporting views, the semantic model and the dashboards. Data engineering is not designed here.
- The **gold layer is always there.** It holds like-for-like tables and columns of the database tables OBIEE reads today, under gold names. Gold is filled by PySpark jobs, on Azure, in a medallion architecture (bronze, silver, gold); not Databricks.
- The design covers the **whole subject area**, because users will build their own reports on the model. Each item says whether a migrated tab uses it.

## Reporting views: one per OBIEE logical table, shared

Gold reaches the reporting team through **lakehouse shortcuts**; Power BI reads in **Direct Lake**. On top, the reporting team creates **one reporting view per OBIEE logical table** (a table of the business model: a fact or a dimension), not one per database table. The views are owned by the reporting team; the semantic model reads only them, one model table per view, never gold directly, and a dashboard reads only the semantic model.

- **Names** of views, their columns and everything of the semantic model: `naming-conventions.md`, beside this file.
- **What a view combines:** the database tables of the logical table's **detail source** (its finest level of detail), joined as OBIEE prints that source's joins, each read through its gold name. A dimension spread over several tables (a snowflake, a lookup) becomes one view. A fact and its dimensions are never combined; two facts never.
- **View columns:** every column the logical table maps (a measure's base column too) is a column of the view, with the OBIEE database table and column it comes from.
- **Other sources:** aggregate sources (a coarser level of detail) go to Data Engineering as candidates; several sources at the same level of detail (fragmentation) are a question.
- **What a view may do:** select, rename and join as above; a simple filter on constant values. Anything more is a candidate for Data Engineering (below).
- **Written first, shared:** every view is written before any subject area is designed ("Write the views"), once, in `artifacts/shared-views/`: its description `vw_<name>.md`, its script `vw_<name>.sql`, its test `vw_<name>.test.sql` and its questions `open-questions/vw_<name>.md`, with a review of its own. A view is written only when Data Engineering has filled in the gold names it needs (otherwise it is blocked). Nobody signs a view's design: its data is compared with OBIEE, and the description then says `Data confirmed:`. A subject area's design points to it and never copies it; a change is made in that one file, and `python tools/kb.py shared-views` lists the subject areas it affects.
- **Questions that recur** across views (an outer join's unmatched rows, a key that may be empty) are best answered once, here, as a rule: the next views then apply it instead of asking.
- **The presentation layer** is not a view: it gives the model's field names (what report authors know) and display folders.
- **Direct Lake and views:** a Direct Lake model that reads a SQL view falls back to DirectQuery. Whether the views stay views or are materialised as Delta tables by Data Engineering: Not set yet (asked of the architects). The design is the same either way.

## Old and new names in the to-be

Every view and every column of the to-be names both sides, so that anyone can trace a figure back to OBIEE:

- a view: its name, the OBIEE logical table it replaces (with its marker), and the gold tables it reads and how they are joined;
- a column: its name, the OBIEE database column it replaces (with its marker), and the gold column it reads.

## What goes to Data Engineering

Logic that is heavy is not built in a view or in DAX. It is built into gold by Data Engineering, so the data in the gold table changes from like-for-like to the result of that logic, and the view then simply reads it.

These are initial rules. **Every case is settled with the architects** (people): the design only proposes. It lists each candidate under "Proposed for Data Engineering (to be settled with the architects)", with what OBIEE does (quoted exactly, with its marker), which rule below makes it heavy, and what reporting would then read from gold. Until the architects settle it, it is an open question, and nothing that depends on it is final.

Logic is a candidate for Data Engineering when it:

1. joins or unions two or more fact tables, or large tables, row by row;
2. pre-aggregates data (OBIEE's aggregate tables and fragmentation);
3. is SQL of several steps: subqueries, window functions, or more than one statement inside an opaque view;
4. transforms every row of a fact table: a derived column computed per row, a type conversion, cleansing;
5. keeps history or snapshots: slowly changing dimensions, period-end balances;
6. was procedural in OBIEE's database: a stored procedure or an ETL step.

Anything else stays with reporting: a rename, a simple filter, a lookup to a small dimension, or a calculation the semantic model can make as a measure.

## Semantic model names

- Tables, columns and measures as report authors see them: OBIEE's presentation names, so that users who build their own reports find what they know. (Proposed; to be confirmed by the Power BI lead.)

## Types

- Type words used in the design: Not set yet (asked of Data Engineering). Until then, the platform-neutral words.
- Money and other amounts: Not set yet.
- Keys: Not set yet.

## Target platform

- Service that holds gold: Not set yet (asked of Data Engineering).
- Table format of gold: Not set yet (asked of Data Engineering).
- Where reporting views live (for example a SQL endpoint), and whether the reporting team may create them: Not set yet (asked of the platform owner).
- How Power BI reads the views (Direct Lake, Import, DirectQuery): Not set yet.

## Building the semantic layer

The rules for building the semantic layer from the design (the platform settings, the model's conventions, deployment) are in `semantic-layer.md` beside this file.
