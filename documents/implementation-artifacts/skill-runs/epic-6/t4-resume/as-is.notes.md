# Notes for the summary

## overview: What report authors see
- Estate sampleapp; Knowledge Base extracted at 2026-12-11T00:00:00Z; only the repository half (rpd) was extracted: the estate has no Web Catalog half, so reports and dashboards were not examined (the manifest; no row identifier).
- Sample Sales is built on the business model SAMPLESALES; report authors see 6 tables with 49 fields, 8 of them measures; the measure used when a query names none is "Fact Target"."Revenue" [kb:sampleapp::pres::Sample Sales].
- The name shown for the table Dim Time is a formula that reads CN_Sample_Sales_Dim_Time [kb:sampleapp::pres::Sample Sales.Dim Time].
- Observation: the displayed name of Dim Time reads the name CN_Sample_Sales_Dim_Time [kb:sampleapp::pres::Sample Sales.Dim Time]; to set beside what the variables unit says about that name.
- Questions: Q1 what name report authors see for the table Dim Time

## table-02-fact-target: Fact Target
- Fact Target holds two measures, Revenue and Units, both summed, both from the database table SAMP_TARGETS_F [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F].
- Both measures are writeable: users can type values in [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Revenue] [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Units].
- Observation: the level of detail of the source "SAMP_TARGETS_F" names no level of "Sales Rep Hierarchy" [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F]; to set beside the sources of Fact Revenue.
- Questions: Q2 what the target measures hold and what happens to typed values

## table-05-dim-products-translated: Dim Products (Translated)
- Dim Products (Translated) is marked as a lookup table; its 3 columns LANG_ID, PROD_DESC, PROD_KEY are not shown to report authors; its key PK_PROD_TRANS1 is PROD_KEY with LANG_ID [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated)].
- It reads the database table SAMP_PRODUCTS_D_TRANSLATION [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).src.SAMP_PRODUCTS_D_TRANSLATION].
- Observation: the table is a lookup table that no field of its own shows [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated)]; to set beside the formula of a column of Dim Products that reads it.
- Questions: Q3 which fields read the lookup table and for which languages

## dbtable-01-employee: Database table EMPLOYEE
- EMPLOYEE has 4 columns, all mapped by Dim Sales Rep; its key EMP_ID is the column EMP_ID; it is read by the source "LTS Employee" of Dim Sales Rep [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE].
- Only EMP_ID has nullable not stated; the other three columns are nullable [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE.EMP_ID].
- Questions: none

## dbtable-02-emp-parent-child: Database table EMP_PARENT_CHILD
- EMP_PARENT_CHILD: 4 columns; key EMP_PARENT_CHILD_Key on MEMBER_KEY; read by the source "LTS Employee" of Dim Sales Rep [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD]
- Relationship table of a parent-child hierarchy: member column MEMBER_KEY, parent (ancestor) column ANCESTOR_KEY, distance column DISTANCE, leaf-flag column IS_LEAF [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD]
- Questions: Q4 whether EMP_PARENT_CHILD_Key is the primary key

## table-01-fact-revenue: Fact Revenue
- Fact Revenue: 22 columns, 9 of them measures, 5 table sources [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue]; keys not recorded (listed in the unit without a row identifier).
- Revenue (EUR), Revenue (GBP) and Revenue (INR) are REVENUE with 0.76, 0.62 and 54.68 in SAMP_REVENUE_F [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map15] and REVENUE alone in Aggregate Revenue [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map8].
- Observation: the formula of the field Preferred Currency reads NQ_SESSION."PREFERRED_CURRENCY" [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Preferred Currency]; to set beside the variables section of Sample Sales.
- Questions: Q5 fixed numbers 0.76, 0.62, 54.68 in SAMP_REVENUE_F; Q6 run-time value of PREFERRED_CURRENCY and other values; Q7 which source serves Revenue and Units; Q8 query behind FactCrossJoin and Preserve.
## table-03-dim-offices: Dim Offices
- Dim Offices is a business table of SAMPLESALES with 10 columns, no measures, 1 source, and one key SAMP_OFFICES_D_Key on the field Office Key [kb:sampleapp::bmm::SAMPLESALES.Dim Offices] [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.key.SAMP_OFFICES_D_Key].
- Its one source reads only the database table SAMP_OFFICES_D, with no join; Sequence is the one field that report authors do not see [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Sequence].
- Observation: the level of detail of the source "SAMP_OFFICES_D" names "Office Detail" in "Office Hierarchy" [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D]; to set beside the drill paths of Sample Sales.
- Questions: Q9 meaning of Sequence and whether it is shown.

## table-04-dim-products: Dim Products
- Dim Products has 12 columns, no measures and 1 source, SAMP_PRODUCTS_D [kb:sampleapp::bmm::SAMPLESALES.Dim Products]; its key SAMP_PRODUCTS_D_Key, made of Prod Key, is recorded as primary key [kb:sampleapp::bmm::SAMPLESALES.Dim Products.key.SAMP_PRODUCTS_D_Key].
- Prod Dsc (Translated) is a formula, mapped in no source, whose text names the column PROD_DESC of "Dim Products (Translated)" [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Dsc (Translated)].
- Observation: the level of detail of the source "SAMP_PRODUCTS_D" is printed as GROUPBYLEVEL naming the level "Product Detail" of the drill path "Products Hierararchy" [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D]; to set beside the drill path "Products Hierararchy".
- Questions: Q10 what Attribute 1, Attribute 2 and Sequence hold, and whether they stay hidden.

## table-06-dim-sales-rep: Dim Sales Rep
- Dim Sales Rep has 5 fields, no measures and one source, "LTS Employee", which joins EMPLOYEE and EMP_PARENT_CHILD [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep].
- Only the field Distance is read from EMP_PARENT_CHILD; the other four fields are read from EMPLOYEE [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map4].
- The key EMP_ID is marked as primary key: true, made of the field "Employee ID" [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.key.EMP_ID].
- Observation: the level of detail of the source "LTS Employee" names the level "Detail" of the drill path "Sales Rep Hierarchy" [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee]; to set beside the source "SAMP_TARGETS_F" of Fact Target.
- Questions: Q11 what the field Distance holds; Q12 what one row of Dim Sales Rep stands for at the level "Detail" of "Sales Rep Hierarchy"

## table-07-dim-time: Dim Time
- Dim Time is a business table with 6 fields, no measures and one key, SAMP_TIME_DAY_D_Key, made of Calendar Date and recorded as primary key: true [kb:sampleapp::bmm::SAMPLESALES.Dim Time.key.SAMP_TIME_DAY_D_Key].
- Two table sources: "LTS Time Day" reads SAMP_TIME_DAY_D with six mappings and "LTS Time Month" reads SAMP_TIME_MTH_D with four [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#table0] [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month#table0].
- Observation: the level of detail of the source "LTS Time Day" names "Dim Time Detail" in "Time Hierarchy" [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day]; to set beside the drill paths of Sample Sales.
- Observation: the level of detail of the source "LTS Time Month" names "Month" in "Time Hierarchy" [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month]; to set beside the drill paths of Sample Sales.
- Observation: the displayed names of the fields of Dim Time are formulas reading NQ_SESSION variables with names starting CN_Sample_Sales_Dim_Time_ [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Year]; to set beside the displayed name of the table Dim Time [kb:sampleapp::pres::Sample Sales.Dim Time] and the variables section of Sample Sales.
- Questions: Q13 values behind the six field display names

## dbtable-03-factcrossjoin: Database table FactCrossJoin
- FactCrossJoin: 1 column (Preserve), no key recorded, read by the source FactCrossJoin of Fact Revenue (listed without a row identifier) [kb:sampleapp::phys::xe.SAMPLESALES.FactCrossJoin].
- The query text is `select 1 Preserve from dual` for database type DefaultMulDB [kb:sampleapp::phys::xe.SAMPLESALES.FactCrossJoin.def.DefaultMulDB]; the export gives no meaning for it, so open question Q8 stays open.
- Questions: none

## dbtable-04-samp-offices-d: Database table SAMP_OFFICES_D
- SAMP_OFFICES_D: 10 columns; key SAMP_OFFICES_D_Key on OFFICE_KEY, not recorded whether primary; read by the table source SAMP_OFFICES_D of Dim Offices [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D].
- Questions: none

## dbtable-05-samp-products-d: Database table SAMP_PRODUCTS_D
- Table SAMP_PRODUCTS_D: 11 columns; key SAMP_PRODUCTS_D_Key on PROD_KEY, primary-key status not recorded; read by the source "SAMP_PRODUCTS_D" of Dim Products [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D].
- Observation: the physical key SAMP_PRODUCTS_D_Key, made of PROD_KEY, is one for which the repository does not say whether it is the primary key [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D.key.SAMP_PRODUCTS_D_Key]; to set beside the logical key SAMP_PRODUCTS_D_Key of Dim Products.
- Questions: Q14 whether the physical key SAMP_PRODUCTS_D_Key is the primary key.

## dbtable-06-samp-products-d-translation: Database table SAMP_PRODUCTS_D_TRANSLATION
- SAMP_PRODUCTS_D_TRANSLATION has 3 columns; key PK_PROD_TRANS1 on LANG_ID and PROD_KEY; read by the table source SAMP_PRODUCTS_D_TRANSLATION of Dim Products (Translated) [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION].
- Questions: none

## dbtable-07-samp-revenue-a: Database table SAMP_REVENUE_A
- SAMP_REVENUE_A: 5 columns; no key recorded (Keys: not recorded); read by the source "Aggregate Revenue" of the business table Fact Revenue [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A].
- The physical column REVENUE is mapped by six Fact Revenue fields, among them Revenue (EUR), Revenue (GBP) and Revenue (INR) [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.REVENUE].
- Observation: the physical column REVENUE of SAMP_REVENUE_A is mapped by the Fact Revenue fields Revenue (EUR), Revenue (GBP) and Revenue (INR) [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.REVENUE]; the source "Aggregate Revenue" of Fact Revenue maps those three measures to REVENUE alone [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map8]; to set beside the sources of Fact Revenue.
- Questions: none

## dbtable-08-samp-revenue-a-mth: Database table SAMP_REVENUE_A_MTH
- SAMP_REVENUE_A_MTH: 4 columns, all mapped by Fact Revenue; no key recorded for it; read by the table source "Aggregate Revenue By Month" of Fact Revenue [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH].
- Observation: the column REVENUE of SAMP_REVENUE_A_MTH is mapped by the field Revenue of Fact Revenue, and the printout gives no multiplication for it [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH.REVENUE]; to set beside the sources of Fact Revenue (open question Q5 concerns the multiplied Revenue columns of SAMP_REVENUE_F).
- Questions: Q15 what one row of SAMP_REVENUE_A_MTH stands for and what its columns hold.

## dbtable-09-samp-revenue-a-yr: Database table SAMP_REVENUE_A_YR
- SAMP_REVENUE_A_YR: 4 columns; no key recorded (Keys: not recorded); read by the table source "Aggregate Revenue by Year" of Fact Revenue [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR].
- Observation: the column REVENUE of SAMP_REVENUE_A_YR is mapped by the field Revenue of Fact Revenue [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.REVENUE]; the table source that reads this table is named "Aggregate Revenue by Year" (no row identifier); to set beside the source "Aggregate Revenue" of Fact Revenue [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map8].
- Questions: Q16 which columns identify one row of SAMP_REVENUE_A_YR

## dbtable-10-samp-revenue-f: Database table SAMP_REVENUE_F
- SAMP_REVENUE_F: 12 columns; keys: not recorded; read by the source "SAMP_REVENUE_F" of Fact Revenue [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F]
- REVENUE is mapped by six logical columns of Fact Revenue, among them Revenue (EUR), Revenue (GBP) and Revenue (INR) [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.REVENUE]; the fixed numbers are not in this unit (open question Q5).
- Five foreign keys leave the table (listed in the unit without a row identifier), each stated in full in the section How the tables relate.
- Questions: none

## dbtable-11-samp-targets-f: Database table SAMP_TARGETS_F
- Database table SAMP_TARGETS_F: 5 columns; no key recorded; read by the table source SAMP_TARGETS_F of Fact Target [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F].
- Questions: Q17 which columns identify one row of SAMP_TARGETS_F

## dbtable-12-samp-time-day-d: Database table SAMP_TIME_DAY_D
- SAMP_TIME_DAY_D: 14 columns; key SAMP_TIME_DAY_D_Key on CALENDAR_DATE, primary-key status not recorded; read by the source LTS Time Day of Dim Time [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D].
- Questions: Q18 primary-key status of SAMP_TIME_DAY_D_Key

## dbtable-13-samp-time-mth-d: Database table SAMP_TIME_MTH_D
- SAMP_TIME_MTH_D: 36 columns; keys SAMP_TIME_MTH_D_Key on MTH_KEY and SAMP_TIME_MTH_D_Key#1 on CAL_YEAR, the repository does not say whether a key is the primary key; read by the source "LTS Time Month" of Dim Time [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D].
- Only 4 of the 36 columns (PER_NAME_HALF, PER_NAME_MONTH, PER_NAME_QTR, PER_NAME_YEAR) are mapped by a field of this subject area; the other 32 are mapped by none [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D].
- Questions: Q19 whether SAMP_TIME_MTH_D_Key and SAMP_TIME_MTH_D_Key#1 are primary keys

## joins: How the tables relate
- Seven business-model joins, each of join type Inner: the first is Dim Time to Fact Target [kb:sampleapp::bmm::joins.Relationship_2004:11061353928600]; the last is Fact Target to Dim Products [kb:sampleapp::bmm::joins.Relationship_2004:2331353851711].
- Database joins: three complex joins from FactCrossJoin, ONE TO ONE, join condition `1=1` [kb:sampleapp::phys::joins.Complex Join]; fourteen foreign keys, whose lines print no cardinality [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.SAMP_REVENUE_F_FKey].
- Observation: the foreign key SAMP_REVENUE_A_YR_Foreign Key points from BILL_YEAR_KEY to the column CAL_YEAR of SAMP_TIME_MTH_D [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.SAMP_REVENUE_A_YR_Foreign Key]; to set beside the key SAMP_TIME_MTH_D_Key#1 on CAL_YEAR, from the unit dbtable-13-samp-time-mth-d [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D].
- Questions: Q20 multiplicities in brackets on business-model joins

## hierarchies: Drill paths
- Four drill paths in SAMPLESALES: Office Hierarchy 5 levels, Products Hierararchy 5, Sales Rep Hierarchy 2 (parent-child), Time Hierarchy 7 and marked as a time dimension [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy].
- Sales Rep Hierarchy is parent-child, with its relationship table EMP_PARENT_CHILD named by the source "LTS Employee" of Dim Sales Rep [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy].
- Observation: the presentation hierarchy "Sales Rep Hierarchy" of "Dim Sales Rep" is recorded as levels: 0; shown by column: Employee Name [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Sales Rep Hierarchy]; to set beside the source "LTS Employee" of Dim Sales Rep, which names the level "Detail" of the drill path "Sales Rep Hierarchy" [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee].
- Questions: Q21 levels of Sales Rep Hierarchy that report authors see

## variables: Values set per user or for the whole system
- PREFERRED_CURRENCY is a session variable (a value set per user at login) with default 'gc1', set by the init block initBlockPrefCurrency [kb:sampleapp::var::PREFERRED_CURRENCY] [kb:sampleapp::var::init.initBlockPrefCurrency]; its query names PREFERED_CURRENCY, which is used by name and not defined in the repository (no row identifier).
- Nine of the ten names this subject area uses are used by name and not defined in the repository: seven CN_Sample_Sales_Dim_Time names, PREFERED_CURRENCY and WEBLANGUAGE (no row identifier).
- Observation: the init block query of PREFERRED_CURRENCY names PREFERED_CURRENCY [kb:sampleapp::var::init.initBlockPrefCurrency]; to set beside the Fact Revenue observation of the field Preferred Currency, which reads PREFERRED_CURRENCY [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Preferred Currency].
- Observation: the column "Prod Dsc (Translated)" of Dim Products uses WEBLANGUAGE, which is used by name and not defined in the repository (no row identifier; section Values set per user or for the whole system); to set beside the Dim Products note on Prod Dsc (Translated) [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Dsc (Translated)].
- Questions: Q22 what WEBLANGUAGE holds and what sets it

## security: Security
- Row filter: the repository records no row filter for the table sources of this subject area (listed in the unit without a row identifier). Write permissions on Fact Target Revenue and Units are held by BI Author Role [kb:sampleapp::sec::obj.ObjPriv_1500:18131355661677.o0] [kb:sampleapp::sec::obj.ObjPriv_1500:18131355661677.o1]; the read permissions on the same two fields name no role [kb:sampleapp::sec::obj.ObjPriv_1500:18161355661677.o0] [kb:sampleapp::sec::obj.ObjPriv_1500:18161355661677.o1].
- Observation: the write permissions on the fields Revenue and Units of Fact Target are held by BI Author Role [kb:sampleapp::sec::obj.ObjPriv_1500:18131355661677.o0]; to set beside the writeable measures of Fact Target.
- Questions: Q23 roles for the read permissions on Fact Target Revenue and Units; Q24 users of BI Author Role

## reports: Reports built on this subject area
- Reports and dashboards are not examined: the estate has no Web Catalog half (listed in the unit without a row identifier), and calculations, filters and prompts inside reports are unknown (listed in the unit without a row identifier).
- Questions: Q25 reports and dashboards not examined

## gaps: What the export did not capture
- Gaps: no error about an object of this subject area was recorded; the estate totals are 95 rows and 1769 occurrences of source content that no table holds, and 15 object types (LogicalSourceFolder 11, QueryPrivilege 1, User 3) have no reader.
- Unread text: InitBlock Value#text (2 occurrences) and Group Description#text (2 occurrences) are estate-wide; not tied to a section of this subject area.
- Questions: Q26 unread InitBlock Value text and the PREFERRED_CURRENCY query

