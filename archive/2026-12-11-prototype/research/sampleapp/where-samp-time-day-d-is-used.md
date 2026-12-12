# In the estate sampleapp: which dashboards and reports get impacted if the table SAMP_TIME_DAY_D changes, and where else is it used?

Estate: sampleapp. Knowledge Base: kb/sampleapp. Status: citations checked, 76 citations, 0 not found.

## Answer

Which dashboards and reports are impacted is not known: this Knowledge Base holds no reports and no dashboards (the tables for them have 0 rows, because no report catalog was exported), so the counts of 0 reports, 0 dashboard pages and 0 dashboards mean "nothing to look in", not "nothing is affected". Inside the repository the table is used in one place: its 14 database columns feed 1 table source, which supplies 6 logical columns of the logical table Dim Time, shown as 6 presentation columns in 1 subject area, Sample Sales. Those 6 columns are also the drill levels of the Time Hierarchy, one of them is the key of Dim Time, and 1 foreign key of the table SAMP_REVENUE_F points at this table's key. Any report or dashboard built on the time columns of Sample Sales would therefore be affected, but which ones exist cannot be said from this export.

## What was found

### The table

The search for the name gave one database table whose whole name is the text: `SAMP_TIME_DAY_D` in the container `xe.SAMPLESALES` [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D]. Its table type is `none`, and it has no source table, so it is not itself an alias. The impact lookup counted 1 database table for "the table and its aliases": no alias of it is recorded.

Its definition for the database is the object name `SAMP_TIME_DAY_D` [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.def.DefaultMulDB].

### Its 14 columns

| Column | Data type | Citation |
|---|---|---|
| `CALENDAR_DATE` | `DATE` | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.CALENDAR_DATE] |
| `DAY_KEY` | `DATE` | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.DAY_KEY] |
| `DAY_OF_MONTH` | `DOUBLE` | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.DAY_OF_MONTH] |
| `DAY_OF_WEEK` | `DOUBLE` | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.DAY_OF_WEEK] |
| `DAY_OF_YEAR` | `DOUBLE` | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.DAY_OF_YEAR] |
| `JULIAN_DAY_NUM` | `DOUBLE` | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.JULIAN_DAY_NUM] |
| `JULIAN_MONTH_NUM` | `DOUBLE` | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.JULIAN_MONTH_NUM] |
| `JULIAN_QTR_NUM` | `DOUBLE` | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.JULIAN_QTR_NUM] |
| `JULIAN_WEEK_NUM` | `DOUBLE` | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.JULIAN_WEEK_NUM] |
| `PER_NAME_HALF` | `VARCHAR` | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.PER_NAME_HALF] |
| `PER_NAME_MONTH` | `VARCHAR` | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.PER_NAME_MONTH] |
| `PER_NAME_QTR` | `VARCHAR` | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.PER_NAME_QTR] |
| `PER_NAME_WEEK` | `VARCHAR` | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.PER_NAME_WEEK] |
| `PER_NAME_YEAR` | `VARCHAR` | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.PER_NAME_YEAR] |

Six of the 14 are read by the business model (next section). For the other eight (`DAY_KEY`, `DAY_OF_MONTH`, `DAY_OF_WEEK`, `DAY_OF_YEAR`, `JULIAN_DAY_NUM`, `JULIAN_MONTH_NUM`, `JULIAN_QTR_NUM`, `JULIAN_WEEK_NUM`) no mapping of a table source was found; the six mappings below are all the mappings of the one source that reads this table.

### Key and joins on the database side

- 1 key is declared on the table: `SAMP_TIME_DAY_D_Key`, on the column `CALENDAR_DATE` [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.key.SAMP_TIME_DAY_D_Key].
- 1 join points at the table (as the second table): the foreign key `SAMP_REVENUE_F_FKey#3` of the table SAMP_REVENUE_F [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F]. Its column is `sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.BILL_DAY_DT` and it refers to `sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.CALENDAR_DATE` [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.SAMP_REVENUE_F_FKey#3]. So a change to `CALENDAR_DATE` also touches how the revenue table is joined to time.
- No join has this table as its first table (0 of 22 joins match).

### The table source that reads it

1 table source of the business model reads the table: `LTS Time Day`, a source of the logical table Dim Time [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day]. It is active, has no filter and no fragment recorded, and its grain is recorded as `GROUPBYLEVEL("SAMPLESALES"."Time Hierarchy"."Dim Time Detail")`. This table is the only physical table of that source [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#table0].

The source maps 6 logical columns, each straight from one database column with no calculation:

| Logical column (Dim Time) | Read from | Mapping |
|---|---|---|
| Per Name Year [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Year] | `"xe".""."SAMPLESALES"."SAMP_TIME_DAY_D"."PER_NAME_YEAR"` | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map0] |
| Per Name Week [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Week] | `"xe".""."SAMPLESALES"."SAMP_TIME_DAY_D"."PER_NAME_WEEK"` | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map1] |
| Per Name Half [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Half] | `"xe".""."SAMPLESALES"."SAMP_TIME_DAY_D"."PER_NAME_HALF"` | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map2] |
| Per Name Month [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Month] | `"xe".""."SAMPLESALES"."SAMP_TIME_DAY_D"."PER_NAME_MONTH"` | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map3] |
| Per Name Qtr [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Qtr] | `"xe".""."SAMPLESALES"."SAMP_TIME_DAY_D"."PER_NAME_QTR"` | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map4] |
| Calendar Date [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Calendar Date] | `"xe".""."SAMPLESALES"."SAMP_TIME_DAY_D"."CALENDAR_DATE"` | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map5] |

### The logical table Dim Time

Dim Time [kb:sampleapp::bmm::SAMPLESALES.Dim Time] has 6 logical columns, the six above, and 2 table sources. None of the six is a measure and none has a formula of its own (the derived expression is empty for all six), so nothing is calculated from them inside the logical table.

- The second source, `LTS Time Month` [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month], reads a different table, SAMP_TIME_MTH_D [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D], at the grain `GROUPBYLEVEL("SAMPLESALES"."Time Hierarchy"."Month")`.
- Calendar Date and Per Name Week are mapped by 1 of the 2 sources: they come from `SAMP_TIME_DAY_D` only.
- Per Name Half, Per Name Month, Per Name Qtr and Per Name Year are mapped by 2 of the 2 sources: they can be answered from either table.
- The primary key of Dim Time, named `SAMP_TIME_DAY_D_Key`, is on Calendar Date [kb:sampleapp::bmm::SAMPLESALES.Dim Time.key.SAMP_TIME_DAY_D_Key].
- Dim Time is joined, inner, to the logical table Fact Target [kb:sampleapp::bmm::joins.Relationship_2004:11061353928600] and to the logical table Fact Revenue [kb:sampleapp::bmm::joins.Relationship_2004:11091353928666]. No join has Dim Time as its second table (0 of 9).

### Drill levels (Time Hierarchy)

The logical dimension Time Hierarchy [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy] has 7 levels. Six of them drill on one of the six columns; the level Dim Time Total [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Dim Time Total] has no drill column.

| Level | Drill column | Level key that holds the column |
|---|---|---|
| Dim Time Detail [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Dim Time Detail] | Calendar Date | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Dim Time Detail.key.Dim Time Detail_Key] |
| Week [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Week] | Per Name Week | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Week.key.Per Name Week] |
| Month [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Month] | Per Name Month | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Month.key.Per Name Month] |
| Quarter [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Quarter] | Per Name Qtr | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Quarter.key.Per Name Qtr] |
| Half Year [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Half Year] | Per Name Half | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Half Year.key.Per Name Half] |
| Year [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Year] | Per Name Year | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Year.key.Per Name Year] |

The search for the hierarchy's name also showed that the grain of 7 table sources is stated in levels of this hierarchy: the two sources of Dim Time above, and five sources of the facts, among them [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F] and [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F], both at the level Dim Time Detail. These fact sources were not researched further (see Open points).

### What a report author sees: subject area Sample Sales

1 subject area shows the columns: Sample Sales [kb:sampleapp::pres::Sample Sales], in its presentation table Dim Time [kb:sampleapp::pres::Sample Sales.Dim Time]. The 6 presentation columns, each with the path that ends at this table and its place in the presentation hierarchy Time Hierarchy [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy]:

| Presentation column | Path to `SAMP_TIME_DAY_D` | Shown at hierarchy level |
|---|---|---|
| Calendar Date [kb:sampleapp::pres::Sample Sales.Dim Time.Calendar Date] | [kb:sampleapp::pres::Sample Sales.Dim Time.Calendar Date#sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day] | [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Dim Time Detail.0] |
| Per Name Half [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Half] | [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Half#sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day] | [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Half Year.0] |
| Per Name Month [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Month] | [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Month#sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day] | [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Month.0] |
| Per Name Qtr [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Qtr] | [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Qtr#sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day] | [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Quarter.0] |
| Per Name Week [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Week] | [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Week#sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day] | [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Week.0] |
| Per Name Year [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Year] | [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Year#sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day] | [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Year.0] |

### Reports and dashboards

Not known. The impact lookup counted report columns: 0, reports: 0, dashboard pages: 0, dashboards: 0, and the Knowledge Base tables analyses, analysis_columns, dashboards, dashboard_pages, dashboard_contents and report_lineage all have 0 rows. No report catalog was exported for this estate, so there was nothing to search.

### Security rules

A search of the table security_rls for the texts "Dim Time" and "SAMP_TIME" found 0 rows. No security rule that names the table or Dim Time was found; that is what was searched, not proof that none applies.

## How far this can be trusted

What the impact lookup said, in its last section:

- This Knowledge Base has no report columns: no report catalog was exported, so nothing can be said about reports and dashboards. That is not the same as "no report is affected".
- SQL views defined in the repository that name the table in their SQL: 0. So there was no view to follow.
- Filters of reports, prompts, and SQL written outside OBIEE are not followed.

What the extractor could not read:

- The table errors has 0 rows: the run recorded no problem.
- The table unparsed has 110 rows over 17 object types, all described there as known gaps and not failures. The ones that touch what was researched here: PhysicalTable, 10 rows, all of kind unread_attribute (PhysicalColumn@lastUpdated, PhysicalColumn@rowCount, PhysicalForeignKey@mdsid, PhysicalKey@mdsid, PhysicalTable@cacheExpiry, PhysicalTable@iconIndex, PhysicalTable@isCacheable, PhysicalTable@lastUpdated, PhysicalTable@rowCount, RefColumn@refId); LogicalTableSource, 12 rows, all unread_attribute (the mdsid and name attributes of Expr, FragmentContent, GroupBy, LogicalColumnExpr and WhereClause, and RefObject@objectTypeId and RefObject@refId); ComplexJoin, 3 rows, all unread_attribute (ComplexJoin@mdsid, Expr@mdsid, Expr@name). These are identifiers, names, cache settings and row counts, not columns, joins or mappings. The other object types (LogicalTable 13, Dimension 11, LogicalSourceFolder 11, InitBlock 10, Group 8, PresentationTable 8, PresentationCatalog 6, PresentationHierarchy 6, ObjectPrivilege 3, User 3, PrivilegePackage 2, Variable 2, LogicalComplexJoin 1, QueryPrivilege 1) were not read row by row.

What no Knowledge Base can show: the filters and prompts of reports, columns used inside a report's own calculation, SQL and data loads outside OBIEE that read or fill this table, and what the time periods mean to the business (for example how a week or a half year is defined).

The citations in this report are checked to exist. That each statement says what its row says is one model's reading.

## What was searched

```
java -jar build/obi2pbi.jar lookup kb/sampleapp
java -jar build/obi2pbi.jar lookup kb/sampleapp --find "SAMP_TIME_DAY_D"
java -jar build/obi2pbi.jar lookup kb/sampleapp --row "[kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D]"
java -jar build/obi2pbi.jar lookup kb/sampleapp --impact "[kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D]"
java -jar build/obi2pbi.jar lookup kb/sampleapp --impact "[kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D]" --limit 14
java -jar build/obi2pbi.jar lookup kb/sampleapp --table physical_joins --where "table1_id=sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D" --full
java -jar build/obi2pbi.jar lookup kb/sampleapp --table physical_joins --where "table2_id=sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D" --full
java -jar build/obi2pbi.jar lookup kb/sampleapp --table physical_keys --where "table_id=sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D" --full
java -jar build/obi2pbi.jar lookup kb/sampleapp --table physical_columns --where "table_id=sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D" --limit 14 --columns name,data_type,nullable
java -jar build/obi2pbi.jar lookup kb/sampleapp --row "[kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day]"
java -jar build/obi2pbi.jar lookup kb/sampleapp --table errors --count-by kind
java -jar build/obi2pbi.jar lookup kb/sampleapp --table unparsed --count-by object_type
java -jar build/obi2pbi.jar lookup kb/sampleapp --table lts_column_map --where "source_id=sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day" --full
java -jar build/obi2pbi.jar lookup kb/sampleapp --table lts_tables --where "source_id=sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day" --full
java -jar build/obi2pbi.jar lookup kb/sampleapp --table unparsed --count-by object_type --limit 17
java -jar build/obi2pbi.jar lookup kb/sampleapp --describe unparsed
java -jar build/obi2pbi.jar lookup kb/sampleapp --table unparsed --where "object_type=PhysicalTable" --full
java -jar build/obi2pbi.jar lookup kb/sampleapp --table unparsed --where "object_type=LogicalTableSource" --limit 12 --columns kind,detail,occurrences
java -jar build/obi2pbi.jar lookup kb/sampleapp --table unparsed --where "object_type=ComplexJoin" --columns kind,detail,occurrences
java -jar build/obi2pbi.jar lookup kb/sampleapp --row "[kb:sampleapp::bmm::SAMPLESALES.Dim Time]"
java -jar build/obi2pbi.jar lookup kb/sampleapp --table logical_table_sources --where "logical_table_id=sampleapp::bmm::SAMPLESALES.Dim Time" --full
java -jar build/obi2pbi.jar lookup kb/sampleapp --table logical_columns --where "table_id=sampleapp::bmm::SAMPLESALES.Dim Time" --full
java -jar build/obi2pbi.jar lookup kb/sampleapp --table bmm_joins --where "table1_id=sampleapp::bmm::SAMPLESALES.Dim Time" --full
java -jar build/obi2pbi.jar lookup kb/sampleapp --table bmm_joins --where "table2_id=sampleapp::bmm::SAMPLESALES.Dim Time" --full
java -jar build/obi2pbi.jar lookup kb/sampleapp --table logical_keys --where "logical_table_id=sampleapp::bmm::SAMPLESALES.Dim Time" --full
java -jar build/obi2pbi.jar lookup kb/sampleapp --table lineage --where "physical_table_id=sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D" --full
java -jar build/obi2pbi.jar lookup kb/sampleapp --row "[kb:sampleapp::bmm::SAMPLESALES.Dim Time.Calendar Date]"
java -jar build/obi2pbi.jar lookup kb/sampleapp --row "[kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Half]"
java -jar build/obi2pbi.jar lookup kb/sampleapp --row "[kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Month]"
java -jar build/obi2pbi.jar lookup kb/sampleapp --row "[kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Qtr]"
java -jar build/obi2pbi.jar lookup kb/sampleapp --row "[kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Week]"
java -jar build/obi2pbi.jar lookup kb/sampleapp --row "[kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Year]"
java -jar build/obi2pbi.jar lookup kb/sampleapp --table lts_tables --where "source_id=sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month" --full
java -jar build/obi2pbi.jar lookup kb/sampleapp --find "Time Hierarchy"
java -jar build/obi2pbi.jar lookup kb/sampleapp --find "Dim Time" --table security_rls
java -jar build/obi2pbi.jar lookup kb/sampleapp --find "SAMP_TIME" --table security_rls
java -jar build/obi2pbi.jar lookup kb/sampleapp --find "SAMP_TIME_DAY"
java -jar build/obi2pbi.jar lookup kb/sampleapp --table logical_levels --where "dimension_id=sampleapp::bmm::SAMPLESALES.Time Hierarchy" --columns name,drill_key_column_id
java -jar build/obi2pbi.jar lookup kb/sampleapp --describe presentation_level_columns
java -jar build/obi2pbi.jar lookup kb/sampleapp --table presentation_level_columns --contains "presentation_column_id=Sample Sales.Dim Time." --limit 20
java -jar build/obi2pbi.jar lookup kb/sampleapp --row "[kb:sampleapp::pres::Sample Sales]"
```

## Open points

- Which reports and dashboards use the time columns of Sample Sales. The report catalog of this estate was not exported; once it is and the Knowledge Base is extracted again, the same impact lookup will list them. Who could know: the OBIEE administrator who can export the Web Catalog.
- How the logical table Fact Target reaches this table. Its source SAMP_TARGETS_F is at the level Dim Time Detail and Fact Target is joined to Dim Time, but the only database join found pointing at `SAMP_TIME_DAY_D` comes from SAMP_REVENUE_F. This branch was not followed (the research had reached about forty lookups): the joins of the table SAMP_TARGETS_F and of SAMP_TIME_MTH_D were not read.
- The five fact table sources whose grain is stated in levels of Time Hierarchy were listed but not researched one by one; a change to the grain of the table (one row per day) would touch them.
- Whether the eight columns not read by the business model are used by anything outside OBIEE (loads, other SQL). Who could know: the owner of the database schema SAMPLESALES.
- Permissions on the presentation table Dim Time and on the hierarchy were searched only by text in security_rls ("Dim Time", "SAMP_TIME"); the table was not read row by row.
- What a week, a half year or the calendar means to the business is not recorded in the export.
