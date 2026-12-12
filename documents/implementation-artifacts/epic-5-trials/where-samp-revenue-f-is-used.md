# Where is the database table SAMP_REVENUE_F used?

Status: confirmed: second derivation agrees, 10 watch-outs checked (W04 could not be handled), 65 citations checked.

Knowledge Base: samples/sampleapp/knowledge. Estate: sampleapp. Written: 2026-12-11.

## Answer

SAMP_REVENUE_F is used in the repository, not in the Web Catalog. Its 12 columns feed 17 logical columns of the logical table Fact Revenue (one table source, no aliases), and one calculated logical column, Preferred Currency, is built from three of them. Those 18 logical columns reach 14 presentation columns of the subject area Sample Sales, table Fact Revenue; four mapped logical columns (Revenue (EUR), Revenue (GBP), Revenue (INR), Sales Employee Key) have no presentation column. The table also takes part in 5 physical joins and 8 aggregation rules.
Not known: which reports and dashboards use it. The Web Catalog is not in this Knowledge Base (the manifest says only the repository half was supplied; the analyses, dashboards and report_lineage tables hold 0 rows), so the answer says nothing about reports or dashboards.

## How it was researched

The plan, as chain of declared links, from the table outward:

physical_tables (SAMP_REVENUE_F) <- physical_columns.table_id -> physical_tables: 12 columns
lts_column_map.physical_expr_refs (list, table lts_column_map__physical_expr_refs) -> physical_columns: 17 mappings
lts_column_map.logical_column_id -> logical_columns: 17 distinct logical columns
logical_columns.derived_expr_refs (side branch, W08 and W06, followed to any depth): 1 calculated column, no further depth
lts_column_map.source_id -> logical_table_sources -> logical_tables (Fact Revenue): 1 table source
lineage.logical_column_id -> lineage.presentation_column_id -> presentation_columns: 13 presentation columns
presentation_columns.logical_column_id (for the calculated column): 1 more presentation column, 14 in all
presentation_columns.table_id -> presentation_tables -> presentation_subject_areas (Sample Sales): all 14 in one table

Side branches, each checked by a count:
- physical_tables <- lts_tables.physical_table_id: 1 table source, with no empty source link
- physical_tables <- lineage.physical_table_id: 13 lineage rows
- physical_tables <- physical_joins (table1_id or table2_id): 5 joins
- physical_tables <- physical_table_definitions.table_id: 1 definition
- physical_tables <- physical_keys.table_id: 0 keys
- physical_tables <- lts_joins (table1_id or table2_id): 0 joins
- physical_tables <- logical_table_sources.closure_table_id: 0
- logical_table_sources__where_refs pointing at its columns: 0
- logical_columns mapped from it <- aggregation_rules.logical_column_id: 8 rules

No join in this plan is undeclared: each step follows a link the schema declares (references_table), or a list table as the schema describes it.

Stage counts (first derivation):

| Stage | Count |
|---|---|
| physical columns of the table | 12 |
| mappings reading one of them (list, and first link: both 17) | 17 |
| distinct logical columns mapped from it | 17 |
| logical columns at any depth, with the calculated column | 18 |
| presentation columns reached (lineage 13, plus the calculated column's 1) | 14 |

## What was found

### The table

- SAMP_REVENUE_F is a physical table in the repository: [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F]. It has one definition: [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.def.DefaultMulDB].
- It is not an alias, and nothing is an alias of it: following physical_tables.source_table_id from it gives only itself. Count of physical_tables rows whose source_table_id is empty: 22 of 22.
- Its 12 columns (by position):

| Column | Citation |
|---|---|
| BILL_DAY_DT | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.BILL_DAY_DT] |
| BILL_MTH_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.BILL_MTH_KEY] |
| DISCNT_VALUE | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.DISCNT_VALUE] |
| OFFICE_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.OFFICE_KEY] |
| ORDER_DAY_DT | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.ORDER_DAY_DT] |
| ORDER_NUMBER | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.ORDER_NUMBER] |
| ORDER_STATUS | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.ORDER_STATUS] |
| ORDER_TYPE | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.ORDER_TYPE] |
| PROD_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.PROD_KEY] |
| REVENUE | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.REVENUE] |
| UNITS | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.UNITS] |
| EMPLOYEE_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.EMPLOYEE_KEY] |

### Physical joins (5)

| Join | Citation |
|---|---|
| SAMP_REVENUE_F_FKey (to SAMP_TIME_MTH_D) | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.SAMP_REVENUE_F_FKey] |
| SAMP_REVENUE_F_FKey#1 (to SAMP_OFFICES_D) | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.SAMP_REVENUE_F_FKey#1] |
| SAMP_REVENUE_F_FKey#2 (to SAMP_PRODUCTS_D) | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.SAMP_REVENUE_F_FKey#2] |
| SAMP_REVENUE_F_FKey#3 (to SAMP_TIME_DAY_D) | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.SAMP_REVENUE_F_FKey#3] |
| SAMP_REVENUE_F_FKey#4 (to EMP_PARENT_CHILD) | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.SAMP_REVENUE_F_FKey#4] |

No physical keys are declared on it (0), and no lts_joins involve it (0).

### Table source and logical table

- One table source maps it: [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F], named SAMP_REVENUE_F, active, of the logical table [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue]. The lts_tables row that lists the table is [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#table0]. Its source link is not empty.

### Logical columns mapped from the table (17)

| Logical column | Citation |
|---|---|
| All Months Revenue | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.All Months Revenue] |
| All Products Revenue | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.All Products Revenue] |
| Bill Day Dt | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Bill Day Dt] |
| Bill Mth Key | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Bill Mth Key] |
| Discnt Value | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Discnt Value] |
| Office Key | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Office Key] |
| Order Day Dt | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Order Day Dt] |
| Order Number | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Order Number] |
| Order Status | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Order Status] |
| Order Type | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Order Type] |
| Prod Key | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Prod Key] |
| Revenue | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue] |
| Revenue (EUR) | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (EUR)] |
| Revenue (GBP) | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (GBP)] |
| Revenue (INR) | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (INR)] |
| Sales Employee Key | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Sales Employee Key] |
| Units | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Units] |

All 17 are columns of the logical table Fact Revenue. All 17 mappings have their physical entries filled (no empty entry on the path, and none in the whole list table).

### Calculated logical column (1)

- Preferred Currency, [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Preferred Currency], is calculated (it has no mapping). Its formula is built from the variable [kb:sampleapp::var::PREFERRED_CURRENCY] and from the logical columns Revenue, Revenue (EUR) and Revenue (GBP) (the three mapped references). No other logical column is calculated from the 17, or from Preferred Currency; the recursion stops at 18.
- So the logical columns that depend on the table are the 17 mapped plus Preferred Currency: 18.

### Logical columns mapped but not presented (4)

- Revenue (EUR), Revenue (GBP), Revenue (INR) and Sales Employee Key are mapped from the table but have no presentation column in this Knowledge Base (count: 4; none of the 4 is the logical column of any presentation column). Revenue (EUR) and Revenue (GBP) reach users only through Preferred Currency.

### Aggregation rules (8)

The following aggregation rules are set on mapped logical columns:
- [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.All Months Revenue#aggr0] (All Months Revenue)
- [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.All Products Revenue#aggr0] (All Products Revenue)
- [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Discnt Value#aggr0] (Discnt Value)
- [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue#aggr0] (Revenue)
- [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (EUR)#aggr0] (Revenue (EUR))
- [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (GBP)#aggr0] (Revenue (GBP))
- [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (INR)#aggr0] (Revenue (INR))
- [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Units#aggr0] (Units)

### Presentation columns (14)

All in the presentation table [kb:sampleapp::pres::Sample Sales.Fact Revenue] (Fact Revenue) of the subject area [kb:sampleapp::pres::Sample Sales] (Sample Sales):

| Presentation column | Citation |
|---|---|
| All Months Revenue | [kb:sampleapp::pres::Sample Sales.Fact Revenue.All Months Revenue] |
| All Products Revenue | [kb:sampleapp::pres::Sample Sales.Fact Revenue.All Products Revenue] |
| Bill Day Dt | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Bill Day Dt] |
| Bill Mth Key | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Bill Mth Key] |
| Discnt Value | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Discnt Value] |
| Office Key | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Office Key] |
| Order Day Dt | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Order Day Dt] |
| Order Number | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Order Number] |
| Order Status | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Order Status] |
| Order Type | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Order Type] |
| Prod Key | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Prod Key] |
| Preferred Currency (calculated, no direct mapping) | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Preferred Currency] |
| Revenue | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Revenue] |
| Units | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Units] |

The 13 presentation columns that have a lineage row for the table are the same as the 13 non-calculated rows of this table (lineage: 13 rows, 13 distinct presentation columns, none without one).

### Reports and dashboards

- Not known. analyses, analysis_columns, dashboards, dashboard_pages, dashboard_contents and report_lineage each hold 0 rows. The manifest (table manifest) says halves_present:sampleapp is rpd and that the pairing is "not paired: only the rpd half was supplied". Nothing in this Knowledge Base says which report or dashboard uses the table or any of its columns.

## How far this can be trusted

Empty links on the path: none. lts_tables.source_id 0 empty of 1; lineage.presentation_column_id 0 empty of 13; lts_column_map list entries empty 0 of 17 on the path (and 0 in the whole list table); physical_joins, lts_joins and the other side branches counted in the Queries section.

errors: 0 rows in total, so nothing was recorded as failing to read. unparsed: 110 rows in total, none of whose detail names SAMP_REVENUE_F or Fact Revenue (count 0). Among the kinds of object on the path: PhysicalTable 10 unread attributes; LogicalTable 13 unread attributes; LogicalTableSource 12 unread attributes; LogicalSourceFolder 11 unmodelled types. These are gaps in the extraction and could in principle hold a use of the table that the export did not carry; the query cannot show what they would contain.

Watch-outs (one line each, all those that were fetched for the tables touched):
- W01: handled. Empty links counted above (0 each on the path).
- W02: handled. errors 0 rows; unparsed counts by kind given above; the Web Catalog side is not extracted (see Reports and dashboards).
- W03: handled. Lists were read from the list tables (lts_column_map__physical_expr_refs, logical_columns__derived_expr_refs, logical_table_sources__where_refs), not from the single link beside them.
- W04: could not be handled. No report column or dashboard is linked (report_lineage 0 rows), so the answer says nothing about reports or dashboards.
- W05: handled. The table has no alias (0 rows point at it through source_table_id; the chain from it is itself only).
- W06: handled. Followed lts_column_map.physical_expr_refs, then logical_columns.derived_expr_refs, to any depth: 18 logical columns.
- W07: handled. The list-based count (17 mappings) equals the first-link count (17), so no mapping was missed by the first link.
- W08: handled. Derived columns followed from the mapped columns (down to Preferred Currency) and from Preferred Currency (no further depth).
- W09: does not apply. No report_lineage rows exist, so no report column with a calculation can be read.
- W13: handled. The one table source lists the table and maps 17 columns from it, so no table is listed without a mapped column.

What no Knowledge Base can show: what the business means by Preferred Currency or any of these figures; which reports and dashboards are built on them; and any use outside OBIEE (SQL or data loads that read the table directly).

## Queries

Queries are given in the order they were run. Output was printed by the tool; each shows its own citations.

1. Tables with row counts (schema query 1):
```
python3 tools/kb.py sql "SELECT k.[table], k.rows, t.description FROM kb_tables k JOIN schema_tables t ON t.[table] = k.[table] WHERE k.kind = 'table' ORDER BY t.layer, k.[table]" --limit 100 --knowledge samples/sampleapp/knowledge
```
2. Watch-outs for all tables (schema query 2):
```
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = '*'" --limit 50 --full --knowledge samples/sampleapp/knowledge
```
3. Links into the name as a table (none; to check the name is not a schema table):
```
python3 tools/kb.py sql "SELECT [table], [column], holds_list FROM schema WHERE references_table = 'SAMP_REVENUE_F'" --limit 50 --knowledge samples/sampleapp/knowledge
```
4. Count of schema rows for the name (0):
```
python3 tools/kb.py sql "SELECT count(*) FROM schema WHERE [table] = 'SAMP_REVENUE_F'" --knowledge samples/sampleapp/knowledge
```
5. Columns of physical_tables (schema query 3):
```
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'physical_tables' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/sampleapp/knowledge
```
6. Watch-outs of physical_tables (schema query 4):
```
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'physical_tables'" --full --knowledge samples/sampleapp/knowledge
```
7. Count of physical tables with the name (1):
```
python3 tools/kb.py sql "SELECT count(*) FROM physical_tables WHERE name = 'SAMP_REVENUE_F'" --knowledge samples/sampleapp/knowledge
```
8. Name search (4 rows; the table is the fourth):
```
python3 tools/kb.py sql "SELECT row_id, name FROM physical_tables WHERE name LIKE '%revenue%'" --limit 20 --knowledge samples/sampleapp/knowledge
```
9. Links into physical_tables (schema query 5):
```
python3 tools/kb.py sql "SELECT [table], [column], holds_list FROM schema WHERE references_table = 'physical_tables'" --limit 50 --knowledge samples/sampleapp/knowledge
```
10. List columns with no declared target (for the side branches):
```
python3 tools/kb.py sql "SELECT [table], [column], holds_list FROM schema WHERE holds_list = 'true' AND references_table = ''" --limit 50 --knowledge samples/sampleapp/knowledge
```
11. Count of physical_tables rows and of those that are not aliases:
```
python3 tools/kb.py sql "SELECT count(*) AS all_rows, sum(source_table_id = '') AS not_alias FROM physical_tables" --knowledge samples/sampleapp/knowledge
```
12. Alias chain from the table (only itself):
```
python3 tools/kb.py sql "WITH RECURSIVE found(id) AS (SELECT row_id FROM physical_tables WHERE name = 'SAMP_REVENUE_F' UNION SELECT t.row_id FROM physical_tables t JOIN found f ON t.source_table_id = f.id) SELECT p.row_id, p.name, p.source_table_id FROM physical_tables p WHERE p.row_id IN (SELECT id FROM found)" --limit 20 --knowledge samples/sampleapp/knowledge
```
13. Columns and watch-outs of lts_tables, then of logical_table_sources (run as four queries):
```
python3 tools/kb.py sql "SELECT [column], references_table, holds_list, note FROM schema WHERE [table] = 'lts_tables' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'lts_tables'" --full --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT [column], references_table, holds_list, note FROM schema WHERE [table] = 'logical_table_sources' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'logical_table_sources'" --full --knowledge samples/sampleapp/knowledge
```
14. Columns and watch-outs of lineage, and the links into the logical tables (three queries):
```
python3 tools/kb.py sql "SELECT [column], references_table, holds_list, note FROM schema WHERE [table] = 'lineage' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'lineage'" --full --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT [table], [column], holds_list FROM schema WHERE references_table IN ('lts_tables','logical_table_sources','logical_tables')" --limit 50 --knowledge samples/sampleapp/knowledge
```
15. Columns and watch-outs of lts_column_map and physical_columns (four queries):
```
python3 tools/kb.py sql "SELECT [column], references_table, holds_list, note FROM schema WHERE [table] = 'lts_column_map' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'lts_column_map'" --full --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT [column], references_table, holds_list, note FROM schema WHERE [table] = 'physical_columns' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'physical_columns'" --full --knowledge samples/sampleapp/knowledge
```
16. Columns and watch-outs of logical_columns (two queries):
```
python3 tools/kb.py sql "SELECT [column], references_table, holds_list, note FROM schema WHERE [table] = 'logical_columns' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'logical_columns'" --full --knowledge samples/sampleapp/knowledge
```
17. Table sources on the table (count and the source rows):
```
python3 tools/kb.py sql "SELECT count(*) AS lts_tables_on_table, sum(source_id = '') AS source_empty FROM lts_tables WHERE physical_table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F'" --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT t.row_id, t.source_id, s.name AS source_name, s.logical_table_id, s.is_active FROM lts_tables t JOIN logical_table_sources s ON s.row_id = t.source_id WHERE t.physical_table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F'" --limit 50 --knowledge samples/sampleapp/knowledge
```
18. Physical columns of the table, and the lineage count:
```
python3 tools/kb.py sql "SELECT count(*) AS columns_of_table FROM physical_columns WHERE table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F'" --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT row_id, name, data_type, position FROM physical_columns WHERE table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F' ORDER BY CAST(position AS INTEGER)" --limit 100 --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT count(*) AS lineage_rows_on_table FROM lineage WHERE physical_table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F'" --knowledge samples/sampleapp/knowledge
```
19. Mappings that read the table's columns, through the list table and through the first link (the entries_empty figure of the first query is not valid, see the note below):
```
python3 tools/kb.py sql "SELECT count(DISTINCT l.row_id) AS mappings_via_list, sum(l.value = '') AS entries_empty FROM lts_column_map__physical_expr_refs l JOIN physical_columns pc ON pc.row_id = l.value WHERE pc.table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F'" --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT count(*) AS mappings_via_first_link FROM lts_column_map m JOIN physical_columns pc ON pc.row_id = m.physical_column_id WHERE pc.table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F'" --knowledge samples/sampleapp/knowledge
```
Note on the first of these: its entries_empty figure is zero by construction, because the join drops empty entries. The correct check is query 28, below.
20. The distinct logical columns mapped from the table (17), and their count:
```
python3 tools/kb.py sql "SELECT DISTINCT m.logical_column_id, lc.name AS logical_column, lc.table_id AS logical_table FROM lts_column_map m JOIN lts_column_map__physical_expr_refs l ON l.row_id = m.row_id JOIN physical_columns pc ON pc.row_id = l.value JOIN logical_columns lc ON lc.row_id = m.logical_column_id WHERE pc.table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F' ORDER BY lc.name" --limit 100 --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT count(*) AS n FROM (SELECT DISTINCT m.logical_column_id FROM lts_column_map m JOIN lts_column_map__physical_expr_refs l ON l.row_id = m.row_id JOIN physical_columns pc ON pc.row_id = l.value WHERE pc.table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F')" --knowledge samples/sampleapp/knowledge
```
21. Columns and watch-outs of presentation_columns (two queries):
```
python3 tools/kb.py sql "SELECT [column], references_table, holds_list, note FROM schema WHERE [table] = 'presentation_columns' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'presentation_columns'" --full --knowledge samples/sampleapp/knowledge
```
22. Lineage rows to presentation and logical columns (13), and the lineage counts:
```
python3 tools/kb.py sql "SELECT l.row_id AS lineage_row, l.presentation_column_id, pc.name AS presentation_column, l.logical_column_id, lc.name AS logical_column, l.source_id, l.physical_column_id FROM lineage l LEFT JOIN presentation_columns pc ON pc.row_id = l.presentation_column_id LEFT JOIN logical_columns lc ON lc.row_id = l.logical_column_id WHERE l.physical_table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F' ORDER BY pc.name" --limit 50 --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT count(*) AS lineage_rows, count(DISTINCT presentation_column_id) AS presentation_columns, sum(presentation_column_id = '') AS no_presentation_column FROM lineage WHERE physical_table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F'" --knowledge samples/sampleapp/knowledge
```
23. Depth of calculated columns, from the mapped logical columns (18 at all depths):
```
python3 tools/kb.py sql "WITH RECURSIVE found(id) AS (SELECT DISTINCT m.logical_column_id FROM lts_column_map m JOIN lts_column_map__physical_expr_refs l ON l.row_id = m.row_id JOIN physical_columns pc ON pc.row_id = l.value WHERE pc.table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F' UNION SELECT d.row_id FROM logical_columns__derived_expr_refs d JOIN found f ON d.value = f.id) SELECT count(*) AS logical_columns_in_all_depths FROM found" --knowledge samples/sampleapp/knowledge
```
24. Derived references that point at the mapped columns (3 rows, 1 calculated column):
```
python3 tools/kb.py sql "SELECT count(*) AS derived_rows_pointing_at_mapped, count(DISTINCT d.row_id) AS calculated_columns FROM logical_columns__derived_expr_refs d WHERE d.value IN (SELECT DISTINCT m.logical_column_id FROM lts_column_map m JOIN lts_column_map__physical_expr_refs l ON l.row_id = m.row_id JOIN physical_columns pc ON pc.row_id = l.value WHERE pc.table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F')" --knowledge samples/sampleapp/knowledge
```
25. Table source filters that use the table's columns (0), and the links from presentation_tables, aggregation_rules and presentation_subject_areas:
```
python3 tools/kb.py sql "SELECT count(DISTINCT row_id) AS sources_whose_where_uses_table_columns FROM logical_table_sources__where_refs w WHERE w.value IN (SELECT row_id FROM physical_columns WHERE table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F')" --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT [table], [column], references_table, holds_list FROM schema WHERE [table] IN ('presentation_tables','aggregation_rules','presentation_subject_areas') AND references_table <> ''" --knowledge samples/sampleapp/knowledge
```
26. The calculated column, its formula, and its references:
```
python3 tools/kb.py sql "SELECT d.row_id AS calculated_column, lc.name, lc.table_id, lc.derived_expr_text FROM logical_columns__derived_expr_refs d JOIN logical_columns lc ON lc.row_id = d.row_id WHERE d.value IN (SELECT DISTINCT m.logical_column_id FROM lts_column_map m JOIN lts_column_map__physical_expr_refs l ON l.row_id = m.row_id JOIN physical_columns pc ON pc.row_id = l.value WHERE pc.table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F')" --full --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT d.row_id AS calc, d.value AS uses, d.position FROM logical_columns__derived_expr_refs d WHERE d.row_id IN (SELECT d2.row_id FROM logical_columns__derived_expr_refs d2 WHERE d2.value IN (SELECT DISTINCT m.logical_column_id FROM lts_column_map m JOIN lts_column_map__physical_expr_refs l ON l.row_id = m.row_id JOIN physical_columns pc ON pc.row_id = l.value WHERE pc.table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F'))" --limit 20 --knowledge samples/sampleapp/knowledge
```
27. Presentation columns reached (14), with their table and subject area:
```
python3 tools/kb.py sql "SELECT p.row_id AS presentation_column, p.name, p.logical_column_id, pt.name AS presentation_table, sa.name AS subject_area FROM presentation_columns p JOIN presentation_tables pt ON pt.row_id = p.table_id JOIN presentation_subject_areas sa ON sa.row_id = pt.subject_area_id WHERE p.logical_column_id IN (SELECT d.row_id FROM logical_columns__derived_expr_refs d WHERE d.value IN (SELECT DISTINCT m.logical_column_id FROM lts_column_map m JOIN lts_column_map__physical_expr_refs l ON l.row_id = m.row_id JOIN physical_columns pc ON pc.row_id = l.value WHERE pc.table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F')) OR p.row_id IN (SELECT presentation_column_id FROM lineage WHERE physical_table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F')" --limit 50 --knowledge samples/sampleapp/knowledge
```
28. Correction of the empty-entry check across the whole list table (0 on the path and overall):
```
python3 tools/kb.py sql "SELECT count(*) AS entries_on_path_mappings, sum(value = '') AS entries_empty FROM lts_column_map__physical_expr_refs WHERE row_id IN (SELECT DISTINCT l.row_id FROM lts_column_map__physical_expr_refs l WHERE l.value IN (SELECT row_id FROM physical_columns WHERE table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F'))" --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT count(*) AS mappings_with_empty_entry_on_path FROM lts_column_map__physical_expr_refs WHERE value = '' AND row_id IN (SELECT row_id FROM lts_column_map WHERE logical_column_id IN (SELECT DISTINCT m.logical_column_id FROM lts_column_map m JOIN lts_column_map__physical_expr_refs l ON l.row_id = m.row_id JOIN physical_columns pc ON pc.row_id = l.value WHERE pc.table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F'))" --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT count(*) AS mappings_with_empty_entry_overall, (SELECT count(*) FROM lts_column_map__physical_expr_refs WHERE value = '') AS empty_entries_overall FROM lts_column_map__physical_expr_refs WHERE value = ''" --knowledge samples/sampleapp/knowledge
```
29. Physical joins, keys, definitions, lts_joins and closure links on the table (counts; the joins were listed in query 30):
```
python3 tools/kb.py sql "SELECT count(*) AS physical_joins_on_table FROM physical_joins WHERE table1_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F' OR table2_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F'" --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT count(*) AS physical_keys_on_table FROM physical_keys WHERE table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F'" --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT count(*) AS definitions_of_table FROM physical_table_definitions WHERE table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F'" --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT count(*) AS lts_joins_on_table FROM lts_joins WHERE table1_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F' OR table2_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F'" --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT count(*) AS logical_table_sources_closure FROM logical_table_sources WHERE closure_table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F'" --knowledge samples/sampleapp/knowledge
```
30. The five physical joins, with their tables:
```
python3 tools/kb.py sql "SELECT j.row_id, j.name, j.table1_id, j.table2_id FROM physical_joins j WHERE j.table1_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F' OR j.table2_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F'" --limit 20 --knowledge samples/sampleapp/knowledge
```
31. Errors and unparsed (counts by kind and object type; the manifest; the unparsed columns):
```
python3 tools/kb.py sql "SELECT count(*) AS errors_rows FROM errors" --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT kind, count(*) AS n FROM unparsed GROUP BY kind ORDER BY n DESC" --limit 30 --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT count(*) AS unparsed_rows FROM unparsed" --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT * FROM manifest" --limit 20 --full --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT [table], [column] FROM schema WHERE [table] = 'unparsed'" --limit 20 --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT kind, object_type, count(*) AS n FROM unparsed GROUP BY kind, object_type ORDER BY n DESC" --limit 30 --knowledge samples/sampleapp/knowledge
```
32. Unparsed rows that name the table or the logical table, by object type on the path, the report tables and errors:
```
python3 tools/kb.py sql "SELECT count(*) AS unparsed_mentioning_table FROM unparsed WHERE detail LIKE '%SAMP_REVENUE_F%' OR detail LIKE '%Fact Revenue%'" --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT object_type, kind, count(*) AS n FROM unparsed WHERE object_type IN ('PhysicalTable','LogicalTable','LogicalTableSource','LogicalSourceFolder','PresentationTable','PresentationCatalog') GROUP BY object_type, kind" --limit 30 --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT count(*) AS report_lineage_rows FROM report_lineage" --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT count(*) AS errors_for_path FROM errors" --knowledge samples/sampleapp/knowledge
```
33. Presentation table and subject area of the reached columns (citations):
```
python3 tools/kb.py sql "SELECT pt.row_id AS presentation_table, pt.name, sa.row_id AS subject_area, sa.name AS subject_area_name FROM presentation_tables pt JOIN presentation_subject_areas sa ON sa.row_id = pt.subject_area_id WHERE pt.row_id IN (SELECT table_id FROM presentation_columns WHERE row_id IN (SELECT presentation_column_id FROM lineage WHERE physical_table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F'))" --limit 10 --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT row_id, table_id FROM physical_table_definitions WHERE table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F'" --limit 5 --knowledge samples/sampleapp/knowledge
```
34. Logical-column and presentation-column checks: presentation columns in the path are counted; the calculated column and the mapped columns not in the presentation layer (4):
```
python3 tools/kb.py sql "SELECT p.row_id, p.name FROM presentation_columns p WHERE p.logical_column_id IN (SELECT DISTINCT m.logical_column_id FROM lts_column_map m JOIN lts_column_map__physical_expr_refs l ON l.row_id = m.row_id JOIN physical_columns pc ON pc.row_id = l.value WHERE pc.table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F') AND p.row_id NOT IN (SELECT presentation_column_id FROM lineage)" --limit 20 --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT count(*) AS mapped_not_in_presentation FROM (SELECT DISTINCT m.logical_column_id FROM lts_column_map m JOIN lts_column_map__physical_expr_refs l ON l.row_id = m.row_id JOIN physical_columns pc ON pc.row_id = l.value WHERE pc.table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F' AND m.logical_column_id NOT IN (SELECT logical_column_id FROM presentation_columns WHERE logical_column_id <> ''))" --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT count(*) AS aggregation_rules_on_path FROM aggregation_rules WHERE logical_column_id IN (SELECT DISTINCT m.logical_column_id FROM lts_column_map m JOIN lts_column_map__physical_expr_refs l ON l.row_id = m.row_id JOIN physical_columns pc ON pc.row_id = l.value WHERE pc.table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F')" --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT a.row_id, a.logical_column_id, lc.name AS logical_column FROM aggregation_rules a JOIN logical_columns lc ON lc.row_id = a.logical_column_id WHERE a.logical_column_id IN (SELECT DISTINCT m.logical_column_id FROM lts_column_map m JOIN lts_column_map__physical_expr_refs l ON l.row_id = m.row_id JOIN physical_columns pc ON pc.row_id = l.value WHERE pc.table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F')" --limit 20 --knowledge samples/sampleapp/knowledge
```
35. Second derivation, from the presentation side (see Second derivation below):
```
python3 tools/kb.py sql "SELECT count(*) AS presentation_columns_all, sum(logical_column_id = '') AS without_logical_column FROM presentation_columns" --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "WITH RECURSIVE down(pres, id) AS (SELECT p.row_id, p.logical_column_id FROM presentation_columns p WHERE p.logical_column_id <> '' UNION SELECT down.pres, d.value FROM down JOIN logical_columns__derived_expr_refs d ON d.row_id = down.id), reached(pres) AS (SELECT DISTINCT dn.pres FROM down dn WHERE dn.id IN (SELECT m.logical_column_id FROM lts_column_map m JOIN lts_column_map__physical_expr_refs l ON l.row_id = m.row_id JOIN physical_columns pc ON pc.row_id = l.value WHERE pc.table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F')) SELECT r.pres AS presentation_column, p.name FROM reached r JOIN presentation_columns p ON p.row_id = r.pres ORDER BY p.name" --limit 50 --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "WITH RECURSIVE down(pres, id) AS (SELECT p.row_id, p.logical_column_id FROM presentation_columns p WHERE p.logical_column_id <> '' UNION SELECT down.pres, d.value FROM down JOIN logical_columns__derived_expr_refs d ON d.row_id = down.id), reached(pres) AS (SELECT DISTINCT dn.pres FROM down dn WHERE dn.id IN (SELECT m.logical_column_id FROM lts_column_map m JOIN lts_column_map__physical_expr_refs l ON l.row_id = m.row_id JOIN physical_columns pc ON pc.row_id = l.value WHERE pc.table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F')) SELECT count(*) AS second_derivation_count FROM reached" --knowledge samples/sampleapp/knowledge
python3 tools/kb.py sql "SELECT presentation_column_id FROM lineage WHERE physical_table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F' EXCEPT SELECT p.row_id FROM presentation_columns p" --knowledge samples/sampleapp/knowledge
```
36. Watch-outs of every table the queries touched:
```
python3 tools/kb.py sql "SELECT watch_out_id, applies_to_table, watch_out FROM schema_watch_outs WHERE applies_to_table IN ('*', 'physical_tables', 'physical_columns', 'lts_column_map', 'lts_column_map__physical_expr_refs', 'lts_tables', 'logical_table_sources', 'logical_table_sources__where_refs', 'lineage', 'logical_columns', 'logical_columns__derived_expr_refs', 'presentation_columns', 'presentation_tables', 'presentation_subject_areas', 'logical_tables', 'physical_joins', 'physical_table_definitions', 'physical_keys', 'lts_joins', 'errors', 'unparsed', 'report_lineage', 'analyses')" --limit 50 --full --knowledge samples/sampleapp/knowledge
```

37. Set comparison of the two derivations' presentation columns, both directions:
```
python3 tools/kb.py sql "WITH RECURSIVE down(pres, id) AS (SELECT p.row_id, p.logical_column_id FROM presentation_columns p WHERE p.logical_column_id <> '' UNION SELECT down.pres, d.value FROM down JOIN logical_columns__derived_expr_refs d ON d.row_id = down.id), reached(pres) AS (SELECT DISTINCT dn.pres FROM down dn WHERE dn.id IN (SELECT m.logical_column_id FROM lts_column_map m JOIN lts_column_map__physical_expr_refs l ON l.row_id = m.row_id JOIN physical_columns pc ON pc.row_id = l.value WHERE pc.table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F')), first(pres) AS (SELECT presentation_column_id FROM lineage WHERE physical_table_id = 'sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F' UNION SELECT row_id FROM presentation_columns WHERE logical_column_id = 'sampleapp::bmm::SAMPLESALES.Fact Revenue.Preferred Currency') SELECT 'second_not_in_first' AS side, count(*) AS n FROM (SELECT pres FROM reached EXCEPT SELECT pres FROM first) UNION ALL SELECT 'first_not_in_second', count(*) FROM (SELECT pres FROM first EXCEPT SELECT pres FROM reached) UNION ALL SELECT 'first_total', count(*) FROM first" --knowledge samples/sampleapp/knowledge
```

Notes on the queries above:
- Query 19 was run; its entries_empty column is not relied on (see query 28).
- Queries 35 and 37 are the second derivation (the second route starts from the presentation side). Query 37 was run after the report was first drafted, and its result is the one stated in Second derivation.
- Two commands were not used for any fact. One count over presentation_columns was run with its output sent to /dev/null (it was a mis-written check against a made-up identifier, and its output was never read). Another, a calculated-column query, failed in the shell on a quoting error before reaching the tool and was run again corrected as query 26.

## Second derivation

Done by another route, without reusing the first derivation's queries: start from all 59 presentation columns (all have a logical column), follow their logical column down through the derived references to any depth, and keep those that reach a logical column mapped from the table.

| Stage | First derivation | Second derivation |
|---|---|---|
| Presentation columns reached | 14 | 14 |

The two derivations agree. The two sets are the same 14 presentation columns: the comparison in query 37 gives 0 in the second set not in the first, 0 in the first not in the second, and 14 in the first.

## Open points

- Reports and dashboards that use this table or its columns: not known from this Knowledge Base (no Web Catalog half supplied; report_lineage 0 rows). Needs the Web Catalog export for the same estate, and a re-extract of the estate, before this question can be answered.
- The 10 PhysicalTable, 13 LogicalTable, 12 LogicalTableSource and 11 LogicalSourceFolder unparsed rows: their content is unknown; none names this table. Whether any of them uses the table is not known from this Knowledge Base.
- Revenue (EUR), Revenue (GBP), Revenue (INR) and Sales Employee Key are mapped from the table but have no presentation column in this Knowledge Base. Whether that is intended in the subject area is a question for the repository owner.
- What Preferred Currency means to the business is not recorded in the Knowledge Base.
