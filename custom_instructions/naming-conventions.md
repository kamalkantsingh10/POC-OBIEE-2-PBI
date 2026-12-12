# Naming conventions

The team's rules for every new name of the migration. Read by "Write the views" (each view helper), by the design of a subject area and of a tab, by their reviews, and by the build's model check. Owned by the reporting team; change it here, never in a document.

Last changed: 2026-12-12 (first version, Story 8.12)

A rule that says `Not set yet` is not applied: the default written after it holds. A name a rule cannot give (it would clash, it would be too long) is an open question, never a silent exception.

## Reporting views

- **Schema:** where the views live is the build setting "Schema of the reporting views" of `semantic-layer.md`.
- **View name:** `vw_` followed by the OBIEE logical table's name in snake case (lower case, every run of other characters than letters and digits as one `_`). "Fact Revenue" gives `vw_fact_revenue`; "Dim Products" gives `vw_dim_products`.
- **Two business tables of one name** (in two business models, often copies such as MT and MT_Full): Not set yet. Default: the first written keeps the name; the next adds its business model, `vw_<business model>_<table>`, and asks a question whether the two are one view.
- **Longest name:** Not set yet. Default: none.

## View columns

- **Column name:** the logical column's name in snake case. "Customer Key" gives `customer_key`.
- **Words to shorten:** Not set yet (for example `number` to `no`, `description` to `desc`).
- **Reserved words** (`date`, `year`, `order`, `group` …): Not set yet. Default: kept, the build quotes every name.
- **A column never has the name of a measure** of the same business table, letter case ignored: Power BI refuses a model table whose column and measure share a name. The column then takes `_value` at the end (`quantity` gives `quantity_value`).

## Semantic model

- **Model tables, columns and measures:** as report authors see them, OBIEE's presentation names, so that users who build their own reports find what they know. (Proposed; to be confirmed by the Power BI lead.)
- **Key columns:** hidden from report authors; their names: Not set yet. Default: the view's.
- **Display folders:** the presentation tables of OBIEE. Not set yet otherwise.
- **Roles:** Not set yet. Default: OBIEE's application role names.
