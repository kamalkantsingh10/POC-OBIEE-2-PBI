# What is the measure Profitability in Daily Actual Income Facts calculated from, down to the database columns?

Status: confirmed: second derivation agrees, 9 watch-outs handled, 31 citations checked.

Knowledge Base: samples/bi-analytics-2013/knowledge. Estate: bi-analytics-2013. Written: 2026-12-11.

## Answer

Profitability in Daily Actual Income Facts is a calculated column, not a stored one: 100 times Income divided by Total Cost, where Income is Amount Sold minus Total Cost. The database columns at the bottom are AMOUNT_SOLD and TOTAL_COST of the physical table Vera_Yakimovich_DW.VY.FCT_ACTUAL_INCOME_PRODUCTS_DAILY (both DOUBLE), reached through the one table source FCT_EUROPEAN_INCOME_PRODUCTS_DAILY, which also filters rows on PART_ID by role. That physical table is an SQL statement that reads FCT_INCOME_PRODUCTS_DAILY and joins DIM_GEO and DIM_TIMES, filtered by the variable VAR_ACT_YEAR (default 2013); the extractor does not parse that SQL, so the join and filter are read from its text. The Knowledge Base does not say what Profitability means to the business, and it marks Profitability as not a measure (is_measure false, no aggregation rule). Counts: 4 logical columns, 2 mappings, 2 physical columns, 1 table source, 0 empty links.

## How it was researched

Plan (links followed, one per line):

- logical_columns (Profitability) -> logical_columns__derived_expr_refs -> logical_columns (Income, Total Cost)
- logical_columns (Income) -> logical_columns__derived_expr_refs -> logical_columns (Amount Sold, Total Cost)
- logical_columns (Amount Sold, Total Cost) <- lts_column_map.logical_column_id; lts_column_map.source_id -> logical_table_sources; lts_column_map.physical_column_id -> physical_columns
- logical_table_sources -> lts_tables.source_id; lts_tables.physical_table_id -> physical_tables -> physical_table_definitions.table_id -> the SQL text

Side branches:

- The source's content filter: logical_table_sources.where_refs -> physical_columns (PART_ID).
- The SQL text of the physical table names FCT_INCOME_PRODUCTS_DAILY, DIM_GEO, DIM_TIMES and the variable VAR_ACT_YEAR. The SQL is not parsed by the extractor, so these are read from the text, not from declared links. The check that they exist as physical tables is by name only.
- Aggregation rules (aggregation_rules) for the measures on the path, to see which are measures.
- Presentation columns (presentation_columns.logical_column_id) to see where users meet Profitability.
- Watch-outs for every table touched (listed under How far this can be trusted).

Counts by stage (first derivation, forward from the measure):

| Stage | Count |
|---|---|
| Profitability rows found by name in logical_columns | 1 |
| Entries in Profitability's derived_expr_refs (Income, Total Cost), empty entries | 2, 0 empty |
| Entries in Income's derived_expr_refs (Amount Sold, Total Cost), empty entries | 2, 0 empty |
| Distinct leaf logical columns (Amount Sold, Total Cost) | 2 |
| lts_column_map mappings reading them (map0, map6), each with a physical_column_id | 2, 0 empty |
| Physical columns reached (AMOUNT_SOLD, TOTAL_COST) | 2 |
| Table sources of the logical table | 1 (FCT_EUROPEAN_INCOME_PRODUCTS_DAILY, active) |
| lts_tables rows for that source (physical tables) | 1 |
| lts_joins rows for that source | 0 (one table, so no join inside the source) |

The count of logical_columns__derived_expr_refs over the whole table is 23 entries on 13 rows, of which 0 are empty.

Helpers: none were started. The path is short (about six links with small results), and the second derivation below was run from the other end by me.

## What was found

### The measure and its formula

The logical column Profitability of the logical table Daily Actual Income Facts [kb:bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts.Profitability] has is_measure false, mapped_source_count 0 (it has no mapping of its own) and this formula, as OBIEE shows it:

```
100*"Vera_Yakimovich_VY"."Daily Actual Income Facts"."Income" /"Vera_Yakimovich_VY"."Daily Actual Income Facts"."Total Cost"
```

Its two entries (derived_expr_refs, in placeholder order) are:

1. Income [kb:bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts.Income]
2. Total Cost [kb:bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts.Total Cost]

The Income column [kb:bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts.Income] is also derived, is_measure false, and has this formula:

```
"Vera_Yakimovich_VY"."Daily Actual Income Facts"."Amount Sold" -"Vera_Yakimovich_VY"."Daily Actual Income Facts"."Total Cost"
```

Its entries are:

1. Amount Sold [kb:bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts.Amount Sold]
2. Total Cost [kb:bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts.Total Cost]

### The two measures that are mapped to the database

Amount Sold [kb:bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts.Amount Sold] is_measure true, mapped by one source (mapped_source_count 1). Its default aggregation rule is SUM, with the citation [kb:bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts.Amount Sold#aggr0], expr_text_desc ` SUM("Vera_Yakimovich_VY"."Daily Actual Income Facts"."Amount Sold")`.

Its mapping in the source FCT_EUROPEAN_INCOME_PRODUCTS_DAILY [kb:bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts.src.FCT_EUROPEAN_INCOME_PRODUCTS_DAILY] is [kb:bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts.src.FCT_EUROPEAN_INCOME_PRODUCTS_DAILY#map0], which reads the physical column [kb:bi-analytics-2013::phys::Vera_Yakimovich_DW.VY.FCT_ACTUAL_INCOME_PRODUCTS_DAILY.AMOUNT_SOLD] with the expression `"Vera_Yakimovich_DW".""."VY"."FCT_ACTUAL_INCOME_PRODUCTS_DAILY"."AMOUNT_SOLD"`.

Total Cost [kb:bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts.Total Cost] is_measure true, mapped by one source. Its default aggregation rule is SUM, citation [kb:bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts.Total Cost#aggr0]. Its mapping is [kb:bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts.src.FCT_EUROPEAN_INCOME_PRODUCTS_DAILY#map6], which reads the physical column [kb:bi-analytics-2013::phys::Vera_Yakimovich_DW.VY.FCT_ACTUAL_INCOME_PRODUCTS_DAILY.TOTAL_COST] with the expression `"Vera_Yakimovich_DW".""."VY"."FCT_ACTUAL_INCOME_PRODUCTS_DAILY"."TOTAL_COST"`.

The physical columns are DOUBLE in the repository: [kb:bi-analytics-2013::phys::Vera_Yakimovich_DW.VY.FCT_ACTUAL_INCOME_PRODUCTS_DAILY.AMOUNT_SOLD] and [kb:bi-analytics-2013::phys::Vera_Yakimovich_DW.VY.FCT_ACTUAL_INCOME_PRODUCTS_DAILY.TOTAL_COST]. Both have no source_column_id.

### The table source and the physical table

The logical table has one table source, FCT_EUROPEAN_INCOME_PRODUCTS_DAILY [kb:bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts.src.FCT_EUROPEAN_INCOME_PRODUCTS_DAILY], active (is_active true), with no fragment and no group-by text. The source has one physical table, [kb:bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts.src.FCT_EUROPEAN_INCOME_PRODUCTS_DAILY#table0], which is [kb:bi-analytics-2013::phys::Vera_Yakimovich_DW.VY.FCT_ACTUAL_INCOME_PRODUCTS_DAILY]. No join is recorded for the source (0 rows in lts_joins).

That physical table has table_type select, so it is an SQL statement defined inside the repository, not a database table. Its SQL, from [kb:bi-analytics-2013::phys::Vera_Yakimovich_DW.VY.FCT_ACTUAL_INCOME_PRODUCTS_DAILY.def.DefaultMulDB], exactly as written:

```
SELECT 
EVENT_DT,
  PRODUCT_ID,
  ORD_GEO_ID,
  CUSTOMER_ID,
  QUANTITY,
  TOTAL_COST,
  AMOUNT_SOLD,
PART_ID
 FROM FCT_INCOME_PRODUCTS_DAILY  INNER JOIN dim_geo ON dim_geo.country_geo_id = FCT_INCOME_PRODUCTS_DAILY.ORD_GEO_ID
INNER JOIN dim_times ON dim_times.time_id = fct_income_products_daily.event_dt
WHERE  calendar_year IN VALUEOF(VAR_ACT_YEAR)
```

The SQL is not parsed by the extractor. Read from the text, it selects AMOUNT_SOLD and TOTAL_COST from FCT_INCOME_PRODUCTS_DAILY [kb:bi-analytics-2013::phys::Vera_Yakimovich_DW.VY.FCT_INCOME_PRODUCTS_DAILY], which has columns of the same names [kb:bi-analytics-2013::phys::Vera_Yakimovich_DW.VY.FCT_INCOME_PRODUCTS_DAILY.AMOUNT_SOLD] and [kb:bi-analytics-2013::phys::Vera_Yakimovich_DW.VY.FCT_INCOME_PRODUCTS_DAILY.TOTAL_COST]. The two inner joins are to DIM_GEO [kb:bi-analytics-2013::phys::Vera_Yakimovich_DW.VY.DIM_GEO] and DIM_TIMES [kb:bi-analytics-2013::phys::Vera_Yakimovich_DW.VY.DIM_TIMES]. Whether the names are passed through unchanged, and how many rows the inner joins drop, is not recorded in the Knowledge Base.

The variable VAR_ACT_YEAR [kb:bi-analytics-2013::var::VAR_ACT_YEAR] has expr_text '2013' and an init block (init.ActualYear). It is used by name in the text above, not through a link. A change to it changes the rows the view returns.

The source's content filter (logical_table_sources.where_text_desc, exactly as written) is:

```
(
Position (';Role_DW_Admin;' in ';' || valueof(NQ_SESSION.ROLEGUIDS) || ';') > 0 
)
or
(
Position (';Role_DW_EM;' in ';' || valueof(NQ_SESSION.ROLEGUIDS) || ';') > 0 and  
"Vera_Yakimovich_DW".""."VY"."FCT_ACTUAL_INCOME_PRODUCTS_DAILY"."PART_ID"  = 150 
)
```

It refers to the physical column [kb:bi-analytics-2013::phys::Vera_Yakimovich_DW.VY.FCT_ACTUAL_INCOME_PRODUCTS_DAILY.PART_ID]. So for a session in role Role_DW_EM the table source returns only rows with PART_ID 150; for Role_DW_Admin it does not filter on PART_ID.

### Where the column appears to users

The presentation columns named Profitability are [kb:bi-analytics-2013::pres::VY-Actual.Daily Actual Income Facts.Profitability] and [kb:bi-analytics-2013::pres::VY.Daily Actual Income Facts.Profitability]. Both have logical_column_id pointing at the logical column above. They sit in the presentation tables VY-Actual.Daily Actual Income Facts and VY.Daily Actual Income Facts (presentation_tables rows, from the query listed under Queries). Reports are not in this Knowledge Base (analyses has 0 rows), so no report that uses it can be named.

### Counts that the first derivation depends on

The tables of this estate that the path reads are listed under Queries. Nothing was found in errors (0 rows).

## How far this can be trusted

Empty links on the path: 0. Every entry of the two derived_expr_refs lists on the path resolved; each of the two mappings has a physical_column_id; the one table source lists one physical table. An empty cell means the link did not resolve (W01), and none was empty here.

What errors and unparsed hold for the kinds of object on the path (counts from the unparsed table, grouped by kind and object type; not read row by row):

- errors: 0 rows in total. Nothing failed in extraction.
- unparsed, LogicalTable: 16 rows of unread_attribute. The attributes include LogicalColumn@isDerived (13 occurrences), which the reader did not read; the derived_expr_refs of the columns are read regardless.
- unparsed, LogicalTableSource: unread attributes, including RefObject@refId (1897) and LogicalColumnExpr (940); the where_text and the mapping attributes are read.
- unparsed, PhysicalTable: 7 rows of unread_attribute (for example PhysicalTable@rowCount, 10 occurrences), none about the columns on the path.
- unparsed, Variable: VAR_ACT_YEAR is not among the redacted values. Two redacted values (REP OLAP PASSWORD and REP OLAP USER) are withheld and do not touch this path. The Description of variables is unread (248 occurrences); it may say what VAR_ACT_YEAR is for, and it is not known here.

Watch-outs (every watch-out for the tables touched, none left out):

- W01: handled. The empty-cell count on the path is 0 (the derived_expr_refs list has 0 empty entries over all 23 entries; both mappings have a physical_column_id).
- W02: handled. errors has 0 rows; unparsed is counted by kind above. Nothing is said here to be absent because of what the extractor did not read.
- W03: handled. The two list columns on the path were followed through their list tables (logical_columns__derived_expr_refs, lts_column_map__physical_expr_refs), not by a join on the cell.
- W04: does not apply. The question is about a repository measure, not a report or dashboard. The Web Catalog tables are empty in this Knowledge Base.
- W05: handled. No physical table is an alias of FCT_ACTUAL_INCOME_PRODUCTS_DAILY: the query for physical tables whose name or source_table_id contains ACTUAL_INCOME returned only that table, with its own source_table_id empty.
- W07: handled. Both mappings read one physical column; the second derivation filtered on physical_expr_refs, not on physical_column_id.
- W08: handled. The derived columns were followed in both directions, up from Profitability to the leaves and from the physical columns up to Profitability.
- W12: handled for this path only. VAR_ACT_YEAR was found in the text of the view, the only place on the path where it is used. Other uses in the estate were not searched and are not needed for this answer.
- W13: handled. The source lists one physical table, and it is mapped; lts_joins has 0 rows for the source, so no table is listed without a mapped column and no inner join inside the source is recorded.

Not known from any Knowledge Base:

- What Profitability means to the business, and why it is 100 times Income over Total Cost.
- Whether the SQL view returns the same AMOUNT_SOLD and TOTAL_COST values as FCT_INCOME_PRODUCTS_DAILY, and how many rows the inner joins drop. The SQL is not parsed and the database is not read.
- The value VAR_ACT_YEAR has at sign-in: the init block init.ActualYear, which sets it, is not read here.
- Which report or dashboard uses Profitability, and who uses it.

## Second derivation

The second derivation runs from the end that is asked for (the physical columns) back to the measure, with queries of its own. Its result:

| Stage | First derivation | Second derivation |
|---|---|---|
| Physical columns reached (AMOUNT_SOLD, TOTAL_COST of the view) | 2 | 2 |
| Mappings that read them (through physical_expr_refs) | 2 | 2 |
| Logical columns (Amount Sold, Total Cost, Income, Profitability) | 4 | 4 |

The two lists of logical columns are the same four: Amount Sold, Income, Profitability and Total Cost, all in the logical table Daily Actual Income Facts.

The two derivations agree.

## Queries

All queries were run from the project folder, in this order. Each query that failed and was run again corrected is left out.

```
python3 tools/kb.py sql "SELECT k.[table], k.rows, t.description FROM kb_tables k JOIN schema_tables t ON t.[table] = k.[table] WHERE k.kind = 'table' ORDER BY t.layer, k.[table]" --limit 100 --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = '*'" --limit 50 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'logical_tables' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'logical_tables'" --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'logical_columns' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'logical_columns'" --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'manifest' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT * FROM manifest" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT count(*) FROM logical_columns WHERE name = 'Profitability'" --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT row_id, name, table_id FROM logical_columns WHERE name LIKE '%profitab%'" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT row_id, business_model, name, source_count FROM logical_tables WHERE name LIKE '%income%' OR name LIKE '%daily%'" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT row_id, name FROM presentation_tables WHERE name LIKE '%income%' OR name LIKE '%daily%'" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT row_id, name FROM presentation_columns WHERE name LIKE '%profitab%'" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT row_id, table_id, is_measure, source_count, mapped_source_count, time_series, derived_expr_text_desc, derived_expr_refs, mapping_expr_text_desc, mapping_expr_refs, descriptor_id_column_id FROM logical_columns WHERE name = 'Profitability'" --limit 5 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT count(*) AS n, count(DISTINCT row_id) FROM logical_columns__derived_expr_refs" --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT l.row_id, l.position, l.value, l.value_table FROM logical_columns__derived_expr_refs l JOIN logical_columns c ON c.row_id = l.row_id WHERE c.name = 'Profitability' ORDER BY l.row_id, CAST(l.position AS INTEGER)" --limit 10 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT count(*) FROM logical_columns__derived_expr_refs l WHERE l.value = ''" --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'lts_column_map' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'lts_column_map'" --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'lts_tables' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'lts_tables'" --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'lts_joins' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'lts_joins'" --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'logical_table_sources' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'logical_table_sources'" --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'logical_columns' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT row_id, is_measure, mapped_source_count, source_count, time_series, derived_expr_text_desc, derived_expr_refs, mapping_expr_text_desc, mapping_expr_refs FROM logical_columns WHERE table_id = 'bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts' AND name IN ('Income','Total Cost')" --limit 10 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT row_id, name, is_active, priority FROM logical_table_sources WHERE logical_table_id = 'bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts'" --limit 10 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT m.row_id, c.name AS logical_name, m.physical_column_id, m.logical_expr_text_desc, m.physical_expr_text_desc, m.physical_expr_refs FROM lts_column_map m JOIN logical_columns c ON c.row_id = m.logical_column_id WHERE m.source_id = 'bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts.src.FCT_EUROPEAN_INCOME_PRODUCTS_DAILY' AND c.name IN ('Income','Total Cost')" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT row_id, is_measure, mapped_source_count, derived_expr_text_desc, derived_expr_refs, mapping_expr_text_desc, mapping_expr_refs FROM logical_columns WHERE table_id = 'bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts' AND name = 'Amount Sold'" --limit 10 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT m.row_id, m.physical_column_id, m.logical_expr_text_desc, m.physical_expr_text_desc, m.physical_expr_refs FROM lts_column_map m JOIN logical_columns c ON c.row_id = m.logical_column_id WHERE m.source_id = 'bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts.src.FCT_EUROPEAN_INCOME_PRODUCTS_DAILY' AND c.name = 'Amount Sold'" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT * FROM aggregation_rules WHERE row_id LIKE '%Daily Actual Income Facts%'" --limit 30 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'physical_columns' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'physical_columns'" --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'physical_tables' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'physical_tables'" --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'aggregation_rules' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'aggregation_rules'" --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT row_id, container, name, table_type, source_table_id FROM physical_tables WHERE name LIKE '%ACTUAL_INCOME%' OR row_id LIKE '%ACTUAL_INCOME%' OR source_table_id LIKE '%ACTUAL_INCOME%'" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT row_id, table_id, name, data_type, source_column_id FROM physical_columns WHERE table_id = 'bi-analytics-2013::phys::Vera_Yakimovich_DW.VY.FCT_ACTUAL_INCOME_PRODUCTS_DAILY' AND name IN ('AMOUNT_SOLD','TOTAL_COST')" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT row_id, physical_table_id, position FROM lts_tables WHERE source_id = 'bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts.src.FCT_EUROPEAN_INCOME_PRODUCTS_DAILY'" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT row_id, source_table_id, position, join_type, cardinality, table1_id, table2_id, physical_join_id FROM lts_joins WHERE source_id = 'bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts.src.FCT_EUROPEAN_INCOME_PRODUCTS_DAILY'" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT is_active, where_text, where_text_desc, where_refs, fragment_text_desc, group_by_text_desc FROM logical_table_sources WHERE row_id = 'bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts.src.FCT_EUROPEAN_INCOME_PRODUCTS_DAILY'" --limit 5 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT l.position, l.value FROM logical_columns__derived_expr_refs l WHERE l.row_id = 'bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts.Income' ORDER BY CAST(l.position AS INTEGER)" --limit 10 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT row_id, logical_column_id, name FROM presentation_columns WHERE row_id IN ('bi-analytics-2013::pres::VY.Daily Actual Income Facts.Profitability','bi-analytics-2013::pres::VY-Actual.Daily Actual Income Facts.Profitability')" --limit 5 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'physical_table_definitions' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'physical_table_definitions'" --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT * FROM physical_table_definitions WHERE table_id = 'bi-analytics-2013::phys::Vera_Yakimovich_DW.VY.FCT_ACTUAL_INCOME_PRODUCTS_DAILY'" --limit 5 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'presentation_columns' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge | grep -A3 -E "column: (row_id|logical_column_id|name)$"
python3 tools/kb.py sql "SELECT row_id, container, name, table_type FROM physical_tables WHERE name IN ('FCT_INCOME_PRODUCTS_DAILY','dim_geo','dim_times','DIM_GEO','DIM_TIMES')" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT * FROM variables WHERE name LIKE '%ACT_YEAR%'" --limit 10 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT [column], meaning FROM schema WHERE [table] = 'unparsed' ORDER BY CAST(position AS INTEGER)" --limit 30 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT count(*) AS n FROM errors" --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT count(*) AS all_rows, count(DISTINCT row_id) AS ids FROM physical_columns WHERE table_id = 'bi-analytics-2013::phys::Vera_Yakimovich_DW.VY.FCT_INCOME_PRODUCTS_DAILY' AND name IN ('AMOUNT_SOLD','TOTAL_COST')" --limit 5 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT row_id, name, data_type FROM physical_columns WHERE table_id = 'bi-analytics-2013::phys::Vera_Yakimovich_DW.VY.FCT_INCOME_PRODUCTS_DAILY' AND name IN ('AMOUNT_SOLD','TOTAL_COST')" --limit 5 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT kind, object_type, count(*) AS n FROM unparsed GROUP BY kind, object_type ORDER BY n DESC" --limit 50 --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT count(*) AS all_rows, sum(descriptor_id_column_id = '') AS empty FROM logical_columns WHERE table_id = 'bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Actual Income Facts'" --limit 5 --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT kind, object_type, detail, occurrences FROM unparsed WHERE object_type IN ('LogicalTable','LogicalTableSource','PhysicalTable','LogicalComplexJoin','Variable') ORDER BY object_type, kind, detail" --limit 60 --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "WITH RECURSIVE p(id) AS (SELECT row_id FROM physical_columns WHERE table_id = 'bi-analytics-2013::phys::Vera_Yakimovich_DW.VY.FCT_ACTUAL_INCOME_PRODUCTS_DAILY' AND name IN ('AMOUNT_SOLD','TOTAL_COST')), m(id) AS (SELECT DISTINCT row_id FROM lts_column_map__physical_expr_refs WHERE value IN (SELECT id FROM p)), up(id) AS (SELECT DISTINCT logical_column_id FROM lts_column_map WHERE row_id IN (SELECT id FROM m) AND logical_column_id <> '' UNION SELECT l.row_id FROM logical_columns__derived_expr_refs l JOIN up u ON l.value = u.id) SELECT (SELECT count(*) FROM p) AS physical_columns, (SELECT count(*) FROM m) AS mappings_reading_them, (SELECT count(*) FROM up) AS logical_columns_reached" --limit 5 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "WITH RECURSIVE p(id) AS (SELECT row_id FROM physical_columns WHERE table_id = 'bi-analytics-2013::phys::Vera_Yakimovich_DW.VY.FCT_ACTUAL_INCOME_PRODUCTS_DAILY' AND name IN ('AMOUNT_SOLD','TOTAL_COST')), m(id) AS (SELECT DISTINCT row_id FROM lts_column_map__physical_expr_refs WHERE value IN (SELECT id FROM p)), up(id) AS (SELECT DISTINCT logical_column_id FROM lts_column_map WHERE row_id IN (SELECT id FROM m) AND logical_column_id <> '' UNION SELECT l.row_id FROM logical_columns__derived_expr_refs l JOIN up u ON l.value = u.id) SELECT c.row_id, c.name, c.table_id FROM logical_columns c WHERE c.row_id IN (SELECT id FROM up)" --limit 10 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT m.row_id, m.logical_column_id, m.physical_column_id FROM lts_column_map m JOIN lts_column_map__physical_expr_refs r ON r.row_id = m.row_id WHERE r.value IN ('bi-analytics-2013::phys::Vera_Yakimovich_DW.VY.FCT_ACTUAL_INCOME_PRODUCTS_DAILY.AMOUNT_SOLD','bi-analytics-2013::phys::Vera_Yakimovich_DW.VY.FCT_ACTUAL_INCOME_PRODUCTS_DAILY.TOTAL_COST')" --limit 10 --full --knowledge samples/bi-analytics-2013/knowledge
python3 tools/kb.py sql "SELECT watch_out_id, applies_to_table, watch_out FROM schema_watch_outs WHERE applies_to_table IN ('*', 'logical_tables', 'logical_columns', 'logical_columns__derived_expr_refs', 'logical_table_sources', 'lts_column_map', 'lts_column_map__physical_expr_refs', 'lts_tables', 'lts_joins', 'physical_tables', 'physical_columns', 'physical_table_definitions', 'aggregation_rules', 'presentation_columns', 'variables', 'errors', 'unparsed', 'manifest', 'schema_tables', 'kb_tables')" --limit 50 --full --knowledge samples/bi-analytics-2013/knowledge
```

## Open points

- The other Profitability, in the logical table Daily Income Facts [kb:bi-analytics-2013::bmm::Vera_Yakimovich_VY.Daily Income Facts.Profitability], has the same shape of formula over its own Income and Total Cost. It was not researched because the question names Daily Actual Income Facts.
- Whether the SQL view passes AMOUNT_SOLD and TOTAL_COST through unchanged, and how many rows its inner joins and the source filter remove. This needs the database, not the Knowledge Base.
- The session value of VAR_ACT_YEAR: the init block init.ActualYear, which sets it, was not read. The variable's Description was not read.
- Which subject area and reports use Profitability. The Web Catalog is not in this Knowledge Base (analyses 0 rows), so no report can be named.
- Whether the business means Profitability as this ratio, and what the 100 scaling is for. Not recorded.
