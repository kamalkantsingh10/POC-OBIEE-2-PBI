# What would be affected if the database table DIM_GEN_PERIODS is changed?

Status: confirmed: second derivation agrees, 13 watch-outs handled, 61 citations checked.

Knowledge Base: samples/bi-analytics-2013/knowledge. Estate: bi-analytics-2013. Written: 2026-12-11.

## Answer

Changing DIM_GEN_PERIODS reaches the repository through one alias, Periods, which stands for it. Periods has the same 8 physical columns, and each is mapped to one logical column of the logical table Periods (8 mappings); those 8 logical columns are the 8 presentation columns of the presentation table Periods in the subject area Anton_Tserakhau. The Operations logical table is joined to Periods through a physical foreign key (Operations.PERIOD_ID to Periods.PERIOD_ID) and one inner business-model join, so a change that loses Periods rows could also drop Operations rows that have no partner. The Knowledge Base finds no formula, filter, variable, security rule or aggregation rule that reads these columns, and no report or dashboard: the Web Catalog was not extracted (report_lineage has 0 rows; the manifest says only the repository half was supplied), so which reports use the subject area is not known. What the figures mean to the business, and any use of the database table outside OBIEE, cannot be seen here.

## How it was researched

Plan (each link as table.column -> table, then the side branches):

1. physical_tables.source_table_id -> physical_tables: the alias Periods (1 row) stands for DIM_GEN_PERIODS (count of tables with source_table_id = DIM_GEN_PERIODS: 1; count of aliases of Periods: 0). Watch-out W05 applied.
2. physical_columns.table_id -> physical_tables: 8 columns of DIM_GEN_PERIODS, 8 columns of Periods.
3. physical_columns.source_column_id -> physical_columns: the 8 Periods columns each stand for one DIM_GEN_PERIODS column (8 rows).
4. physical_keys.table_id -> physical_tables: one key on each table (DIM_GEN_PERIODS_PK, Periods_Key).
5. physical_joins (foreign key Operations_Foreign Key#3, table2_id -> Periods): 1 row, referencing Periods.PERIOD_ID.
6. lts_column_map.physical_column_id (and physical_expr_refs list) -> physical_columns: 0 mappings from DIM_GEN_PERIODS, 8 mappings from Periods (single link and list agree).
7. lts_column_map.logical_column_id -> logical_columns (8 distinct), logical_columns.table_id -> logical_tables (Periods).
8. logical_columns (derived_expr_refs, mapping_expr_refs), logical_table_sources (where, fragment, group-by refs), aggregation_rules, variables, security_rls -> the 8 logical columns: 0 rows each. logical_keys.columns -> 1 row and logical_level_keys.columns -> 4 rows (counts below).
9. logical_keys.logical_table_id and logical_level_keys.level_id -> logical_levels -> logical_dimensions -> presentation_hierarchies -> presentation_tables: one dimension, one hierarchy, presentation table Periods.
10. lineage.physical_table_id -> presentation_columns -> presentation_tables -> presentation_subject_areas: 8 lineage rows on Periods, 0 on DIM_GEN_PERIODS.
11. bmm_joins.table1_id / table2_id -> logical_tables: one inner join between Operations and Periods.
12. Side branches: lts_tables and lts_joins (table sources that list Periods); text search of formula and rule columns for the name; errors and unparsed; the catalog (report_lineage, analyses, dashboards, dashboard_contents, analysis_criteria).

Side joins not declared by the schema: none. Every join above follows a declared link.

Counts at each stage (first derivation, from the table):

| Stage | Count |
|---|---|
| Physical tables standing for DIM_GEN_PERIODS (itself and its alias) | 2 (itself 1, alias 1) |
| Physical columns of DIM_GEN_PERIODS (directly mapped) | 0 of 8 |
| Physical columns of the alias Periods mapped by lts_column_map | 8 of 8 |
| Logical columns mapped (distinct) | 8 |
| Logical tables | 1 (Periods) |
| Presentation columns (via logical column) | 8 |
| Presentation tables | 1 (Periods) |
| Subject areas | 1 (Anton_Tserakhau) |

Second derivation: see "Confirm" lines under "How far this can be trusted" and the comparison table below.

Helpers: none were started. The chain was short and each step needed the result of the one before.

## What was found

### The table and its alias

- The table DIM_GEN_PERIODS is one physical table: [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS] (container Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW, table_type none, not an alias).
- The alias: [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods], named Periods, has source_table_id pointing at DIM_GEN_PERIODS. It is the only alias of DIM_GEN_PERIODS (physical_tables, 1 row). Periods has no alias of its own (0 rows).
- Neither table has a physical_table_definitions row (0 rows for each), so the Knowledge Base does not record the database object name of the alias.

### Columns and keys

| Column | DIM_GEN_PERIODS column | Periods column (alias) |
|---|---|---|
| END_DT | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS.END_DT] | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.END_DT] |
| PERIOD_CODE | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS.PERIOD_CODE] | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.PERIOD_CODE] |
| PERIOD_DESC | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS.PERIOD_DESC] | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.PERIOD_DESC] |
| PERIOD_ID | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS.PERIOD_ID] | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.PERIOD_ID] |
| PERIOD_TYPE_DESC | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS.PERIOD_TYPE_DESC] | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.PERIOD_TYPE_DESC] |
| PERIOD_TYPE_ID | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS.PERIOD_TYPE_ID] | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.PERIOD_TYPE_ID] |
| PERIOD_TYPE_NAME | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS.PERIOD_TYPE_NAME] | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.PERIOD_TYPE_NAME] |
| START_DT | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS.START_DT] | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.START_DT] |

The 8 Periods columns each name their DIM_GEN_PERIODS column in source_column_id (8 rows). DIM_GEN_PERIODS has 8 columns and Periods has 8 columns.

- Physical key of DIM_GEN_PERIODS: [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS.key.DIM_GEN_PERIODS_PK], on PERIOD_ID (1 key).
- Physical key of Periods: [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.key.Periods_Key], on Periods.PERIOD_ID (1 key).
- Foreign key: [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Operations.Operations_Foreign Key#3] (kind foreign_key): Operations.PERIOD_ID refers to Periods.PERIOD_ID. It is the only physical join that names Periods or DIM_GEN_PERIODS (physical_joins, 1 row; 0 rows name DIM_GEN_PERIODS as table1 or table2 or in a list).

### Mappings, logical columns and presentation

Eight table-source mappings read the Periods columns, all from the Periods table source. None reads a DIM_GEN_PERIODS column directly.

| Mapping | Periods column | Logical column (logical table Periods) |
|---|---|---|
| [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.src.Periods#map0] | END_DT | [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.End date] |
| [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.src.Periods#map1] | PERIOD_CODE | [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.Period code] |
| [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.src.Periods#map2] | PERIOD_DESC | [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.Period description] |
| [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.src.Periods#map3] | PERIOD_ID | [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.Period identifier] |
| [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.src.Periods#map4] | PERIOD_TYPE_DESC | [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.Period type description] |
| [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.src.Periods#map5] | PERIOD_TYPE_ID | [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.Period type identifier] |
| [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.src.Periods#map6] | PERIOD_TYPE_NAME | [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.Period type name] |
| [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.src.Periods#map7] | START_DT | [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.Start date] |

- The logical table Periods: [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods].
- Table sources that list the physical table Periods (lts_tables, 2 rows): the Periods source, [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.src.Periods#table0], and the Operations source, [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Operations.src.Operations#table0]. The Operations source lists Periods, but none of the 8 mappings comes from it: all 8 come from the Periods source. So the Operations source is joined to Periods without mapping a Periods column (watch-out W13). No lts_tables row names DIM_GEN_PERIODS (0 rows).
- Lineage: 8 rows name Periods as the physical table, one per presentation column, for example [kb:bi-analytics-2013::pres::Anton_Tserakhau.Periods.End date#bi-analytics-2013::bmm::Anton_Tserakhau.Periods.src.Periods]. 0 rows name DIM_GEN_PERIODS.
- Presentation: the 8 presentation columns of the presentation table Periods are [kb:bi-analytics-2013::pres::Anton_Tserakhau.Periods.End date], [kb:bi-analytics-2013::pres::Anton_Tserakhau.Periods.Period code], [kb:bi-analytics-2013::pres::Anton_Tserakhau.Periods.Period description], [kb:bi-analytics-2013::pres::Anton_Tserakhau.Periods.Period identifier], [kb:bi-analytics-2013::pres::Anton_Tserakhau.Periods.Period type description], [kb:bi-analytics-2013::pres::Anton_Tserakhau.Periods.Period type identifier], [kb:bi-analytics-2013::pres::Anton_Tserakhau.Periods.Period type name] and [kb:bi-analytics-2013::pres::Anton_Tserakhau.Periods.Start date].
- The presentation table: [kb:bi-analytics-2013::pres::Anton_Tserakhau.Periods], in the one subject area [kb:bi-analytics-2013::pres::Anton_Tserakhau] (18 subject areas in the Knowledge Base; this is the only one that holds a column of the path).

### Logical keys, dimension and hierarchy

- Logical key Periods_Key ([kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.key.Periods_Key]) is primary and is declared on the logical column Period identifier. It is the only logical key that uses one of the 8 columns (logical_keys, 1 row).
- Four level keys (logical_level_keys) use the 8 columns, all in the dimension Periods: Type/Period:
  - [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods: Type/Period.Period Type.key.Period type identifier] (primary, level Period Type);
  - [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods: Type/Period.Period Type.key.Period type name] (drill-down, level Period Type);
  - [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods: Type/Period.Period.key.Period description] (drill-down, level Period);
  - [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods: Type/Period.Period.key.Periods Detail_Key] (primary, level Period).
- The presentation hierarchy of that dimension is [kb:bi-analytics-2013::pres::Anton_Tserakhau.Periods.Periods: Type Period - Period], on the presentation table Periods.

### Joins that use the table

- Logical join: [kb:bi-analytics-2013::bmm::joins.Relationship_2004:4069531380650893], an Inner join between Operations (multiplicity n..n) and Periods (multiplicity 0..1). It is the only logical join that names Periods (bmm_joins: 4 rows name Operations or Periods; 0 rows have an empty table link).
- Table-source joins: [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Operations.src.Operations#table0.join0] (RightOuter, ONE TO MANY, Periods and Operations) and [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Operations.src.Operations#table1.join0] (LeftOuter, MANY TO ONE, Operations and Periods). Both use the foreign key [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Operations.Operations_Foreign Key#3].
- schema_tables describes bmm_joins as: "An inner join drops rows that have no partner, so it can change a number without changing any formula." That is the reason the Inner join above matters.

### What does not use the columns (found, not read)

- Calculated columns: 0 logical columns have a formula that reads the 8 columns (logical_columns__derived_expr_refs, 0 rows; mapping_expr_refs, 0 rows).
- Logical table sources: 0 where, fragment or group-by references to the 8 columns (3 list tables, 0 rows each).
- Aggregation rules, variables and security rules: 0 references to the 8 logical columns (aggregation_rules__expr_refs, variables__expr_refs, security_rls__expr_refs, each 0 rows) and 0 references to the physical columns of Periods or DIM_GEN_PERIODS (variables, security_rls and physical_joins expression lists, 0 rows each).
- Text search of 26 formula, filter and rule text columns for `GEN_PERIOD` found 0 matches in each, and of 13 text columns for `Periods` found 0 matches in each (both searches are LIKE searches; the text of a formula is not parsed).
- Catalog: report_lineage 0 rows, analyses 0 rows, analysis_criteria 0 rows, dashboards 0 rows, dashboard_contents 0 rows, dashboard_pages 0 rows. The manifest (table manifest) gives halves_present for the estate as rpd only and pairing as "not paired: only the rpd half was supplied". So the Knowledge Base cannot say which reports or dashboards use these columns.

## How far this can be trusted

Empty links (counts, all empty, as read):

- lts_column_map: 0 of 940 with an empty physical_column_id; 0 of 940 with an empty physical_expr_refs cell.
- lts_tables: 0 of 93 with an empty physical_table_id.
- lineage: 0 of 1501 with an empty physical_table_id.
- bmm_joins: 0 of 75 with an empty table1_id or table2_id.
- physical_columns: 856 of 957 have an empty source_column_id. That is expected: only aliased columns have one.

Errors and unparsed:

- errors: 0 rows. Nothing went wrong during extraction, as far as the table records.
- unparsed: 211 rows (table unparsed), by kind: unmodelled_type 102 (QueryPrivilege 72, Project 30), unread_attribute 82, unread_element 21, unread_text 4, redacted_value 2. The 2 redacted_value rows are variables whose values the extractor withheld as credentials; they are not shown here.
- Unparsed rows name attributes, not objects. On the path of this question the unread attributes are PhysicalTable attributes (rowCount, 10 occurrences; lastUpdated, 10; pollFreq, 8; isCacheable, 6), LogicalTableSource attributes (Expr, FragmentContent, GroupBy, WhereClause and others), LogicalTable and PresentationTable attributes. The Knowledge Base cannot say whether any of these belong to DIM_GEN_PERIODS or to Periods. Of the unread PhysicalTable attributes, rowCount and lastUpdated and pollFreq are the ones that could matter for a change to the table (refresh and cache settings), and they are not in the Knowledge Base.

Watch-outs (applied in the watch-out pass below):

- W01: handled. The empty-link counts above.
- W02: handled. errors and unparsed were read; see counts above.
- W03: handled. List columns were followed through their list tables (for example lts_column_map__physical_expr_refs, logical_keys__columns, logical_level_keys__columns, physical_keys__columns, physical_joins__referenced_columns).
- W04: handled. report_lineage has 0 rows, so no catalog link resolved; the answer says nothing about reports or dashboards.
- W05: handled. The alias Periods was found through source_table_id; Periods has no alias of its own.
- W06: handled. lineage was read, and the path was also taken from lts_column_map.physical_expr_refs (8 entries) and from logical_columns.derived_expr_refs (0 rows).
- W07: handled. The single link and the list both give 8 mappings for Periods.
- W08: handled. Calculated columns reading the 8 logical columns: 0.
- W09: does not apply. report_lineage has 0 rows, so there are no report columns in this Knowledge Base.
- W10: does not apply. dashboard_contents has 0 rows.
- W11: does not apply. analysis_criteria has 0 rows.
- W12: handled. Variables were searched by text (`GEN_PERIOD` and `Periods`, 0 matches) and by their _refs lists (0 rows for the 8 logical columns and for the physical columns of both tables).
- W13: handled. The Operations table source lists Periods and maps none of its columns; it is still joined (lts_joins rows above).

Second derivation (by another route: from all 940 mappings, backwards to the table):

| Stage | First derivation (from the table) | Second derivation (from all 940 mappings) |
|---|---|---|
| Mappings reaching DIM_GEN_PERIODS (directly or through its alias) | 8 | 8 |
| Physical columns read | 8 | 8 |
| Logical columns mapped (distinct) | 8 | 8 |
| Presentation columns (linked to those logical columns) | 8 | 8 |
| Presentation tables | 1 (Periods) | 1 (Periods) |
| Subject areas | 1 (Anton_Tserakhau) | 1 (Anton_Tserakhau) |

The two lists of 8 mappings are the same (#map0 to #map7). The second derivation did not repeat the join, key or hierarchy checks; those were done once, by a single query each, and are not independently checked.

The two derivations agree.

Not known from this Knowledge Base:

- What Periods and DIM_GEN_PERIODS hold, and what the figures mean to the business.
- Whether anything outside OBIEE (ETL jobs, database views, other tools) reads DIM_GEN_PERIODS.
- Which reports and dashboards use the subject area Anton_Tserakhau. The Web Catalog was not extracted (manifest: rpd only).
- The database object name behind the alias Periods (no physical_table_definitions row for either table).
- Any refresh, cache or row-count setting of the table (unparsed, see above).

## Queries

All queries were run from the project folder, with `--knowledge samples/bi-analytics-2013/knowledge` on every call. Those that returned nothing, failed, or were wrong are included, and marked.

```
python3 tools/kb.py sql "SELECT k.[table], k.rows, t.description FROM kb_tables k JOIN schema_tables t ON t.[table] = k.[table] WHERE k.kind = 'table' ORDER BY t.layer, k.[table]" --limit 100 --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = '*'" --limit 50 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'physical_tables' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'physical_tables'" --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT * FROM manifest" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) FROM physical_tables WHERE name = 'DIM_GEN_PERIODS'" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) FROM physical_tables WHERE lower(name) = 'dim_gen_periods'" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT row_id, name, container, table_type, source_table_id FROM physical_tables WHERE name LIKE '%gen_period%'" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT [table], [column], holds_list FROM schema WHERE references_table = 'physical_tables'" --limit 50 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT [table], [column] FROM schema WHERE holds_list = 'true' AND references_table = ''" --limit 50 --full --knowledge samples/bi-analytics-2013/knowledge
```

Wrong query (the citation's brackets were typed into the WHERE value; 0 rows, so it was run again as the next query):

```
python3 tools/kb.py sql "SELECT row_id, name FROM physical_tables WHERE source_table_id = '[kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS]'" --limit 20 --knowledge samples/bi-analytics-2013/knowledge
```

Corrected, the same link found the alias:

```
python3 tools/kb.py sql "SELECT row_id, name, source_table_id FROM physical_tables WHERE source_table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS'" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
```

Schema and watch-outs of the physical tables used (each run as schema query 3 and watch-out query 4 for the table):

```
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'physical_columns' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'physical_columns'" --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'physical_joins' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'physical_joins'" --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'physical_keys' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'physical_keys'" --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'physical_table_definitions' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'physical_table_definitions'" --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'lts_tables' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'lts_tables'" --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'lts_joins' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'lts_joins'" --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'lts_column_map' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'lts_column_map'" --full --knowledge samples/bi-analytics-2013/knowledge
```

Columns, joins, keys and definitions of DIM_GEN_PERIODS:

```
python3 tools/kb.py sql "SELECT count(*) AS columns_of_table FROM physical_columns WHERE table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS'" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT row_id, name, data_type, position FROM physical_columns WHERE table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS' ORDER BY CAST(position AS INTEGER)" --limit 200 --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT row_id, kind, name, table1_id, table2_id, cardinality FROM physical_joins WHERE table1_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS' OR table2_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS'" --limit 50 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT row_id, name, columns FROM physical_keys WHERE table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS'" --limit 50 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT row_id, database, text FROM physical_table_definitions WHERE table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS'" --limit 50 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT row_id, name, table_type, source_table_id FROM physical_tables WHERE row_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS'" --knowledge samples/bi-analytics-2013/knowledge
```

Table sources, joins and lineage of DIM_GEN_PERIODS (all 0 rows, except where noted):

```
python3 tools/kb.py sql "SELECT count(*) AS lts_tables_using_table, count(DISTINCT source_id) AS sources FROM lts_tables WHERE physical_table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS'" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT t.row_id, t.source_id, t.position, s.name AS logical_table_source_name FROM lts_tables t LEFT JOIN logical_table_sources s ON s.row_id = t.source_id WHERE t.physical_table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS'" --limit 50 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS joins_naming_table, sum(table1_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS') AS as_table1, sum(table2_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS') AS as_table2 FROM lts_joins WHERE table1_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS' OR table2_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS'" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT row_id, source_id, join_type, cardinality, table1_id, table2_id, physical_join_id FROM lts_joins WHERE table1_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS' OR table2_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS'" --limit 50 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS lineage_rows_using_table FROM lineage WHERE physical_table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS'" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS closure_uses FROM logical_table_sources WHERE closure_table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS'" --knowledge samples/bi-analytics-2013/knowledge
```

Column mappings that read the columns of DIM_GEN_PERIODS (0 found):

```
python3 tools/kb.py sql "SELECT count(*) AS mappings_by_single_link FROM lts_column_map WHERE physical_column_id IN (SELECT row_id FROM physical_columns WHERE table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS')" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(DISTINCT l.row_id) AS mappings_by_list, count(*) AS entries FROM lts_column_map__physical_expr_refs l JOIN physical_columns c ON c.row_id = l.value WHERE c.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS'" --knowledge samples/bi-analytics-2013/knowledge
```

The same list query was run a second time by mistake, with the same result (0):

```
python3 tools/kb.py sql "SELECT count(DISTINCT l.row_id) AS mappings_by_list, count(*) AS entries FROM lts_column_map__physical_expr_refs l JOIN physical_columns c ON c.row_id = l.value WHERE c.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS'" --knowledge samples/bi-analytics-2013/knowledge
```

Returned 0 rows, as expected: no mapping reads a column of DIM_GEN_PERIODS (the mapping query for Periods, below, is the one that found them):

```
python3 tools/kb.py sql "SELECT l.row_id AS mapping, l.position, c.name AS physical_column, m.source_id, m.logical_column_id, m.logical_expr_text_desc FROM lts_column_map__physical_expr_refs l JOIN physical_columns c ON c.row_id = l.value JOIN lts_column_map m ON m.row_id = l.row_id WHERE c.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS' ORDER BY l.row_id" --limit 200 --full --knowledge samples/bi-analytics-2013/knowledge
```

Empty links and a text search for the name:

```
python3 tools/kb.py sql "SELECT count(*) AS all_rows, sum(physical_column_id = '') AS single_link_empty, sum(physical_expr_refs = '') AS list_cell_empty FROM lts_column_map" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS all_rows, sum(physical_table_id = '') AS table_link_empty FROM lts_tables" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT row_id, physical_expr_text_desc, logical_column_id FROM lts_column_map WHERE physical_expr_text_desc LIKE '%GEN_PERIODS%' OR physical_expr_text LIKE '%GEN_PERIODS%'" --limit 50 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS n FROM lineage WHERE physical_table_id = ''" --knowledge samples/bi-analytics-2013/knowledge
```

Text columns that could name a table, then a search of them for the name:

```
python3 tools/kb.py sql "SELECT [table], [column] FROM schema WHERE ([column] LIKE '%text%' OR [column] LIKE '%formula%' OR [column] LIKE '%expr%' OR [column] LIKE '%where%' OR [column] LIKE '%fragment%' OR [column] LIKE '%group%' OR [column] LIKE '%filter%' OR [column] LIKE '%definition%') AND [column] NOT LIKE '%_refs' AND [column] NOT LIKE '%_refs_%' ORDER BY [table], [column]" --limit 200 --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT 'aggregation_rules.expr_text' AS source, count(*) AS n FROM aggregation_rules WHERE expr_text LIKE '%GEN_PERIOD%' UNION ALL SELECT 'analysis_columns.formula', count(*) FROM analysis_columns WHERE formula LIKE '%GEN_PERIOD%' UNION ALL SELECT 'analysis_filters.expr_text', count(*) FROM analysis_filters WHERE expr_text LIKE '%GEN_PERIOD%' UNION ALL SELECT 'analysis_prompts.column_formula', count(*) FROM analysis_prompts WHERE column_formula LIKE '%GEN_PERIOD%' UNION ALL SELECT 'logical_columns.derived_expr_text', count(*) FROM logical_columns WHERE derived_expr_text LIKE '%GEN_PERIOD%' UNION ALL SELECT 'logical_columns.derived_expr_text_desc', count(*) FROM logical_columns WHERE derived_expr_text_desc LIKE '%GEN_PERIOD%' UNION ALL SELECT 'logical_columns.mapping_expr_text', count(*) FROM logical_columns WHERE mapping_expr_text LIKE '%GEN_PERIOD%' UNION ALL SELECT 'logical_columns.mapping_expr_text_desc', count(*) FROM logical_columns WHERE mapping_expr_text_desc LIKE '%GEN_PERIOD%' UNION ALL SELECT 'logical_table_sources.fragment_text', count(*) FROM logical_table_sources WHERE fragment_text LIKE '%GEN_PERIOD%' UNION ALL SELECT 'logical_table_sources.fragment_text_desc', count(*) FROM logical_table_sources WHERE fragment_text_desc LIKE '%GEN_PERIOD%' UNION ALL SELECT 'logical_table_sources.group_by_text', count(*) FROM logical_table_sources WHERE group_by_text LIKE '%GEN_PERIOD%' UNION ALL SELECT 'logical_table_sources.group_by_text_desc', count(*) FROM logical_table_sources WHERE group_by_text_desc LIKE '%GEN_PERIOD%' UNION ALL SELECT 'logical_table_sources.where_text', count(*) FROM logical_table_sources WHERE where_text LIKE '%GEN_PERIOD%' UNION ALL SELECT 'logical_table_sources.where_text_desc', count(*) FROM logical_table_sources WHERE where_text_desc LIKE '%GEN_PERIOD%' UNION ALL SELECT 'lts_column_map.logical_expr_text', count(*) FROM lts_column_map WHERE logical_expr_text LIKE '%GEN_PERIOD%' UNION ALL SELECT 'lts_column_map.logical_expr_text_desc', count(*) FROM lts_column_map WHERE logical_expr_text_desc LIKE '%GEN_PERIOD%' UNION ALL SELECT 'lts_column_map.physical_expr_text_desc', count(*) FROM lts_column_map WHERE physical_expr_text_desc LIKE '%GEN_PERIOD%' UNION ALL SELECT 'physical_joins.expr_text', count(*) FROM physical_joins WHERE expr_text LIKE '%GEN_PERIOD%' UNION ALL SELECT 'physical_joins.expr_text_desc', count(*) FROM physical_joins WHERE expr_text_desc LIKE '%GEN_PERIOD%' UNION ALL SELECT 'physical_table_definitions.text', count(*) FROM physical_table_definitions WHERE text LIKE '%GEN_PERIOD%' UNION ALL SELECT 'report_lineage.reference_text', count(*) FROM report_lineage WHERE reference_text LIKE '%GEN_PERIOD%' UNION ALL SELECT 'saved_filters.expr_text', count(*) FROM saved_filters WHERE expr_text LIKE '%GEN_PERIOD%' UNION ALL SELECT 'security_rls.expr_text', count(*) FROM security_rls WHERE expr_text LIKE '%GEN_PERIOD%' UNION ALL SELECT 'security_rls.expr_text_desc', count(*) FROM security_rls WHERE expr_text_desc LIKE '%GEN_PERIOD%' UNION ALL SELECT 'variables.expr_text', count(*) FROM variables WHERE expr_text LIKE '%GEN_PERIOD%' UNION ALL SELECT 'variables.expr_text_desc', count(*) FROM variables WHERE expr_text_desc LIKE '%GEN_PERIOD%'" --limit 100 --knowledge samples/bi-analytics-2013/knowledge
```

Errors and unparsed (both read; errors 0 rows, unparsed 211 rows):

```
python3 tools/kb.py sql "SELECT count(*) AS n FROM errors" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS n FROM unparsed" --knowledge samples/bi-analytics-2013/knowledge
```

Also run, and not counted: two commands whose output was sent to /dev/null and which check nothing useful (a schema query and an unparsed count, both with `AND 1=0` or `WHERE 0`). They are not repeated here.

Alias columns and the alias table:

```
python3 tools/kb.py sql "SELECT count(*) AS n FROM physical_columns WHERE source_column_id = ''" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT c.row_id, c.name, c.table_id, s.row_id AS aliased_column, s.table_id AS aliased_table_id FROM physical_columns c JOIN physical_columns s ON s.row_id = c.source_column_id WHERE s.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS'" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT row_id, name, container, table_type, source_table_id, description FROM physical_tables WHERE row_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods' OR name = 'Periods' OR lower(name) = 'periods'" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS columns_of_periods FROM physical_columns WHERE table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods'" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS periods_aliases FROM physical_tables WHERE source_table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods'" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS n, sum(source_table_id = '') AS empty_source FROM physical_tables WHERE table_type = 'none' AND 1=1" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS lts_tables_using_periods FROM lts_tables WHERE physical_table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods'" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT row_id, name, source_table_id FROM physical_tables WHERE source_table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS'" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
```

Table sources, joins, lineage and mappings of the alias Periods:

```
python3 tools/kb.py sql "SELECT t.row_id, t.source_id, t.position, t.physical_table_id, s.name AS logical_table_source_name, s.logical_table_id FROM lts_tables t LEFT JOIN logical_table_sources s ON s.row_id = t.source_id WHERE t.physical_table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods'" --limit 50 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS joins_naming_periods, sum(table1_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods') AS as_table1, sum(table2_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods') AS as_table2 FROM lts_joins WHERE table1_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods' OR table2_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods'" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS lineage_rows FROM lineage WHERE physical_table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods'" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS closure_uses FROM logical_table_sources WHERE closure_table_id IN ('bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS','bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods')" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(DISTINCT l.row_id) AS mappings_by_list, count(*) AS entries FROM lts_column_map__physical_expr_refs l JOIN physical_columns c ON c.row_id = l.value WHERE c.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods'" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS mappings_by_single_link FROM lts_column_map WHERE physical_column_id IN (SELECT row_id FROM physical_columns WHERE table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods')" --knowledge samples/bi-analytics-2013/knowledge
```

Empty links for the mappings and table sources (all 0), then the list of the eight mappings:

```
python3 tools/kb.py sql "SELECT count(*) AS all_rows, sum(physical_column_id = '') AS single_link_empty, sum(physical_expr_refs = '') AS list_cell_empty FROM lts_column_map" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS all_rows, sum(physical_table_id = '') AS table_link_empty FROM lts_tables" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT m.row_id AS mapping, pc.name AS physical_column, lc.name AS logical_column, lt.name AS logical_table, s.name AS table_source, s.is_active, m.logical_column_id, m.physical_column_id FROM lts_column_map m JOIN physical_columns pc ON pc.row_id = m.physical_column_id JOIN logical_columns lc ON lc.row_id = m.logical_column_id JOIN logical_tables lt ON lt.row_id = lc.table_id JOIN logical_table_sources s ON s.row_id = m.source_id WHERE pc.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods' ORDER BY pc.name, lt.name" --limit 50 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS mapped_logical_columns, count(DISTINCT m.logical_column_id) AS distinct_logical_columns FROM lts_column_map m JOIN physical_columns pc ON pc.row_id = m.physical_column_id WHERE pc.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods'" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS derived_columns_reading_them FROM logical_columns__derived_expr_refs l WHERE l.value IN (SELECT m.logical_column_id FROM lts_column_map m JOIN physical_columns pc ON pc.row_id = m.physical_column_id WHERE pc.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods')" --knowledge samples/bi-analytics-2013/knowledge
```

Joins and lineage of the alias Periods:

```
python3 tools/kb.py sql "SELECT j.row_id, s.name AS table_source, lt.name AS logical_table, j.source_table_id, j.join_type, j.cardinality, j.table1_id, j.table2_id, j.physical_join_id FROM lts_joins j JOIN logical_table_sources s ON s.row_id = j.source_id JOIN logical_tables lt ON lt.row_id = s.logical_table_id WHERE j.table1_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods' OR j.table2_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods'" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT t.row_id, s.name, lt.name AS logical_table FROM lts_tables t JOIN logical_table_sources s ON s.row_id = t.source_id JOIN logical_tables lt ON lt.row_id = s.logical_table_id WHERE t.source_id = 'bi-analytics-2013::bmm::Anton_Tserakhau.Operations.src.Operations'" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT l.row_id AS lineage_row, pc.name AS presentation_column, lc.name AS logical_column, l.source_id, l.physical_column_id FROM lineage l JOIN presentation_columns pc ON pc.row_id = l.presentation_column_id JOIN logical_columns lc ON lc.row_id = l.logical_column_id WHERE l.physical_table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods' ORDER BY pc.name" --limit 50 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS presentation_columns_from_lineage_columns FROM presentation_columns WHERE logical_column_id IN (SELECT logical_column_id FROM lineage WHERE physical_table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods')" --knowledge samples/bi-analytics-2013/knowledge
```

Schema and watch-outs of the logical, presentation and join tables used (each as schema query 3 and watch-out query 4):

```
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'logical_columns' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'logical_columns'" --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'logical_tables' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'logical_tables'" --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'logical_table_sources' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'logical_table_sources'" --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'lineage' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'lineage'" --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'presentation_columns' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'presentation_tables' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'presentation_subject_areas' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'bmm_joins' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
```

Watch-outs of the presentation and join tables were fetched with the same pattern (each returned 0 rows, except where noted above). Then:

```
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'logical_keys' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'logical_level_keys' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'logical_levels' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'logical_dimensions' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'presentation_hierarchies' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/bi-analytics-2013/knowledge
```

Physical joins, keys and presentation columns that use the alias:

```
python3 tools/kb.py sql "SELECT row_id, kind, name, table1_id, table2_id, cardinality, columns, referenced_columns FROM physical_joins WHERE table1_id IN ('bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods','bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS') OR table2_id IN ('bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods','bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS') OR row_id LIKE '%Operations_Foreign Key#3%'" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS periods_fk_refs FROM physical_joins__referenced_columns l JOIN physical_columns c ON c.row_id = l.value WHERE c.table_id IN ('bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods','bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS')" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT row_id, name, columns FROM physical_keys WHERE table_id IN ('bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods','bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS')" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT pc.row_id, pc.name, pt.name AS presentation_table, sa.name AS subject_area FROM presentation_columns pc JOIN presentation_tables pt ON pt.row_id = pc.table_id JOIN presentation_subject_areas sa ON sa.row_id = pt.subject_area_id WHERE pc.logical_column_id IN (SELECT l.logical_column_id FROM lineage l WHERE l.physical_table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods') ORDER BY pt.name, pc.name" --limit 50 --full --knowledge samples/bi-analytics-2013/knowledge
```

Physical join and key lists that name the columns of DIM_GEN_PERIODS (0 rows each, except the key, which has 1 entry):

```
python3 tools/kb.py sql "SELECT 'physical_joins.columns' AS list, count(DISTINCT l.row_id) AS rows_found, count(*) AS entries FROM physical_joins__columns l JOIN physical_columns c ON c.row_id = l.value WHERE c.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS' UNION ALL SELECT 'physical_joins.referenced_columns', count(DISTINCT l.row_id), count(*) FROM physical_joins__referenced_columns l JOIN physical_columns c ON c.row_id = l.value WHERE c.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS' UNION ALL SELECT 'physical_keys.columns', count(DISTINCT l.row_id), count(*) FROM physical_keys__columns l JOIN physical_columns c ON c.row_id = l.value WHERE c.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS' UNION ALL SELECT 'physical_columns.source_column_id (aliases of its columns)', count(*), 0 FROM physical_columns WHERE source_column_id IN (SELECT row_id FROM physical_columns WHERE table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS')" --limit 20 --knowledge samples/bi-analytics-2013/knowledge
```

Failed (the unparsed table has no column object_name; the tool answered with the columns it has):

```
python3 tools/kb.py sql "SELECT count(*) AS unparsed_mentioning_table FROM unparsed WHERE 1=1 AND (object_name LIKE '%GEN_PERIOD%' OR content LIKE '%GEN_PERIOD%')" --knowledge samples/bi-analytics-2013/knowledge
```

Sample of unparsed (one row; its detail is withheld here):

```
python3 tools/kb.py sql "SELECT * FROM unparsed LIMIT 1" --knowledge samples/bi-analytics-2013/knowledge
```

Counts of the list-valued and single-link references to the 8 logical columns of Periods, as one union (run after a first attempt in the form given under "Failed", below):

```
python3 tools/kb.py sql "SELECT 'logical_keys.columns (list)' AS place, count(DISTINCT row_id) AS n FROM logical_keys__columns WHERE value IN (SELECT m.logical_column_id FROM lts_column_map m JOIN physical_columns pc ON pc.row_id = m.physical_column_id WHERE pc.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods') UNION ALL SELECT 'logical_level_keys.columns (list)', count(DISTINCT row_id) FROM logical_level_keys__columns WHERE value IN (SELECT m.logical_column_id FROM lts_column_map m JOIN physical_columns pc ON pc.row_id = m.physical_column_id WHERE pc.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods') UNION ALL SELECT 'logical_columns.derived_expr_refs (list)', count(DISTINCT row_id) FROM logical_columns__derived_expr_refs WHERE value IN (SELECT m.logical_column_id FROM lts_column_map m JOIN physical_columns pc ON pc.row_id = m.physical_column_id WHERE pc.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods') UNION ALL SELECT 'logical_columns.mapping_expr_refs (list)', count(DISTINCT row_id) FROM logical_columns__mapping_expr_refs WHERE value IN (SELECT m.logical_column_id FROM lts_column_map m JOIN physical_columns pc ON pc.row_id = m.physical_column_id WHERE pc.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods') UNION ALL SELECT 'logical_table_sources.where_refs (list)', count(DISTINCT row_id) FROM logical_table_sources__where_refs WHERE value IN (SELECT m.logical_column_id FROM lts_column_map m JOIN physical_columns pc ON pc.row_id = m.physical_column_id WHERE pc.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods') UNION ALL SELECT 'logical_table_sources.group_by_refs (list)', count(DISTINCT row_id) FROM logical_table_sources__group_by_refs WHERE value IN (SELECT m.logical_column_id FROM lts_column_map m JOIN physical_columns pc ON pc.row_id = m.physical_column_id WHERE pc.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods') UNION ALL SELECT 'logical_table_sources.fragment_refs (list)', count(DISTINCT row_id) FROM logical_table_sources__fragment_refs WHERE value IN (SELECT m.logical_column_id FROM lts_column_map m JOIN physical_columns pc ON pc.row_id = m.physical_column_id WHERE pc.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods') UNION ALL SELECT 'lts_column_map.logical_expr_refs (list)', count(DISTINCT row_id) FROM lts_column_map__logical_expr_refs WHERE value IN (SELECT m.logical_column_id FROM lts_column_map m JOIN physical_columns pc ON pc.row_id = m.physical_column_id WHERE pc.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods') UNION ALL SELECT 'aggregation_rules.expr_refs (list)', count(DISTINCT row_id) FROM aggregation_rules__expr_refs WHERE value IN (SELECT m.logical_column_id FROM lts_column_map m JOIN physical_columns pc ON pc.row_id = m.physical_column_id WHERE pc.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods') UNION ALL SELECT 'variables.expr_refs (list)', count(DISTINCT row_id) FROM variables__expr_refs WHERE value IN (SELECT m.logical_column_id FROM lts_column_map m JOIN physical_columns pc ON pc.row_id = m.physical_column_id WHERE pc.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods') UNION ALL SELECT 'security_rls.expr_refs (list)', count(DISTINCT row_id) FROM security_rls__expr_refs WHERE value IN (SELECT m.logical_column_id FROM lts_column_map m JOIN physical_columns pc ON pc.row_id = m.physical_column_id WHERE pc.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods') UNION ALL SELECT 'aggregation_rules.logical_column_id (single)', count(*) FROM aggregation_rules WHERE logical_column_id IN (SELECT m.logical_column_id FROM lts_column_map m JOIN physical_columns pc ON pc.row_id = m.physical_column_id WHERE pc.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods') UNION ALL SELECT 'logical_columns.descriptor_id_column_id (single)', count(*) FROM logical_columns WHERE descriptor_id_column_id IN (SELECT m.logical_column_id FROM lts_column_map m JOIN physical_columns pc ON pc.row_id = m.physical_column_id WHERE pc.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods') UNION ALL SELECT 'presentation_subject_areas.implicit_fact_column_id (single)', count(*) FROM presentation_subject_areas WHERE implicit_fact_column_id IN (SELECT m.logical_column_id FROM lts_column_map m JOIN physical_columns pc ON pc.row_id = m.physical_column_id WHERE pc.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods')" --limit 50 --knowledge samples/bi-analytics-2013/knowledge
```

Failed: the first version of this union, written as a common table expression and run with `--file` from the scratchpad, did not return within 120 seconds and was moved to the background. Its output was never read, and it was not used. The same union was then run inline, as above.

```
python3 tools/kb.py sql --file /tmp/claude-1000/s/070271171684/scratchpad/periods_refs.sql --limit 50 --knowledge samples/bi-analytics-2013/knowledge
```

Logical keys and level keys that use the eight columns, with their dimension and hierarchy:

```
python3 tools/kb.py sql "SELECT k.row_id AS logical_key, k.name AS key_name, k.is_primary, k.columns, lt.name AS logical_table FROM logical_keys k JOIN logical_tables lt ON lt.row_id = k.logical_table_id WHERE k.row_id IN (SELECT row_id FROM logical_keys__columns WHERE value IN (SELECT m.logical_column_id FROM lts_column_map m JOIN physical_columns pc ON pc.row_id = m.physical_column_id WHERE pc.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods'))" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT k.row_id AS level_key, k.name AS key_name, k.is_primary, k.is_chronological, k.is_for_drill_down, lv.name AS level, d.name AS dimension, d.is_value_based, d.is_time FROM logical_level_keys k JOIN logical_levels lv ON lv.row_id = k.level_id JOIN logical_dimensions d ON d.row_id = lv.dimension_id WHERE k.row_id IN (SELECT row_id FROM logical_level_keys__columns WHERE value IN (SELECT m.logical_column_id FROM lts_column_map m JOIN physical_columns pc ON pc.row_id = m.physical_column_id WHERE pc.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods'))" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT DISTINCT lv.name AS level, d.name AS dimension, ph.name AS presentation_hierarchy, pt.name AS presentation_table FROM logical_level_keys k JOIN logical_levels lv ON lv.row_id = k.level_id JOIN logical_dimensions d ON d.row_id = lv.dimension_id LEFT JOIN presentation_hierarchies ph ON ph.dimension_id = d.row_id LEFT JOIN presentation_tables pt ON pt.row_id = ph.table_id WHERE k.row_id IN (SELECT row_id FROM logical_level_keys__columns WHERE value IN (SELECT m.logical_column_id FROM lts_column_map m JOIN physical_columns pc ON pc.row_id = m.physical_column_id WHERE pc.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods'))" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
```

Logical joins and the catalog:

```
python3 tools/kb.py sql "SELECT j.row_id, j.join_type, j.multiplicity1, j.multiplicity2, t1.name AS table1, t2.name AS table2 FROM bmm_joins j LEFT JOIN logical_tables t1 ON t1.row_id = j.table1_id LEFT JOIN logical_tables t2 ON t2.row_id = j.table2_id WHERE t1.name = 'Periods' OR t2.name = 'Periods' OR t1.name = 'Operations' OR t2.name = 'Operations'" --limit 20 --full --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS n FROM bmm_joins j WHERE j.table1_id = '' OR j.table2_id = ''" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS report_lineage_rows FROM report_lineage" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS subject_areas FROM presentation_subject_areas" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT name, business_model FROM presentation_subject_areas WHERE row_id IN (SELECT subject_area_id FROM presentation_tables WHERE row_id IN (SELECT table_id FROM presentation_columns WHERE logical_column_id IN (SELECT logical_column_id FROM lineage WHERE physical_table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods')))" --knowledge samples/bi-analytics-2013/knowledge
```

Schema of the list-valued columns, and of the logical join and hierarchy tables (run before use):

```
python3 tools/kb.py sql "SELECT [table], [column], references_table FROM schema WHERE holds_list = 'true' ORDER BY [table], [column]" --limit 100 --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT [table], [column], meaning FROM schema WHERE [table] IN ('bmm_joins','logical_keys','logical_level_keys','logical_levels','logical_dimensions','variables','security_rls','aggregation_rules') AND (references_table LIKE 'logical%' OR references_table = 'physical_columns' OR references_table = 'logical_tables' OR [column] LIKE '%table%' OR [column] LIKE '%column%')" --limit 100 --knowledge samples/bi-analytics-2013/knowledge
```

Second derivation (from the mappings side, all 940 rows):

```
python3 tools/kb.py sql "SELECT count(*) AS all_mappings, sum(m.physical_column_id <> '') AS mappings_with_column, count(DISTINCT CASE WHEN pt.row_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS' OR pt.source_table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS' THEN m.row_id END) AS mappings_reaching_table_or_alias FROM lts_column_map m LEFT JOIN physical_columns pc ON pc.row_id = m.physical_column_id LEFT JOIN physical_tables pt ON pt.row_id = pc.table_id" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT m.row_id AS mapping, pt.name AS physical_table, pc.name AS physical_column, lt.name AS logical_table, lc.name AS logical_column, pres.name AS presentation_column, pres_t.name AS presentation_table, sa.name AS subject_area FROM lts_column_map m JOIN physical_columns pc ON pc.row_id = m.physical_column_id JOIN physical_tables pt ON pt.row_id = pc.table_id JOIN logical_columns lc ON lc.row_id = m.logical_column_id JOIN logical_tables lt ON lt.row_id = lc.table_id LEFT JOIN presentation_columns pres ON pres.logical_column_id = lc.row_id LEFT JOIN presentation_tables pres_t ON pres_t.row_id = pres.table_id LEFT JOIN presentation_subject_areas sa ON sa.row_id = pres_t.subject_area_id WHERE pt.row_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS' OR pt.source_table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS'" --limit 50 --knowledge samples/bi-analytics-2013/knowledge
```

Text search for the alias name, the formula columns and the rules (all 0):

```
python3 tools/kb.py sql "SELECT 'logical_columns.derived_expr_text' AS source, count(*) AS n FROM logical_columns WHERE derived_expr_text LIKE '%Periods%' UNION ALL SELECT 'logical_columns.mapping_expr_text', count(*) FROM logical_columns WHERE mapping_expr_text LIKE '%Periods%' UNION ALL SELECT 'logical_table_sources.where_text', count(*) FROM logical_table_sources WHERE where_text LIKE '%Periods%' UNION ALL SELECT 'logical_table_sources.fragment_text', count(*) FROM logical_table_sources WHERE fragment_text LIKE '%Periods%' UNION ALL SELECT 'logical_table_sources.group_by_text', count(*) FROM logical_table_sources WHERE group_by_text LIKE '%Periods%' UNION ALL SELECT 'lts_column_map.logical_expr_text', count(*) FROM lts_column_map WHERE logical_expr_text LIKE '%Periods%' UNION ALL SELECT 'lts_column_map.physical_expr_text', count(*) FROM lts_column_map WHERE physical_expr_text LIKE '%Periods%' UNION ALL SELECT 'physical_joins.expr_text', count(*) FROM physical_joins WHERE expr_text LIKE '%Periods%' UNION ALL SELECT 'variables.expr_text', count(*) FROM variables WHERE expr_text LIKE '%Periods%' UNION ALL SELECT 'security_rls.expr_text', count(*) FROM security_rls WHERE expr_text LIKE '%Periods%' UNION ALL SELECT 'aggregation_rules.expr_text', count(*) FROM aggregation_rules WHERE expr_text LIKE '%Periods%' UNION ALL SELECT 'physical_table_definitions.text', count(*) FROM physical_table_definitions WHERE text LIKE '%Periods%' UNION ALL SELECT 'errors (all rows)', count(*) FROM errors" --limit 30 --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT count(*) AS periods_definitions FROM physical_table_definitions WHERE table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods'" --knowledge samples/bi-analytics-2013/knowledge
```

Variables, security rules and the physical join lists, and the catalog counts (all 0):

```
python3 tools/kb.py sql "SELECT 'variables.expr_refs -> physical columns of Periods or DIM_GEN_PERIODS' AS place, count(*) AS n FROM variables__expr_refs l JOIN physical_columns c ON c.row_id = l.value WHERE c.table_id IN ('bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods','bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS') UNION ALL SELECT 'security_rls.expr_refs -> same columns', count(*) FROM security_rls__expr_refs l JOIN physical_columns c ON c.row_id = l.value WHERE c.table_id IN ('bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods','bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS') UNION ALL SELECT 'physical_joins.expr_refs -> same columns', count(*) FROM physical_joins__expr_refs l JOIN physical_columns c ON c.row_id = l.value WHERE c.table_id IN ('bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods','bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS') UNION ALL SELECT 'physical_joins.columns -> same columns (Periods FK source is Operations)', count(*) FROM physical_joins__columns l JOIN physical_columns c ON c.row_id = l.value WHERE c.table_id IN ('bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods','bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS') UNION ALL SELECT 'report_lineage rows', count(*) FROM report_lineage UNION ALL SELECT 'dashboard_contents rows', count(*) FROM dashboard_contents UNION ALL SELECT 'analysis_criteria rows', count(*) FROM analysis_criteria" --limit 20 --knowledge samples/bi-analytics-2013/knowledge
```

Catalog and schema-table counts read from the first schema query (0 rows each: analyses, analysis_columns, analysis_criteria, analysis_filters, analysis_prompts, analysis_views, dashboard_contents, dashboard_pages, dashboards, report_lineage, saved_filters, catalog_versions, coverage_summary, errors).

The subject area, the presentation table and the hierarchy were fetched by these commands:

```
python3 tools/kb.py sql "SELECT row_id, name FROM presentation_subject_areas WHERE name = 'Anton_Tserakhau'" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT row_id, name, subject_area_id FROM presentation_tables WHERE name = 'Periods'" --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT row_id, name FROM presentation_hierarchies WHERE name LIKE 'Periods%'" --knowledge samples/bi-analytics-2013/knowledge
```

Unparsed by kind, and the rows for the path's object types (counts only):

```
python3 tools/kb.py sql "SELECT kind, object_type, count(*) AS n FROM unparsed GROUP BY kind, object_type ORDER BY n DESC" --limit 50 --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT kind, count(*) AS n FROM unparsed GROUP BY kind ORDER BY n DESC" --limit 50 --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT kind, object_type, count(*) AS n, sum(detail LIKE '%Periods%' OR detail LIKE '%GEN_PERIOD%' OR detail LIKE '%Operations%') AS mention_periods_or_operations FROM unparsed WHERE object_type IN ('PhysicalTable','LogicalTable','LogicalTableSource','PresentationTable','LogicalComplexJoin','Dimension','PresentationHierarchy') GROUP BY kind, object_type" --limit 50 --knowledge samples/bi-analytics-2013/knowledge
```

```
python3 tools/kb.py sql "SELECT kind, object_type, detail, occurrences FROM unparsed WHERE object_type IN ('PhysicalTable','LogicalTable','LogicalTableSource','LogicalComplexJoin','PresentationTable') ORDER BY object_type, detail" --limit 60 --full --knowledge samples/bi-analytics-2013/knowledge
```

All watch-outs, read before the watch-out pass:

```
python3 tools/kb.py sql "SELECT watch_out_id, applies_to_table, watch_out FROM schema_watch_outs ORDER BY watch_out_id" --limit 50 --full --knowledge samples/bi-analytics-2013/knowledge
```

Watch-out pass: the 13 watch-outs listed under "How far this can be trusted" were checked against the tables the queries touched, list tables included (lts_column_map__physical_expr_refs, lts_column_map__logical_expr_refs, logical_keys__columns, logical_level_keys__columns, logical_columns__derived_expr_refs, logical_columns__mapping_expr_refs, logical_table_sources__where_refs, logical_table_sources__group_by_refs, logical_table_sources__fragment_refs, aggregation_rules__expr_refs, variables__expr_refs, security_rls__expr_refs, physical_joins__columns, physical_joins__referenced_columns, physical_joins__expr_refs, physical_keys__columns).

## Open points

1. Reports and dashboards that use the subject area Anton_Tserakhau or the presentation table Periods: not known. The Web Catalog half was not extracted (manifest: only the rpd half was supplied; report_lineage, analyses and dashboards are empty). Whoever holds the OBIEE estate should export the Web Catalog too and the extract should be re-run.
2. Anything outside OBIEE that reads DIM_GEN_PERIODS (ETL jobs, database views, other tools): not in the Knowledge Base. The database owner would know.
3. The database object behind the alias Periods: the alias is recorded to stand for DIM_GEN_PERIODS (source_table_id), but no table definition is recorded for either table (physical_table_definitions, 0 rows each). Confirm in the repository that Periods is the alias of DIM_GEN_PERIODS and not of another table in the same schema.
4. The meaning of the figures in the Periods table and its logical columns: not recorded in the export. The business owner would know.
5. Unread attributes on the physical table (rowCount, lastUpdated, pollFreq, isCacheable) and the unread expression attributes on table sources: the Knowledge Base cannot show whether they belong to these tables. If a refresh or cache setting matters, check it in the repository.
6. The two derivations agree on the mapping path. The join, key and hierarchy checks were done once. A second check of the Operations-Periods inner join against the repository would settle whether the change to Periods rows changes the Operations counts.
7. The first attempt at the alias lookup was wrong (citation brackets in the value) and was corrected; the corrected query is listed above.

## Before you save it

Checked: every number in Answer is one the tool printed (8 columns, 1 alias, 8 mappings, 8 logical columns, 8 presentation columns, 1 presentation table, 1 subject area, 1 logical join, 1 logical key, 4 level keys, 1 presentation hierarchy, 2 table sources listing Periods, 1 foreign key, 0 reports, 0 dashboards, 211 unparsed rows, 0 errors, 13 watch-outs).
