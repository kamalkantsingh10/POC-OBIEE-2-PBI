# Notes for the summary
## Overview of Sample Sales
- Estate "sampleapp"; Knowledge Base extracted 2026-12-11T00:00:00Z (extractor 0.1.0). Subject area built on business model SAMPLESALES, implicit measure "Fact Target"."Revenue" [kb:sampleapp::pres::Sample Sales]
- Six presentation tables; Dim Time shows the name VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time) [kb:sampleapp::pres::Sample Sales.Dim Time]
- Web Catalog not extracted: reports and dashboards not examined (counts: 0 reports, 0 dashboards)
- Questions: none
## table-01-fact-revenue: Fact Revenue
- Fact Revenue has 9 measures and 13 fields shown or hidden of 22 columns, from 5 sources [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue]; no key is recorded for it [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue].
- Revenue (EUR), (GBP), (INR) are the column REVENUE multiplied by 0.76, 0.62, 54.68 in "SAMP_REVENUE_F" and unmultiplied in "Aggregate Revenue" [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map14].
- Only "Aggregate Revenue" records a priority group (1) [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue].
- Preserve is mapped from the query-defined table FactCrossJoin, type select [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.FactCrossJoin#table0].
- Observation: the source "SAMP_REVENUE_F" of Fact Revenue names levels "Sales Rep Hierarchy", "Dim Time Detail", "Office Detail" and "Product Detail" [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F]; to set beside the sources of Fact Target and the drill paths.
- Questions: Q1 what Revenue (EUR), (GBP), (INR) hold and why multiplied in one source only; Q2 which source is used when none records a priority group; Q3 what FactCrossJoin holds
## table-02-fact-target: Fact Target
- Fact Target has 2 measures, Revenue and Units, both summed and both writeable, from 1 source SAMP_TARGETS_F [kb:sampleapp::bmm::SAMPLESALES.Fact Target]; no key is recorded.
- Observation: the source "SAMP_TARGETS_F" of Fact Target names the levels Dim Time Detail, Office Detail and Product Detail and no level of "Sales Rep Hierarchy" [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F]; to set beside the source "SAMP_REVENUE_F" of Fact Revenue, which names "Sales Rep Hierarchy" [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F].
- Questions: Q4 what Revenue and Units of Fact Target hold and what happens to typed values
## table-03-dim-offices: Dim Offices
- Dim Offices has 10 columns, no measures, and one key SAMP_OFFICES_D_Key on "Office Key" [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.key.SAMP_OFFICES_D_Key]; source SAMP_OFFICES_D reads one table [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#table0].
- Questions: none
## table-04-dim-products: Dim Products
- Dim Products has 12 columns, no measures, and primary key SAMP_PRODUCTS_D_Key on "Prod Key" [kb:sampleapp::bmm::SAMPLESALES.Dim Products.key.SAMP_PRODUCTS_D_Key]; source SAMP_PRODUCTS_D reads one table [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#table0].
- Questions: Q5 which language WEBLANGUAGE holds for a user
## table-05-dim-products-translated: Dim Products (Translated)
- Dim Products (Translated) is a lookup table with 3 columns and a key PK_PROD_TRANS1 on PROD_KEY, LANG_ID [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).key.PK_PROD_TRANS1]; source SAMP_PRODUCTS_D_TRANSLATION reads one table.
- Questions: none
## table-06-dim-sales-rep: Dim Sales Rep
- Dim Sales Rep has 5 fields, all shown, from one source "LTS Employee" that reads EMPLOYEE and EMP_PARENT_CHILD and joins them in two rows (the joins as printed) [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#table0.join0]; key EMP_ID [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.key.EMP_ID].
- Questions: Q6 what the distance in EMP_PARENT_CHILD counts
## table-07-dim-time: Dim Time
- Dim Time has 6 fields, all shown, key SAMP_TIME_DAY_D_Key on "Calendar Date" [kb:sampleapp::bmm::SAMPLESALES.Dim Time.key.SAMP_TIME_DAY_D_Key]; two sources "LTS Time Day" and "LTS Time Month", each reading one table.
- Questions: none
## dbtable-01-employee: Database table EMPLOYEE
- EMPLOYEE has 4 columns, all mapped, and one key EMP_ID on EMP_ID [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE]; read by source LTS Employee of Dim Sales Rep (listed without a row identifier).
- Questions: none
## dbtable-02-emp-parent-child: Database table EMP_PARENT_CHILD
- EMP_PARENT_CHILD has 4 columns, 1 mapped (DISTANCE), and one key EMP_PARENT_CHILD_Key on MEMBER_KEY [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD]; relationship table of the parent-child hierarchy; read by LTS Employee of Dim Sales Rep (listed without a row identifier).
- Questions: Q6 is raised in its Dim Sales Rep unit; see the section Dim Sales Rep
## dbtable-03-factcrossjoin: Database table FactCrossJoin
- FactCrossJoin is a query kept in the repository (type select), one column Preserve, no key, read by source FactCrossJoin of Fact Revenue (listed without a row identifier); its SQL is `select 1 Preserve from dual` [kb:sampleapp::phys::xe.SAMPLESALES.FactCrossJoin.def.DefaultMulDB].
- Settles Q3: the query recorded for FactCrossJoin is `select 1 Preserve from dual` [kb:sampleapp::phys::xe.SAMPLESALES.FactCrossJoin.def.DefaultMulDB]
- Questions: none
## dbtable-04-samp-offices-d: Database table SAMP_OFFICES_D
- SAMP_OFFICES_D has 10 columns, all mapped by Dim Offices, and one key SAMP_OFFICES_D_Key on OFFICE_KEY [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D.key.SAMP_OFFICES_D_Key]; read by source SAMP_OFFICES_D of Dim Offices (listed without a row identifier).
- Questions: none
## dbtable-05-samp-products-d: Database table SAMP_PRODUCTS_D
- SAMP_PRODUCTS_D has 11 columns, all mapped by Dim Products, and one key SAMP_PRODUCTS_D_Key on PROD_KEY [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D.key.SAMP_PRODUCTS_D_Key]; read by source SAMP_PRODUCTS_D of Dim Products (listed without a row identifier).
- Questions: none
## dbtable-06-samp-products-d-translation: Database table SAMP_PRODUCTS_D_TRANSLATION
- SAMP_PRODUCTS_D_TRANSLATION has 3 columns, all mapped by Dim Products (Translated), and one key PK_PROD_TRANS1 on LANG_ID, PROD_KEY [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.key.PK_PROD_TRANS1]; read by its lookup source (listed without a row identifier).
- Questions: none
## dbtable-07-samp-revenue-a: Database table SAMP_REVENUE_A
- SAMP_REVENUE_A has 5 columns, all mapped by Fact Revenue, and no key recorded [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.def.DefaultMulDB]; read by source Aggregate Revenue (listed without a row identifier).
- Questions: none
## dbtable-08-samp-revenue-a-mth: Database table SAMP_REVENUE_A_MTH
- SAMP_REVENUE_A_MTH has 4 columns, all mapped by Fact Revenue, no key recorded [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH]; read by source Aggregate Revenue By Month (listed without a row identifier).
- Questions: none
## dbtable-09-samp-revenue-a-yr: Database table SAMP_REVENUE_A_YR
- SAMP_REVENUE_A_YR has 4 columns, all mapped by Fact Revenue, no key recorded [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR]; its foreign key points at SAMP_TIME_MTH_D (CAL_YEAR) [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.BILL_YEAR_KEY].
- Questions: Q7 why the year key foreign key points at SAMP_TIME_MTH_D
## dbtable-10-samp-revenue-f: Database table SAMP_REVENUE_F
- SAMP_REVENUE_F has 12 columns, all mapped by Fact Revenue, no key recorded [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F]; read by source SAMP_REVENUE_F of Fact Revenue (listed without a row identifier).
- Observation: the foreign key SAMP_REVENUE_F_FKey#3 links BILL_DAY_DT to SAMP_TIME_DAY_D CALENDAR_DATE [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.BILL_DAY_DT]; set beside the foreign key SAMP_REVENUE_A_YR_Foreign Key, which points at SAMP_TIME_MTH_D.
- Questions: none
## dbtable-11-samp-targets-f: Database table SAMP_TARGETS_F
- SAMP_TARGETS_F has 5 columns, all mapped by Fact Target, no key recorded [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F]; read by source SAMP_TARGETS_F of Fact Target (listed without a row identifier).
- Questions: none
## dbtable-12-samp-time-day-d: Database table SAMP_TIME_DAY_D
- SAMP_TIME_DAY_D has 14 columns, 6 mapped by Dim Time, and one key SAMP_TIME_DAY_D_Key on CALENDAR_DATE [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.key.SAMP_TIME_DAY_D_Key]; read by LTS Time Day of Dim Time (listed without a row identifier).
- Questions: none
## dbtable-13-samp-time-mth-d: Database table SAMP_TIME_MTH_D
- SAMP_TIME_MTH_D has 36 columns, 4 mapped by Dim Time, and two keys: SAMP_TIME_MTH_D_Key on MTH_KEY [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.key.SAMP_TIME_MTH_D_Key] and SAMP_TIME_MTH_D_Key#1 on CAL_YEAR [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.key.SAMP_TIME_MTH_D_Key#1]; read by LTS Time Month of Dim Time (listed without a row identifier).
- Questions: none
## joins: How the tables relate
- Business-model joins: 7, all Inner, e.g. Dim Time (0..1) to Fact Revenue (0..n) [kb:sampleapp::bmm::joins.Relationship_2004:11091353928666]; database joins: 3 complex joins from FactCrossJoin, all ONE TO ONE with `1=1`, and 14 foreign keys [kb:sampleapp::phys::joins.Complex Join].
- Questions: none
## hierarchies: Drill paths
- Four drill paths, all offered to report authors: Office Hierarchy (5 levels), Products Hierararchy (5), Sales Rep Hierarchy (parent-child, 2 levels, presentation hierarchy with no level), Time Hierarchy (7 levels, time dimension) [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Sales Rep Hierarchy].
- Observation: the parent-child drill path Sales Rep Hierarchy is offered with 0 presentation levels, while its logical dimension has levels Total and Detail [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy.Detail]; set beside the sources of Fact Revenue, which name its Detail level [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F].
- Questions: none
## variables: Values set per user or for the whole system
- PREFERRED_CURRENCY is a session variable with default 'gc1' and security mask 2, set by init block initBlockPrefCurrency [kb:sampleapp::var::PREFERRED_CURRENCY]; the init query is `select 'VALUEOF(NQ_SESSION.PREFERED_CURRENCY)' from dual` [kb:sampleapp::var::init.initBlockPrefCurrency].
- Nine names used by name and not defined in the repository, among them WEBLANGUAGE (see Dim Products) and the seven CN_Sample_Sales_Dim_Time names (no row identifier).
- Questions: Q8 what PREFERRED_CURRENCY holds at run time; Q9 where the display-name variables of Dim Time hold their values
## security: Security
- No row filter; six permissions, of which four are read/write on Fact Target columns with no role recorded; one role BI Author Role holds a write package and a query privilege [kb:sampleapp::sec::pkg.PrivPack_4209:18101355661677.q0].
- Questions: none
## reports: Reports built on this subject area
- No Web Catalog half: reports and dashboards not examined; counts 0 [kb:sampleapp::pres::Sample Sales] (no row identifier for the statement).
- Questions: none
## gaps: What the export did not capture
- Errors: none about this subject area; 95 kinds of content not read (1769 occurrences) [kb:sampleapp::phys::xe.SAMPLESALES] (counts, no row identifier).
- Questions: none
## review
- Correction (overview): the reports and dashboards statement is stated without a marker, as listed in the unit without a row identifier; no longer: "Web Catalog half ... examined [kb:sampleapp::pres::Sample Sales]"; supersedes the note "Web Catalog not extracted: reports and dashboards not examined"
- Correction (_summary): Reports and dashboards row has no marker (manifest, no row identifier); no longer: the same row citing the subject area marker
- Correction (dbtable-09-samp-revenue-a-yr): SAMP_TIME_MTH_D is named by the key; it is not recorded as a monthly time table; no longer: "is recorded as the monthly time table"; supersedes the note "its foreign key points at SAMP_TIME_MTH_D (CAL_YEAR)"
- Correction (variables): the display names of Dim Time's table and six fields use seven CN_Sample_Sales_Dim_Time names; no longer: "seven names of the fields"; supersedes no note
- Correction (table-06-dim-sales-rep): added: the field Distance is mapped from EMP_PARENT_CHILD.DISTANCE, and what the distance counts is not recorded [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map4]; supersedes no note
