# Notes for the summary
## overview: What report authors see
- Subject area "Pilot Sales" is built on the business model "Pilot Sales BM"; four report-author tables: Date (3 fields, "Dim Date"), Product (4, "Dim Product"), Region (2, "Dim Region"), Sales Facts (4, "Fact Sales") [kb:pilot-estate::pres::Pilot Sales].
- Counts as printed: 4 presentation tables, 13 columns, 3 measures, 4 business tables, 4 database tables with 18 columns and 3 keys, 3 business-model joins, 3 database joins, 1 drill path, 1 variable, 3 security rows, 5 reports on 1 dashboard, 62 kinds of source content not read.
- Estate "pilot-estate"; repository and catalog extracted; Knowledge Base extracted 2026-12-11T20:34:28Z, extractor 0.1.0 (manifest, no row identifier). Not examined: 62 kinds of source content (see gaps).
- Questions: none
## table-01-fact-sales: Business table Fact Sales
- Fact Sales: 4 columns, 3 measures (Cost, Revenue, Units Sold, all SUM), 1 field (Gross Margin, a formula Revenue minus Cost), one source "W_SALES_F", no keys recorded [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales].
- Source W_SALES_F: content filter quoted in the section; reads W_SALES_F and W_REGION_D (no column of W_REGION_D mapped), joins them INNER, MANY TO ONE on REGION_KEY [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table0.join0].
- Observation: the content filter of source W_SALES_F names the session variable PILOT_VIEWER_REGION and the role "Pilot Regional Viewer" [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F]; to set beside the sections Security and Values set per user or for the whole system.
- Observation: W_SALES_F reads W_REGION_D with no mapped column [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table1]; to set beside Database table W_REGION_D and Business table Dim Region.
- Questions: none
## table-02-dim-date: Business table Dim Date
- Dim Date: 3 fields (Month, Quarter, Year), no measures, one source "W_DATE_D" with one database table and no join; priority and level of detail not recorded [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.src.W_DATE_D].
- Key "Dim Date Key" is recorded as primary and made of the field Month alone [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.key.Dim Date Key].
- To check in a later part: whether the key of W_DATE_D on CAL_MONTH is the one the database table records (section Database table W_DATE_D).
- Questions: none
## table-03-dim-product: Business table Dim Product
- Dim Product: 4 fields (Brand, Pack Size, Product, Product Line), no measures, one source "W_PRODUCT_D" with one database table and no join [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D].
- Key "Dim Product Key" is recorded as primary and made of the field Product alone [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.key.Dim Product Key].
- To check in a later part: whether the key of W_PRODUCT_D on PRODUCT_NAME is the one the database table records (section Database table W_PRODUCT_D).
- Questions: none
## table-04-dim-region: Business table Dim Region
- Dim Region: 2 fields (Country, Region), no measures, one source "W_REGION_D" with one database table and no join [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.src.W_REGION_D].
- Key "Dim Region Key" is recorded as primary and made of the field Region alone [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.key.Dim Region Key].
- Observation: no field of Dim Region is mapped from REGION_KEY of W_REGION_D [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.src.W_REGION_D#map1]; to set beside the join on "W_REGION_D" ("REGION_KEY") in the source of Fact Sales [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table0.join0].
- To check in a later part: the database table W_REGION_D and its key (section Database table W_REGION_D).
- Questions: none
## dbtable-01-w-date-d: Database table W_DATE_D
- W_DATE_D (Pilot Warehouse.PILOT_DW, type none): 4 columns (DATE_KEY, CAL_YEAR, CAL_QUARTER, CAL_MONTH), 3 mapped by Dim Date, DATE_KEY mapped by none; key W_DATE_D_PK made of DATE_KEY; read by the source of Dim Date only [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D].
- Observation: DATE_KEY is the column the foreign key W_SALES_F_FK_DATE points at, and no field maps it [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.DATE_KEY]; to set beside the sources of Fact Sales (which read W_SALES_F and W_REGION_D only) and the joins.
- Finding candidate: the logical key of Dim Date is Month (CAL_MONTH) [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.key.Dim Date Key], while the physical key W_DATE_D_PK is DATE_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.key.W_DATE_D_PK]; to set beside each other.
- Questions: none yet
## dbtable-02-w-product-d: Database table W_PRODUCT_D
- W_PRODUCT_D (Pilot Warehouse.PILOT_DW, type none): 5 columns (PRODUCT_KEY, PRODUCT_LINE, BRAND_NAME, PRODUCT_NAME, PACK_SIZE), 4 mapped by Dim Product, PRODUCT_KEY mapped by none; key W_PRODUCT_D_PK made of PRODUCT_KEY; read by the source of Dim Product only [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D].
- Observation: PRODUCT_KEY is the column the foreign key W_SALES_F_FK_PRODUCT points at, and no field maps it [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.PRODUCT_KEY]; to set beside the sources of Fact Sales (which read W_SALES_F and W_REGION_D only) and the joins.
- Finding candidate: the logical key of Dim Product is Product (PRODUCT_NAME) [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.key.Dim Product Key], while the physical key W_PRODUCT_D_PK is PRODUCT_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.key.W_PRODUCT_D_PK]; to set beside each other.
- Questions: none yet
## dbtable-03-w-region-d: Database table W_REGION_D
- W_REGION_D (Pilot Warehouse.PILOT_DW, type none): 3 columns (REGION_KEY, REGION_NAME, COUNTRY_NAME), 2 mapped by Dim Region, REGION_KEY mapped by none; key W_REGION_D_PK made of REGION_KEY; read by the source of Dim Region, and joined (no mapped column) by the source of Fact Sales [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D].
- Observation: REGION_KEY is the column of the foreign key W_SALES_F_FK_REGION and of the join in the source of Fact Sales; no field of Dim Region maps it [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.REGION_KEY]. Already set beside in the note of Dim Region.
- Questions: none yet
## dbtable-04-w-sales-f: Database table W_SALES_F
- W_SALES_F (Pilot Warehouse.PILOT_DW, type none): 6 columns (DATE_KEY, PRODUCT_KEY, REGION_KEY, SALES_AMT, UNITS_SOLD, COST_AMT), 3 mapped by Fact Sales, the three keys mapped by none; no key recorded; three foreign keys (to W_DATE_D, W_PRODUCT_D, W_REGION_D); read by the source of Fact Sales [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F].
- Finding candidate: the source of Fact Sales reads W_SALES_F and W_REGION_D only [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table0] [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table1], while the foreign keys W_SALES_F_FK_DATE and W_SALES_F_FK_PRODUCT lead to W_DATE_D and W_PRODUCT_D [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.DATE_KEY]; check against the business-model joins in the section How the tables relate.
- Questions: none yet
## joins: Joins: how the tables relate
- Business-model joins: Fact Sales (0..n) to Dim Date, Dim Product and Dim Region (1..1 each), all Inner [kb:pilot-estate::bmm::joins.Fact Sales - Dim Date] [kb:pilot-estate::bmm::joins.Fact Sales - Dim Product] [kb:pilot-estate::bmm::joins.Fact Sales - Dim Region].
- Database foreign keys: W_SALES_F_FK_DATE, W_SALES_F_FK_PRODUCT, W_SALES_F_FK_REGION, from W_SALES_F to W_DATE_D, W_PRODUCT_D, W_REGION_D; cardinality not recorded [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.W_SALES_F_FK_DATE].
- Finding candidate: the source of Fact Sales reads W_SALES_F and W_REGION_D only, so the foreign keys to W_DATE_D and W_PRODUCT_D are not used by that source; raised as open question Q1 (answer needed, not yet a finding).
- Questions: Q1 are the foreign keys from W_SALES_F to W_DATE_D and W_PRODUCT_D used by the Fact Sales source
## hierarchies: Drill paths
- Drill path "Date Hierarchy" of Pilot Sales BM: levels Year (5 members, key Year Key), Quarter (20, Quarter Key), Month (60, Month Key); all primary and drill-down true, chronological key not recorded; top level Year; offered to report authors in the presentation table Date [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy].
- Observation: the level key of Month is "Dim Date"."Month" [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Month.key.Month Key], the same column as the logical key of Dim Date [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.key.Dim Date Key]; to set beside the physical key of W_DATE_D.
- Questions: none
## variables: Values set per user or for the whole system
- Session variable PILOT_VIEWER_REGION, default 'All Regions', set by init block "Pilot Viewer Region" (session, enabled, refresh 0); query reads PILOT_DW.W_REGION_ACCESS, which is not among the subject area's database tables [kb:pilot-estate::var::init.Pilot Viewer Region].
- Names used and not defined in the repository: ROLES (security rule and source W_SALES_F), USER (init block) (no row identifier).
- Observation: PILOT_VIEWER_REGION is used in the content filter of source W_SALES_F [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F]; already set beside in the note of Fact Sales.
- Questions: Q2 what PILOT_VIEWER_REGION holds at run time and whether W_REGION_ACCESS holds the rows; Q3 whether ROLES and USER are set by OBIEE itself or outside the repository
## security: Security
- One row filter on source W_SALES_F of Fact Sales, quoted in the section; it tests the role Pilot Regional Viewer through ROLES and compares REGION_NAME with PILOT_VIEWER_REGION [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#filter].
- One permission: read on subject area "Pilot Sales", privilege package Pilot Viewer Package, held by Pilot Regional Viewer [kb:pilot-estate::sec::obj.Pilot Viewer Read.o0]; the role has query privilege "Pilot Viewer Query Limits" [kb:pilot-estate::sec::pkg.Pilot Viewer Package.q0]; role guid not recorded.
- Observation: the row filter's text is the same as the content filter of source W_SALES_F in Fact Sales [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F]; both are quoted exactly from their printouts.
- Questions: none new (Q2 and Q3 cover the variables and ROLES)
## reports-01-sales-overview: Reports on dashboard "sales overview"
- Dashboard "sales overview": page 0 "monthly" places revenue by month and margin by month and the prompt /shared/Pilot Sales/Prompts/Year Prompt; page 1 "by product" places revenue by product and units by region [kb:pilot-estate::cat::pilot sales/_portal/sales overview/dashboard layout].
- Report "margin by month": calculation column c4 "Margin %" with the formula `("Sales Facts"."Revenue" - "Sales Facts"."Cost") / "Sales Facts"."Revenue" * 100`, not linked to a presentation column [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.4]; its column c3 "Sales Facts"."Gross Margin" is computed, not sourced [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.3].
- Observation: "Sales Facts"."Gross Margin" is used by a report as a computed, not sourced column [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.3]; to set beside the field Gross Margin of Fact Sales (mapped in 0 of 1 sources).
- Report "revenue by month" filters `"Region"."Country"` equal to Freedonia [kb:pilot-estate::cat::pilot sales/reports/revenue by month#f0.3]; a fixed value in a report, stated as recorded.
- Questions: none new
## reports-02-reports: Reports not placed on a dashboard
- Report "quarterly revenue draft" (catalog folder pilot sales/reports, no dashboard places it): columns Date Year, Date Quarter, Sales Facts Revenue; no filter, no prompt [kb:pilot-estate::cat::pilot sales/reports/quarterly revenue draft].
- Questions: none
## gaps: What the export did not capture
- No error about an object of this subject area. Unread source content: 62 rows, 321 occurrences over the whole estate (manifest and totals; no row identifier). Two unmodelled object types left out: QueryPrivilege (1) and a report view type (1) (no row identifier).
- Unread attribute InitBlock@connectionPoolRef (x1): named and counted only (no row identifier).
- Questions: none
## review
- Correction (table-01-fact-sales): priority group caveat added; "no priority between sources" removed; no longer: Fact Sales has one source, so no priority between sources applies; supersedes the note "Fact Sales: 4 columns, 3 measures".
- Correction (table-02-dim-date): priority caveat added; physical key stated, no longer: whether that is the intended key is checked; supersedes no note.
- Correction (table-03-dim-product): priority caveat added; physical key stated; supersedes no note.
- Correction (table-04-dim-region): priority caveat added; marker added to REGION_KEY statement; supersedes no note.
- Correction (dbtable-01-w-date-d): "No other source reads this table" now reads "No other source of this subject area reads this table"; supersedes no note.
- Correction (dbtable-02-w-product-d): same wording correction; supersedes no note.
- Correction (dbtable-04-w-sales-f): key sentence reduced to the printout's words; supersedes no note.
- Correction (hierarchies): counts as printed; the sentence about Dim Date's drill path removed; supersedes the note "Drill path Date Hierarchy of Pilot Sales BM".
- Correction (reports-01-sales-overview): column c4 has no lineage, no match and no source state recorded; "revenue by month" filter has two parts; supersedes no note.
- Correction (summary): row filter stated by its text only; margin calculation link stated as no link recorded.
- Correction (_findings): F1 names the physical columns DATE_KEY, PRODUCT_KEY, REGION_KEY and the logical fields Month, Product, Region; no longer: surrogate key columns; supersedes no note.
- Correction (dbtable-03-w-region-d): Read by now points to the Fact Sales section for the join, without the other unit's facts; supersedes no note.
