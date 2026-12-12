# Which presentation columns depend on the database table DIM_GEN_PERIODS?

Status: confirmed: second derivation agrees, 11 watch-outs handled, W04 and W09 could not be handled (see Answer), 56 citations checked.

Knowledge Base: samples/bi-analytics-2013/knowledge. Estate: bi-analytics-2013. Written: 2026-12-11.

## Answer

I read "depend on" as: a presentation column is built, through its logical column, from a column of the table or of an alias of it, directly or through calculated columns; table sources that only join the table are reported as a side branch. Eight presentation columns depend on DIM_GEN_PERIODS, all through its alias Periods: the eight logical columns of the logical table Periods read all eight columns of DIM_GEN_PERIODS through that alias, and no calculated column lies between them. A second table source, Operations, joins the alias with two outer joins and maps none of its columns; its eight presentation columns are reported separately, and the Knowledge Base cannot say whether their values depend on that join. Which reports or dashboards use any of these columns is not known: the Web Catalog was not extracted (analyses, dashboards and report_lineage each have 0 rows, and the manifest says only the repository half was supplied).

## How it was researched

Plan, each link declared in the schema, one per line:

```
physical_tables.source_table_id -> physical_tables (aliases, to any depth; watch-out W05)
physical_columns.table_id -> physical_tables
lts_column_map__physical_expr_refs.value -> physical_columns
lts_column_map__logical_expr_refs.value -> logical_columns
logical_columns__derived_expr_refs.value -> logical_columns (to any depth; watch-out W08)
presentation_columns.logical_column_id -> logical_columns
```

Side branches, from the notes and watch-outs read in step 2:

- lts_tables.physical_table_id -> physical_tables: the table sources that list the table or its alias, whether or not they map a column from it (watch-out W13), with lts_joins for their joins.
- physical_joins: the declared foreign keys on the table or its alias.
- report_lineage, analyses, dashboards: the Web Catalog. All have 0 rows.
- lineage: used only as a cross-check.

Every join above follows a declared link. No join was made on undeclared columns.

Counts. The first derivation was run first, from DIM_GEN_PERIODS towards the presentation columns, and was wrong: it joined only the 8 columns of DIM_GEN_PERIODS itself, found 0 mappings, and did not follow the alias Periods, whose 8 columns each name one of them as source_column_id (watch-out W05). It is corrected here to follow aliases, and its two later stage counts, which had no recorded query, are recounted. The second derivation ran from the other end: it started from every database column and from the logical link of every presentation column, climbed up through the alias links and the mapping references, and kept what reached DIM_GEN_PERIODS. Both were run in this chat; no helper was used.

| Stage | First derivation (corrected) | Second derivation |
|---|---|---|
| Database tables: DIM_GEN_PERIODS and its aliases | 2 | 2 |
| Their columns | 16 | 16 |
| Column mappings reading one of them | 8 | 8 |
| Logical columns mapped from them | 8 | 8 |
| Logical columns calculated from those, to any depth (added by the derived step) | 8 (0 added) | 8 (0 added) |
| Presentation columns | 8 | 8 |

The two derivations agree. The lists agree as well: both give the same 8 presentation columns, with none in one list only. A cross-check through lineage gives the same 8 presentation columns, for the 16 columns (lineage has no row for a formula-only column, watch-out W06).

## What was found

The table and its alias. DIM_GEN_PERIODS is [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS]. Its alias Periods is [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods]; its source_table_id names DIM_GEN_PERIODS. Eight of the estate's physical tables are aliases (count of physical_tables rows with a source_table_id); the alias closure of DIM_GEN_PERIODS is 2 tables, and Periods is not itself an alias of another table. Each of the 8 columns of the alias names one column of DIM_GEN_PERIODS as its source_column_id:

| Column | Row in DIM_GEN_PERIODS | Row in Periods (alias) |
|---|---|---|
| END_DT | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS.END_DT] | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.END_DT] |
| PERIOD_CODE | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS.PERIOD_CODE] | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.PERIOD_CODE] |
| PERIOD_DESC | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS.PERIOD_DESC] | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.PERIOD_DESC] |
| PERIOD_ID | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS.PERIOD_ID] | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.PERIOD_ID] |
| PERIOD_TYPE_DESC | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS.PERIOD_TYPE_DESC] | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.PERIOD_TYPE_DESC] |
| PERIOD_TYPE_ID | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS.PERIOD_TYPE_ID] | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.PERIOD_TYPE_ID] |
| PERIOD_TYPE_NAME | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS.PERIOD_TYPE_NAME] | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.PERIOD_TYPE_NAME] |
| START_DT | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS.START_DT] | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.START_DT] |

No mapping reads a column of DIM_GEN_PERIODS directly: the count of mappings whose physical reference is one of its own columns is 0. All 8 mappings read the Periods columns.

The eight presentation columns that depend on the table. Each is shown by a logical column of the logical table Periods, which is mapped from the alias column in the mapping named (complete list, 8 of 8):

| Name | Presentation column | Logical column | Mapping | Physical column read |
|---|---|---|---|---|
| End date | [kb:bi-analytics-2013::pres::Anton_Tserakhau.Periods.End date] | [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.End date] | [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.src.Periods#map0] | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.END_DT] |
| Period code | [kb:bi-analytics-2013::pres::Anton_Tserakhau.Periods.Period code] | [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.Period code] | [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.src.Periods#map1] | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.PERIOD_CODE] |
| Period description | [kb:bi-analytics-2013::pres::Anton_Tserakhau.Periods.Period description] | [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.Period description] | [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.src.Periods#map2] | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.PERIOD_DESC] |
| Period identifier | [kb:bi-analytics-2013::pres::Anton_Tserakhau.Periods.Period identifier] | [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.Period identifier] | [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.src.Periods#map3] | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.PERIOD_ID] |
| Period type description | [kb:bi-analytics-2013::pres::Anton_Tserakhau.Periods.Period type description] | [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.Period type description] | [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.src.Periods#map4] | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.PERIOD_TYPE_DESC] |
| Period type identifier | [kb:bi-analytics-2013::pres::Anton_Tserakhau.Periods.Period type identifier] | [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.Period type identifier] | [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.src.Periods#map5] | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.PERIOD_TYPE_ID] |
| Period type name | [kb:bi-analytics-2013::pres::Anton_Tserakhau.Periods.Period type name] | [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.Period type name] | [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.src.Periods#map6] | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.PERIOD_TYPE_NAME] |
| Start date | [kb:bi-analytics-2013::pres::Anton_Tserakhau.Periods.Start date] | [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.Start date] | [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.src.Periods#map7] | [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Periods.START_DT] |

No calculated logical column lies between these mappings and the presentation columns: the derived step adds 0 logical columns.

A second table source joins the alias. The logical table Operations has a table source, [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Operations.src.Operations], which lists Periods among its tables ([kb:bi-analytics-2013::bmm::Anton_Tserakhau.Operations.src.Operations#table0]). It joins Periods to Operations with two joins, both outer as the source writes them: [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Operations.src.Operations#table0.join0] (join_type RightOuter, cardinality ONE TO MANY, over the physical foreign key [kb:bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.Operations.Operations_Foreign Key#3]) and [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Operations.src.Operations#table1.join0] (join_type LeftOuter, cardinality MANY TO ONE). The source maps none of the Periods columns: none of its mappings reads a Periods column, and the eight mappings that do all belong to the Periods source. The logical table Operations has 8 logical columns (2 with no mapping) and 8 presentation columns, counted from the tool. The Periods source is the other one that lists the table: [kb:bi-analytics-2013::bmm::Anton_Tserakhau.Periods.src.Periods#table0].

Web Catalog. report_lineage has 0 rows, analyses 0, dashboards 0. Nothing was found about which reports or dashboards use these columns; this is not the same as "not used" (see How far this can be trusted).

## How far this can be trusted

Links followed, and the empty ones (counts from the tool):

- lts_column_map__physical_expr_refs.value: 940 entries, 0 empty.
- lts_column_map__logical_expr_refs.value: 940 entries, 0 empty.
- logical_columns__derived_expr_refs.value: 23 entries, 0 empty.
- presentation_columns.logical_column_id: 1484 rows, 0 empty.
- lts_tables.physical_table_id: 93 rows, 0 empty.
- physical_columns.source_column_id on the 8 Periods columns: 8 of 8 resolved.

errors: 0 rows, so nothing was recorded as failing. unparsed: 211 rows in all. For the object types on this path, counted by object type: LogicalTable 16 rows (unread attributes, including AttrDefn on 933 occurrences), LogicalTableSource 12 rows, PhysicalTable 7 rows (for example PhysicalKey on 63 occurrences and PhysicalForeignKey on 82), PresentationTable 10 rows. unparsed has no row for LogicalColumn or PhysicalColumn. Nothing in unparsed says that a column of DIM_GEN_PERIODS or of Periods was not read; the rows concern other attributes.

Watch-out pass (every watch-out of the tables touched, and those for all tables):

- W01: handled. Empty cells counted above; the empty-link counts are 0 on every link followed.
- W02: handled. errors has 0 rows; unparsed counted by object type above. Nothing is said to be absent.
- W03: handled. Every list column was read through its list table (lts_column_map__physical_expr_refs, lts_column_map__logical_expr_refs, logical_columns__derived_expr_refs); no join was made on a list cell.
- W04: could not be handled. report_lineage has 0 rows, so no report or dashboard can be linked to a column. The manifest gives halves_present rpd only and pairing "not paired". The answer says nothing about reports or dashboards.
- W05: handled. The alias closure of DIM_GEN_PERIODS is 2 tables (the recursive count), and the alias was followed. This is what the first derivation missed.
- W06: handled. The derivation does not use lineage; the cross-check with lineage gives the same 8 presentation columns.
- W07: handled. Mappings were found through physical_expr_refs (the list), not through physical_column_id alone.
- W08: handled. Calculated columns were followed in both directions; none of the 8 is calculated from another column that reads the table (0 added).
- W09: could not be handled. No report column can be counted by resolution because report_lineage has 0 rows.
- W10: does not apply. dashboard_contents was not queried and the Web Catalog has 0 rows; no dashboard reference is on this path.
- W11: does not apply. analysis_criteria was not queried and analyses has 0 rows.
- W12: does not apply. variables was not queried; the path followed (physical and logical column references) does not run through a variable.
- W13: handled. lts_tables was read: the table is listed by two table sources (Operations and Periods), and the Operations source joins it without mapping a column. The Operations branch is reported above.

What no Knowledge Base can show: what any of these columns means to the business; SQL, data loads or views outside OBIEE that fill DIM_GEN_PERIODS or Periods; who uses the reports, since none are in this export; and whether the outer joins of the Operations source change any figure.

## Queries

Every query run in this chat, in order. Queries that failed and were run again corrected are left out. The schema and watch-out queries come first, then the first derivation, then the second derivation and the checks.

```
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT k.[table], k.rows, t.description FROM kb_tables k JOIN schema_tables t ON t.[table] = k.[table] WHERE k.kind = 'table' ORDER BY t.layer, k.[table]" --limit 100
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = '*'" --limit 50 --full
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT watch_out_id, applies_to_table, watch_out FROM schema_watch_outs WHERE applies_to_table IN ('physical_tables','physical_columns','lts_column_map','lts_column_map__physical_expr_refs','lts_column_map__logical_expr_refs','logical_columns','logical_columns__derived_expr_refs','presentation_columns','lineage','manifest')" --limit 50 --full
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT [table], [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'lts_column_map' ORDER BY CAST(position AS INTEGER)" --limit 80 --full
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT [table], [column], meaning, references_table, holds_list, note FROM schema WHERE [table] IN ('physical_columns','physical_tables','logical_columns','presentation_columns') ORDER BY [table], CAST(position AS INTEGER)" --limit 200 --full
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT [table], [column] FROM schema WHERE holds_list = 'true' AND references_table = ''" --limit 50
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT [table], [column], holds_list, references_table FROM schema WHERE references_table <> '' AND [table] IN ('lts_column_map','logical_columns','presentation_columns','physical_columns','lineage')" --limit 80
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT row_id, name FROM physical_tables WHERE name = 'DIM_GEN_PERIODS'"
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT name, row_id FROM physical_columns WHERE table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS' ORDER BY name"
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT count(DISTINCT l.row_id) FROM lts_column_map__physical_expr_refs l JOIN physical_columns c ON c.row_id = l.value WHERE c.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS'"
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT count(*) FROM physical_tables WHERE name = 'DIM_GEN_PERIODS'"
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT row_id, name, source_table_id, table_type FROM physical_tables WHERE name LIKE '%GEN%PERIOD%'" --limit 20
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT count(*) FROM physical_tables WHERE source_table_id <> ''"
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT t.row_id, t.name, t.source_table_id, s.name AS alias_of FROM physical_tables t JOIN physical_tables s ON s.row_id = t.source_table_id WHERE s.name = 'DIM_GEN_PERIODS'" --limit 20
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT count(*) FROM physical_tables WHERE source_table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS'"
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "WITH RECURSIVE found(id) AS (SELECT row_id FROM physical_tables WHERE name = 'DIM_GEN_PERIODS' UNION SELECT t.row_id FROM physical_tables t JOIN found f ON t.source_table_id = f.id) SELECT count(*) FROM found" --limit 5
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT row_id, name FROM physical_tables WHERE row_id IN (WITH RECURSIVE found(id) AS (SELECT row_id FROM physical_tables WHERE name = 'DIM_GEN_PERIODS' UNION SELECT t.row_id FROM physical_tables t JOIN found f ON t.source_table_id = f.id) SELECT id FROM found)" --limit 20
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT c.row_id, c.name, c.table_id, c.source_column_id FROM physical_columns c WHERE c.table_id IN (SELECT row_id FROM physical_tables WHERE name IN ('DIM_GEN_PERIODS','Periods')) ORDER BY c.table_id, CAST(c.position AS INTEGER)" --limit 50 --full
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT count(*) AS entries, sum(value = '') AS entries_empty FROM lts_column_map__physical_expr_refs" --limit 5
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT count(*) AS entries, sum(value = '') AS entries_empty FROM lts_column_map__logical_expr_refs" --limit 5
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT count(*) AS entries, sum(value = '') AS entries_empty FROM logical_columns__derived_expr_refs" --limit 5
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT count(*) AS all_rows, sum(logical_column_id = '') AS no_logical FROM presentation_columns" --limit 5
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "WITH RECURSIVE target(id) AS (SELECT row_id FROM physical_columns WHERE table_id IN (SELECT row_id FROM physical_tables WHERE name IN ('DIM_GEN_PERIODS','Periods'))), mapped(map_id) AS (SELECT DISTINCT row_id FROM lts_column_map__physical_expr_refs WHERE value IN (SELECT id FROM target)), direct(lc) AS (SELECT DISTINCT value FROM lts_column_map__logical_expr_refs WHERE row_id IN (SELECT map_id FROM mapped) AND value <> ''), dep(lc) AS (SELECT lc FROM direct UNION SELECT d.row_id FROM logical_columns__derived_expr_refs d JOIN dep x ON d.value = x.lc) SELECT (SELECT count(*) FROM target) AS stage_target_columns, (SELECT count(*) FROM mapped) AS stage_mappings, (SELECT count(*) FROM direct) AS stage_direct_logical, (SELECT count(*) FROM dep) AS stage_logical_incl_derived, (SELECT count(*) FROM presentation_columns WHERE logical_column_id IN (SELECT lc FROM dep)) AS stage_presentation_columns" --limit 5
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "WITH RECURSIVE target(id) AS (SELECT row_id FROM physical_columns WHERE table_id IN (SELECT row_id FROM physical_tables WHERE name IN ('DIM_GEN_PERIODS','Periods'))), mapped(map_id) AS (SELECT DISTINCT row_id FROM lts_column_map__physical_expr_refs WHERE value IN (SELECT id FROM target)), direct(lc) AS (SELECT DISTINCT value FROM lts_column_map__logical_expr_refs WHERE row_id IN (SELECT map_id FROM mapped) AND value <> ''), dep(lc) AS (SELECT lc FROM direct UNION SELECT d.row_id FROM logical_columns__derived_expr_refs d JOIN dep x ON d.value = x.lc) SELECT p.row_id AS presentation_column, p.name AS presentation_name, p.logical_column_id AS logical_column, l.name AS logical_name, pr.value AS physical_column_read, pr.row_id AS mapping FROM presentation_columns p JOIN logical_columns l ON l.row_id = p.logical_column_id JOIN lts_column_map__logical_expr_refs lr ON lr.value = p.logical_column_id JOIN lts_column_map__physical_expr_refs pr ON pr.row_id = lr.row_id WHERE p.logical_column_id IN (SELECT lc FROM dep) AND lr.row_id IN (SELECT map_id FROM mapped) ORDER BY p.row_id" --limit 50 --full
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT key, value FROM manifest" --limit 20 --full
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT count(*) FROM unparsed" --limit 5
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT kind, object_type, count(*) AS n FROM unparsed GROUP BY kind, object_type ORDER BY n DESC" --limit 50
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT object_type, detail, occurrences FROM unparsed WHERE object_type IN ('PhysicalTable','PhysicalColumn','LogicalColumn','PresentationColumn','BusinessModel','LogicalTableSource','Presentation','MapItem','LogicalTable','PresentationTable') ORDER BY object_type, detail" --limit 60 --full
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT [column], meaning FROM schema WHERE [table] = 'unparsed' ORDER BY CAST(position AS INTEGER)" --limit 30 --full
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT count(*) AS report_lineage_rows FROM report_lineage" --limit 5
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT count(*) FROM errors" --limit 5
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT count(*) AS lineage_rows_for_target FROM lineage WHERE physical_column_id IN (SELECT row_id FROM physical_columns WHERE table_id IN (SELECT row_id FROM physical_tables WHERE name IN ('DIM_GEN_PERIODS','Periods')))" --limit 5
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT count(DISTINCT presentation_column_id) AS lineage_presentation_columns, sum(presentation_column_id IN (SELECT row_id FROM presentation_columns WHERE logical_column_id IN (SELECT row_id FROM logical_columns WHERE name IN ('End date','Period code','Period description','Period identifier','Period type description','Period type identifier','Period type name','Start date')))) AS among_eight FROM lineage WHERE physical_column_id IN (SELECT row_id FROM physical_columns WHERE table_id IN (SELECT row_id FROM physical_tables WHERE name IN ('DIM_GEN_PERIODS','Periods')))" --limit 5
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT count(*) AS mappings_reading_dim_gen_periods_directly FROM lts_column_map__physical_expr_refs l JOIN physical_columns c ON c.row_id = l.value WHERE c.table_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS'" --limit 5
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT watch_out_id, applies_to_table, watch_out FROM schema_watch_outs WHERE watch_out_id IN ('W10','W11','W12','W13')" --limit 10 --full
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT [column], meaning, references_table, holds_list FROM schema WHERE [table] = 'lts_tables' ORDER BY CAST(position AS INTEGER)" --limit 30 --full
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT count(*) AS lts_tables_rows, sum(physical_table_id = '') AS empty_link FROM lts_tables" --limit 5
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT lt.row_id, lt.source_id, lt.physical_table_id, pt.name AS physical_name, ls.logical_table_id FROM lts_tables lt JOIN physical_tables pt ON pt.row_id = lt.physical_table_id JOIN logical_table_sources ls ON ls.row_id = lt.source_id WHERE pt.name IN ('DIM_GEN_PERIODS','Periods')" --limit 50 --full
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT [column], meaning, references_table, holds_list FROM schema WHERE [table] IN ('lts_joins','logical_table_sources') ORDER BY [table], CAST(position AS INTEGER)" --limit 40 --full
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT watch_out_id, applies_to_table, watch_out FROM schema_watch_outs WHERE applies_to_table IN ('lts_joins','logical_table_sources','logical_tables','bmm_joins')" --limit 20 --full
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT row_id, name, is_active, fragment_text_desc, where_text_desc, group_by_text_desc FROM logical_table_sources WHERE row_id IN ('bi-analytics-2013::bmm::Anton_Tserakhau.Operations.src.Operations', 'bi-analytics-2013::bmm::Anton_Tserakhau.Periods.src.Periods')" --limit 5 --full
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT j.row_id, j.source_id, j.join_type, j.cardinality, j.table1_id, j.table2_id, j.physical_join_id FROM lts_joins j WHERE j.source_id IN ('bi-analytics-2013::bmm::Anton_Tserakhau.Operations.src.Operations')" --limit 20 --full
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT count(*) AS logical_cols, sum(mapped_source_count = '0') AS unmapped FROM logical_columns WHERE table_id = 'bi-analytics-2013::bmm::Anton_Tserakhau.Operations'" --limit 5
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT count(*) AS presentation_columns_of_operations FROM presentation_columns p JOIN logical_columns l ON l.row_id = p.logical_column_id WHERE l.table_id = 'bi-analytics-2013::bmm::Anton_Tserakhau.Operations'" --limit 5
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT count(*) AS operations_source_refs FROM lts_column_map__physical_expr_refs l JOIN lts_column_map m ON m.row_id = l.row_id WHERE m.source_id = 'bi-analytics-2013::bmm::Anton_Tserakhau.Operations.src.Operations'" --limit 5
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT [column], meaning, references_table FROM schema WHERE [table] = 'physical_joins' ORDER BY CAST(position AS INTEGER)" --limit 20 --full
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT j.row_id, j.table1_id, j.table2_id FROM physical_joins j WHERE j.table1_id IN (SELECT row_id FROM physical_tables WHERE name IN ('DIM_GEN_PERIODS','Periods')) OR j.table2_id IN (SELECT row_id FROM physical_tables WHERE name IN ('DIM_GEN_PERIODS','Periods'))" --limit 20 --full
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT count(*) AS n FROM lts_joins WHERE table1_id IN (SELECT row_id FROM physical_tables WHERE name IN ('DIM_GEN_PERIODS','Periods')) OR table2_id IN (SELECT row_id FROM physical_tables WHERE name IN ('DIM_GEN_PERIODS','Periods'))" --limit 5
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "WITH RECURSIVE tbl(id) AS (SELECT row_id FROM physical_tables WHERE row_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS' UNION SELECT t.row_id FROM physical_tables t JOIN tbl x ON t.source_table_id = x.id), col(id) AS (SELECT c.row_id FROM physical_columns c JOIN tbl x ON c.table_id = x.id), map(id) AS (SELECT DISTINCT l.row_id FROM lts_column_map__physical_expr_refs l JOIN col c ON l.value = c.id), lc(id) AS (SELECT DISTINCT l.value FROM lts_column_map__logical_expr_refs l JOIN map m ON l.row_id = m.id WHERE l.value <> ''), dl(id) AS (SELECT id FROM lc UNION SELECT d.row_id FROM logical_columns__derived_expr_refs d JOIN dl x ON d.value = x.id), pres(id) AS (SELECT p.row_id FROM presentation_columns p JOIN dl x ON p.logical_column_id = x.id) SELECT (SELECT count(*) FROM tbl) AS stage_tables, (SELECT count(*) FROM col) AS stage_columns, (SELECT count(*) FROM map) AS stage_mappings, (SELECT count(*) FROM lc) AS stage_logical_direct, (SELECT count(*) FROM dl) AS stage_logical_with_derived, (SELECT count(*) FROM pres) AS stage_presentation" --limit 5
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "WITH RECURSIVE pcup(pc, cur) AS (SELECT c.row_id, c.table_id FROM physical_columns c UNION SELECT u.pc, t.source_table_id FROM pcup u JOIN physical_tables t ON t.row_id = u.cur WHERE t.source_table_id <> ''), hitpc(pc) AS (SELECT DISTINCT pc FROM pcup WHERE cur = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS'), hitmap(map_id) AS (SELECT DISTINCT r.row_id FROM lts_column_map__physical_expr_refs r JOIN hitpc h ON h.pc = r.value), hitlc(lc) AS (SELECT DISTINCT l.value FROM lts_column_map__logical_expr_refs l JOIN hitmap m ON m.map_id = l.row_id WHERE l.value <> ''), lcdown(start, cur) AS (SELECT p.logical_column_id, p.logical_column_id FROM presentation_columns p WHERE p.logical_column_id <> '' UNION SELECT u.start, d.value FROM lcdown u JOIN logical_columns__derived_expr_refs d ON d.row_id = u.cur), reach(start) AS (SELECT DISTINCT start FROM lcdown WHERE cur IN (SELECT lc FROM hitlc)) SELECT (SELECT count(*) FROM hitpc) AS db_columns_reaching_dim, (SELECT count(*) FROM hitmap) AS mappings_reading_them, (SELECT count(*) FROM hitlc) AS logical_columns_mapped_from_them, (SELECT count(*) FROM presentation_columns WHERE logical_column_id IN (SELECT start FROM reach)) AS presentation_columns_reached" --limit 5
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "WITH RECURSIVE pcup(pc, cur) AS (SELECT c.row_id, c.table_id FROM physical_columns c UNION SELECT u.pc, t.source_table_id FROM pcup u JOIN physical_tables t ON t.row_id = u.cur WHERE t.source_table_id <> ''), hitpc(pc) AS (SELECT DISTINCT pc FROM pcup WHERE cur = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS'), hitmap(map_id) AS (SELECT DISTINCT r.row_id FROM lts_column_map__physical_expr_refs r JOIN hitpc h ON h.pc = r.value), hitlc(lc) AS (SELECT DISTINCT l.value FROM lts_column_map__logical_expr_refs l JOIN hitmap m ON m.map_id = l.row_id WHERE l.value <> ''), lcdown(start, cur) AS (SELECT p.logical_column_id, p.logical_column_id FROM presentation_columns p WHERE p.logical_column_id <> '' UNION SELECT u.start, d.value FROM lcdown u JOIN logical_columns__derived_expr_refs d ON d.row_id = u.cur), reach(start) AS (SELECT DISTINCT start FROM lcdown WHERE cur IN (SELECT lc FROM hitlc)) SELECT p.row_id AS presentation_column, p.name AS presentation_name FROM presentation_columns p WHERE p.logical_column_id IN (SELECT start FROM reach) ORDER BY p.row_id" --limit 20 --full
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "WITH RECURSIVE pcup(pc, cur) AS (SELECT c.row_id, c.table_id FROM physical_columns c UNION SELECT u.pc, t.source_table_id FROM pcup u JOIN physical_tables t ON t.row_id = u.cur WHERE t.source_table_id <> ''), hitpc(pc) AS (SELECT DISTINCT pc FROM pcup WHERE cur = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS') SELECT count(DISTINCT c.table_id) AS tables_of_those_columns FROM physical_columns c JOIN hitpc h ON h.pc = c.row_id" --limit 5
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "WITH RECURSIVE target(id) AS (SELECT row_id FROM physical_columns WHERE table_id IN (SELECT row_id FROM physical_tables WHERE name IN ('DIM_GEN_PERIODS','Periods'))), mapped(map_id) AS (SELECT DISTINCT row_id FROM lts_column_map__physical_expr_refs WHERE value IN (SELECT id FROM target)), direct(lc) AS (SELECT DISTINCT value FROM lts_column_map__logical_expr_refs WHERE row_id IN (SELECT map_id FROM mapped) AND value <> ''), dep(lc) AS (SELECT lc FROM direct UNION SELECT d.row_id FROM logical_columns__derived_expr_refs d JOIN dep x ON d.value = x.lc), back(id) AS (SELECT row_id FROM presentation_columns WHERE logical_column_id IN (SELECT lc FROM dep)), tbl(id) AS (SELECT row_id FROM physical_tables WHERE row_id = 'bi-analytics-2013::phys::Anton_Tserakhau_DW.ANTON_TSERAKHAU_DW.DIM_GEN_PERIODS' UNION SELECT t.row_id FROM physical_tables t JOIN tbl x ON t.source_table_id = x.id), col(id) AS (SELECT c.row_id FROM physical_columns c JOIN tbl x ON c.table_id = x.id), fmap(id) AS (SELECT DISTINCT l.row_id FROM lts_column_map__physical_expr_refs l JOIN col c ON l.value = c.id), flc(id) AS (SELECT DISTINCT l.value FROM lts_column_map__logical_expr_refs l JOIN fmap m ON l.row_id = m.id WHERE l.value <> ''), fdl(id) AS (SELECT id FROM flc UNION SELECT d.row_id FROM logical_columns__derived_expr_refs d JOIN fdl x ON d.value = x.id), fwd(id) AS (SELECT p.row_id FROM presentation_columns p JOIN fdl x ON p.logical_column_id = x.id) SELECT (SELECT count(*) FROM fwd) AS forward_presentation, (SELECT count(*) FROM back) AS backward_presentation, (SELECT count(*) FROM (SELECT id FROM fwd EXCEPT SELECT id FROM back)) AS only_forward, (SELECT count(*) FROM (SELECT id FROM back EXCEPT SELECT id FROM fwd)) AS only_backward" --limit 5
python3 tools/kb.py sql --knowledge samples/bi-analytics-2013/knowledge "SELECT watch_out_id, applies_to_table, watch_out FROM schema_watch_outs WHERE applies_to_table IN ('*', 'physical_tables', 'physical_columns', 'lts_column_map', 'lts_column_map__physical_expr_refs', 'lts_column_map__logical_expr_refs', 'logical_columns', 'logical_columns__derived_expr_refs', 'presentation_columns', 'lineage', 'report_lineage', 'unparsed', 'errors', 'manifest')" --limit 50 --full
```

Note on the two lists comparison: the forward route's 8 presentation columns and the backward route's 8 are the same rows; the list was compared in this chat by set difference (0 in either list only), using the forward and backward queries above.

## Open points

- Which reports and dashboards use these columns is not known. The Web Catalog was not extracted (report_lineage, analyses and dashboards have 0 rows; the manifest records only the rpd half). Someone with the catalog export would have to run the report_lineage check (W04, W09).
- The Operations table source joins the alias with two outer joins and maps none of its columns. Whether its eight presentation columns change with that join, and by how much, is not recorded in this Knowledge Base (W13).
- The physical foreign key Operations.Operations_Foreign Key#3 also points at the alias, and its referenced columns were not read: they are outside the question as asked (presentation columns) and were not followed.
- What these columns mean to the business is not recorded here.
- variables was not queried; W12 was judged not to apply on the path followed, not on a check of variables.
