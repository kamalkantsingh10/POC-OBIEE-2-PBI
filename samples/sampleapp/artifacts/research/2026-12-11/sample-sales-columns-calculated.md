# How many columns does the subject area Sample Sales show to users, and how many of them are calculated from other columns rather than read from the database?

Status: confirmed: second derivation agrees, 8 watch-outs handled, 65 citations checked.

Knowledge Base: samples/sampleapp/knowledge. Estate: sampleapp. Written: 2026-12-11.

## Answer

Sample Sales shows 49 columns to users, across its six presentation tables (49 column entries; 42 distinct names, because several names such as Office Key and Revenue appear in more than one table). Two of the 49 are calculated from other columns and read nothing from the database directly: Prod Dsc (Translated) in Dim Products and Preferred Currency in Fact Revenue. The other 47 each read a database column through a mapping. Two routes give the same counts. Not known from this Knowledge Base: whether any of the 49 is hidden from users, because the export holds no visibility setting for presentation columns; and whether reports add further calculated columns, because the Web Catalog half of the estate was not supplied.

## How it was researched

Plan (each link is declared in the schema unless marked):

```
presentation_subject_areas (name = 'Sample Sales') -> presentation_tables (subject_area_id)
presentation_tables -> presentation_columns (table_id)            [declared, read from the table side]
presentation_columns.logical_column_id -> logical_columns           [declared]
logical_columns: derived_expr_refs (formula columns) -> logical_columns, variables   [declared as a list column]
logical_columns: mapped_source_count (mapped columns) -> lineage -> physical_columns   [declared]
```

Side branches: the formula columns (logical_columns.derived_expr_refs, followed one level; every column it names is mapped, not calculated, so the chain stops there); the variable PREFERRED_CURRENCY named by one formula; lineage as the second route; errors and unparsed for the kinds of object on the path.

Stage counts (first derivation, from the subject area down):

| Stage | Count |
|---|---|
| Subject areas named Sample Sales | 1 |
| Presentation tables of that subject area | 6 |
| Presentation columns of those tables | 49 |
| Presentation columns with an empty logical_column_id | 0 |
| Logical columns with a formula (derived_expr_text not empty) and no mapping | 2 |
| Presentation columns read from the database (logical column mapped by at least one source) | 47 |

Second derivation, by another route (written after the first, from the other end): from the presentation columns through lineage, and from the formula columns forward to the presentation columns.

| Stage | First derivation | Second derivation |
|---|---|---|
| Presentation columns of Sample Sales | 49 | 49 |
| Of these, with at least one lineage row (read from a database column) | 47 | 47 |
| Of these, with no lineage row (calculated) | 2 | 2 |
| Presentation columns whose logical column is a formula, found from logical_columns | 2 | 2 |

The two derivations agree. The two columns with no lineage row are the two that the formula route finds, and they are the same two.

Joins: every join used is declared in the schema. No helper agents were started, because the path is short (six tables, two formula columns) and the second derivation was run here from the other end.

## What was found

### The subject area and its tables

Subject area [kb:sampleapp::pres::Sample Sales], business model SAMPLESALES (the name `SAMPLESALES` in the subject area row of presentation_subject_areas). It has six presentation tables:

| Presentation table | Citation |
|---|---|
| Dim Offices | [kb:sampleapp::pres::Sample Sales.Dim Offices] |
| Dim Products | [kb:sampleapp::pres::Sample Sales.Dim Products] |
| Dim Sales Rep | [kb:sampleapp::pres::Sample Sales.Dim Sales Rep] |
| Dim Time | [kb:sampleapp::pres::Sample Sales.Dim Time] |
| Fact Revenue | [kb:sampleapp::pres::Sample Sales.Fact Revenue] |
| Fact Target | [kb:sampleapp::pres::Sample Sales.Fact Target] |

### The 49 presentation columns, and how each is supplied

Kind: "read" means the logical column has a mapping to a database column (lineage has a row for it); "calculated" means the logical column has a formula and no mapping.

| Presentation table | Column | Kind | Citation |
|---|---|---|---|
| Dim Offices | Area Name | read | [kb:sampleapp::pres::Sample Sales.Dim Offices.Area Name] |
| Dim Offices | Company | read | [kb:sampleapp::pres::Sample Sales.Dim Offices.Company] |
| Dim Offices | Company Key | read | [kb:sampleapp::pres::Sample Sales.Dim Offices.Company Key] |
| Dim Offices | Department | read | [kb:sampleapp::pres::Sample Sales.Dim Offices.Department] |
| Dim Offices | Dept Key | read | [kb:sampleapp::pres::Sample Sales.Dim Offices.Dept Key] |
| Dim Offices | Office Dsc | read | [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Dsc] |
| Dim Offices | Office Key | read | [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Key] |
| Dim Offices | Org Key | read | [kb:sampleapp::pres::Sample Sales.Dim Offices.Org Key] |
| Dim Offices | Organization | read | [kb:sampleapp::pres::Sample Sales.Dim Offices.Organization] |
| Dim Products | Brand | read | [kb:sampleapp::pres::Sample Sales.Dim Products.Brand] |
| Dim Products | Brand Key | read | [kb:sampleapp::pres::Sample Sales.Dim Products.Brand Key] |
| Dim Products | Lob | read | [kb:sampleapp::pres::Sample Sales.Dim Products.Lob] |
| Dim Products | Lob Key | read | [kb:sampleapp::pres::Sample Sales.Dim Products.Lob Key] |
| Dim Products | Prod Dsc | read | [kb:sampleapp::pres::Sample Sales.Dim Products.Prod Dsc] |
| Dim Products | Prod Dsc (Translated) | calculated | [kb:sampleapp::pres::Sample Sales.Dim Products.Prod Dsc (Translated)] |
| Dim Products | Prod Key | read | [kb:sampleapp::pres::Sample Sales.Dim Products.Prod Key] |
| Dim Products | Type | read | [kb:sampleapp::pres::Sample Sales.Dim Products.Type] |
| Dim Products | Type Key | read | [kb:sampleapp::pres::Sample Sales.Dim Products.Type Key] |
| Dim Sales Rep | Distance | read | [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Distance] |
| Dim Sales Rep | Employee ID | read | [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Employee ID] |
| Dim Sales Rep | Employee Name | read | [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Employee Name] |
| Dim Sales Rep | Manager ID | read | [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Manager ID] |
| Dim Sales Rep | Office ID | read | [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Office ID] |
| Dim Time | Calendar Date | read | [kb:sampleapp::pres::Sample Sales.Dim Time.Calendar Date] |
| Dim Time | Per Name Half | read | [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Half] |
| Dim Time | Per Name Month | read | [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Month] |
| Dim Time | Per Name Qtr | read | [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Qtr] |
| Dim Time | Per Name Week | read | [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Week] |
| Dim Time | Per Name Year | read | [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Year] |
| Fact Revenue | All Months Revenue | read | [kb:sampleapp::pres::Sample Sales.Fact Revenue.All Months Revenue] |
| Fact Revenue | All Products Revenue | read | [kb:sampleapp::pres::Sample Sales.Fact Revenue.All Products Revenue] |
| Fact Revenue | Bill Day Dt | read | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Bill Day Dt] |
| Fact Revenue | Bill Mth Key | read | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Bill Mth Key] |
| Fact Revenue | Discnt Value | read | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Discnt Value] |
| Fact Revenue | Office Key | read | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Office Key] |
| Fact Revenue | Order Day Dt | read | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Order Day Dt] |
| Fact Revenue | Order Number | read | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Order Number] |
| Fact Revenue | Order Status | read | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Order Status] |
| Fact Revenue | Order Type | read | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Order Type] |
| Fact Revenue | Preferred Currency | calculated | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Preferred Currency] |
| Fact Revenue | Preserve | read | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Preserve] |
| Fact Revenue | Prod Key | read | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Prod Key] |
| Fact Revenue | Revenue | read | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Revenue] |
| Fact Revenue | Units | read | [kb:sampleapp::pres::Sample Sales.Fact Revenue.Units] |
| Fact Target | Bill Mth Key | read | [kb:sampleapp::pres::Sample Sales.Fact Target.Bill Mth Key] |
| Fact Target | Office Key | read | [kb:sampleapp::pres::Sample Sales.Fact Target.Office Key] |
| Fact Target | Prod Key | read | [kb:sampleapp::pres::Sample Sales.Fact Target.Prod Key] |
| Fact Target | Revenue | read | [kb:sampleapp::pres::Sample Sales.Fact Target.Revenue] |
| Fact Target | Units | read | [kb:sampleapp::pres::Sample Sales.Fact Target.Units] |

Totals: 49 columns; 47 read; 2 calculated. Counts by table: Dim Offices 9, Dim Products 9, Dim Sales Rep 5, Dim Time 6, Fact Revenue 15, Fact Target 5.

### The two calculated columns

Prod Dsc (Translated) is defined by the formula of [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Dsc (Translated)]. Its formula names three logical columns, each of which is read from the database:

- [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).PROD_DESC] (mapped by 1 source)
- [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Dsc] (mapped by 1 source)
- [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Key] (mapped by 1 source)

The formula as OBIEE writes it:

```
Lookup(SPARSE   "SAMPLESALES"."Dim Products (Translated)"."PROD_DESC" ,  "SAMPLESALES"."Dim Products"."Prod Dsc"  , "SAMPLESALES"."Dim Products"."Prod Key", VALUEOF(NQ_SESSION.WEBLANGUAGE) )
```

Preferred Currency is defined by the formula of [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Preferred Currency]. It names the session variable [kb:sampleapp::var::PREFERRED_CURRENCY] and three logical columns, each read from the database:

- [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue] (mapped by 4 sources)
- [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (EUR)] (mapped by 2 sources)
- [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (GBP)] (mapped by 2 sources)

The formula as OBIEE writes it:

```
 INDEXCOL( CASE  VALUEOF(NQ_SESSION."PREFERRED_CURRENCY") WHEN 'gc1' THEN 0 WHEN 'gc2' THEN 1 WHEN 'gc3' THEN 2 END , "SAMPLESALES"."Fact Revenue"."Revenue", "SAMPLESALES"."Fact Revenue"."Revenue (EUR)", "SAMPLESALES"."Fact Revenue"."Revenue (GBP)")
```

Neither calculated column has a row in lineage, which is why the second derivation finds the same two.

The Knowledge Base has 2 calculated logical columns in all (query 22), and both are in this subject area. The Knowledge Base shows what the formula reads; it does not show what the business means by the figure or which value the currency variable takes in use.

## How far this can be trusted

Empty links: 0 of the 49 presentation columns has an empty logical_column_id, and all 49 join to a logical column (query 20 returned 49 rows). Mapping counts: the 47 read columns each have at least one mapping; for several of them mapped_source_count is below source_count (for example Calendar Date 1 of 2, Per Name Week 1 of 2, Revenue in Fact Revenue 4 of 5). That affects which sources supply the figure, not whether it is read from the database.

errors: 0 rows. The run was clean.

unparsed: 110 rows, in four kinds: unread_attribute 78, unread_element 15, unmodelled_type 15, unread_text 2. For the object types on this path, the gaps are display-name and description attributes of presentation columns and tables (PresentationColumn@hasDispName and PresentationColumn@hasDispDescription, 59 occurrences each), attributes of presentation hierarchies, and unread attributes of logical tables (13 occurrences) and logical table sources (12 occurrences). None of the gap rows concerns whether a presentation column is in its table. The nearest is PresentationHierarchy RefPresentationColumn@refId (17 occurrences), which concerns the columns shown in hierarchy levels, not the table's column list. The 13 logical-table and 12 logical-table-source gaps were not read one by one.

Watch-outs:

- W01: handled. 0 of 49 presentation columns has an empty logical_column_id; the 7 identifiers in the two formulas were all found.
- W02: handled. errors has 0 rows; the unparsed gaps on the path are listed above and none removes a presentation column from the count.
- W03: handled. derived_expr_refs was read one line at a time; each identifier was looked up and each was found.
- W04: does not apply. The question is about the subject area, not a report or a dashboard. The Web Catalog half was not supplied (manifest: "not paired: only the rpd half was supplied"), so the Web Catalog tables hold 0 rows.
- W06: handled. lineage was used as the second route; it has no row for the two formula columns, as the watch-out says.
- W07: does not apply. No query filtered lts_column_map on physical_column_id.
- W08: handled. Each calculated column was followed one level through derived_expr_refs; every column it names is mapped, not calculated, so there is no deeper level.
- W12: handled for this question. The variable PREFERRED_CURRENCY was found through the refs of Preferred Currency. No search for other uses of the variable was made, because the question does not ask for it.

Gaps that no Knowledge Base can show: whether a presentation column is hidden from users (the Knowledge Base carries no visibility setting for presentation columns); what a calculated figure means to the business; which currency the variable takes in use.

## Queries

Every query was run with `--knowledge samples/sampleapp/knowledge`, in this order.

Query 1 (tables and row counts):

```
python tools/kb.py sql "SELECT k.[table], k.rows, t.description FROM kb_tables k JOIN schema_tables t ON t.[table] = k.[table] WHERE k.kind = 'table' ORDER BY t.layer, k.[table]" --limit 100 --knowledge samples/sampleapp/knowledge
```

Query 2 (watch-outs for all tables):

```
python tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = '*'" --limit 50 --full --knowledge samples/sampleapp/knowledge
```

Query 3 (columns of presentation_subject_areas):

```
python tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'presentation_subject_areas' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/sampleapp/knowledge
```

Query 4 (watch-outs of presentation_subject_areas): 

```
python tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'presentation_subject_areas'" --full --knowledge samples/sampleapp/knowledge
```

Query 5 (columns of presentation_tables):

```
python tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'presentation_tables' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/sampleapp/knowledge
```

Query 6 (watch-outs of presentation_tables):

```
python tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'presentation_tables'" --full --knowledge samples/sampleapp/knowledge
```

Query 7 (columns of presentation_columns):

```
python tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'presentation_columns' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/sampleapp/knowledge
```

Query 8 (watch-outs of presentation_columns):

```
python tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'presentation_columns'" --full --knowledge samples/sampleapp/knowledge
```

Query 9 (columns of logical_columns):

```
python tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'logical_columns' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/sampleapp/knowledge
```

Query 10 (watch-outs of logical_columns):

```
python tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'logical_columns'" --full --knowledge samples/sampleapp/knowledge
```

Query 11 (columns of lineage):

```
python tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'lineage' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/sampleapp/knowledge
```

Query 12 (watch-outs of lineage):

```
python tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'lineage'" --full --knowledge samples/sampleapp/knowledge
```

Query 13 (columns of lts_column_map):

```
python tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'lts_column_map' ORDER BY CAST(position AS INTEGER)" --limit 80 --full --knowledge samples/sampleapp/knowledge
```

Query 14 (watch-outs of lts_column_map):

```
python tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table = 'lts_column_map'" --full --knowledge samples/sampleapp/knowledge
```

Query 15 (count of subject areas named Sample Sales):

```
python tools/kb.py sql "SELECT count(*) FROM presentation_subject_areas WHERE name = 'Sample Sales'" --knowledge samples/sampleapp/knowledge
```

Query 16 (all subject areas):

```
python tools/kb.py sql "SELECT row_id, name, business_model, implicit_fact_column_id, aliases FROM presentation_subject_areas" --limit 20 --knowledge samples/sampleapp/knowledge
```

Query 17 (presentation tables of Sample Sales):

```
python tools/kb.py sql "SELECT row_id, name, display_name FROM presentation_tables WHERE subject_area_id IN (SELECT row_id FROM presentation_subject_areas WHERE name = 'Sample Sales')" --limit 50 --knowledge samples/sampleapp/knowledge
```

Query 18 (count and empty links of presentation columns):

```
python tools/kb.py sql "SELECT count(*) AS all_rows, sum(logical_column_id = '') AS link_is_empty, count(DISTINCT row_id) AS distinct_ids FROM presentation_columns WHERE table_id IN (SELECT row_id FROM presentation_tables WHERE subject_area_id IN (SELECT row_id FROM presentation_subject_areas WHERE name = 'Sample Sales'))" --knowledge samples/sampleapp/knowledge
```

Query 19 (list of presentation columns):

```
python tools/kb.py sql "SELECT p.table_id, p.row_id, p.name, p.logical_column_id, p.override_logical_name FROM presentation_columns p WHERE p.table_id IN (SELECT row_id FROM presentation_tables WHERE subject_area_id IN (SELECT row_id FROM presentation_subject_areas WHERE name = 'Sample Sales')) ORDER BY p.table_id, p.name" --limit 100 --knowledge samples/sampleapp/knowledge
```

Query 20 (classify the 49 logical columns):

```
python tools/kb.py sql "WITH sa(id) AS (SELECT row_id FROM presentation_subject_areas WHERE name = 'Sample Sales'), t(id) AS (SELECT row_id FROM presentation_tables WHERE subject_area_id IN (SELECT id FROM sa)), pc(id, lc) AS (SELECT row_id, logical_column_id FROM presentation_columns WHERE table_id IN (SELECT id FROM t)) SELECT l.name, l.derived_expr_text <> '' AS has_formula, l.mapped_source_count, l.source_count, l.derived_expr_refs <> '' AS has_refs, l.is_measure, l.derived_expr_text_desc FROM pc JOIN logical_columns l ON l.row_id = pc.lc ORDER BY l.table_id, l.name" --limit 60 --full --knowledge samples/sampleapp/knowledge
```

Query 21 (the formula columns and their references):

```
python tools/kb.py sql "SELECT l.row_id, l.name, l.derived_expr_refs FROM logical_columns l WHERE l.derived_expr_text <> '' OR l.derived_expr_refs <> ''" --limit 50 --full --knowledge samples/sampleapp/knowledge
```

Query 22 (count of calculated logical columns in the whole Knowledge Base):

```
python tools/kb.py sql "SELECT count(*) AS calculated_logical_columns FROM logical_columns WHERE derived_expr_text <> ''" --knowledge samples/sampleapp/knowledge
```

Query 23 (rows in errors):

```
python tools/kb.py sql "SELECT count(*) AS rows_in_errors FROM errors" --knowledge samples/sampleapp/knowledge
```

Query 24 (rows in unparsed):

```
python tools/kb.py sql "SELECT count(*) AS unparsed_rows, sum(CASE WHEN kind LIKE '%presentation%' THEN 1 ELSE 0 END) AS presentation_kind FROM unparsed" --knowledge samples/sampleapp/knowledge
```

Query 25 (columns of unparsed):

```
python tools/kb.py sql "SELECT [column], meaning FROM schema WHERE [table] = 'unparsed' ORDER BY CAST(position AS INTEGER)" --limit 30 --full --knowledge samples/sampleapp/knowledge
```

Query 26 (the logical columns the formulas name, with their mappings):

```
python tools/kb.py sql "SELECT row_id, name, table_id, mapped_source_count FROM logical_columns WHERE row_id IN ('sampleapp::bmm::SAMPLESALES.Dim Products (Translated).PROD_DESC', 'sampleapp::bmm::SAMPLESALES.Dim Products.Prod Dsc', 'sampleapp::bmm::SAMPLESALES.Dim Products.Prod Key', 'sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (EUR)', 'sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (GBP)', 'sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue')" --limit 20 --knowledge samples/sampleapp/knowledge
```

Query 27 (the variable named by a formula):

```
python tools/kb.py sql "SELECT row_id, name FROM variables WHERE row_id LIKE '%PREFERRED_CURRENCY%'" --knowledge samples/sampleapp/knowledge
```

Query 28 (unparsed rows by kind):

```
python tools/kb.py sql "SELECT kind, count(*) AS n FROM unparsed GROUP BY kind ORDER BY n DESC" --limit 30 --knowledge samples/sampleapp/knowledge
```

Query 29 (unparsed rows by object type and kind):

```
python tools/kb.py sql "SELECT object_type, kind, count(*) AS n FROM unparsed GROUP BY object_type, kind ORDER BY n DESC" --limit 40 --knowledge samples/sampleapp/knowledge
```

Query 30 (unparsed rows of the object types on the path):

```
python tools/kb.py sql "SELECT count(*) AS n FROM unparsed WHERE object_type IN ('PresentationTable','PresentationColumn','LogicalColumn','LogicalTable','SubjectArea','Presentation','PresentationCatalog')" --knowledge samples/sampleapp/knowledge
```

Query 31 (unparsed rows naming presentation columns in their detail):

```
python tools/kb.py sql "SELECT count(*) AS n FROM unparsed WHERE detail LIKE '%ColumnFormula%' OR detail LIKE '%Presentation%'" --knowledge samples/sampleapp/knowledge
```

Query 32 (unparsed rows of the presentation object types):

```
python tools/kb.py sql "SELECT kind, object_type, detail, occurrences FROM unparsed WHERE object_type IN ('PresentationTable','PresentationHierarchy','PresentationCatalog') ORDER BY object_type, kind, detail" --limit 30 --full --knowledge samples/sampleapp/knowledge
```

Query 33 (second derivation: from the presentation columns through lineage):

```
python tools/kb.py sql "WITH pc(id) AS (SELECT p.row_id FROM presentation_columns p JOIN presentation_tables t ON t.row_id = p.table_id JOIN presentation_subject_areas s ON s.row_id = t.subject_area_id WHERE s.name = 'Sample Sales') SELECT (SELECT count(*) FROM pc) AS presentation_columns, (SELECT count(DISTINCT presentation_column_id) FROM lineage WHERE presentation_column_id IN (SELECT id FROM pc)) AS with_a_lineage_row, (SELECT count(DISTINCT presentation_column_id) FROM lineage WHERE presentation_column_id IN (SELECT id FROM pc) AND physical_column_id <> '') AS with_a_physical_column, (SELECT count(*) FROM pc WHERE id NOT IN (SELECT presentation_column_id FROM lineage)) AS with_no_lineage_row" --knowledge samples/sampleapp/knowledge
```

Query 34 (second derivation: from the formula columns forward to the presentation columns):

```
python tools/kb.py sql "SELECT p.row_id, p.name, p.table_id FROM logical_columns l JOIN presentation_columns p ON p.logical_column_id = l.row_id WHERE l.derived_expr_text <> '' ORDER BY p.row_id" --limit 20 --knowledge samples/sampleapp/knowledge
```

Query 35 (second derivation: Sample Sales columns with no lineage row):

```
python tools/kb.py sql "SELECT p.row_id, p.name FROM presentation_columns p JOIN presentation_tables t ON t.row_id = p.table_id JOIN presentation_subject_areas s ON s.row_id = t.subject_area_id WHERE s.name = 'Sample Sales' AND p.row_id NOT IN (SELECT presentation_column_id FROM lineage) ORDER BY p.row_id" --limit 20 --knowledge samples/sampleapp/knowledge
```

Query 36 (watch-outs of the tables touched and of all tables):

```
python tools/kb.py sql "SELECT watch_out_id, applies_to_table, watch_out FROM schema_watch_outs WHERE applies_to_table IN ('*', 'presentation_subject_areas', 'presentation_tables', 'presentation_columns', 'logical_columns', 'lineage', 'variables', 'unparsed', 'errors', 'lts_column_map')" --limit 50 --full --knowledge samples/sampleapp/knowledge
```

Query 37 (distinct column names of Sample Sales):

```
python tools/kb.py sql "SELECT count(DISTINCT p.name) AS distinct_names FROM presentation_columns p JOIN presentation_tables t ON t.row_id = p.table_id JOIN presentation_subject_areas s ON s.row_id = t.subject_area_id WHERE s.name = 'Sample Sales'" --knowledge samples/sampleapp/knowledge
```

Query 38 (manifest):

```
python tools/kb.py sql "SELECT [key], value FROM manifest" --limit 20 --full --knowledge samples/sampleapp/knowledge
```

## Open points

- Whether any of the 49 columns is hidden from users: the Knowledge Base carries no visibility setting for presentation columns. Someone who can open the repository in OBIEE Administration must confirm it.
- Columns that reports add to the subject area (calculations written inside a report): not counted. The Web Catalog half was not supplied, so analysis_columns holds 0 rows. Someone must extract the Web Catalog half to answer this.
- Display names: the export did not carry the display-name attributes of presentation columns (59 unread occurrences). Column counts are by presentation column; captions shown to users may differ.
- The 13 unread logical-table attributes and 12 unread logical-table-source attributes in unparsed were not read one by one for this question.
- What Prod Dsc (Translated) and Preferred Currency mean to the business, and which currency the variable PREFERRED_CURRENCY takes in use: not recorded in the Knowledge Base.
