# What does the dashboard 'git test dashboard' use: which reports, and which database tables behind them?

Status: confirmed: second derivation agrees, 7 watch-outs handled, 26 citations checked.

Knowledge Base: samples/sampleapp-v607/knowledge. Estate: sampleapp-v607. Written: 2026-12-11.

## Answer

'git test dashboard' is the name of two dashboards in the Web Catalog, and both use the same two reports: `Revenues by Product Type` and `Shipped Amount by Product Type, Brand`. Each dashboard has one page, and each page holds both reports (2 distinct reports, 4 references, all of them resolved). The database tables behind the reports are not known from this Knowledge Base: the five report columns used by the reports do not link to the repository at all (5 of 5 unresolved), the repository half of the estate was not supplied, and the physical tables hold 0 rows.

## How it was researched

Plan, as declared links:

```
dashboards.name -> dashboard_contents (container_id, the dashboard's page reference) -> dashboard_pages
dashboard_pages -> dashboard_contents (container_id, the page's report references)
dashboard_contents.target_id -> analyses
analyses -> analysis_criteria (analysis_id)
analyses -> analysis_columns (analysis_id)
analysis_columns -> report_lineage (analysis_column_id)
report_lineage.presentation_column_id -> presentation_columns -> logical_columns -> physical_columns
```

Side branches: the watch-outs of `dashboard_contents`, `analysis_criteria` and `report_lineage` (W10, W11, W09); the list columns (none on this path: `holds_list` is false for every column read); `errors` and `unparsed` (counts below); `presentation_subject_areas` for `analysis_criteria.subject_area` (see W11).

Joins the schema does not declare as `references_table`, with the reason for each: `dashboard_contents.container_id` to `dashboards` and `dashboard_pages`, because the schema note says it is a row of one or the other, and `dashboard_contents.target_id` to `analyses`, because the schema says it is the identifier of the object the reference points at. Both are used as the note describes; the join results are the counts below.

Count at each stage (first derivation):

| Stage | Count |
|---|---|
| Dashboards named `git test dashboard` | 2 |
| Page references held by those 2 dashboards (element `dashboardPageRef`, resolution `exact`) | 2 |
| Pages reached | 2 |
| Report references held by those 2 pages (element `reportRef`; resolution `case_normalised`, 0 unresolved) | 4 |
| Distinct reports reached | 2 |
| Criteria blocks of those 2 reports | 2 |
| Report columns of those 2 reports | 5 |
| `report_lineage` rows of those 5 columns (resolution `unresolved`) | 5 |
| Of those 5 lineage rows: presentation column, logical column, physical column and subject area id empty | 5 each |
| Physical columns reached | 0 |

No helpers were started: the walk is short (about 30 queries) and each count depended on the one before it.

Second derivation, from the end the question asks for (the database side), without reusing the first queries:

| Stage | First derivation | Second derivation |
|---|---|---|
| Physical columns | 0 | 0 |
| `report_lineage` rows that name a physical column (estate-wide, first: the 5 rows of these reports; second: all rows) | 0 of 5 | 0 of 11143 |
| Reports that reach a physical column | 0 of 2 | 0 |
| Dashboard references to such reports | 0 | 0 |

The two derivations agree. They are weak evidence on their own: both end at zero because the repository half is missing from the Knowledge Base, so the second route cannot find a path that the first also could not find.

## What was found

### The dashboards

There are two dashboards named `git test dashboard`, in two folders of the catalog:

- `00. va projects/_portal/git test dashboard/dashboard layout` [kb:sampleapp-v607::cat::00. va projects/_portal/git test dashboard/dashboard layout]
- `git_test_dash/_portal/git test dashboard/dashboard layout` [kb:sampleapp-v607::cat::git_test_dash/_portal/git test dashboard/dashboard layout]

Each holds one page reference, which resolved exactly to a page called `page 1`:

- [kb:sampleapp-v607::cat::00. va projects/_portal/git test dashboard/dashboard layout#page0] to [kb:sampleapp-v607::cat::00. va projects/_portal/git test dashboard/page 1]
- [kb:sampleapp-v607::cat::git_test_dash/_portal/git test dashboard/dashboard layout#page0] to [kb:sampleapp-v607::cat::git_test_dash/_portal/git test dashboard/page 1]

The two pages are catalog objects of their own, and `dashboard_pages` lists each with its dashboard: [kb:sampleapp-v607::cat::00. va projects/_portal/git test dashboard/page 1] and [kb:sampleapp-v607::cat::git_test_dash/_portal/git test dashboard/page 1].

### The reports on the pages

Each page holds two report references. All four resolved after ignoring letter case; none is unresolved.

- Item 0 of the first page: `/shared/GIT_TEST_DASH/GIT_TEST_ANALYSES/Revenues by Product Type` [kb:sampleapp-v607::cat::00. va projects/_portal/git test dashboard/page 1#item0], which points at [kb:sampleapp-v607::cat::git_test_dash/git_test_analyses/revenues by product type]
- Item 1 of the first page: `/shared/GIT_TEST_DASH/GIT_TEST_ANALYSES/Shipped Amount by Product Type, Brand` [kb:sampleapp-v607::cat::00. va projects/_portal/git test dashboard/page 1#item1], which points at [kb:sampleapp-v607::cat::git_test_dash/git_test_analyses/shipped amount by product type, brand]
- Item 0 and item 1 of the second page: [kb:sampleapp-v607::cat::git_test_dash/_portal/git test dashboard/page 1#item0] and [kb:sampleapp-v607::cat::git_test_dash/_portal/git test dashboard/page 1#item1], pointing at the same two reports.

Both dashboards therefore use the same two reports, which are the catalog objects `revenues by product type` and `shipped amount by product type, brand` (both in the folder `git_test_dash/git_test_analyses`).

### The columns of the reports

Each report has one criteria block, with the subject area `"A - Sample Sales"` (the double quotes are part of the value as the catalog wrote it): [kb:sampleapp-v607::cat::git_test_dash/git_test_analyses/revenues by product type#criteria0] and [kb:sampleapp-v607::cat::git_test_dash/git_test_analyses/shipped amount by product type, brand#criteria0].

The report `revenues by product type` has two columns:

- `"Products"."P2  Product Type"` [kb:sampleapp-v607::cat::git_test_dash/git_test_analyses/revenues by product type#c0.0]
- `"Base Facts"."1- Revenue"` [kb:sampleapp-v607::cat::git_test_dash/git_test_analyses/revenues by product type#c0.1]

The report `shipped amount by product type, brand` has three columns:

- `"Products"."P2  Product Type"` [kb:sampleapp-v607::cat::git_test_dash/git_test_analyses/shipped amount by product type, brand#c0.0]
- `"Products"."P4  Brand"` [kb:sampleapp-v607::cat::git_test_dash/git_test_analyses/shipped amount by product type, brand#c0.1]
- `"Base Facts"."7- Shipped Amount"` [kb:sampleapp-v607::cat::git_test_dash/git_test_analyses/shipped amount by product type, brand#c0.2]

All five are plain column references, none is a calculation and none calls a database function.

### Link from the reports to the repository

Each of the five columns has a `report_lineage` row, and every one is unresolved: [kb:sampleapp-v607::cat::git_test_dash/git_test_analyses/revenues by product type#c0.0#lineage], [kb:sampleapp-v607::cat::git_test_dash/git_test_analyses/revenues by product type#c0.1#lineage], [kb:sampleapp-v607::cat::git_test_dash/git_test_analyses/shipped amount by product type, brand#c0.0#lineage], [kb:sampleapp-v607::cat::git_test_dash/git_test_analyses/shipped amount by product type, brand#c0.1#lineage] and [kb:sampleapp-v607::cat::git_test_dash/git_test_analyses/shipped amount by product type, brand#c0.2#lineage]. For all five, the presentation column, the logical column, the physical column and the subject area id are empty (5 of 5 in each case).

### Database tables

None can be named. The table `physical_tables` holds 0 rows, and so do `physical_columns`, `lineage`, `presentation_columns` and `presentation_subject_areas`. The table `manifest` says `halves_present:sampleapp-v607` is `catalog` and `pairing:sampleapp-v607` is `not paired: only the catalog half was supplied`. Nothing in this Knowledge Base says which database tables the reports read.

### Errors and gaps

- The table `errors` holds 1185 rows, all of kind `unresolved_reference`. None names these two dashboards, pages or reports (a search of `source_id` for `git test` and `git_test_dash` found 0 rows).
- The table `unparsed` holds 1053 rows. For the report object types it holds 713 rows (`unread_attribute` 464, `unread_element` 136, `excluded_by_scope` 77, `unread_text` 36), and for the dashboard page type 242 more (`unread_attribute` 140, `unread_element` 56, `excluded_by_scope` 34, `unread_text` 12). It has no object identifier, so these cannot be tied to the two reports.

## How far this can be trusted

Empty links, with counts (the first derivation): 5 of 5 `report_lineage` rows have an empty subject area id, presentation column, logical column and physical column. 0 of 4 page references have an empty `target_id`.

Errors and unparsed: as in "Errors and gaps" above.

Watch-outs (the `*` rows and those of every table the queries touched):

- W01: handled. Empty cells counted above: 5 of 5 empty links in `report_lineage`; 0 empty `target_id` in the page references.
- W02: handled. `errors` and `unparsed` were searched and counted (see "Errors and gaps"). Nothing about these two reports was found in either, and that absence is stated as such: the unparsed rows cannot name an object.
- W03: does not apply. No column on the path has `holds_list` true, so no join was made on a list column.
- W04: handled. `report_lineage` has 11143 rows: 5806 unresolved, 4586 not a column reference, 751 outside the semantic model, and 0 exact or case_normalised. The Knowledge Base cannot answer which database column or table these reports use. The manifest shows only the catalog half was extracted.
- W09: does not apply to these five columns: each formula is a plain reference and none is a calculation (`is_computation` is false for all five). It applies estate-wide to 4586 rows, which this question does not reach.
- W10: handled. The page references were counted by resolution before listing: 4 `case_normalised`, 0 unresolved, and the two dashboard-to-page references are `exact`.
- W11: handled. The subject area `"A - Sample Sales"` is kept with its quotes; `presentation_subject_areas` has 0 rows, so the subject area could not be matched to a repository subject area, and `subject_area_id` is empty for all five rows.

What no Knowledge Base can show here: what the reports mean to the business, which database tables are read at run time in the BI Server (the repository is not in this estate), and who opens these dashboards.

## Queries

All queries run for this report, in order. Each was run with `--knowledge samples/sampleapp-v607/knowledge`. Queries that failed on a wrong column name or a wrong quote were corrected and re-run; the corrected forms are the ones listed.

```
python3 tools/kb.py sql "SELECT k.[table], k.rows, t.description FROM kb_tables k JOIN schema_tables t ON t.[table] = k.[table] WHERE k.kind = 'table' ORDER BY t.layer, k.[table]" --limit 100 --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = '*'" --limit 50 --full --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) FROM dashboards WHERE name = 'git test dashboard'" --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT row_id, name FROM dashboards WHERE name LIKE '%git test%'" --limit 20 --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT * FROM manifest" --limit 20 --full --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT [table], [column], meaning, references_table, holds_list, note FROM schema WHERE [table] IN ('dashboards','dashboard_pages','dashboard_contents') ORDER BY [table], CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT applies_to_table, watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table IN ('dashboards','dashboard_pages','dashboard_contents','analyses','analysis_criteria','report_lineage')" --limit 50 --full --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS n, resolution, element FROM dashboard_contents WHERE container_id IN (SELECT row_id FROM dashboards WHERE name = 'git test dashboard') GROUP BY resolution, element ORDER BY element, resolution" --limit 50 --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT row_id, container_id, element, position, reference, resolution, target_id, target_kind, detail FROM dashboard_contents WHERE container_id IN (SELECT row_id FROM dashboards WHERE name = 'git test dashboard')" --limit 100 --full --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT row_id, container_id, element, position, reference, resolution, target_id, target_kind, detail FROM dashboard_contents WHERE container_id IN ('sampleapp-v607::cat::00. va projects/_portal/git test dashboard/page 1', 'sampleapp-v607::cat::git_test_dash/_portal/git test dashboard/page 1')" --limit 100 --full --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT row_id, dashboard_id, position, name, catalog_path FROM dashboard_pages WHERE name = 'page 1' OR dashboard_id IN (SELECT row_id FROM dashboards WHERE name = 'git test dashboard')" --limit 30 --full --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS n, resolution FROM report_lineage GROUP BY resolution ORDER BY n DESC" --limit 50 --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'report_lineage' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT [table], [column], references_table, holds_list FROM schema WHERE [table] IN ('analyses','analysis_criteria','analysis_columns') AND (references_table <> '' OR holds_list = 'true' OR [column] IN ('name','subject_area','catalog_path','row_id'))" --limit 80 --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT row_id, name, catalog_path FROM analyses WHERE row_id IN ('sampleapp-v607::cat::git_test_dash/git_test_analyses/revenues by product type', 'sampleapp-v607::cat::git_test_dash/git_test_analyses/shipped amount by product type, brand')" --limit 10 --full --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT c.row_id, c.analysis_id, c.subject_area FROM analysis_criteria c WHERE c.analysis_id IN ('sampleapp-v607::cat::git_test_dash/git_test_analyses/revenues by product type', 'sampleapp-v607::cat::git_test_dash/git_test_analyses/shipped amount by product type, brand')" --limit 20 --full --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'analysis_columns' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS columns_n, sum(formula = '') AS no_formula, sum(is_computation = 'true') AS computations FROM analysis_columns WHERE analysis_id IN ('sampleapp-v607::cat::git_test_dash/git_test_analyses/revenues by product type', 'sampleapp-v607::cat::git_test_dash/git_test_analyses/shipped amount by product type, brand')" --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT c.analysis_id, c.row_id, c.position, c.column_id, c.heading, c.formula, c.is_computation, c.uses_eval FROM analysis_columns c WHERE c.analysis_id IN ('sampleapp-v607::cat::git_test_dash/git_test_analyses/revenues by product type', 'sampleapp-v607::cat::git_test_dash/git_test_analyses/shipped amount by product type, brand') ORDER BY c.analysis_id, CAST(c.position AS INTEGER)" --limit 60 --full --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT l.row_id, l.analysis_column_id, l.subject_area, l.reference_text, l.resolution, l.presentation_column_id, l.logical_column_id, l.physical_column_id, l.source_state FROM report_lineage l WHERE l.analysis_id IN ('sampleapp-v607::cat::git_test_dash/git_test_analyses/revenues by product type', 'sampleapp-v607::cat::git_test_dash/git_test_analyses/shipped amount by product type, brand') ORDER BY l.analysis_id, l.row_id" --limit 20 --full --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS n, kind FROM errors GROUP BY kind ORDER BY n DESC" --limit 30 --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT [table], [column], meaning, note FROM schema WHERE [table] IN ('errors','unparsed') AND [column] IN ('kind','object_type','object','object_id','row_id','detail','message','source_object','where','item','what','construct','reason','column') ORDER BY [table]" --limit 40 --full --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT [table], [column] FROM schema WHERE [table] IN ('errors','unparsed')" --limit 40 --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS n, kind, object_type FROM errors GROUP BY kind, object_type ORDER BY n DESC" --limit 40 --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS n, source_id FROM errors WHERE source_id LIKE '%git_test_dash%' OR source_id LIKE '%git test dashboard%' OR source_id LIKE '%git test%' GROUP BY source_id" --limit 20 --full --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS n, kind, object_type FROM unparsed GROUP BY kind, object_type ORDER BY n DESC" --limit 40 --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS reports_to_physical FROM report_lineage WHERE physical_column_id <> ''" --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS n, resolution, source_state FROM report_lineage GROUP BY resolution, source_state" --limit 20 --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS physical_columns FROM physical_columns" --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS subject_areas FROM presentation_subject_areas" --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT watch_out_id, applies_to_table, watch_out FROM schema_watch_outs WHERE applies_to_table IN ('*','dashboard_pages','dashboards','dashboard_contents','analyses','analysis_criteria','analysis_columns','report_lineage','errors','unparsed','manifest','physical_columns','presentation_subject_areas')" --limit 50 --full --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS n, resolution FROM report_lineage WHERE analysis_id IN ('sampleapp-v607::cat::git_test_dash/git_test_analyses/revenues by product type', 'sampleapp-v607::cat::git_test_dash/git_test_analyses/shipped amount by product type, brand') GROUP BY resolution" --limit 10 --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS n FROM analysis_columns WHERE analysis_id IN ('sampleapp-v607::cat::git_test_dash/git_test_analyses/revenues by product type', 'sampleapp-v607::cat::git_test_dash/git_test_analyses/shipped amount by product type, brand') AND formula <> ''" --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS all_rows, sum(subject_area_id = '') AS subject_area_empty, sum(presentation_column_id = '') AS presentation_empty, sum(logical_column_id = '') AS logical_empty, sum(physical_column_id = '') AS physical_empty FROM report_lineage WHERE analysis_id IN ('sampleapp-v607::cat::git_test_dash/git_test_analyses/revenues by product type', 'sampleapp-v607::cat::git_test_dash/git_test_analyses/shipped amount by product type, brand')" --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS all_rows, sum(target_id = '') AS target_empty FROM dashboard_contents WHERE container_id IN ('sampleapp-v607::cat::00. va projects/_portal/git test dashboard/page 1', 'sampleapp-v607::cat::git_test_dash/_portal/git test dashboard/page 1')" --knowledge samples/sampleapp-v607/knowledge
```

```
python3 tools/kb.py sql "WITH b(id) AS (SELECT row_id FROM physical_columns), c(id) AS (SELECT row_id FROM report_lineage WHERE physical_column_id IN (SELECT id FROM b)), d(id) AS (SELECT analysis_id FROM report_lineage WHERE row_id IN (SELECT id FROM c)), e(id) AS (SELECT container_id FROM dashboard_contents WHERE target_id IN (SELECT id FROM d)) SELECT (SELECT count(*) FROM b) AS physical_columns, (SELECT count(*) FROM c) AS lineage_rows_to_physical, (SELECT count(*) FROM d) AS reports, (SELECT count(*) FROM e) AS dashboard_references" --knowledge samples/sampleapp-v607/knowledge
```

## Open points

- Two dashboards share the name `git test dashboard`. Both are reported above. If only one is meant, the user should say which folder it is in.
- The database tables cannot be named from this Knowledge Base. To answer that, the repository half of the estate has to be extracted and paired with this catalog half (the manifest says it was not), then the question asked again.
- The subject area `"A - Sample Sales"` has no match in this estate's presentation layer, so the reports' columns cannot be followed into the business model. Whoever holds the repository should confirm which subject area it is.
- The 713 `unparsed` rows for report object types cannot be tied to these two reports; the reports' own attributes may hold further links that were not read.
- What the reports mean to the business is not recorded here; the people who own the dashboards would need to say.
