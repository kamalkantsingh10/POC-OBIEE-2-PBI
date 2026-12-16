# Rules for creating the logical layer: the reporting views

OBIEE's logical layer (its business model) becomes the **reporting views**: one view per OBIEE logical table, over gold. This file holds every rule for creating them. Read in full by "Write the views of a subject area" (each view helper) and by the review of a view; the designs only point to views. Owned by the reporting team; change it here, never in a view.

**Add the team's own rules** as a section of their own, under a heading that says what it is about (for example a schema the views must be created in, or an object to create before them): the view helpers read every section of this file. Keep a rule short and testable.

Last changed: 2026-12-13 (from `naming-conventions.md` and the "Reporting views" of `to-be-design.md`, Story 10.2)

A rule that says `Not set yet` is not applied: the default written after it holds. A name a rule cannot give (it would clash, it would be too long) is an open question, never a silent exception.

## What a view is

Gold reaches the reporting team through **lakehouse shortcuts**; Power BI reads in **Direct Lake**. On top, the reporting team creates **one reporting view per OBIEE logical table** (a table of the business model: a fact or a dimension), not one per database table. The views are owned by the reporting team; the semantic model reads only them, one model table per view, never gold directly, and a dashboard reads only the semantic model.

- **What a view combines:** the database tables of the logical table's **detail source** (its finest level of detail), joined as OBIEE prints that source's joins, each read through its gold name. A dimension spread over several tables (a snowflake, a lookup) becomes one view. A fact and its dimensions are never combined; two facts never.
- **View columns:** every column the logical table maps (a measure's base column too) is a column of the view, with the OBIEE database table and column it comes from.
- **Other sources:** aggregate sources (a coarser level of detail) go to Data Engineering as candidates; several sources at the same level of detail (fragmentation) are a question.
- **What a view may do:** select, rename and join as above; a simple filter on constant values. Anything more is a candidate for Data Engineering (`to-be-design.md`, "What goes to Data Engineering").
- **Written first, shared:** every view is written before any subject area is designed ("Write the views of a subject area"), once, in a folder of its own, `artifacts/shared-views/vw_<name>/`: its description `vw_<name>.md`, its script `vw_<name>.sql`, its test `vw_<name>.test.sql` and its questions `open-questions.md`, with a review of its own. A view is written only when Data Engineering has filled in the gold names it needs (otherwise it is blocked). Nobody signs a view's design: its data is compared with OBIEE, and the description then says `Data confirmed:`. A subject area's design points to it and never copies it; a change is made in that one view's files, and `python tools/kb.py shared-views` lists the subject areas it affects.
- **Questions that recur** across views (an outer join's unmatched rows, a key that may be empty) are best answered once, in this file, as a rule: the next views then apply it instead of asking.
- **The presentation layer** is not a view: it gives the model's field names (what report authors know) and display folders.
- **Direct Lake and views:** a Direct Lake model that reads a SQL view falls back to DirectQuery. Whether the views stay views or are materialised as Delta tables by Data Engineering: Not set yet (asked of the architects). The design is the same either way.

## Where the views are created

- **Schema of the views:** the build setting "Schema of the reporting views" of `semantic-layer.md` (the build reads it there).
- **Other schemas, or objects to create before the views:** Not set yet.

## Naming conventions

### Views

- **View name:** `vw_` followed by the OBIEE logical table's name in snake case (lower case, every run of other characters than letters and digits as one `_`). "Fact Revenue" gives `vw_fact_revenue`; "Dim Products" gives `vw_dim_products`.
- **Two business tables of one name** (in two business models, often copies such as MT and MT_Full): Not set yet. Default: the first written keeps the name; the next adds its business model, `vw_<business model>_<table>`, and asks a question whether the two are one view.
- **Longest name:** Not set yet. Default: none.

### View columns

- **Column name:** the logical column's name in snake case. "Customer Key" gives `customer_key`.
- **Words to shorten:** Not set yet (for example `number` to `no`, `description` to `desc`).
- **Reserved words** (`date`, `year`, `order`, `group` …): Not set yet. Default: kept, the build quotes every name.
- **A column never has the name of a measure** of the same business table, letter case ignored: Power BI refuses a model table whose column and measure share a name. The column then takes `_value` at the end (`quantity` gives `quantity_value`).

## More rules

None yet.
