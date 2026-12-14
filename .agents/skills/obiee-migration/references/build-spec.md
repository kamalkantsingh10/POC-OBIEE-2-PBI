# Writing the build spec of a subject area

The shared design (`artifacts/subject-areas/<folder>/to-be-model.md`) is a document for people: it may have been edited by hand since the skill wrote it. Before a build you read it as a person would and write what the generator needs into `artifacts/subject-areas/<folder>/to-be-model.spec.json`. Then `check-spec` compares your spec with the design, item by item and value by value, and `build-model` builds only from a spec that passes.

You copy; you never decide. Every value comes from the design's text, word for word. When the design leaves something open (`none until Q3 is answered`, `missing`), the spec leaves it open too. If you cannot find a value, write `null`: the build marks it as a placeholder, which is the right result.

## Steps

1. Check the design's status line (line 1). If it does not start `Status: reviewed`, stop: the design must be reviewed first (step 6).
2. Read the whole design, then read it again by sections: the opening table, the views (T items; a T item that says `View: [view:vw_<name>]` is read in its file `artifacts/shared-views/vw_<name>/vw_<name>.md`, whose column rows `C01`, `C02` … are that item's `T<nn>.C01`, `T<nn>.C02` …), the model tables, relationships (R), measures (M), hierarchies (H), security (S). The section headings and the line forms may differ from the skill's layout when people edited them: go by the item identifiers (`T01`, `T01.C02`, `R01`, `M01`, `H01`, `S01`), which never change.
3. Write the spec in the form below, one entry for every item, in the design's order.
4. Run `python tools/kb.py check-spec --area "<area>"`. For every finding in `to-be-model.spec.check.csv`, read the item in the design again and correct the spec, never the design. Run it again until it exits 0. If a finding says the design itself is unclear (a value you can only guess), leave the value `null` and tell the user which item needs a correction in the design.
5. Then run `build-model` (step 14 continues).

The spec records the design's checksum (`design_sha256`, the SHA-256 of the file's bytes) and its status line. `check-spec` refuses a spec written from an older design: when the design changes, write the spec again. A view read from `artifacts/shared-views/` must be reviewed too (its own status line), and its checksum goes into `view_sha256` (`{"vw_w_sales_f": "<checksum of that file>"}`): when the view file changes, write the spec again. Compute a checksum (with `python`, or `python3` where that is the name) with `python -c "import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())" <design>`.

## The form

```json
{
  "spec_version": 1,
  "subject_area": "Shop Sales",
  "design_status": "<line 1 of the design, whole>",
  "design_sha256": "<checksum>",
  "storage_mode": "import",
  "storage_mode_open": null,
  "views": [
    {"item": "T02", "name": "vw_w_sales_f", "obiee_schema": null, "obiee_table": "W_SALES_F",
     "used_by_tab": "yes", "filter": "status_code <> 'X'", "query": null, "shared": true,
     "joins": [
       {"left_table": "W_SALES_F", "left_column": "DATE_KEY", "right_table": "W_DATE_D", "right_column": "DATE_KEY",
        "kind": "left outer"}
     ],
     "columns": [
       {"item": "T02.C02", "name": "sales_amt", "type": "number, precision 18, scale 2", "obiee_column": "SALES_AMT"},
       {"item": "T02.C05", "name": "cal_year", "type": "whole number", "obiee_table": "W_DATE_D", "obiee_column": "CAL_YEAR"}
     ]}
  ],
  "view_sha256": {"vw_w_sales_f": "<checksum of artifacts/shared-views/vw_w_sales_f/vw_w_sales_f.md>"},
  "model_tables": [
    {"name": "Fact Sales", "reads": "T02", "open": null, "date_table": false,
     "fields": [{"column": "T02.C04", "display_name": "Region", "shown": true}]}
  ],
  "relationships": [
    {"item": "R01", "from": "T02.C01", "to": "T01.C01", "cardinality": "many to one", "direction": "single", "reason": null}
  ],
  "measures": [
    {"item": "M01", "name": "Revenue", "used_by_tab": "yes", "home_table": "Fact Sales", "format": "#,0.00",
     "display_folder": "Sales", "description": "The sales amount; replaces OBIEE's Revenue.",
     "dax": "Revenue = SUM ( 'Fact Sales'[sales_amt] )", "open": null},
    {"item": "M03", "name": "Target", "used_by_tab": "no", "home_table": "Fact Sales", "format": "#,0",
     "display_folder": null, "description": "Typed in by users in OBIEE.", "dax": null, "open": "Q1"}
  ],
  "hierarchies": [
    {"item": "H01", "name": "Calendar", "used_by_tab": "yes",
     "levels": [{"name": "Year", "column": "T01.C03"}, {"name": "Date", "column": "T01.C02"}]}
  ],
  "roles": [
    {"item": "S01", "name": "East Viewer", "obiee_role": "East Viewer", "used_by_tab": "yes",
     "table": "Fact Sales", "filter": "'Fact Sales'[Region] = \"EAST\"", "open": null}
  ]
}
```

| Key | What to copy |
|---|---|
| `storage_mode` | `import` or `directQuery` when the design's opening states it; else `null`, and `storage_mode_open` the question that asks it (`"Q8"`); the build then uses the team's build setting and lists that as a placeholder |
| views: `name`, `obiee_table`, `obiee_schema` | The view's name in the T heading; the OBIEE database table its detail source reads first (the table the joins start from) and its schema (as `gold-names.csv` writes it), `null` when the design does not give the schema |
| views: `filter`, `query` | The view filter's text, whole, without its indentation; the OBIEE query when the design says the table is defined by one; else `null` |
| views: `shared`, `joins` | `shared`: `true` when the T item points to a view of `artifacts/shared-views/`, else `false`. `joins`: one per line under `View joins`, `TABLE.COLUMN = TABLE.COLUMN (<kind>)`: the left table and column, the right table and column, the kind as written (`left outer`, `inner` …); `[]` when there are none |
| columns | One per `T..C..` row (or `C..` row of the view file, under the item's T identifier): the column name, the type as written, the OBIEE column it comes from (the part after the table name), and `obiee_table` when that table is not the view's `obiee_table` (a joined table) |
| model_tables | When the design contradicts itself (a "Date table: yes" line and a question saying it is not marked yet), copy the line, and tell the user which item must be made consistent. One per model table: its name, the T item it reads (or `null` and `open`), whether it is the date table, and each field the design lists for it, no other: its T column and the name report authors see (`shown: false` when the design says it is hidden; a key column the design does not list is hidden by the build) |
| relationships | From (the many side) and To as T column identifiers; cardinality `many to one`, `one to one`, `many to many` or `null` when the row says missing (the row governs, not a proposal elsewhere: the build then writes many to one and lists it); direction `single`, `both` (with `reason`, the design's words) or `null` |
| measures | The name, the home table, format, display folder and description as written; `dax` the whole DAX block, each line without its four-space indentation, line breaks kept; or `null` and `open` the question named in `DAX: none until Q<n>` |
| hierarchies | Each level's name and its T column (a grand-total level with no column, such as "Total" or "All", is left out: Power BI has no such level); when the design says the hierarchy waits for an answer (`none until Q4 is answered`), `open` the question too (the build then leaves it out) |
| roles | The role's name (the S heading's name when the design gives no other); the OBIEE role it replaces; the model table the row filter is on; the filter's DAX, or `null` and `open` |

`used_by_tab` is `yes` or `no` as the item's `Used by a tab` line says. The spec carries nothing the design does not: no gold names (the build reads `gold-names.csv` itself), no settings (it reads `custom_instructions/semantic-layer.md`).
