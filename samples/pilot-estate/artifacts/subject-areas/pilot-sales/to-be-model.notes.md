# Notes

## Settings read in step 1 (for the opening)
- Team rules: custom_instructions/to-be-design.md, last changed 2026-12-12. Set: scope (reporting only, gold always there, whole subject area); reporting views named vw_ + OBIEE table name in lower case without schema, columns named in lower case; views read gold names from gold-names.csv; heavy logic (six rules) goes to Data Engineering, settled with the architects. Not set yet: target platform (service, table format, where views live, Power BI read mode), types (words for money, keys), semantic model names (general practice 17 applies: OBIEE presentation names).
- Build settings: custom_instructions/semantic-layer.md, last changed 2026-12-12. Its build settings are marked pilot values, not the team's answers. Storage mode is therefore not settled by the team (to-be-design.md: "How Power BI reads the views ... Not set yet"): open question. Modelling conventions: all Not set yet, so general practices hold.
- Gold names: 22 rows of gold-names.csv (tables and columns). 18 filled in. 4 empty: W_REGION_D (table and REGION_KEY, REGION_NAME, COUNTRY_NAME). Views for them read "gold name: missing".
- As-is: artifacts/subject-areas/pilot-sales/as-is.md, line 1 "Status: reviewed 2026-12-11 ...". Knowledge Base extracted_at: 2026-12-11T22:26:40Z.
- used: tabs 2 (sales overview monthly, sales overview by product); used_rows 207 of slice_rows 220; presentation columns used 12 of 13 (Product Pack Size is not used by a tab).
- Units: 16, rows to cover 74, used 73.

## overview: What this design covers
- Four presentation tables, all used by a tab: Date (3 columns), Product (4), Region (2), Sales Facts (4) [kb:pilot-estate::pres::Pilot Sales.Date] and the others as in part 0001.
- Implicit fact column: none recorded [kb:pilot-estate::pres::Pilot Sales]
- Items: none
- Decision: none
- Questions: none

## dbtable-01-w-date-d: Database table W_DATE_D
- Database table W_DATE_D in Pilot Warehouse.PILOT_DW, 4 columns, key W_DATE_D_PK on DATE_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.key.W_DATE_D_PK]. Gold: dim_calendar; columns date_key, calendar_year, calendar_quarter, calendar_month (gold-names.csv).
- Items: T01 vw_w_date_d (4 columns, C01 to C04); key: date_key, primary key not stated; read by Dim Date
- Decision: none
- Questions: none

## dbtable-02-w-product-d: Database table W_PRODUCT_D
- Database table W_PRODUCT_D in Pilot Warehouse.PILOT_DW, 5 columns, key W_PRODUCT_D_PK on PRODUCT_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.key.W_PRODUCT_D_PK]. Gold: dim_product; columns product_key, product_line, brand_name, product_name, pack_size (gold-names.csv).
- Items: T02 vw_w_product_d (5 columns, C01 to C05); key: product_key, primary key not stated; read by Dim Product
- Decision: none
- Questions: none

## dbtable-03-w-region-d: Database table W_REGION_D
- Database table W_REGION_D in Pilot Warehouse.PILOT_DW, 3 columns, key W_REGION_D_PK on REGION_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.key.W_REGION_D_PK]. Gold names: missing for the table and all columns (gold-names.csv rows empty).
- Items: T03 vw_w_region_d (3 columns, C01 to C03); key: region_key, primary key not stated; read by Dim Region and Fact Sales (join)
- Decision: none
- Questions: none (the missing gold names go into the one question "Gold names to fill in" after the last unit)

## dbtable-04-w-sales-f: Database table W_SALES_F
- Database table W_SALES_F in Pilot Warehouse.PILOT_DW, 6 columns, no key recorded [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F]. Gold: fact_sales; columns date_key, product_key, region_key, sales_amount, quantity_sold, cost_amount (gold-names.csv).
- Items: T04 vw_w_sales_f (6 columns, C01 to C06); key: missing; read by Fact Sales; links to T01, T02, T03
- Decision: none
- Questions: Q1 key of W_SALES_F

## table-01-fact-sales: Logical table "Fact Sales"
- Model table Fact Sales, Reads: T04, Date table: no. One source W_SALES_F (content filter and inner join to W_REGION_D inside it, both as recorded). Keys not recorded.
- Items: M01 Cost; M02 Gross Margin (calculated from M03 and M01); M03 Revenue; M04 Units Sold. Fields that are not measures: none.
- Decision: content filter with ROLES and PILOT_VIEWER_REGION (per-user values) and the join inside the source. Q2 and Q3.
- Questions: Q2 content filter of source W_SALES_F (where and per-user value); Q3 join inside source W_SALES_F to W_REGION_D
- Columns of the view used by the measures: sales_amt (M03), units_sold (M04), cost_amt (M01). Hidden in the model: yes (proposal; numeric fact columns do not add up by themselves).

## table-02-dim-date: Logical table "Dim Date"
- Model table Dim Date, Reads: T01, Date table: yes (marking is Q4). Key Dim Date Key on Month alone (as recorded). Fields: Year (T01.C02), Quarter (T01.C03), Month (T01.C04). No measures.
- Items: none (no new identifier; the fields are carried by T01)
- Decision: the date column and one row per day (Q4)
- Questions: Q4 date column of Dim Date, one row per day, sort order of Month and Quarter

## table-03-dim-product: Logical table "Dim Product"
- Model table Dim Product, Reads: T02, Date table: no. Key Dim Product Key on Product name alone (as recorded); relationships proposed on product_key (T02.C01). Fields: Brand (T02.C03), Pack Size (T02.C05, not used by a tab), Product (T02.C04), Product Line (T02.C02). No measures.
- Items: none
- Decision: none
- Questions: none

## table-04-dim-region: Logical table "Dim Region"
- Model table Dim Region, Reads: T03, Date table: no. Key Dim Region Key on Region name alone (as recorded); relationship to Fact Sales on region_key (T03.C01). Fields: Country (T03.C03), Region (T03.C02). No measures.
- Items: none
- Decision: none
- Questions: none

## joins: Joins: how the tables relate
- Physical foreign keys, each as R item: R01 T04.C01 to T01.C01 (DATE_KEY), R02 T04.C02 to T02.C01 (PRODUCT_KEY), R03 T04.C03 to T03.C01 (REGION_KEY). Cardinality and direction not printed: missing; proposal many to one, single direction, from the dimension to the fact, held until Q5 (R01, R02) or Q3 (R03).
- Business-model joins: Fact Sales to Dim Date, Dim Product, Dim Region, each Inner, carried by R01, R02, R03.
- Items: R01 (fact to Dim Date), R02 (fact to Dim Product), R03 (fact to Dim Region)
- Decision: whether the fact relates to Dim Date and Dim Product (Q5); the join inside the source (Q3)
- Questions: Q5 fact to Dim Date and Dim Product, as-is document question Q1

## hierarchies: Hierarchies
- H01 Date Hierarchy (Year, Quarter, Month; levels on Dim Date, from T01.C02, T01.C03, T01.C04). Used by a tab: yes. Member counts as recorded: 5, 20, 60. Built on the date table: waits for Q4.
- Items: H01 Date Hierarchy
- Decision: none beyond Q4
- Questions: none new

## security: Security
- S01 row filter on the source W_SALES_F of Fact Sales (the condition with ROLES and PILOT_VIEWER_REGION): proposal and DAX none until Q2.
- S02 read permission on Pilot Sales held by Pilot Regional Viewer: a decision (Q6), DAX none until Q6.
- Query privilege of Pilot Regional Viewer under "Also in this unit" (not an S item).
- Items: S01 (row filter), S02 (read permission)
- Questions: Q6 who may read Pilot Sales, and whether the model restricts it as OBIEE does

## variables: Values set per user or for the whole system
- PILOT_VIEWER_REGION: session variable, default 'All Regions', init block "Pilot Viewer Region" reads PILOT_DW.W_REGION_ACCESS (not in the subject area). Used by S01 and the source's content filter. Decision: Q2.
- ROLES and USER used by name, not defined in the repository (as-is Q3).
- Items: none (variables carry no identifier)
- Questions: none new (Q2 covers)

## reports-01-sales-overview: Reports on dashboard "sales overview"
- M05 Margin %: report calculation of the report "margin by month" (column 4), on the tab monthly. Formula (Revenue - Cost) / Revenue * 100, as recorded. Proposal with DAX DIVIDE([Gross Margin],[Revenue]) * 100, format #,0.0.
- Items: M05 Margin %
- Decision: none
- Questions: none

## reports-02-reports: Reports in catalog folder "pilot sales/reports" that no dashboard places
- Nothing required (0 rows). One report, "quarterly revenue draft", on no tab; no calculation column.
- Items: none
- Questions: none

## gaps: What this design could not see
- No errors about objects of this subject area. Unread content: 62 rows, 321 occurrences (manifest totals). Two unmodelled types: QueryPrivilege (1), report view (1).
- Items: none
- Questions: none

## Step 5 questions
- Q7 Gold names to fill in (W_REGION_D: table and three columns empty; 18 of 22 rows filled).
- Q8 Storage mode (team's rules: Not set yet; semantic-layer.md Import is a pilot value).

## review
- Correction (table-01-fact-sales): Gross Margin is the one logical column of Fact Sales that OBIEE does not treat as a measure; it is a formula calculated from other logical columns [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Gross Margin]; no longer: "Fields that are not measures: none"; supersedes: to be matched
- Correction (table-01-fact-sales): the keys of Fact Sales are not recorded [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales]; removed, the printout does not say it: "The keys of the new fact are carried by the relationships"; supersedes: to be matched
- Correction (table-02-dim-date): the key of W_DATE_D is set out in T01 (a pointer; the key is recorded in dbtable-01-w-date-d); no longer: "The physical key of W_DATE_D is on DATE_KEY"; supersedes: to be matched
- Correction (table-03-dim-product): the key of W_PRODUCT_D is set out in T02 (a pointer; the key is recorded in dbtable-02-w-product-d); no longer: "The physical key of W_PRODUCT_D is on PRODUCT_KEY"; supersedes: to be matched
- Correction (table-04-dim-region): the key of W_REGION_D is set out in T03 (a pointer; the key is recorded in dbtable-03-w-region-d); no longer: "The physical key of W_REGION_D is on REGION_KEY"; supersedes: to be matched
- Correction (reports-01-sales-overview): what OBIEE gives when the revenue of "margin by month" is zero is missing, not recorded in the export; no longer: "A zero revenue gives an empty value"; supersedes: to be matched
- Correction (reports-02-reports): the columns of "quarterly revenue draft" are Date Year, Date Quarter and Sales Facts Revenue; no tab use is claimed through other reports; no longer: "which a tab uses through other reports"; supersedes: to be matched
- Correction (joins): no cardinality or direction is proposed yet: R01 and R02 wait for Q5, and R03 waits for Q3; no longer: "proposal many to one, single direction, from the dimension to the fact, held until Q5 (R01, R02) or Q3 (R03)"; supersedes: to be matched
- Correction (table-01-fact-sales) supersedes the note "Items: M01 Cost; M02 Gross Margin"
- Correction (table-01-fact-sales) supersedes no note
- Correction (table-02-dim-date) supersedes no note
- Correction (table-03-dim-product) supersedes no note
- Correction (table-04-dim-region) supersedes no note
- Correction (reports-01-sales-overview) supersedes no note
- Correction (reports-02-reports) supersedes no note
- Correction (joins) supersedes the note "Physical foreign keys, each as R item"
