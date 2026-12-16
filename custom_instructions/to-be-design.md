# Rules for the to-be design

Read by "Design a subject area" and "Design a tab" before they write, and by the review of a design. A rule that says `Not set yet` is not applied: the design keeps OBIEE's names and the platform-neutral types for it.

Last changed: 2026-12-13 (the rules of the views moved to create-logical-layer.md; the names of the semantic model to semantic-layer.md)

## Scope

- The design covers **reporting only**: the reporting views, the semantic model and the dashboards. Data engineering is not designed here.
- The **gold layer is always there.** It holds like-for-like tables and columns of the database tables OBIEE reads today, under gold names. Gold is filled by PySpark jobs, on Azure, in a medallion architecture (bronze, silver, gold); not Databricks.
- The design covers the **whole subject area**, because users will build their own reports on the model. Each item says whether a migrated tab uses it.

## Reporting views

Written first, by "Write the views of a subject area", one per OBIEE logical table, shared across subject areas. Every rule for them (what a view is, where it is created, its names) is in `create-logical-layer.md`, beside this file.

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

- In `semantic-layer.md`, "Names in the semantic model".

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
