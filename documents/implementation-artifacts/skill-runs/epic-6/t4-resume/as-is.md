Status: draft, not reviewed

# Sample Sales — the semantic model as it exists today

**What this is.** A plain-language description of the Sample Sales subject area in OBIEE: what report authors see, what each number is, how the tables relate, where the data comes from and what the database tables hold. It describes the existing system only.

**How to read it.** Statements of fact end with a marker in square brackets. The marker names the row of the Knowledge Base the statement came from, so any statement can be checked. A marker that starts with "answer" means the statement rests on an answer a person gave, not on OBIEE. Text shown as code is copied from OBIEE exactly. Where the export does not settle something, the text points to a numbered open question near the end; each says how to find the answer and has an empty answer line for you.

| | |
|---|---|
| Subject area | Sample Sales |
| Estate | sampleapp (repository half only) |
| Knowledge Base extracted | 2026-12-11T00:00:00Z |
| Reports and dashboards | not examined: the estate has no Web Catalog half (the manifest; no row identifier) |

## The model in one page

**What the subject area holds.** Report authors see 6 tables with 49 fields, 8 of them measures; the measure used when a query names none is "Fact Target"."Revenue" [kb:sampleapp::pres::Sample Sales]. The business model is SAMPLESALES [kb:sampleapp::pres::Sample Sales].

- Fact Revenue: 22 columns, 9 of them measures, 5 table sources [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue].
- Fact Target: two measures, Revenue and Units, both summed, both from the database table SAMP_TARGETS_F [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F].
- Dim Offices, Dim Products, Dim Products (Translated), Dim Sales Rep and Dim Time are the business tables that describe them (sections Dim Offices, Dim Products, Dim Products (Translated), Dim Sales Rep and Dim Time).
- Four drill paths: "Office Hierarchy" 5 levels, "Products Hierararchy" 5 levels, "Sales Rep Hierarchy" 2 levels (parent-child), "Time Hierarchy" 7 levels [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy].

**The database tables the subject area reads.** Thirteen database tables; the table below gives their columns, the keys the export records and the source that reads each one. Where the export does not say whether a key is the primary key, the table says so.

| Database table | Columns | Key (as recorded) | Read by | Evidence |
|---|---|---|---|---|
| EMPLOYEE | 4 | EMP_ID | LTS Employee of Dim Sales Rep | [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE] |
| EMP_PARENT_CHILD | 4 | EMP_PARENT_CHILD_Key on MEMBER_KEY; primary key not recorded (Q4) | LTS Employee of Dim Sales Rep | [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD] |
| FactCrossJoin | 1 | none recorded | source FactCrossJoin of Fact Revenue | [kb:sampleapp::phys::xe.SAMPLESALES.FactCrossJoin] |
| SAMP_OFFICES_D | 10 | SAMP_OFFICES_D_Key on OFFICE_KEY; primary key not recorded | Dim Offices | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D] |
| SAMP_PRODUCTS_D | 11 | SAMP_PRODUCTS_D_Key on PROD_KEY; primary key not recorded (Q14) | Dim Products | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D] |
| SAMP_PRODUCTS_D_TRANSLATION | 3 | PK_PROD_TRANS1 on LANG_ID and PROD_KEY | Dim Products (Translated) | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION] |
| SAMP_REVENUE_A | 5 | none recorded | source Aggregate Revenue of Fact Revenue | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A] |
| SAMP_REVENUE_A_MTH | 4 | none recorded (Q15) | source Aggregate Revenue By Month of Fact Revenue | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH] |
| SAMP_REVENUE_A_YR | 4 | none recorded (Q16) | source Aggregate Revenue by Year of Fact Revenue | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR] |
| SAMP_REVENUE_F | 12 | none recorded | source SAMP_REVENUE_F of Fact Revenue | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F] |
| SAMP_TARGETS_F | 5 | none recorded (Q17) | source SAMP_TARGETS_F of Fact Target | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F] |
| SAMP_TIME_DAY_D | 14 | SAMP_TIME_DAY_D_Key on CALENDAR_DATE; primary key not recorded (Q18) | LTS Time Day of Dim Time | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D] |
| SAMP_TIME_MTH_D | 36 | SAMP_TIME_MTH_D_Key on MTH_KEY and SAMP_TIME_MTH_D_Key#1 on CAL_YEAR; primary key not recorded (Q19) | LTS Time Month of Dim Time | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D] |

**Things a reader must know before relying on a number.**

1. The fields Revenue (EUR), Revenue (GBP) and Revenue (INR) are the database column REVENUE with the numbers 0.76, 0.62 and 54.68 applied in the source SAMP_REVENUE_F, and the source "Aggregate Revenue" uses REVENUE alone [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map15] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map8]. Where the numbers come from is open question Q5; which source OBIEE uses for Revenue and Units is open question Q7.
2. The field Preferred Currency reads the session variable PREFERRED_CURRENCY, whose default is 'gc1' [kb:sampleapp::var::PREFERRED_CURRENCY]. What a user gets at run time is open question Q6.
3. The displayed names of the table Dim Time and of its six fields are formulas that read CN_Sample_Sales_Dim_Time names, which the repository does not define (open questions Q1 and Q13).
4. The export records no primary-key status for most physical keys, and no key at all for six tables (open questions Q4, Q14, Q15, Q16, Q17, Q18 and Q19).

**What was not examined or went wrong.** Reports and dashboards were not examined, because the estate has no Web Catalog half (open question Q25). The extraction recorded no error about an object of this subject area, but it recorded source content that no table holds: 95 rows and 1769 occurrences across the estate, and 15 object types with no reader (section What the export did not capture; open question Q26).

**Open questions.** 26 questions are open (Q1 to Q26), each at the end of the document with how to find the answer. None has been answered yet, and none has been settled by the export.

## What report authors see

The subject area "Sample Sales" is built on the business model SAMPLESALES. Its other name (alias) is `SAMPLESALES`. When a query names no measure, OBIEE uses "Fact Target"."Revenue" (the implicit fact column) [kb:sampleapp::pres::Sample Sales].

Report authors see 6 tables:

| Table | Fields | Business table behind it | Evidence |
|---|---|---|---|
| Dim Offices | 9 | Dim Offices | [kb:sampleapp::pres::Sample Sales.Dim Offices] |
| Dim Products | 9 | Dim Products | [kb:sampleapp::pres::Sample Sales.Dim Products] |
| Dim Sales Rep | 5 | Dim Sales Rep | [kb:sampleapp::pres::Sample Sales.Dim Sales Rep] |
| Dim Time | 6 | Dim Time | [kb:sampleapp::pres::Sample Sales.Dim Time] |
| Fact Revenue | 15 | Fact Revenue | [kb:sampleapp::pres::Sample Sales.Fact Revenue] |
| Fact Target | 5 | Fact Target | [kb:sampleapp::pres::Sample Sales.Fact Target] |

The name shown to users for the table Dim Time is a formula: `VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time)` [kb:sampleapp::pres::Sample Sales.Dim Time]. What name that gives is not recorded (open question Q1).

### Counts

These are counted from the tables of this subject area and have no row identifier.

| What | Count |
|---|---|
| Tables report authors see | 6 |
| Fields report authors see | 49 |
| Of which measures | 8 |
| Business tables described | 7 |
| Columns of the business tables | 63 |
| Of which measures (those not shown to report authors are described with their business table) | 11 |
| Sources | 12 |
| Database tables | 13 |
| Their columns (every column of each table, mapped or not) | 113 |
| Their keys | 8 |
| Business-model joins | 7 |
| Database joins | 17 |
| Drill paths | 4 |
| Hierarchies offered to report authors | 4 |
| Variables | 1 |
| Security rows | 7 |
| Reports built on the subject area | 0 |
| Dashboards placing them | 0 |
| Saved filters they use | 0 |
| Errors about objects of the subject area | 0 |
| Kinds of source content not read | 95 |

### Items of the estate that are not in this subject area

Counts from the manifest, with no row identifier. No section describes them: 2 object permissions whose target was not recorded; 0 role privileges of packages that no permission here goes through; 1 query that sets no value used here (init block); 1 variable that no expression here names.

### What was examined

The estate is sampleapp. Of its halves, the repository half (rpd) was extracted. The estate has no Web Catalog half, so reports and dashboards were not examined. The Knowledge Base was extracted at 2026-12-11T00:00:00Z with extractor version 0.1.0 (the manifest; no row identifier).

## Fact Revenue

Fact Revenue is a business table of the subject area Sample Sales, built on the business model SAMPLESALES. The repository gives it 22 columns, 9 of them measures, and 5 table sources; 7 of its columns are not shown to report authors in this subject area [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue]. Report authors see its fields in the presentation table "Fact Revenue" [kb:sampleapp::pres::Sample Sales.Fact Revenue.Revenue].

### Keys

Keys: not recorded. The repository declares no key for this logical table. (listed in the unit without a row identifier)

### Measures

| Measure | How it is summarised | Can be typed into | In sources | Evidence |
|---|---|---|---|---|
| All Months Revenue | ` SUM("SAMPLESALES"."Fact Revenue"."All Months Revenue")` (is the default rule: yes) | no | 2 of 5: "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.All Months Revenue] [kb:sampleapp::pres::Sample Sales.Fact Revenue.All Months Revenue] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.All Months Revenue#aggr0] |
| All Products Revenue | ` SUM("SAMPLESALES"."Fact Revenue"."All Products Revenue")` (is the default rule: yes) | no | 2 of 5: "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.All Products Revenue] [kb:sampleapp::pres::Sample Sales.Fact Revenue.All Products Revenue] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.All Products Revenue#aggr0] |
| Discnt Value | ` SUM("SAMPLESALES"."Fact Revenue"."Discnt Value")` (is the default rule: yes) | no | 2 of 5: "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Discnt Value] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Discnt Value] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Discnt Value#aggr0] |
| Preserve | ` MAX("SAMPLESALES"."Fact Revenue"."Preserve")` (is the default rule: yes) | no | 1 of 5: "FactCrossJoin" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Preserve] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Preserve] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Preserve#aggr0] |
| Revenue | ` SUM("SAMPLESALES"."Fact Revenue"."Revenue")` (is the default rule: yes) | no | 4 of 5: "Aggregate Revenue By Month", "Aggregate Revenue by Year", "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Revenue] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue#aggr0] |
| Units | ` SUM("SAMPLESALES"."Fact Revenue"."Units")` (is the default rule: yes) | no | 4 of 5: "Aggregate Revenue By Month", "Aggregate Revenue by Year", "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Units] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Units] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Units#aggr0] |

### Fields

| Field | In sources | Evidence |
|---|---|---|
| Bill Day Dt | 1 of 5: "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Bill Day Dt] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Bill Day Dt] |
| Bill Mth Key | 2 of 5: "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Bill Mth Key] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Bill Mth Key] |
| Office Key | 1 of 5: "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Office Key] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Office Key] |
| Order Day Dt | 1 of 5: "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Order Day Dt] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Order Day Dt] |
| Order Number | 1 of 5: "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Order Number] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Order Number] |
| Order Status | 1 of 5: "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Order Status] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Order Status] |
| Order Type | 1 of 5: "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Order Type] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Order Type] |
| Preferred Currency | 0 of 5 (formula, calculated from other logical objects) | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Preferred Currency] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Preferred Currency] |
| Prod Key | 2 of 5: "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Prod Key] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Prod Key] |

The formula of the field Preferred Currency, exactly [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Preferred Currency]:

```
 INDEXCOL( CASE  VALUEOF(NQ_SESSION."PREFERRED_CURRENCY") WHEN 'gc1' THEN 0 WHEN 'gc2' THEN 1 WHEN 'gc3' THEN 2 END , "SAMPLESALES"."Fact Revenue"."Revenue", "SAMPLESALES"."Fact Revenue"."Revenue (EUR)", "SAMPLESALES"."Fact Revenue"."Revenue (GBP)")
```

### Measures and fields report authors do not see

Measures:

| Measure | How it is summarised | Can be typed into | In sources | Evidence |
|---|---|---|---|---|
| Revenue (EUR) | ` SUM("SAMPLESALES"."Fact Revenue"."Revenue (EUR)")` (is the default rule: yes) | no | 2 of 5: "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (EUR)] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (EUR)#aggr0] |
| Revenue (GBP) | ` SUM("SAMPLESALES"."Fact Revenue"."Revenue (GBP)")` (is the default rule: yes) | no | 2 of 5: "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (GBP)] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (GBP)#aggr0] |
| Revenue (INR) | ` SUM("SAMPLESALES"."Fact Revenue"."Revenue (INR)")` (is the default rule: yes) | no | 2 of 5: "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (INR)] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (INR)#aggr0] |

Fields:

| Field | In sources | Evidence |
|---|---|---|
| BILL_MTH_KEY | 1 of 5: "Aggregate Revenue By Month" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.BILL_MTH_KEY] |
| BILL_YEAR_KEY | 1 of 5: "Aggregate Revenue by Year" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.BILL_YEAR_KEY] |
| DISCNT_VALUE | 2 of 5: "Aggregate Revenue By Month", "Aggregate Revenue by Year" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.DISCNT_VALUE] |
| Sales Employee Key | 1 of 5: "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Sales Employee Key] |

### Where the data comes from

#### Source "Aggregate Revenue"

Active: true. Priority group: 1. Level of detail (grain; the source's group by), exactly [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue]:

```
 GROUPBYLEVEL("SAMPLESALES"."Time Hierarchy"."Month", "SAMPLESALES"."Products Hierararchy"."Product Detail")
```

No content filter is recorded for this source.

Each table is described in its own section: see the section Database table SAMP_REVENUE_A.

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| SAMP_REVENUE_A | xe.SAMPLESALES | none | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#table0] |

This source reads one table, so it makes no join.

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Bill Mth Key | SAMP_REVENUE_A.BILL_MTH_KEY | DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map0] |
| Discnt Value | SAMP_REVENUE_A.DISCNT_VALUE | DOUBLE, precision 7, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map1] |
| Prod Key | SAMP_REVENUE_A.PROD_KEY | DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map2] |
| Revenue | SAMP_REVENUE_A.REVENUE | DOUBLE, precision 8, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map3] |
| Units | SAMP_REVENUE_A.UNITS | DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map4] |
| All Products Revenue | SAMP_REVENUE_A.REVENUE | DOUBLE, precision 8, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map5] |
| All Months Revenue | SAMP_REVENUE_A.REVENUE | DOUBLE, precision 8, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map6] |
| Revenue (GBP) | SAMP_REVENUE_A.REVENUE | DOUBLE, precision 8, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map7] |
| Revenue (EUR) | SAMP_REVENUE_A.REVENUE | DOUBLE, precision 8, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map8] |
| Revenue (INR) | SAMP_REVENUE_A.REVENUE | DOUBLE, precision 8, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map9] |

#### Source "Aggregate Revenue By Month"

Active: true. Priority group: not recorded (empty; it does not mean lowest). Level of detail (grain; the source's group by): ` GROUPBYLEVEL("SAMPLESALES"."Time Hierarchy"."Month")` [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue By Month].

No content filter is recorded for this source.

Each table is described in its own section: see the section Database table SAMP_REVENUE_A_MTH.

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| SAMP_REVENUE_A_MTH | xe.SAMPLESALES | none | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue By Month#table0] |

This source reads one table, so it makes no join.

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Revenue | SAMP_REVENUE_A_MTH.REVENUE | DOUBLE, precision 22, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue By Month#map0] |
| Units | SAMP_REVENUE_A_MTH.UNITS | DOUBLE, precision 22, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue By Month#map1] |
| BILL_MTH_KEY | SAMP_REVENUE_A_MTH.BILL_MTH_KEY | DOUBLE, precision 22, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue By Month#map2] |
| DISCNT_VALUE | SAMP_REVENUE_A_MTH.DISCNT_VALUE | DOUBLE, precision 22, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue By Month#map3] |

#### Source "Aggregate Revenue by Year"

Active: true. Priority group: not recorded (empty; it does not mean lowest). Level of detail (grain; the source's group by): ` GROUPBYLEVEL("SAMPLESALES"."Time Hierarchy"."Year")` [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue by Year].

No content filter is recorded for this source.

Each table is described in its own section: see the section Database table SAMP_REVENUE_A_YR.

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| SAMP_REVENUE_A_YR | xe.SAMPLESALES | none | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue by Year#table0] |

This source reads one table, so it makes no join.

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Revenue | SAMP_REVENUE_A_YR.REVENUE | DOUBLE, precision 22, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue by Year#map0] |
| Units | SAMP_REVENUE_A_YR.UNITS | DOUBLE, precision 22, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue by Year#map1] |
| DISCNT_VALUE | SAMP_REVENUE_A_YR.DISCNT_VALUE | DOUBLE, precision 22, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue by Year#map2] |
| BILL_YEAR_KEY | SAMP_REVENUE_A_YR.BILL_YEAR_KEY | DOUBLE, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue by Year#map3] |

#### Source "FactCrossJoin"

Active: true. Priority group: not recorded (empty; it does not mean lowest). Level of detail: not recorded: the repository gives this source no level of detail [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.FactCrossJoin].

No content filter is recorded for this source.

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| FactCrossJoin | xe.SAMPLESALES | select (not a database table: it is a query kept in the repository) | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.FactCrossJoin#table0] |

This is not a database table, so it has no section of its own.

This source reads one table, so it makes no join.

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Preserve | FactCrossJoin.Preserve | DOUBLE, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.FactCrossJoin#map0] |

#### Source "SAMP_REVENUE_F"

Active: true. Priority group: not recorded (empty; it does not mean lowest). Level of detail (grain; the source's group by), exactly [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F]:

```
 GROUPBYLEVEL("SAMPLESALES"."Sales Rep Hierarchy"."Detail", "SAMPLESALES"."Time Hierarchy"."Dim Time Detail", "SAMPLESALES"."Office Hierarchy"."Office Detail", "SAMPLESALES"."Products Hierararchy"."Product Detail")
```

No content filter is recorded for this source.

Each table is described in its own section: see the section Database table SAMP_REVENUE_F.

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| SAMP_REVENUE_F | xe.SAMPLESALES | none | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#table0] |

This source reads one table, so it makes no join.

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Bill Day Dt | SAMP_REVENUE_F.BILL_DAY_DT | DATE, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map0] |
| Bill Mth Key | SAMP_REVENUE_F.BILL_MTH_KEY | DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map1] |
| Discnt Value | SAMP_REVENUE_F.DISCNT_VALUE | DOUBLE, precision 6, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map2] |
| Office Key | SAMP_REVENUE_F.OFFICE_KEY | DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map3] |
| Order Day Dt | SAMP_REVENUE_F.ORDER_DAY_DT | DATETIME, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map4] |
| Order Number | SAMP_REVENUE_F.ORDER_NUMBER | DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map5] |
| Order Status | SAMP_REVENUE_F.ORDER_STATUS | VARCHAR, precision 11, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map6] |
| Order Type | SAMP_REVENUE_F.ORDER_TYPE | VARCHAR, precision 8, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map7] |
| Prod Key | SAMP_REVENUE_F.PROD_KEY | DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map8] |
| Revenue | SAMP_REVENUE_F.REVENUE | DOUBLE, precision 7, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map9] |
| Units | SAMP_REVENUE_F.UNITS | DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map10] |
| All Products Revenue | SAMP_REVENUE_F.REVENUE | DOUBLE, precision 7, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map11] |
| All Months Revenue | SAMP_REVENUE_F.REVENUE | DOUBLE, precision 7, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map12] |
| Sales Employee Key | SAMP_REVENUE_F.EMPLOYEE_KEY | INT, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map13] |
| Revenue (GBP) | `"xe".""."SAMPLESALES"."SAMP_REVENUE_F"."REVENUE" * 0.62` | DOUBLE, precision 7, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map14] |
| Revenue (EUR) | `"xe".""."SAMPLESALES"."SAMP_REVENUE_F"."REVENUE" * 0.76` | DOUBLE, precision 7, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map15] |
| Revenue (INR) | `"xe".""."SAMPLESALES"."SAMP_REVENUE_F"."REVENUE" * 54.68` | DOUBLE, precision 7, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map16] |

### Points to note

- Revenue (EUR), Revenue (GBP) and Revenue (INR) are mapped in two sources in two different ways. In "Aggregate Revenue" each is the column REVENUE of SAMP_REVENUE_A with no multiplication [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map8] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map7] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map9]. In "SAMP_REVENUE_F" each is the column REVENUE multiplied by 0.76, 0.62 and 54.68 [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map15] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map14] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map16]. Where the three numbers come from is not recorded (open question Q5).
- The formula of Preferred Currency reads the session variable NQ_SESSION."PREFERRED_CURRENCY" and names the values 'gc1', 'gc2' and 'gc3' [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Preferred Currency]. The printout records no run-time value for that variable and no value for any other setting (open question Q6).
- Revenue and Units are each mapped in four sources, but only "Aggregate Revenue" has a priority group, 1 [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue]; the other sources record "not recorded (empty; it does not mean lowest)" [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue By Month] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F]. Which source is used for a query is not recorded (open question Q7).
- Preserve is mapped only from "FactCrossJoin", which is a query kept in the repository and not a database table [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.FactCrossJoin#table0]; its aggregation rule is ` MAX("SAMPLESALES"."Fact Revenue"."Preserve")` [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Preserve#aggr0]. The query itself is not in the printout (open question Q8).

## Fact Target

Fact Target is a business table of the business model SAMPLESALES. It has 5 columns, 2 of them measures, all shown to report authors, and 1 source [kb:sampleapp::bmm::SAMPLESALES.Fact Target].

### Keys

Keys: not recorded. The repository declares no key for this business table.

### Measures

| Measure | How it is summarised | Can be typed into | In sources | Evidence |
|---|---|---|---|---|
| Revenue | ` SUM("SAMPLESALES"."Fact Target"."Revenue")` (the default rule) | yes | 1 of 1: "SAMP_TARGETS_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Revenue] [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Revenue#aggr0] [kb:sampleapp::pres::Sample Sales.Fact Target.Revenue] |
| Units | ` SUM("SAMPLESALES"."Fact Target"."Units")` (the default rule) | yes | 1 of 1: "SAMP_TARGETS_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Units] [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Units#aggr0] [kb:sampleapp::pres::Sample Sales.Fact Target.Units] |

Report authors see both under the same names, in the table Fact Target. What the two measures hold, and what happens to a value that is typed in, is not recorded (open question Q2).

### Fields

| Field | In sources | Evidence |
|---|---|---|
| Bill Mth Key | 1 of 1: "SAMP_TARGETS_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Bill Mth Key] [kb:sampleapp::pres::Sample Sales.Fact Target.Bill Mth Key] |
| Office Key | 1 of 1: "SAMP_TARGETS_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Office Key] [kb:sampleapp::pres::Sample Sales.Fact Target.Office Key] |
| Prod Key | 1 of 1: "SAMP_TARGETS_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Prod Key] [kb:sampleapp::pres::Sample Sales.Fact Target.Prod Key] |

Report authors see the three fields under the same names, in the table Fact Target.

### Measures and fields report authors do not see

None: every column of this business table is shown to report authors.

### Where the data comes from

#### Source "SAMP_TARGETS_F"

The source is active. Its priority group is not recorded (empty; it does not mean lowest). It is built on 1 database table, so it makes no join [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F]. Its level of detail is:

```
GROUPBYLEVEL("SAMPLESALES"."Time Hierarchy"."Dim Time Detail", "SAMPLESALES"."Office Hierarchy"."Office Detail", "SAMPLESALES"."Products Hierararchy"."Product Detail")
```

It names the level "Dim Time Detail" of "Time Hierarchy", the level "Office Detail" of "Office Hierarchy" and the level "Product Detail" of "Products Hierararchy".

No content filter is recorded for this source.

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| SAMP_TARGETS_F (see the section Database table SAMP_TARGETS_F) | xe.SAMPLESALES | none | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#table0] |

This source reads one table, so it makes no join.

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Bill Mth Key | SAMP_TARGETS_F.BILL_MTH_KEY | type DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#map0] |
| Office Key | SAMP_TARGETS_F.OFFICE_KEY | type DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#map1] |
| Prod Key | SAMP_TARGETS_F.PROD_KEY | type DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#map2] |
| Revenue | SAMP_TARGETS_F.REVENUE | type DOUBLE, precision 8, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#map3] |
| Units | SAMP_TARGETS_F.UNITS | type DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#map4] |

### Points to note

- Both measures can be typed into [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Revenue] [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Units].
- The table has no key recorded.

## Dim Offices

Dim Offices is a business table of the business model SAMPLESALES. The export counts 10 columns, 0 measures, 1 source, and 1 column that report authors do not see in this subject area [kb:sampleapp::bmm::SAMPLESALES.Dim Offices].

### Keys

| Key | Primary key (as recorded) | Fields | Evidence |
|---|---|---|---|
| SAMP_OFFICES_D_Key | true | Office Key | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.key.SAMP_OFFICES_D_Key] |

### Measures

This table has no measures. [kb:sampleapp::bmm::SAMPLESALES.Dim Offices]

### Fields

| Field | In sources | Evidence |
|---|---|---|
| Area Name | 1 of 1: SAMP_OFFICES_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Area Name] [kb:sampleapp::pres::Sample Sales.Dim Offices.Area Name] |
| Company | 1 of 1: SAMP_OFFICES_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Company] [kb:sampleapp::pres::Sample Sales.Dim Offices.Company] |
| Company Key | 1 of 1: SAMP_OFFICES_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Company Key] [kb:sampleapp::pres::Sample Sales.Dim Offices.Company Key] |
| Department | 1 of 1: SAMP_OFFICES_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Department] [kb:sampleapp::pres::Sample Sales.Dim Offices.Department] |
| Dept Key | 1 of 1: SAMP_OFFICES_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Dept Key] [kb:sampleapp::pres::Sample Sales.Dim Offices.Dept Key] |
| Office Dsc | 1 of 1: SAMP_OFFICES_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Office Dsc] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Dsc] |
| Office Key | 1 of 1: SAMP_OFFICES_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Office Key] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Key] |
| Org Key | 1 of 1: SAMP_OFFICES_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Org Key] [kb:sampleapp::pres::Sample Sales.Dim Offices.Org Key] |
| Organization | 1 of 1: SAMP_OFFICES_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Organization] [kb:sampleapp::pres::Sample Sales.Dim Offices.Organization] |

### Measures and fields report authors do not see

Shown to report authors: NO (it has no presentation column in this subject area) [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Sequence].

| Field | In sources | Evidence |
|---|---|---|
| Sequence | 1 of 1: SAMP_OFFICES_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Sequence] |

The meaning of Sequence is not recorded (open question Q9).

### Where the data comes from

Dim Offices has one source, SAMP_OFFICES_D [kb:sampleapp::bmm::SAMPLESALES.Dim Offices].

#### Source "SAMP_OFFICES_D"

- Active: true [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D].
- Priority group: not recorded [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D].
- Level of detail (grain; the source's group by): ` GROUPBYLEVEL("SAMPLESALES"."Office Hierarchy"."Office Detail")` [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D].
- No parent-child hierarchy is recorded for this source.
- No content filter is recorded for this source.

Database tables this source reads:

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| SAMP_OFFICES_D (see the section Database table SAMP_OFFICES_D) | xe.SAMPLESALES | none | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#table0] |

This source reads one table, so it makes no join.

Mapping (Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.)

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Company | SAMP_OFFICES_D.COMPANY | type VARCHAR, precision 14, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#map0] |
| Company Key | SAMP_OFFICES_D.COMPANY_KEY | type DOUBLE, precision 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#map1] |
| Department | SAMP_OFFICES_D.DEPARTMENT | type VARCHAR, precision 25, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#map2] |
| Dept Key | SAMP_OFFICES_D.DEPT_KEY | type DOUBLE, precision 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#map3] |
| Office Dsc | SAMP_OFFICES_D.OFFICE_DSC | type VARCHAR, precision 17, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#map4] |
| Office Key | SAMP_OFFICES_D.OFFICE_KEY | type DOUBLE, precision 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#map5] |
| Org Key | SAMP_OFFICES_D.ORG_KEY | type DOUBLE, precision 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#map6] |
| Organization | SAMP_OFFICES_D.ORGANIZATION | type VARCHAR, precision 18, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#map7] |
| Sequence | SAMP_OFFICES_D.SEQUENCE | type DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#map8] |
| Area Name | SAMP_OFFICES_D.AREA_NAME | type VARCHAR, precision 25, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#map9] |

### Points to note

- Sequence is the one field of Dim Offices that report authors do not see; it is mapped from SAMP_OFFICES_D.SEQUENCE [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#map8] (open question Q9).
- The level of detail of the source names "Office Detail" in "Office Hierarchy" [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D]; this section does not describe that drill path.

## Dim Products

The business table Dim Products belongs to the business model SAMPLESALES. It has 12 columns, 0 of them measures, 1 source, and 3 columns that are not shown to report authors in this subject area [kb:sampleapp::bmm::SAMPLESALES.Dim Products]. Its key is SAMP_PRODUCTS_D_Key, made of the field Prod Key, recorded as primary key: true [kb:sampleapp::bmm::SAMPLESALES.Dim Products.key.SAMP_PRODUCTS_D_Key]. The fields report authors see are listed under Fields; the three they do not see are listed under Measures and fields report authors do not see [kb:sampleapp::bmm::SAMPLESALES.Dim Products].

### Keys

| Key | Primary key (as recorded) | Fields | Evidence |
|---|---|---|---|
| SAMP_PRODUCTS_D_Key | true | Prod Key | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.key.SAMP_PRODUCTS_D_Key] |

### Measures

This table has no measures; the printout counts 0 [kb:sampleapp::bmm::SAMPLESALES.Dim Products].

### Fields

| Field | In sources | Evidence |
|---|---|---|
| Brand | 1 of 1: SAMP_PRODUCTS_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Brand] [kb:sampleapp::pres::Sample Sales.Dim Products.Brand] |
| Brand Key | 1 of 1: SAMP_PRODUCTS_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Brand Key] [kb:sampleapp::pres::Sample Sales.Dim Products.Brand Key] |
| Lob | 1 of 1: SAMP_PRODUCTS_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Lob] [kb:sampleapp::pres::Sample Sales.Dim Products.Lob] |
| Lob Key | 1 of 1: SAMP_PRODUCTS_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Lob Key] [kb:sampleapp::pres::Sample Sales.Dim Products.Lob Key] |
| Prod Dsc | 1 of 1: SAMP_PRODUCTS_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Dsc] [kb:sampleapp::pres::Sample Sales.Dim Products.Prod Dsc] |
| Prod Dsc (Translated) | 0 of 1; it is a formula, see below | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Dsc (Translated)] [kb:sampleapp::pres::Sample Sales.Dim Products.Prod Dsc (Translated)] |
| Prod Key | 1 of 1: SAMP_PRODUCTS_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Key] [kb:sampleapp::pres::Sample Sales.Dim Products.Prod Key] |
| Type | 1 of 1: SAMP_PRODUCTS_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Type] [kb:sampleapp::pres::Sample Sales.Dim Products.Type] |
| Type Key | 1 of 1: SAMP_PRODUCTS_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Type Key] [kb:sampleapp::pres::Sample Sales.Dim Products.Type Key] |

The field Prod Dsc (Translated) is a formula, calculated from other logical objects. Its text, as printed [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Dsc (Translated)]:

```
Lookup(SPARSE   "SAMPLESALES"."Dim Products (Translated)"."PROD_DESC" ,  "SAMPLESALES"."Dim Products"."Prod Dsc"  , "SAMPLESALES"."Dim Products"."Prod Key", VALUEOF(NQ_SESSION.WEBLANGUAGE) )
```

The export records no run-time value for NQ_SESSION.WEBLANGUAGE. Which fields read the lookup table and for which languages is open question Q3; what value a user gets at run time is open question Q6.

### Measures and fields report authors do not see

| Field | In sources | Evidence |
|---|---|---|
| Attribute 1 | 1 of 1: SAMP_PRODUCTS_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Attribute 1] |
| Attribute 2 | 1 of 1: SAMP_PRODUCTS_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Attribute 2] |
| Sequence | 1 of 1: SAMP_PRODUCTS_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Sequence] |

For each of the three, the printout says: shown to report authors: NO (it has no presentation column in this subject area) [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Attribute 1] [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Attribute 2] [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Sequence]. None of the three is a measure. What they hold is not described; see open question Q10.

### Where the data comes from

#### Source "SAMP_PRODUCTS_D"

The source is active: true. Priority group: not recorded [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D]. Level of detail (grain): `GROUPBYLEVEL("SAMPLESALES"."Products Hierararchy"."Product Detail")` [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D]. Physical tables it is built on: 1 (one table, so the source makes no join) [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D].

No parent-child hierarchy is recorded for this source.

No content filter is recorded for this source.

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| SAMP_PRODUCTS_D | xe.SAMPLESALES | none | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#table0] |

Each is described in the section Database table SAMP_PRODUCTS_D.

This source reads one table, so it makes no join [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D].

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Attribute 1 | SAMP_PRODUCTS_D.ATTRIBUTE_1 | type VARCHAR, precision 7, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map0] |
| Attribute 2 | SAMP_PRODUCTS_D.ATTRIBUTE_2 | type VARCHAR, precision 6, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map1] |
| Type Key | SAMP_PRODUCTS_D.TYPE_KEY | type DOUBLE, precision 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map10] |
| Brand | SAMP_PRODUCTS_D.BRAND | type VARCHAR, precision 8, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map2] |
| Brand Key | SAMP_PRODUCTS_D.BRAND_KEY | type DOUBLE, precision 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map3] |
| Lob | SAMP_PRODUCTS_D.LOB | type VARCHAR, precision 13, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map4] |
| Lob Key | SAMP_PRODUCTS_D.LOB_KEY | type DOUBLE, precision 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map5] |
| Prod Dsc | SAMP_PRODUCTS_D.PROD_DSC | type VARCHAR, precision 26, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map6] |
| Prod Key | SAMP_PRODUCTS_D.PROD_KEY | type DOUBLE, precision 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map7] |
| Sequence | SAMP_PRODUCTS_D.SEQUENCE | type DOUBLE, precision 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map8] |
| Type | SAMP_PRODUCTS_D.TYPE | type VARCHAR, precision 12, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map9] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Points to note

- Lob: its identifier is held by logical column "Dim Products"."Lob Key" [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Lob].
- Prod Dsc: its identifier is held by logical column "Dim Products"."Prod Key" [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Dsc].
- Type: its identifier is held by logical column "Dim Products"."Type Key" [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Type].
- Prod Dsc (Translated) is mapped in 0 of 1 sources; its formula names the column PROD_DESC of the table "Dim Products (Translated)". See the section Dim Products (Translated) [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Dsc (Translated)].

## Dim Products (Translated)

Dim Products (Translated) is a business table of the business model SAMPLESALES. It is marked as a lookup table (read through the LOOKUP function, typically for translated names; not joined like a dimension). It has 3 columns, none of them a measure, none shown to report authors in this subject area, and 1 source [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated)].

### Keys

| Key | Primary key (as recorded) | Fields | Evidence |
|---|---|---|---|
| PK_PROD_TRANS1 | true | PROD_KEY, LANG_ID | [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).key.PK_PROD_TRANS1] |

### Measures

This table has no measures.

### Fields

This table has no fields that report authors see.

### Measures and fields report authors do not see

| Field | In sources | Evidence |
|---|---|---|
| LANG_ID | 1 of 1: "SAMP_PRODUCTS_D_TRANSLATION" | [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).LANG_ID] |
| PROD_DESC | 1 of 1: "SAMP_PRODUCTS_D_TRANSLATION" | [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).PROD_DESC] |
| PROD_KEY | 1 of 1: "SAMP_PRODUCTS_D_TRANSLATION" | [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).PROD_KEY] |

### Where the data comes from

#### Source "SAMP_PRODUCTS_D_TRANSLATION"

The source is active. Its priority group is not recorded (empty; it does not mean lowest). Its level of detail is not recorded: the repository gives this source no level of detail. It is built on 1 database table, so it makes no join [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).src.SAMP_PRODUCTS_D_TRANSLATION].

No content filter is recorded for this source.

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| SAMP_PRODUCTS_D_TRANSLATION (see the section Database table SAMP_PRODUCTS_D_TRANSLATION) | xe.SAMPLESALES | none | [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).src.SAMP_PRODUCTS_D_TRANSLATION#table0] |

This source reads one table, so it makes no join.

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| LANG_ID | SAMP_PRODUCTS_D_TRANSLATION.LANG_ID | type VARCHAR, precision 2, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).src.SAMP_PRODUCTS_D_TRANSLATION#map0] |
| PROD_DESC | SAMP_PRODUCTS_D_TRANSLATION.PROD_DESC | type VARCHAR, precision 50, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).src.SAMP_PRODUCTS_D_TRANSLATION#map1] |
| PROD_KEY | SAMP_PRODUCTS_D_TRANSLATION.PROD_KEY | type DOUBLE, precision 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).src.SAMP_PRODUCTS_D_TRANSLATION#map2] |

### Points to note

- No column of this table is shown to report authors, and it is marked as a lookup table [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated)]. Where it is read from is not stated in this unit (open question Q3).

## Dim Sales Rep

Dim Sales Rep is a business table of the business model SAMPLESALES. [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep] It has 5 columns (counted), of which 0 are measures, and 0 are not shown to report authors in this subject area. [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep] The repository declares 1 table source for it, and 1 table source is described below. [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep]

### Keys

| Key | Primary key (as recorded) | Fields | Evidence |
|---|---|---|---|
| EMP_ID | true | Employee ID | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.key.EMP_ID] |

### Measures

This table has no measures. [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep]

### Fields

| Field | In sources | Evidence |
|---|---|---|
| Distance (open question Q11) | 1 of 1: LTS Employee | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.Distance] [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Distance] |
| Employee ID | 1 of 1: LTS Employee | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.Employee ID] [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Employee ID] |
| Employee Name | 1 of 1: LTS Employee | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.Employee Name] [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Employee Name] |
| Manager ID | 1 of 1: LTS Employee | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.Manager ID] [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Manager ID] |
| Office ID | 1 of 1: LTS Employee | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.Office ID] [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Office ID] |

### Measures and fields report authors do not see

Every column of this table is shown to report authors in this subject area, so none is left out. [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep]

### Where the data comes from

#### Source "LTS Employee"

- Active: true. Priority group: not recorded. Level of detail (grain; the source's group by): `GROUPBYLEVEL("SAMPLESALES"."Sales Rep Hierarchy"."Detail")` (open question Q12). [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee]
- Parent-child hierarchy: the relationships are held in physical table "EMP_PARENT_CHILD", which the printout describes as its closure table. The section Database table EMP_PARENT_CHILD names its member, parent, distance and leaf columns. [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee]
- Content filter: No content filter is recorded for this source.
- Physical tables: the source is built on 2 physical tables, so it joins them. [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee]

Database tables read by this source:

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| EMPLOYEE (see the section Database table EMPLOYEE) | xe.SAMPLESALES | none | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#table0] |
| EMP_PARENT_CHILD (see the section Database table EMP_PARENT_CHILD) | xe.SAMPLESALES | none | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#table1] |

Joins within this source:

| Listed under | From | To | Join type | Cardinality | On | Evidence |
|---|---|---|---|---|---|---|
| EMPLOYEE | EMPLOYEE | EMP_PARENT_CHILD | Inner | ONE TO MANY | foreign key EMP_PARENT_CHILD_FKey: `"EMP_PARENT_CHILD" ("ANCESTOR_KEY") = "EMPLOYEE" ("EMP_ID")` | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#table0.join0] |
| EMP_PARENT_CHILD | EMP_PARENT_CHILD | EMPLOYEE | Inner | MANY TO ONE | foreign key EMP_PARENT_CHILD_FKey: `"EMP_PARENT_CHILD" ("ANCESTOR_KEY") = "EMPLOYEE" ("EMP_ID")` | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#table1.join0] |

Mapping of the fields to database columns:

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Employee ID | EMPLOYEE.EMP_ID | type DOUBLE, precision 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map0] |
| Employee Name | EMPLOYEE.EMP_NAME | type VARCHAR, precision 40, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map1] |
| Manager ID | EMPLOYEE.MANAGER_ID | type DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map2] |
| Office ID | EMPLOYEE.OFFICE_ID | type DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map3] |
| Distance (open question Q11) | EMP_PARENT_CHILD.DISTANCE | type INT, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map4] |

### Points to note

- Distance is the only field read from EMP_PARENT_CHILD; the other four fields are read from EMPLOYEE. [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map4] [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map0]
- The printout says nothing about what a value of Distance stands for (open question Q11). [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map4]
- The printout does not say what one row of Dim Sales Rep stands for at the level "Detail" (open question Q12). [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee]

## Dim Time

Dim Time is a business table of the business model SAMPLESALES. It has 6 columns, 0 measures and 2 table sources, as its line counts them [kb:sampleapp::bmm::SAMPLESALES.Dim Time]. The two table sources are "LTS Time Day" and "LTS Time Month" [kb:sampleapp::bmm::SAMPLESALES.Dim Time].

### Keys

| Key | Primary key (as recorded) | Fields | Evidence |
|---|---|---|---|
| SAMP_TIME_DAY_D_Key | true | Calendar Date | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.key.SAMP_TIME_DAY_D_Key] |

### Measures

This table has no measures [kb:sampleapp::bmm::SAMPLESALES.Dim Time].

### Fields

Each field is shown to report authors in the presentation table "Dim Time" under its own name. The name shown to users (display name) is a formula, quoted exactly. What the values behind these formulas hold is not stated in the export (open question Q13).

| Field | In sources (n of m, and their names) | Name shown to users (display name) | Evidence |
|---|---|---|---|
| Calendar Date | 1 of 2: "LTS Time Day" | `VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time_Calendar_Date)` | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Calendar Date] [kb:sampleapp::pres::Sample Sales.Dim Time.Calendar Date] |
| Per Name Half | 2 of 2: "LTS Time Day", "LTS Time Month" | `VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time_Per_Name_Half)` | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Half] [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Half] |
| Per Name Month | 2 of 2: "LTS Time Day", "LTS Time Month" | `VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time_Per_Name_Month)` | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Month] [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Month] |
| Per Name Qtr | 2 of 2: "LTS Time Day", "LTS Time Month" | `VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time_Per_Name_Qtr)` | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Qtr] [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Qtr] |
| Per Name Week | 1 of 2: "LTS Time Day" | `VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time_Per_Name_Week)` | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Week] [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Week] |
| Per Name Year | 2 of 2: "LTS Time Day", "LTS Time Month" | `VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time_Per_Name_Year)` | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Year] [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Year] |

### Measures and fields report authors do not see

No column of this table is hidden from report authors in this subject area: the count is 0 [kb:sampleapp::bmm::SAMPLESALES.Dim Time].

### Where the data comes from

The table has two table sources, "LTS Time Day" and "LTS Time Month" [kb:sampleapp::bmm::SAMPLESALES.Dim Time].

#### Source "LTS Time Day"

The source is active: true. Its priority group is not recorded [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day]. Its level of detail (grain; the source's group by) is `GROUPBYLEVEL("SAMPLESALES"."Time Hierarchy"."Dim Time Detail")` [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day]. No parent-child hierarchy is recorded for this source. No content filter is recorded for this source.

It is built on 1 database table, so the source makes no join [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day].

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| SAMP_TIME_DAY_D | xe.SAMPLESALES | none | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#table0] |

See the section Database table SAMP_TIME_DAY_D.

Mapping of the logical columns:

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Per Name Year | SAMP_TIME_DAY_D.PER_NAME_YEAR | type VARCHAR, precision 4, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map0] |
| Per Name Week | SAMP_TIME_DAY_D.PER_NAME_WEEK | type VARCHAR, precision 12, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map1] |
| Per Name Half | SAMP_TIME_DAY_D.PER_NAME_HALF | type VARCHAR, precision 8, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map2] |
| Per Name Month | SAMP_TIME_DAY_D.PER_NAME_MONTH | type VARCHAR, precision 9, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map3] |
| Per Name Qtr | SAMP_TIME_DAY_D.PER_NAME_QTR | type VARCHAR, precision 7, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map4] |
| Calendar Date | SAMP_TIME_DAY_D.CALENDAR_DATE | type DATE, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map5] |

#### Source "LTS Time Month"

The source is active: true. Its priority group is not recorded [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month]. Its level of detail (grain; the source's group by) is `GROUPBYLEVEL("SAMPLESALES"."Time Hierarchy"."Month")` [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month]. No parent-child hierarchy is recorded for this source. No content filter is recorded for this source.

It is built on 1 database table, so the source makes no join [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month].

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| SAMP_TIME_MTH_D | xe.SAMPLESALES | none | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month#table0] |

See the section Database table SAMP_TIME_MTH_D.

Mapping of the logical columns:

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Per Name Year | SAMP_TIME_MTH_D.PER_NAME_YEAR | type VARCHAR, precision 4, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month#map0] |
| Per Name Half | SAMP_TIME_MTH_D.PER_NAME_HALF | type VARCHAR, precision 8, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month#map1] |
| Per Name Month | SAMP_TIME_MTH_D.PER_NAME_MONTH | type VARCHAR, precision 9, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month#map2] |
| Per Name Qtr | SAMP_TIME_MTH_D.PER_NAME_QTR | type VARCHAR, precision 7, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month#map3] |

### Points to note

- Per Name Week and Calendar Date are each mapped in one table source only, "LTS Time Day" [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Week] [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Calendar Date].
- Per Name Year is recorded as nullable not stated in "LTS Time Day" [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map0] and as nullable true in "LTS Time Month" [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month#map0].

## Database table EMPLOYEE

EMPLOYEE is a database table in xe.SAMPLESALES, type "none"; it is not an alias of another table. The repository lists 4 columns for it, all 4 mapped by a field of this subject area, and 1 key [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE]. No object name in the database and no query is recorded for this table: the repository knows the table only by its name.

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | EMP_ID | DOUBLE | 15 | not recorded | not stated | `samplesales` | Dim Sales Rep, Employee ID | [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE.EMP_ID] |
| 2 | EMP_NAME | VARCHAR | 40 | not recorded | true | `samplesales` | Dim Sales Rep, Employee Name | [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE.EMP_NAME] |
| 3 | MANAGER_ID | DOUBLE | 15 | not recorded | true | `samplesales` | Dim Sales Rep, Manager ID | [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE.MANAGER_ID] |
| 4 | OFFICE_ID | DOUBLE | 15 | not recorded | true | `samplesales` | Dim Sales Rep, Office ID | [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE.OFFICE_ID] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

| Key | Columns | Evidence |
|---|---|---|
| EMP_ID | EMP_ID | [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE.key.EMP_ID] |

The repository does not say whether a physical key is the primary key. 1 foreign key of this subject area points at exactly the column of this key [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE.key.EMP_ID].

### Foreign keys and joins

- Complex join "Complex Join#2": from FactCrossJoin to this table; stated in full in the section How the tables relate.
- Foreign key "EMP_PARENT_CHILD_FKey": from EMP_PARENT_CHILD (ANCESTOR_KEY) to this table (EMP_ID); stated in full in the section How the tables relate.

### Read by

The source "LTS Employee" of the business table Dim Sales Rep (listed in the unit without a row identifier).

## Database table EMP_PARENT_CHILD

EMP_PARENT_CHILD is a database table in xe.SAMPLESALES, type "none"; it is not an alias of another table [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD]. The repository records it as the relationship table of a parent-child hierarchy, with one row per member and ancestor. The member column is MEMBER_KEY, the parent (ancestor) column is ANCESTOR_KEY, the distance column (steps between the two) is DISTANCE, and the leaf-flag column is IS_LEAF [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD]. The repository lists 4 columns for the table, 1 of them mapped by a logical column of this subject area, and 1 key [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD].

Its object in the database, for the database type DefaultMulDB, is `EMP_PARENT_CHILD` [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD.def.DefaultMulDB].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | MEMBER_KEY | DOUBLE | 15 | not recorded | not stated | not recorded | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD.MEMBER_KEY] |
| 2 | ANCESTOR_KEY | DOUBLE | 15 | not recorded | not stated | not recorded | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD.ANCESTOR_KEY] |
| 3 | DISTANCE | INT | not recorded | not recorded | not stated | not recorded | Dim Sales Rep, Distance | [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD.DISTANCE] |
| 4 | IS_LEAF | INT | not recorded | not recorded | not stated | not recorded | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD.IS_LEAF] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

| Key | Columns | Evidence |
|---|---|---|
| EMP_PARENT_CHILD_Key | MEMBER_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD.key.EMP_PARENT_CHILD_Key] |

One foreign key of this subject area points at exactly these columns [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD.key.EMP_PARENT_CHILD_Key]. The repository does not say whether a physical key is the primary key (stated in the unit without a row identifier; open question Q4).

### Foreign keys and joins

- EMP_PARENT_CHILD_FKey: from this table, column ANCESTOR_KEY, to EMPLOYEE, column EMP_ID; stated in full in the section How the tables relate.
- SAMP_REVENUE_F_FKey#4: from SAMP_REVENUE_F, column EMPLOYEE_KEY, to this table, column MEMBER_KEY; stated in full in the section How the tables relate.

### Read by

- The source "LTS Employee" of the business table Dim Sales Rep (listed in the unit without a row identifier).

## Database table FactCrossJoin

FactCrossJoin is a physical table in xe.SAMPLESALES. Its type is select. It is not an alias of another table [kb:sampleapp::phys::xe.SAMPLESALES.FactCrossJoin]. The export gives its query text and no meaning for it (open question Q8).

Its query in the database, for the database type DefaultMulDB, is `select 1 Preserve from dual` [kb:sampleapp::phys::xe.SAMPLESALES.FactCrossJoin.def.DefaultMulDB].

The repository lists 1 column for it, 1 of them mapped by a logical column of this subject area, and 0 keys [kb:sampleapp::phys::xe.SAMPLESALES.FactCrossJoin].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | Preserve | DOUBLE | not recorded | not recorded | not stated | not recorded | Fact Revenue, Preserve | [kb:sampleapp::phys::xe.SAMPLESALES.FactCrossJoin.Preserve] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

Keys: not recorded. The repository declares no key for this table, so nothing in the repository says which column(s) identify a row [kb:sampleapp::phys::xe.SAMPLESALES.FactCrossJoin]. The repository does not say whether a physical key is the primary key [kb:sampleapp::phys::xe.SAMPLESALES.FactCrossJoin].

### Foreign keys and joins

- Complex Join (kind complex_join): from FactCrossJoin to "SAMP_OFFICES_D". Stated in full in the section How the tables relate.
- Complex Join#1 (kind complex_join): from FactCrossJoin to "SAMP_PRODUCTS_D". Stated in full in the section How the tables relate.
- Complex Join#2 (kind complex_join): from FactCrossJoin to "EMPLOYEE". Stated in full in the section How the tables relate.

### Read by

The source FactCrossJoin of the business table Fact Revenue (listed in the unit without a row identifier). See the section Fact Revenue.

## Database table SAMP_OFFICES_D

SAMP_OFFICES_D is a database table in xe.SAMPLESALES, type "none"; it is not an alias of another table. The repository lists 10 columns for it, of which 10 are mapped by a field of this subject area, and 1 key [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D].

What the table is in the database: not recorded. No SQL and no separate object name are recorded; the repository knows the table only by its name [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | COMPANY | VARCHAR | 14 | not recorded | true | `samplesales` | Dim Offices, Company | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D.COMPANY] |
| 2 | COMPANY_KEY | DOUBLE | 15 | not recorded | not stated | `samplesales` | Dim Offices, Company Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D.COMPANY_KEY] |
| 3 | DEPARTMENT | VARCHAR | 25 | not recorded | true | `samplesales` | Dim Offices, Department | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D.DEPARTMENT] |
| 4 | DEPT_KEY | DOUBLE | 15 | not recorded | not stated | `samplesales` | Dim Offices, Dept Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D.DEPT_KEY] |
| 5 | OFFICE_DSC | VARCHAR | 17 | not recorded | true | `samplesales` | Dim Offices, Office Dsc | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D.OFFICE_DSC] |
| 6 | OFFICE_KEY | DOUBLE | 15 | not recorded | not stated | `samplesales` | Dim Offices, Office Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D.OFFICE_KEY] |
| 7 | ORGANIZATION | VARCHAR | 18 | not recorded | true | `samplesales` | Dim Offices, Organization | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D.ORGANIZATION] |
| 8 | ORG_KEY | DOUBLE | 15 | not recorded | not stated | `samplesales` | Dim Offices, Org Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D.ORG_KEY] |
| 9 | SEQUENCE | DOUBLE | 15 | not recorded | true | `samplesales` | Dim Offices, Sequence (the field report authors do not see; open question Q9) | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D.SEQUENCE] |
| 10 | AREA_NAME | VARCHAR | 25 | not recorded | true | not recorded | Dim Offices, Area Name | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D.AREA_NAME] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

The repository does not say whether a physical key is the primary key. The same doubt for EMP_PARENT_CHILD_Key is open question Q4.

| Key | Columns | Evidence |
|---|---|---|
| SAMP_OFFICES_D_Key | OFFICE_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D.key.SAMP_OFFICES_D_Key] |

The repository counts 2 foreign keys that point at exactly these columns (listed below).

### Foreign keys and joins

- Complex join "Complex Join" from "FactCrossJoin" to this table; no column is printed. Stated in full in the section How the tables relate.
- Foreign key "SAMP_REVENUE_F_FKey#1" from SAMP_REVENUE_F (OFFICE_KEY) to this table (OFFICE_KEY). Stated in full in the section How the tables relate.
- Foreign key "SAMP_TARGETS_F_FKey#1" from SAMP_TARGETS_F (OFFICE_KEY) to this table (OFFICE_KEY). Stated in full in the section How the tables relate.

### Read by

The table source SAMP_OFFICES_D of the business table Dim Offices reads this table (no row identifier here; see the section Dim Offices).

## Database table SAMP_PRODUCTS_D

SAMP_PRODUCTS_D is a database table in xe.SAMPLESALES, type "none"; it is not an alias of another physical table. The repository lists 11 columns for it, of which 11 are mapped by a logical column of this subject area, and 1 key [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D].

Object in the database: not recorded. No SQL and no separate object name are recorded; the repository knows the table only by the name above [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | ATTRIBUTE_1 | VARCHAR | 7 | not recorded | true | `samplesales` | Dim Products, Attribute 1 | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D.ATTRIBUTE_1] |
| 2 | ATTRIBUTE_2 | VARCHAR | 6 | not recorded | true | `samplesales` | Dim Products, Attribute 2 | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D.ATTRIBUTE_2] |
| 3 | BRAND | VARCHAR | 8 | not recorded | true | `samplesales` | Dim Products, Brand | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D.BRAND] |
| 4 | BRAND_KEY | DOUBLE | 15 | not recorded | not stated | `samplesales` | Dim Products, Brand Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D.BRAND_KEY] |
| 5 | LOB | VARCHAR | 13 | not recorded | true | `samplesales` | Dim Products, Lob | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D.LOB] |
| 6 | LOB_KEY | DOUBLE | 15 | not recorded | not stated | `samplesales` | Dim Products, Lob Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D.LOB_KEY] |
| 7 | PROD_DSC | VARCHAR | 26 | not recorded | true | `samplesales` | Dim Products, Prod Dsc | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D.PROD_DSC] |
| 8 | PROD_KEY | DOUBLE | 15 | not recorded | not stated | `samplesales` | Dim Products, Prod Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D.PROD_KEY] |
| 9 | SEQUENCE | DOUBLE | 15 | not recorded | not stated | `samplesales` | Dim Products, Sequence | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D.SEQUENCE] |
| 10 | TYPE | VARCHAR | 12 | not recorded | true | `samplesales` | Dim Products, Type | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D.TYPE] |
| 11 | TYPE_KEY | DOUBLE | 15 | not recorded | not stated | `samplesales` | Dim Products, Type Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D.TYPE_KEY] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

ATTRIBUTE_1, ATTRIBUTE_2 and SEQUENCE are mapped to the fields Attribute 1, Attribute 2 and Sequence of Dim Products; what they hold is open (open question Q10).

### Keys

| Key | Columns | Evidence |
|---|---|---|
| SAMP_PRODUCTS_D_Key | PROD_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D.key.SAMP_PRODUCTS_D_Key] |

Foreign keys of this subject area that point at exactly these columns: 4 [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D.key.SAMP_PRODUCTS_D_Key].

The repository does not say whether a physical key is the primary key. For this key, whether it is the primary key is not recorded (open question Q14). [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D.key.SAMP_PRODUCTS_D_Key]

### Foreign keys and joins

- Complex Join#1 (complex join): from "FactCrossJoin" to SAMP_PRODUCTS_D. Stated in full in the section How the tables relate.
- SAMP_PRODUCTS_D_TRANSLATION_FKey (foreign key): from SAMP_PRODUCTS_D_TRANSLATION (PROD_KEY) to SAMP_PRODUCTS_D (PROD_KEY). Stated in full in the section How the tables relate.
- SAMP_REVENUE_A_FKey#1 (foreign key): from SAMP_REVENUE_A (PROD_KEY) to SAMP_PRODUCTS_D (PROD_KEY). Stated in full in the section How the tables relate.
- SAMP_REVENUE_F_FKey#2 (foreign key): from SAMP_REVENUE_F (PROD_KEY) to SAMP_PRODUCTS_D (PROD_KEY). Stated in full in the section How the tables relate.
- SAMP_TARGETS_F_FKey#2 (foreign key): from SAMP_TARGETS_F (PROD_KEY) to SAMP_PRODUCTS_D (PROD_KEY). Stated in full in the section How the tables relate.

### Read by

The source "SAMP_PRODUCTS_D" of the business table Dim Products (no row identifier here); see the section Dim Products.

## Database table SAMP_PRODUCTS_D_TRANSLATION

SAMP_PRODUCTS_D_TRANSLATION is a database table in xe.SAMPLESALES, type "none"; it is not an alias of another physical table [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION]. The repository lists 3 columns for it (counted), 3 of them mapped by a field of this subject area, and 1 key [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION].

Its object in the database, for the database type DefaultMulDB, is `SAMP_PRODUCTS_D_TRANSLATION` [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.def.DefaultMulDB].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | LANG_ID | VARCHAR | 2 | not recorded | not stated | `samplesales` | Dim Products (Translated), LANG_ID | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.LANG_ID] |
| 2 | PROD_DESC | VARCHAR | 50 | not recorded | not stated | `samplesales` | Dim Products (Translated), PROD_DESC | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.PROD_DESC] |
| 3 | PROD_KEY | DOUBLE | 15 | not recorded | not stated | `samplesales` | Dim Products (Translated), PROD_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.PROD_KEY] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

The repository does not say whether a physical key is the primary key [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.key.PK_PROD_TRANS1]. The same doubt as in open question Q4 applies to PK_PROD_TRANS1.

| Key | Columns | Evidence |
|---|---|---|
| PK_PROD_TRANS1 | LANG_ID, PROD_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.key.PK_PROD_TRANS1] |

Foreign keys of this subject area that point at exactly these columns: 0 [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.key.PK_PROD_TRANS1].

### Foreign keys and joins

- Foreign key SAMP_PRODUCTS_D_TRANSLATION_FKey (kind foreign_key): from this table, column PROD_KEY, to SAMP_PRODUCTS_D, column PROD_KEY. Stated in full in the section How the tables relate. (listed in the unit without a row identifier)

### Read by

- Table source SAMP_PRODUCTS_D_TRANSLATION, of the business table Dim Products (Translated); see the section Dim Products (Translated). (listed in the unit without a row identifier) Which fields of that business table read this table, and for which languages, is open question Q3.

## Database table SAMP_REVENUE_A

SAMP_REVENUE_A is a database table in xe.SAMPLESALES, type none; it is not an alias of another physical table [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A]. The repository lists 5 columns for it, all 5 mapped by a field of this subject area, and 0 keys [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A]. Its object in the database, for database type DefaultMulDB, is `SAMP_REVENUE_A` [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.def.DefaultMulDB].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | BILL_MTH_KEY | DOUBLE | 15 | not recorded | true | `samplesales` | Fact Revenue: Bill Mth Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.BILL_MTH_KEY] |
| 2 | DISCNT_VALUE | DOUBLE | 7 | 2 | true | `samplesales` | Fact Revenue: Discnt Value | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.DISCNT_VALUE] |
| 3 | PROD_KEY | DOUBLE | 15 | not recorded | true | `samplesales` | Fact Revenue: Prod Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.PROD_KEY] |
| 4 | REVENUE | DOUBLE | 8 | 2 | true | `samplesales` | Fact Revenue: Revenue, All Products Revenue, All Months Revenue, Revenue (GBP), Revenue (EUR), Revenue (INR) | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.REVENUE] |
| 5 | UNITS | DOUBLE | 15 | not recorded | true | `samplesales` | Fact Revenue: Units | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.UNITS] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

Keys: not recorded. The repository declares no key for this table, so nothing in the repository says which column(s) identify a row. [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A]

### Foreign keys and joins

- SAMP_REVENUE_A_FKey: from BILL_MTH_KEY to SAMP_TIME_MTH_D (MTH_KEY); stated in full in the section How the tables relate.
- SAMP_REVENUE_A_FKey#1: from PROD_KEY to SAMP_PRODUCTS_D (PROD_KEY); stated in full in the section How the tables relate.

### Read by

The source Aggregate Revenue of the business table Fact Revenue (listed in the unit without a row identifier; see the section Fact Revenue).

## Database table SAMP_REVENUE_A_MTH

SAMP_REVENUE_A_MTH is a database table in xe.SAMPLESALES, type "none"; it is not an alias of another table. The repository lists 4 columns for it, all 4 mapped by a field of this subject area, and 0 keys [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH].

Not recorded: no SQL and no separate object name (listed in the unit without a row identifier). The repository knows the table only by its name.

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | BILL_MTH_KEY | DOUBLE | 22 | not recorded | true | `samplesales` | Fact Revenue, BILL_MTH_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH.BILL_MTH_KEY] |
| 2 | DISCNT_VALUE | DOUBLE | 22 | not recorded | true | `samplesales` | Fact Revenue, DISCNT_VALUE | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH.DISCNT_VALUE] |
| 3 | REVENUE | DOUBLE | 22 | not recorded | true | `samplesales` | Fact Revenue, Revenue | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH.REVENUE] |
| 4 | UNITS | DOUBLE | 22 | not recorded | true | `samplesales` | Fact Revenue, Units | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH.UNITS] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

Keys: not recorded. The repository declares no key for this table, so nothing in the repository says which column(s) identify a row (listed in the unit without a row identifier).

### Foreign keys and joins

SAMP_REVENUE_A_MTH_Foreign Key, a foreign key from BILL_MTH_KEY of this table to SAMP_TIME_MTH_D, column MTH_KEY; stated in full in the section How the tables relate (no row identifier here: each is stated in full, with its citation, in the unit joins).

### Read by

The source "Aggregate Revenue By Month" of the business table Fact Revenue, see the section Fact Revenue (no row identifier here: each source is stated in the unit of its logical table). Open question Q15 asks what a row of this table stands for; open question Q7 asks which source serves Revenue and Units.

## Database table SAMP_REVENUE_A_YR

SAMP_REVENUE_A_YR is a database table in xe.SAMPLESALES, of type none; it is not an alias of a physical table [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR]. The repository lists 4 columns for it, and 4 of them are mapped by a logical column of this subject area [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR]. It has 0 keys [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR]. Its object in the database, for database type DefaultMulDB, is `SAMP_REVENUE_A_YR` [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.def.DefaultMulDB].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | BILL_YEAR_KEY | DOUBLE | not recorded | not recorded | true | not recorded | Fact Revenue, BILL_YEAR_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.BILL_YEAR_KEY] |
| 2 | DISCNT_VALUE | DOUBLE | 22 | not recorded | true | `samplesales` | Fact Revenue, DISCNT_VALUE | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.DISCNT_VALUE] |
| 3 | REVENUE | DOUBLE | 22 | not recorded | true | `samplesales` | Fact Revenue, Revenue | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.REVENUE] |
| 4 | UNITS | DOUBLE | 22 | not recorded | true | `samplesales` | Fact Revenue, Units | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.UNITS] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

Keys: not recorded. The repository declares no key for this table, so nothing in the repository says which column(s) identify a row [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR]. The repository does not say whether a physical key is the primary key [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR]. (open question Q16)

### Foreign keys and joins

- Foreign key SAMP_REVENUE_A_YR_Foreign Key: from BILL_YEAR_KEY of this table to CAL_YEAR of SAMP_TIME_MTH_D; stated in full in the section How the tables relate.

### Read by

- The table source "Aggregate Revenue by Year" of the business table Fact Revenue reads this table (no row identifier here: see the section Fact Revenue).
- The columns REVENUE and UNITS are mapped by the fields Revenue and Units of Fact Revenue [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.REVENUE] [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.UNITS]; which source serves them is open question Q7.

## Database table SAMP_REVENUE_F

SAMP_REVENUE_F is a database table in xe.SAMPLESALES, type "none"; it is not an alias of another physical table. The repository lists 12 columns for it, of which 12 are mapped by a logical column of this subject area, and 0 keys [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F]. Its object in the database, for the database type DefaultMulDB, is `SAMP_REVENUE_F` [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.def.DefaultMulDB].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | BILL_DAY_DT | DATE | not recorded | not recorded | true | not recorded | Fact Revenue, Bill Day Dt | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.BILL_DAY_DT] |
| 2 | BILL_MTH_KEY | DOUBLE | 15 | not recorded | true | `samplesales` | Fact Revenue, Bill Mth Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.BILL_MTH_KEY] |
| 3 | DISCNT_VALUE | DOUBLE | 6 | 2 | true | `samplesales` | Fact Revenue, Discnt Value | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.DISCNT_VALUE] |
| 4 | OFFICE_KEY | DOUBLE | 15 | not recorded | true | `samplesales` | Fact Revenue, Office Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.OFFICE_KEY] |
| 5 | ORDER_DAY_DT | DATETIME | not recorded | not recorded | true | `samplesales` | Fact Revenue, Order Day Dt | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.ORDER_DAY_DT] |
| 6 | ORDER_NUMBER | DOUBLE | 15 | not recorded | true | `samplesales` | Fact Revenue, Order Number | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.ORDER_NUMBER] |
| 7 | ORDER_STATUS | VARCHAR | 11 | not recorded | true | `samplesales` | Fact Revenue, Order Status | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.ORDER_STATUS] |
| 8 | ORDER_TYPE | VARCHAR | 8 | not recorded | true | `samplesales` | Fact Revenue, Order Type | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.ORDER_TYPE] |
| 9 | PROD_KEY | DOUBLE | 15 | not recorded | true | `samplesales` | Fact Revenue, Prod Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.PROD_KEY] |
| 10 | REVENUE | DOUBLE | 7 | 2 | true | `samplesales` | Fact Revenue, All Products Revenue; Fact Revenue, All Months Revenue; Fact Revenue, Revenue (GBP); Fact Revenue, Revenue (EUR); Fact Revenue, Revenue (INR); Fact Revenue, Revenue | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.REVENUE] |
| 11 | UNITS | DOUBLE | 15 | not recorded | true | `samplesales` | Fact Revenue, Units | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.UNITS] |
| 12 | EMPLOYEE_KEY | INT | not recorded | not recorded | not stated | not recorded | Fact Revenue, Sales Employee Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.EMPLOYEE_KEY] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

How each logical column mapped to REVENUE is calculated is set out in the section Fact Revenue; the fixed numbers applied to REVENUE in one of its sources are open question Q5.

### Keys

Keys: not recorded. The repository declares no key for this table, so nothing in the repository says which column(s) identify a row. The repository does not say whether a physical key is the primary key. [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F]

### Foreign keys and joins

- SAMP_REVENUE_F_FKey: from this table BILL_MTH_KEY to SAMP_TIME_MTH_D (MTH_KEY); stated in full in the section How the tables relate.
- SAMP_REVENUE_F_FKey#1: from this table OFFICE_KEY to SAMP_OFFICES_D (OFFICE_KEY); stated in full in the section How the tables relate.
- SAMP_REVENUE_F_FKey#2: from this table PROD_KEY to SAMP_PRODUCTS_D (PROD_KEY); stated in full in the section How the tables relate.
- SAMP_REVENUE_F_FKey#3: from this table BILL_DAY_DT to SAMP_TIME_DAY_D (CALENDAR_DATE); stated in full in the section How the tables relate.
- SAMP_REVENUE_F_FKey#4: from this table EMPLOYEE_KEY to EMP_PARENT_CHILD (MEMBER_KEY); stated in full in the section How the tables relate.

### Read by

The source "SAMP_REVENUE_F" of the business table Fact Revenue (listed in the unit without a row identifier; see the section Fact Revenue).

## Database table SAMP_TARGETS_F

SAMP_TARGETS_F is a database table in xe.SAMPLESALES, type "none"; it is not an alias of another table. The repository lists 5 columns for it, of which 5 are mapped by a logical column of this subject area, and 0 keys [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F]. Its object in the database, for the database type DefaultMulDB, is `SAMP_TARGETS_F` [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.def.DefaultMulDB].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | BILL_MTH_KEY | DOUBLE | 15 | not recorded | true | `samplesales` | "Fact Target"."Bill Mth Key" | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.BILL_MTH_KEY] |
| 2 | OFFICE_KEY | DOUBLE | 15 | not recorded | true | `samplesales` | "Fact Target"."Office Key" | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.OFFICE_KEY] |
| 3 | PROD_KEY | DOUBLE | 15 | not recorded | true | `samplesales` | "Fact Target"."Prod Key" | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.PROD_KEY] |
| 4 | REVENUE | DOUBLE | 8 | 2 | true | `samplesales` | "Fact Target"."Revenue" | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.REVENUE] |
| 5 | UNITS | DOUBLE | 15 | not recorded | true | `samplesales` | "Fact Target"."Units" | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.UNITS] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

What the target measures hold is open question Q2.

### Keys

Keys: not recorded. The repository declares no key for this table, so nothing in the repository says which column(s) identify a row [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F]. The repository does not say whether a physical key is the primary key (open question Q17 concerns which columns identify a row).

### Foreign keys and joins

- SAMP_TARGETS_F_FKey: from this table BILL_MTH_KEY to SAMP_TIME_MTH_D MTH_KEY; stated in full in the section How the tables relate.
- SAMP_TARGETS_F_FKey#1: from this table OFFICE_KEY to SAMP_OFFICES_D OFFICE_KEY; stated in full in the section How the tables relate.
- SAMP_TARGETS_F_FKey#2: from this table PROD_KEY to SAMP_PRODUCTS_D PROD_KEY; stated in full in the section How the tables relate.

### Read by

The table source SAMP_TARGETS_F of the business table Fact Target (listed in the unit without a row identifier); see the section Fact Target.

## Database table SAMP_TIME_DAY_D

SAMP_TIME_DAY_D is a database table in xe.SAMPLESALES, type "none"; it is not an alias of another physical table [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D]. The repository lists 14 columns for it, 6 of them mapped by a logical column of this subject area, and 1 key. Its object in the database, for database type DefaultMulDB, is `SAMP_TIME_DAY_D` [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.def.DefaultMulDB].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | CALENDAR_DATE | DATE | not recorded | not recorded | not stated | not recorded | Dim Time, Calendar Date | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.CALENDAR_DATE] |
| 2 | DAY_KEY | DATE | not recorded | not recorded | not stated | not recorded | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.DAY_KEY] |
| 3 | DAY_OF_MONTH | DOUBLE | 15 | not recorded | not stated | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.DAY_OF_MONTH] |
| 4 | DAY_OF_WEEK | DOUBLE | 15 | not recorded | not stated | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.DAY_OF_WEEK] |
| 5 | DAY_OF_YEAR | DOUBLE | 15 | not recorded | not stated | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.DAY_OF_YEAR] |
| 6 | JULIAN_DAY_NUM | DOUBLE | 15 | not recorded | not stated | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.JULIAN_DAY_NUM] |
| 7 | JULIAN_MONTH_NUM | DOUBLE | 15 | not recorded | not stated | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.JULIAN_MONTH_NUM] |
| 8 | JULIAN_QTR_NUM | DOUBLE | 15 | not recorded | not stated | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.JULIAN_QTR_NUM] |
| 9 | JULIAN_WEEK_NUM | DOUBLE | 15 | not recorded | not stated | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.JULIAN_WEEK_NUM] |
| 10 | PER_NAME_HALF | VARCHAR | 8 | not recorded | not stated | `samplesales` | Dim Time, Per Name Half | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.PER_NAME_HALF] |
| 11 | PER_NAME_MONTH | VARCHAR | 9 | not recorded | not stated | `samplesales` | Dim Time, Per Name Month | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.PER_NAME_MONTH] |
| 12 | PER_NAME_QTR | VARCHAR | 7 | not recorded | not stated | `samplesales` | Dim Time, Per Name Qtr | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.PER_NAME_QTR] |
| 13 | PER_NAME_WEEK | VARCHAR | 12 | not recorded | not stated | `samplesales` | Dim Time, Per Name Week | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.PER_NAME_WEEK] |
| 14 | PER_NAME_YEAR | VARCHAR | 4 | not recorded | not stated | `samplesales` | Dim Time, Per Name Year | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.PER_NAME_YEAR] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

| Key | Columns | Evidence |
|---|---|---|
| SAMP_TIME_DAY_D_Key | CALENDAR_DATE | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.key.SAMP_TIME_DAY_D_Key] |

The repository does not say whether a physical key is the primary key (open question Q18) [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.key.SAMP_TIME_DAY_D_Key]. The printout records 1 foreign key of this subject area that points at exactly these columns, listed below.

### Foreign keys and joins

Foreign key SAMP_REVENUE_F_FKey#3, from SAMP_REVENUE_F (BILL_DAY_DT) to this table (CALENDAR_DATE). It is stated in full in the section How the tables relate.

### Read by

Source LTS Time Day, of the business table Dim Time, reads this table. See the section Dim Time.

## Database table SAMP_TIME_MTH_D

SAMP_TIME_MTH_D is a database table in xe.SAMPLESALES, type "none"; it is not an alias of another table. The repository lists 36 columns for it, 4 of them mapped by a logical column of this subject area, and 2 keys [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D].

Not recorded: no SQL and no separate object name. The repository knows the table only by the name above [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D].

### Columns

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled. No scale is printed on any column line, so Scale is "not recorded" in every row (counted from the column lines of this table).

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | BEG_OF_QTR_WID | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.BEG_OF_QTR_WID] |
| 2 | CAL_HALF | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.CAL_HALF] |
| 3 | CAL_HALF_YEAR_END_DATE | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.CAL_HALF_YEAR_END_DATE] |
| 4 | CAL_MONTH | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.CAL_MONTH] |
| 5 | CAL_MONTH_END_DATE | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.CAL_MONTH_END_DATE] |
| 6 | CAL_QTR | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.CAL_QTR] |
| 7 | CAL_QTR_END_DATE | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.CAL_QTR_END_DATE] |
| 8 | CAL_YEAR | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.CAL_YEAR] |
| 9 | CAL_YEAR_END_DATE | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.CAL_YEAR_END_DATE] |
| 10 | DAYS_IN_FSCL_HALF_YEAR | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.DAYS_IN_FSCL_HALF_YEAR] |
| 11 | DAYS_IN_FSCL_MONTH | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.DAYS_IN_FSCL_MONTH] |
| 12 | DAYS_IN_FSCL_QTR | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.DAYS_IN_FSCL_QTR] |
| 13 | DAYS_IN_FSCL_YEAR | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.DAYS_IN_FSCL_YEAR] |
| 14 | DAYS_IN_HALF_YEAR | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.DAYS_IN_HALF_YEAR] |
| 15 | DAYS_IN_MTH | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.DAYS_IN_MTH] |
| 16 | DAYS_IN_QTR | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.DAYS_IN_QTR] |
| 17 | DAYS_IN_YEAR | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.DAYS_IN_YEAR] |
| 18 | FSCL_HALF | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.FSCL_HALF] |
| 19 | FSCL_HALF_YEAR_END_DATE | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.FSCL_HALF_YEAR_END_DATE] |
| 20 | FSCL_MONTH | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.FSCL_MONTH] |
| 21 | FSCL_MONTH_END_DATE | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.FSCL_MONTH_END_DATE] |
| 22 | FSCL_QTR | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.FSCL_QTR] |
| 23 | FSCL_QTR_END_DATE | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.FSCL_QTR_END_DATE] |
| 24 | FSCL_YEAR | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.FSCL_YEAR] |
| 25 | FSCL_YEAR_END_DATE | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.FSCL_YEAR_END_DATE] |
| 26 | JULIAN_MONTH_NUM | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.JULIAN_MONTH_NUM] |
| 27 | JULIAN_QTR_NUM | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.JULIAN_QTR_NUM] |
| 28 | LOADED | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.LOADED] |
| 29 | MONTH_AGO_WID | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.MONTH_AGO_WID] |
| 30 | MTH_KEY | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.MTH_KEY] |
| 31 | PER_NAME_HALF | VARCHAR | 8 | not recorded | true | `samplesales` | Dim Time, Per Name Half | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.PER_NAME_HALF] |
| 32 | PER_NAME_MONTH | VARCHAR | 9 | not recorded | true | `samplesales` | Dim Time, Per Name Month | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.PER_NAME_MONTH] |
| 33 | PER_NAME_QTR | VARCHAR | 7 | not recorded | true | `samplesales` | Dim Time, Per Name Qtr | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.PER_NAME_QTR] |
| 34 | PER_NAME_YEAR | VARCHAR | 4 | not recorded | true | `samplesales` | Dim Time, Per Name Year | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.PER_NAME_YEAR] |
| 35 | QUARTER_AGO_WID | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.QUARTER_AGO_WID] |
| 36 | YEAR_AGO_WID | DOUBLE | 15 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.YEAR_AGO_WID] |

### Keys

The repository does not say whether a physical key is the primary key [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D] (open question Q19).

| Key | Columns | Evidence |
|---|---|---|
| SAMP_TIME_MTH_D_Key | MTH_KEY; foreign keys of this subject area that point at exactly these columns: 4 | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.key.SAMP_TIME_MTH_D_Key] |
| SAMP_TIME_MTH_D_Key#1 | CAL_YEAR; foreign keys of this subject area that point at exactly these columns: 1 | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.key.SAMP_TIME_MTH_D_Key#1] |

### Foreign keys and joins

- Foreign key SAMP_REVENUE_A_FKey: from SAMP_REVENUE_A, column BILL_MTH_KEY, to this table, column MTH_KEY; stated in full in the section How the tables relate.
- Foreign key SAMP_REVENUE_A_MTH_Foreign Key: from SAMP_REVENUE_A_MTH, column BILL_MTH_KEY, to this table, column MTH_KEY; stated in full in the section How the tables relate.
- Foreign key SAMP_REVENUE_A_YR_Foreign Key: from SAMP_REVENUE_A_YR, column BILL_YEAR_KEY, to this table, column CAL_YEAR; stated in full in the section How the tables relate.
- Foreign key SAMP_REVENUE_F_FKey: from SAMP_REVENUE_F, column BILL_MTH_KEY, to this table, column MTH_KEY; stated in full in the section How the tables relate.
- Foreign key SAMP_TARGETS_F_FKey: from SAMP_TARGETS_F, column BILL_MTH_KEY, to this table, column MTH_KEY; stated in full in the section How the tables relate.

### Read by

The source "LTS Time Month" of the business table Dim Time (listed in the unit without a row identifier); see the section Dim Time.

## How the tables relate

This section lists how the business tables of Sample Sales are joined, and how the database tables the subject area reads are joined. The printout gives 24 rows for this unit: 7 business-model joins and 17 database joins (counted). The database joins are 3 complex joins and 14 foreign keys (counted).

The printout prints a multiplicity in brackets after each business table and calls it "its side's multiplicity". What the values mean is open question Q20.

### Business-model joins

| From | Rows (as printed) | To | Rows (as printed) | Join type | Evidence |
|---|---|---|---|---|---|
| Dim Time | (0..1) | Fact Target | (0..n) | Inner | [kb:sampleapp::bmm::joins.Relationship_2004:11061353928600] |
| Dim Time | (0..1) | Fact Revenue | (0..n) | Inner | [kb:sampleapp::bmm::joins.Relationship_2004:11091353928666] |
| Dim Sales Rep | (1..1) | Fact Revenue | (0..n) | Inner | [kb:sampleapp::bmm::joins.Relationship_2004:17511354089145] |
| Fact Revenue | (n..n) | Dim Offices | (0..1) | Inner | [kb:sampleapp::bmm::joins.Relationship_2004:2111353851711] |
| Fact Revenue | (n..n) | Dim Products | (0..1) | Inner | [kb:sampleapp::bmm::joins.Relationship_2004:2141353851711] |
| Fact Target | (n..n) | Dim Offices | (0..1) | Inner | [kb:sampleapp::bmm::joins.Relationship_2004:2301353851711] |
| Fact Target | (n..n) | Dim Products | (0..1) | Inner | [kb:sampleapp::bmm::joins.Relationship_2004:2331353851711] |

### Database joins

The printout states, for the block: a foreign key pairs its columns with the columns of the key it points at, in the order given, when the two lists have the same length (explanation printed for the block, no row identifier).

No column is recorded for the complex joins. No cardinality and no join condition is recorded for the foreign keys. The printout gives no meaning for the complex joins from FactCrossJoin; the query behind FactCrossJoin is open question Q8.

| Kind | Name | From table | To table | Cardinality | Join condition | Evidence |
|---|---|---|---|---|---|---|
| complex_join | Complex Join | FactCrossJoin | SAMP_OFFICES_D | ONE TO ONE | `1=1` | [kb:sampleapp::phys::joins.Complex Join] |
| complex_join | Complex Join#1 | FactCrossJoin | SAMP_PRODUCTS_D | ONE TO ONE | `1=1` | [kb:sampleapp::phys::joins.Complex Join#1] |
| complex_join | Complex Join#2 | FactCrossJoin | EMPLOYEE | ONE TO ONE | `1=1` | [kb:sampleapp::phys::joins.Complex Join#2] |
| foreign_key | EMP_PARENT_CHILD_FKey | EMP_PARENT_CHILD (ANCESTOR_KEY) | EMPLOYEE (EMP_ID) | not recorded | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD.EMP_PARENT_CHILD_FKey] |
| foreign_key | SAMP_PRODUCTS_D_TRANSLATION_FKey | SAMP_PRODUCTS_D_TRANSLATION (PROD_KEY) | SAMP_PRODUCTS_D (PROD_KEY) | not recorded | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.SAMP_PRODUCTS_D_TRANSLATION_FKey] |
| foreign_key | SAMP_REVENUE_A_FKey | SAMP_REVENUE_A (BILL_MTH_KEY) | SAMP_TIME_MTH_D (MTH_KEY) | not recorded | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.SAMP_REVENUE_A_FKey] |
| foreign_key | SAMP_REVENUE_A_FKey#1 | SAMP_REVENUE_A (PROD_KEY) | SAMP_PRODUCTS_D (PROD_KEY) | not recorded | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.SAMP_REVENUE_A_FKey#1] |
| foreign_key | SAMP_REVENUE_A_MTH_Foreign Key | SAMP_REVENUE_A_MTH (BILL_MTH_KEY) | SAMP_TIME_MTH_D (MTH_KEY) | not recorded | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH.SAMP_REVENUE_A_MTH_Foreign Key] |
| foreign_key | SAMP_REVENUE_A_YR_Foreign Key | SAMP_REVENUE_A_YR (BILL_YEAR_KEY) | SAMP_TIME_MTH_D (CAL_YEAR) | not recorded | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.SAMP_REVENUE_A_YR_Foreign Key] |
| foreign_key | SAMP_REVENUE_F_FKey | SAMP_REVENUE_F (BILL_MTH_KEY) | SAMP_TIME_MTH_D (MTH_KEY) | not recorded | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.SAMP_REVENUE_F_FKey] |
| foreign_key | SAMP_REVENUE_F_FKey#1 | SAMP_REVENUE_F (OFFICE_KEY) | SAMP_OFFICES_D (OFFICE_KEY) | not recorded | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.SAMP_REVENUE_F_FKey#1] |
| foreign_key | SAMP_REVENUE_F_FKey#2 | SAMP_REVENUE_F (PROD_KEY) | SAMP_PRODUCTS_D (PROD_KEY) | not recorded | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.SAMP_REVENUE_F_FKey#2] |
| foreign_key | SAMP_REVENUE_F_FKey#3 | SAMP_REVENUE_F (BILL_DAY_DT) | SAMP_TIME_DAY_D (CALENDAR_DATE) | not recorded | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.SAMP_REVENUE_F_FKey#3] |
| foreign_key | SAMP_REVENUE_F_FKey#4 | SAMP_REVENUE_F (EMPLOYEE_KEY) | EMP_PARENT_CHILD (MEMBER_KEY) | not recorded | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.SAMP_REVENUE_F_FKey#4] |
| foreign_key | SAMP_TARGETS_F_FKey | SAMP_TARGETS_F (BILL_MTH_KEY) | SAMP_TIME_MTH_D (MTH_KEY) | not recorded | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.SAMP_TARGETS_F_FKey] |
| foreign_key | SAMP_TARGETS_F_FKey#1 | SAMP_TARGETS_F (OFFICE_KEY) | SAMP_OFFICES_D (OFFICE_KEY) | not recorded | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.SAMP_TARGETS_F_FKey#1] |
| foreign_key | SAMP_TARGETS_F_FKey#2 | SAMP_TARGETS_F (PROD_KEY) | SAMP_PRODUCTS_D (PROD_KEY) | not recorded | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.SAMP_TARGETS_F_FKey#2] |

The type of each column named in these joins is in the section of its database table; this section does not repeat it. The sections are: Database table FactCrossJoin, Database table SAMP_OFFICES_D, Database table SAMP_PRODUCTS_D, Database table EMPLOYEE, Database table EMP_PARENT_CHILD, Database table SAMP_PRODUCTS_D_TRANSLATION, Database table SAMP_REVENUE_A, Database table SAMP_TIME_MTH_D, Database table SAMP_REVENUE_A_MTH, Database table SAMP_REVENUE_A_YR, Database table SAMP_REVENUE_F, Database table SAMP_TIME_DAY_D, Database table SAMP_TARGETS_F.

## Drill paths

The business model SAMPLESALES holds four drill paths: "Office Hierarchy" [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy], "Products Hierararchy" [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy], "Sales Rep Hierarchy" [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy] and "Time Hierarchy" [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy]. Each is offered to report authors as a presentation hierarchy in its presentation table: "Office Hierarchy" in "Dim Offices" [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy], "Products Hierararchy" in "Dim Products" [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy], "Sales Rep Hierarchy" in "Dim Sales Rep" [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Sales Rep Hierarchy] and "Time Hierarchy" in "Dim Time" [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy].

### Office Hierarchy

Kind: levels. Levels: 5. Marked as a time dimension: not recorded. Default root level: "Dim Offices Total" [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy].

Path, top down: Dim Offices Total (grand total), Company, Organization, Department, Office Detail [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy].

Offered to report authors: yes, as the presentation hierarchy "Office Hierarchy" with 5 presentation levels [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy].

| Level | Level above | Level(s) below | Key column | Keys | Member count as recorded | Shown to report authors as | Evidence |
|---|---|---|---|---|---|---|---|
| 0: Dim Offices Total (grand total) | none recorded (a top level) | "Company" | none recorded | No key is recorded for this level. | 1 | Presentation level "Dim Offices Total"; no column is printed for it | [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Dim Offices Total] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy.Dim Offices Total] |
| 1: Company | "Dim Offices Total" | "Organization" | "Dim Offices"."Company" | Company: made of "Dim Offices"."Company"; primary key of the level: not recorded; chronological key: not recorded; used for drill-down: true.<br>Company Key: made of "Dim Offices"."Company Key"; primary key of the level: true; chronological key: not recorded; used for drill-down: not recorded. | 1 | Presentation level "Company"; shows column Company | [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Company] [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Company.key.Company] [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Company.key.Company Key] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy.Company] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy.Company.0] |
| 2: Organization | "Company" | "Department" | "Dim Offices"."Organization" | Org Key: made of "Dim Offices"."Org Key"; primary key of the level: true; chronological key: not recorded; used for drill-down: not recorded.<br>Organization: made of "Dim Offices"."Organization"; primary key of the level: not recorded; chronological key: not recorded; used for drill-down: true. | 1 | Presentation level "Organization"; shows column Organization | [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Organization] [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Organization.key.Org Key] [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Organization.key.Organization] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy.Organization] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy.Organization.0] |
| 3: Department | "Organization" | "Office Detail" | "Dim Offices"."Department" | Department: made of "Dim Offices"."Department"; primary key of the level: not recorded; chronological key: not recorded; used for drill-down: true.<br>Dept Key: made of "Dim Offices"."Dept Key"; primary key of the level: true; chronological key: not recorded; used for drill-down: not recorded. | 1 | Presentation level "Department"; shows column Department | [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Department] [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Department.key.Department] [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Department.key.Dept Key] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy.Department] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy.Department.0] |
| 4: Office Detail | "Department" | none recorded (a lowest level) | "Dim Offices"."Office Dsc" | Office Dsc: made of "Dim Offices"."Office Dsc"; primary key of the level: not recorded; chronological key: not recorded; used for drill-down: true.<br>Office Key: made of "Dim Offices"."Office Key"; primary key of the level: true; chronological key: not recorded; used for drill-down: not recorded. | 1 | Presentation level "Office Detail"; shows column Office Dsc | [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Office Detail] [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Office Detail.key.Office Dsc] [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Office Detail.key.Office Key] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy.Office Detail] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy.Office Detail.0] |

### Products Hierararchy

Kind: levels. Levels: 5. Marked as a time dimension: not recorded. Default root level: "Dim Products Total" [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy].

Path, top down: Dim Products Total (grand total), Brand, Line Of Business, Products Type, Product Detail [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy].

Offered to report authors: yes, as the presentation hierarchy "Products Hierararchy" with 5 presentation levels [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy].

| Level | Level above | Level(s) below | Key column | Keys | Member count as recorded | Shown to report authors as | Evidence |
|---|---|---|---|---|---|---|---|
| 0: Dim Products Total (grand total) | none recorded (a top level) | "Brand" | none recorded | No key is recorded for this level. | 1 | Presentation level "Dim Products Total"; no column is printed for it | [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Dim Products Total] [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy.Dim Products Total] |
| 1: Brand | "Dim Products Total" | "Line Of Business" | "Dim Products"."Brand" | Brand: made of "Dim Products"."Brand"; primary key of the level: true; chronological key: not recorded; used for drill-down: true. | 1 | Presentation level "Brand"; shows column Brand | [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Brand] [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Brand.key.Brand] [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy.Brand] [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy.Brand.0] |
| 2: Line Of Business | "Brand" | "Products Type" | "Dim Products"."Lob" | Lob: made of "Dim Products"."Lob"; primary key of the level: true; chronological key: not recorded; used for drill-down: true. | 1 | Presentation level "Line Of Business"; shows column Lob | [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Line Of Business] [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Line Of Business.key.Lob] [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy.Line Of Business] [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy.Line Of Business.0] |
| 3: Products Type | "Line Of Business" | "Product Detail" | "Dim Products"."Type" | Type: made of "Dim Products"."Type"; primary key of the level: true; chronological key: not recorded; used for drill-down: true. | 1 | Presentation level "Products Type"; shows column Type | [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Products Type] [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Products Type.key.Type] [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy.Products Type] [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy.Products Type.0] |
| 4: Product Detail | "Products Type" | none recorded (a lowest level) | "Dim Products"."Prod Dsc" | Dim Products Detail_Key: made of "Dim Products"."Prod Dsc"; primary key of the level: true; chronological key: not recorded; used for drill-down: true.<br>Dim Products Detail_Key1: made of "Dim Products"."Prod Key"; primary key of the level: not recorded; chronological key: not recorded; used for drill-down: not recorded. | 1 | Presentation level "Product Detail"; shows column Prod Dsc | [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Product Detail] [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Product Detail.key.Dim Products Detail_Key] [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Product Detail.key.Dim Products Detail_Key1] [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy.Product Detail] [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy.Product Detail.0] |

### Sales Rep Hierarchy

Kind: parent-child. Levels: 2. Marked as a time dimension: not recorded. Default root level: "Total" [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy].

Path, top down: Total (grand total), Detail [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy].

Relationship table: the parent-child relationships are held in the physical table "EMP_PARENT_CHILD", named by the table source "LTS Employee" of the business table "Dim Sales Rep" [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy]. The member, parent, distance and leaf columns of that table are not in this printout; see the section Database table EMP_PARENT_CHILD.

Offered to report authors: yes, as the presentation hierarchy "Sales Rep Hierarchy" in "Dim Sales Rep", with levels: 0; shown by column: Employee Name [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Sales Rep Hierarchy].

| Level | Level above | Level(s) below | Key column | Keys | Member count as recorded | Shown to report authors as | Evidence |
|---|---|---|---|---|---|---|---|
| 0: Total (grand total) | none recorded (a top level) | "Detail" | none recorded | No key is recorded for this level. | 1 | No presentation level is printed for this level. | [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy.Total] |
| 1: Detail | "Total" | none recorded (a lowest level) | "Dim Sales Rep"."Employee ID" | EMP_ID: made of "Dim Sales Rep"."Employee ID"; primary key of the level: true; chronological key: not recorded; used for drill-down: true. | 1 | No presentation level is printed for this level; the hierarchy is shown by column: Employee Name | [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy.Detail] [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy.Detail.key.EMP_ID] [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Sales Rep Hierarchy] |

What one row of "Dim Sales Rep" stands for at the level "Detail" is open question Q12. How the levels appear to report authors is open question Q21.

### Time Hierarchy

Kind: levels. Levels: 7. Marked as a time dimension: true. Default root level: "Dim Time Total" [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy].

Path, top down: Dim Time Total (grand total), Year, Half Year, Quarter, Month, Week, Dim Time Detail [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy].

Offered to report authors: yes, as the presentation hierarchy "Time Hierarchy" with 7 presentation levels [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy].

| Level | Level above | Level(s) below | Key column | Keys | Member count as recorded | Shown to report authors as | Evidence |
|---|---|---|---|---|---|---|---|
| 0: Dim Time Total (grand total) | none recorded (a top level) | "Year" | none recorded | No key is recorded for this level. | 1 | Presentation level "Dim Time Total"; no column is printed for it | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Dim Time Total] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Dim Time Total] |
| 1: Year | "Dim Time Total" | "Half Year" | "Dim Time"."Per Name Year" | Per Name Year: made of "Dim Time"."Per Name Year"; primary key of the level: true; chronological key: true; used for drill-down: true. | 2 | Presentation level "Year"; shows column Per Name Year | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Year] [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Year.key.Per Name Year] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Year] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Year.0] |
| 2: Half Year | "Year" | "Quarter" | "Dim Time"."Per Name Half" | Per Name Half: made of "Dim Time"."Per Name Half"; primary key of the level: true; chronological key: true; used for drill-down: true. | 180 | Presentation level "Half Year"; shows column Per Name Half | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Half Year] [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Half Year.key.Per Name Half] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Half Year] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Half Year.0] |
| 3: Quarter | "Half Year" | "Month" | "Dim Time"."Per Name Qtr" | Per Name Qtr: made of "Dim Time"."Per Name Qtr"; primary key of the level: true; chronological key: true; used for drill-down: true. | 270 | Presentation level "Quarter"; shows column Per Name Qtr | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Quarter] [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Quarter.key.Per Name Qtr] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Quarter] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Quarter.0] |
| 4: Month | "Quarter" | "Week" | "Dim Time"."Per Name Month" | Per Name Month: made of "Dim Time"."Per Name Month"; primary key of the level: true; chronological key: true; used for drill-down: true. | 322 | Presentation level "Month"; shows column Per Name Month | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Month] [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Month.key.Per Name Month] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Month] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Month.0] |
| 5: Week | "Month" | "Dim Time Detail" | "Dim Time"."Per Name Week" | Per Name Week: made of "Dim Time"."Per Name Week"; primary key of the level: true; chronological key: true; used for drill-down: true. | 350 | Presentation level "Week"; shows column Per Name Week | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Week] [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Week.key.Per Name Week] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Week] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Week.0] |
| 6: Dim Time Detail | "Week" | none recorded (a lowest level) | "Dim Time"."Calendar Date" | Dim Time Detail_Key: made of "Dim Time"."Calendar Date"; primary key of the level: true; chronological key: true; used for drill-down: true. | 365 | Presentation level "Dim Time Detail"; shows column Calendar Date | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Dim Time Detail] [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Dim Time Detail.key.Dim Time Detail_Key] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Dim Time Detail] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Dim Time Detail.0] |

## Values set per user or for the whole system

The repository defines one variable that this subject area uses, PREFERRED_CURRENCY. It is a session variable (a value set per user at login), with security mask `2` and default value `'gc1'` [kb:sampleapp::var::PREFERRED_CURRENCY].

It is pointed at by (a placeholder of the formula stands for it): the column "Preferred Currency" (formula) of the business table Fact Revenue [kb:sampleapp::var::PREFERRED_CURRENCY].

The init block that sets it is initBlockPrefCurrency; session: true; enabled: not recorded; refresh period: not recorded [kb:sampleapp::var::init.initBlockPrefCurrency]. The query that sets the value is:

```
select 'VALUEOF(NQ_SESSION.PREFERED_CURRENCY)' from dual
```

[kb:sampleapp::var::init.initBlockPrefCurrency]

The name in that query, PREFERED_CURRENCY, is used by name, not defined in the repository (no row identifier). What the variable holds at run time is not recorded (open question Q6).

The variable names below are used in the expressions, display-name formulas, filters and SQL texts of this subject area, inside VALUEOF(...). Each name has no row identifier, so no marker is given. The repository does not say whether a name it does not define is a session variable the server sets itself, or one set outside the repository.

| Name | In the repository | Used in |
|---|---|---|
| `CN_Sample_Sales_Dim_Time` | used by name, not defined in the repository | presentation table "Dim Time" |
| `CN_Sample_Sales_Dim_Time_Calendar_Date` | used by name, not defined in the repository | presentation column "Dim Time"."Calendar Date" |
| `CN_Sample_Sales_Dim_Time_Per_Name_Half` | used by name, not defined in the repository | presentation column "Dim Time"."Per Name Half" |
| `CN_Sample_Sales_Dim_Time_Per_Name_Month` | used by name, not defined in the repository | presentation column "Dim Time"."Per Name Month" |
| `CN_Sample_Sales_Dim_Time_Per_Name_Qtr` | used by name, not defined in the repository | presentation column "Dim Time"."Per Name Qtr" |
| `CN_Sample_Sales_Dim_Time_Per_Name_Week` | used by name, not defined in the repository | presentation column "Dim Time"."Per Name Week" |
| `CN_Sample_Sales_Dim_Time_Per_Name_Year` | used by name, not defined in the repository | presentation column "Dim Time"."Per Name Year" |
| `PREFERED_CURRENCY` | used by name, not defined in the repository | init block "initBlockPrefCurrency" |
| `PREFERRED_CURRENCY` | defined in the repository (stated above) | logical column "Fact Revenue"."Preferred Currency" |
| `WEBLANGUAGE` | used by name, not defined in the repository | logical column "Dim Products"."Prod Dsc (Translated)" |

What the names starting CN_Sample_Sales_Dim_Time hold is open question Q1 for the table and open question Q13 for the six fields. What WEBLANGUAGE holds is open question Q22.

## Security

### Row filters

The repository records no row filter for the table sources of this subject area (listed in the unit without a row identifier).

### Permissions

| Permission | On | Privilege package | Held by | Evidence |
|---|---|---|---|---|
| `write` | field Revenue of the table Fact Target (OBIEE name "Fact Target"."Revenue") | `sampleapp::sec::pkg.PrivPack_4209:18101355661677` | BI Author Role (6D7874D30FD9EC2E7C15CF8DD0C61529AF3BDCAD955E5AD1372E6D902B14F0A9 3FA146A018E99435FCE83B3F7BDDBF5A30BAF7BEF918C3AFAA354A94E310F903) | [kb:sampleapp::sec::obj.ObjPriv_1500:18131355661677.o0] |
| `write` | field Units of the table Fact Target (OBIEE name "Fact Target"."Units") | `sampleapp::sec::pkg.PrivPack_4209:18101355661677` | BI Author Role (6D7874D30FD9EC2E7C15CF8DD0C61529AF3BDCAD955E5AD1372E6D902B14F0A9 3FA146A018E99435FCE83B3F7BDDBF5A30BAF7BEF918C3AFAA354A94E310F903) | [kb:sampleapp::sec::obj.ObjPriv_1500:18131355661677.o1] |
| `read` | field Revenue of the table Fact Target (OBIEE name "Fact Target"."Revenue") | `sampleapp::sec::pkg.PrivPack_4209:18141355661677` | no role is recorded in this subject area's database for that privilege package | [kb:sampleapp::sec::obj.ObjPriv_1500:18161355661677.o0] |
| `read` | field Units of the table Fact Target (OBIEE name "Fact Target"."Units") | `sampleapp::sec::pkg.PrivPack_4209:18141355661677` | no role is recorded in this subject area's database for that privilege package | [kb:sampleapp::sec::obj.ObjPriv_1500:18161355661677.o1] |
| `read` | field Revenue of the table Fact Target (OBIEE name "Fact Target"."Revenue") | `sampleapp::sec::pkg.PrivPack_4209:18181355661677` | no role is recorded in this subject area's database for that privilege package | [kb:sampleapp::sec::obj.ObjPriv_1500:18201355661677.o0] |
| `write` | field Revenue of the table Fact Target (OBIEE name "Fact Target"."Revenue") | `sampleapp::sec::pkg.PrivPack_4209:18181355661677` | no role is recorded in this subject area's database for that privilege package | [kb:sampleapp::sec::obj.ObjPriv_1500:18211355661677.o0] |

### Roles that hold a privilege package

- role display name: BI Author Role; role name in the repository: 6D7874D30FD9EC2E7C15CF8DD0C61529AF3BDCAD955E5AD1372E6D902B14F0A9 3FA146A018E99435FCE83B3F7BDDBF5A30BAF7BEF918C3AFAA354A94E310F903; role guid: BIAuthor; query privilege `QueryPriv_4204:18331355753308`; of privilege package `PrivPack_4209:18101355661677`; kind: query_privilege [kb:sampleapp::sec::pkg.PrivPack_4209:18101355661677.q0]

Open question Q23 covers which roles hold the read permissions on Fact Target Revenue and Units. Open question Q24 covers which users hold BI Author Role.

## Reports built on this subject area

No report is recorded for this subject area. The estate has no Web Catalog half, so reports and dashboards were not examined (listed in the unit without a row identifier). Calculations, filters and prompts defined inside reports are unknown (listed in the unit without a row identifier). Open question Q25 asks which reports and dashboards use this subject area.

## What the export did not capture

Errors: None: the extraction recorded no error about an object of this subject area. (No row identifier.)

Totals of the source content that no table holds (computed from the rows of the table unparsed in this subject area's database; no row identifier). A row is one attribute, element or text of one kind of object; its occurrences are how often it is in the source over the whole estate, not only in this subject area.

- kind: all kinds together; rows: 95; occurrences in the source: 1769
- kind: unread_attribute; rows: 78; occurrences in the source: 1674
- kind: unread_element; rows: 15; occurrences in the source: 91
- kind: unread_text; rows: 2; occurrences in the source: 4

### Source content that no table holds, by kind of gap and kind of object

The table unparsed; no row identifier. Each entry in the last column is followed by how often it occurs.

| Kind of gap | Kind of object | Rows (identifiers included) | Occurrences in all | What was not read |
|---|---|---|---|---|
| unread_attribute | Dimension | 7 | 179 | LogicalLevel@isFDUC (x22); LogicalLevel@levelConst (x22); RefLogicalColumn@logicalColumnRef (x34); RefLogicalLevel@logicalLevelRef (x1) |
| unread_attribute | Group | 4 | 14 | Group@displayName (x5); Group@guid (x5); RefGroup@groupRef (x2) |
| unread_attribute | InitBlock | 5 | 9 | DBMapItem@name (x2); InitBlock@connectionPoolRef (x2); InitBlock@isRowWiseInit (x1); RefVariable@variableRef (x2) |
| unread_attribute | LogicalTable | 13 | 177 | LogicalColumn@isDerived (x2); MeasureDefn@isCommutative (x13); RefLogicalTableSource@logicalTableSourceRef (x17); RefObject@objectTypeId (x19) |
| unread_attribute | LogicalTableSource | 12 | 894 | RefObject@objectTypeId (x206) |
| unread_attribute | ObjectPrivilege | 3 | 22 | RefObject@objectTypeId (x8) |
| unread_attribute | PhysicalTable | 10 | 89 | PhysicalColumn@lastUpdated (x2); PhysicalColumn@rowCount (x2); PhysicalTable@cacheExpiry (x1); PhysicalTable@iconIndex (x4); PhysicalTable@isCacheable (x4); PhysicalTable@lastUpdated (x4); PhysicalTable@rowCount (x4) |
| unread_attribute | PresentationCatalog | 4 | 26 | PresentationCatalog@hasDispDescription (x3); PresentationCatalog@hasDispName (x3); RefPresentationTable@presentationTableRef (x10) |
| unread_attribute | PresentationHierarchy | 6 | 87 | PresentationHierarchy@hasDispDescription (x5); PresentationHierarchy@hasDispName (x5); PresentationLevel@containerRef (x20); PresentationLevel@hasDispDescription (x20); PresentationLevel@hasDispName (x20) |
| unread_attribute | PresentationTable | 6 | 148 | PresentationColumn@hasDispDescription (x59); PresentationColumn@hasDispName (x59); PresentationTable@hasDispDescription (x10); PresentationTable@hasDispName (x10); RefPresentationHierarchy@presentationHierarchyRef (x5) |
| unread_attribute | PrivilegePackage | 2 | 4 | PrivilegePackage@userRef (x3); QueryPrivilegeMapping@databaseRef (x1) |
| unread_element | Dimension | 4 | 54 | RefLogicalColumn (x34); RefLogicalColumns (x18); RefLogicalLevel (x1); RefPreferredDrillDown (x1) |
| unread_element | Group | 3 | 6 | Description (x2); RefChildGroups (x2); RefGroup (x2) |
| unread_element | InitBlock | 4 | 8 | DBMapItem (x2); RefVariable (x2); RefVariables (x2); Value (x2) |
| unread_element | PresentationCatalog | 2 | 13 | RefPresentationTable (x10); RefTables (x3) |
| unread_element | PresentationTable | 2 | 10 | RefHierarchies (x5); RefPresentationHierarchy (x5) |
| unread_text | Group | 1 | 2 | Description#text (x2) |
| unread_text | InitBlock | 1 | 2 | Value#text (x2) |

The two InitBlock lines (Value, and Value#text) are not tied to a named init block in this export; see open question Q26.

### Identifiers that were not read, while the content of their elements is read

The table unparsed; no row identifier. They are counted in the totals above.

- attribute: @mdsid; identifier of: AggrRule (x13), ComplexJoin (x4), Expr (x116), FragmentContent (x17), GroupBy (x17), LogicalColumnExpr (x95), LogicalComplexJoin (x9), LogicalKey (x32), MeasureDefn (x13), ObjectPrivilege (x6), PhysicalForeignKey (x18), PhysicalKey (x14), WhereClause (x17)
- attribute: @name; identifier of: Expr (x116), FragmentContent (x17), GroupBy (x17), LogicalColumnExpr (x95), MeasureDefn (x13), WhereClause (x17)
- attribute: @refId; identifier of: RefColumn (x36), RefGroup (x2), RefLogicalColumn (x70), RefLogicalLevel (x18), RefLogicalTableSource (x17), RefObject (x234), RefPresentationColumn (x17), RefPresentationHierarchy (x5), RefPresentationTable (x10), RefVariable (x2)

### What was left out of this subject area's database (the manifest)

No row identifier. An "unmodelled_type" is a whole type of object that has no reader: nothing of such an object is in the Knowledge Base, and its count is of objects. For the other kinds the count is of occurrences.

- errors of the estate that are not about an object of this subject area: 0
- rows of unparsed about whole object types or files with no reader, or about kinds of object this subject area does not hold: 15 (15 unmodelled_type)
- rows that are here only so that a reference from another row resolves (for example the table at the far end of a join): 0

| Kind of gap | Kind of object | What was not read | Rows | Occurrences |
|---|---|---|---|---|
| unmodelled_type | object type | LogicalSourceFolder | 11 | 11 |
| unmodelled_type | object type | QueryPrivilege | 1 | 1 |
| unmodelled_type | object type | User | 3 | 3 |

## Observations across sections

- The level of detail of the source "SAMP_TARGETS_F" of Fact Target names no level of "Sales Rep Hierarchy" [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F]. The level of detail of the source "LTS Employee" of Dim Sales Rep names the level "Detail" of "Sales Rep Hierarchy" [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee].
- The presentation hierarchy "Sales Rep Hierarchy" of "Dim Sales Rep" is shown by the column Employee Name [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Sales Rep Hierarchy]. The level "Detail" of the drill path "Sales Rep Hierarchy" has the key EMP_ID made of "Dim Sales Rep"."Employee ID" [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy.Detail].
- The name shown to users for the table Dim Time is the formula reading CN_Sample_Sales_Dim_Time [kb:sampleapp::pres::Sample Sales.Dim Time]. The section Values set per user or for the whole system says that CN_Sample_Sales_Dim_Time is used by name and not defined in the repository (section Values set per user or for the whole system; no row identifier).
- The formula of "Preferred Currency" reads NQ_SESSION."PREFERRED_CURRENCY" [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Preferred Currency]. The query of the init block initBlockPrefCurrency names PREFERED_CURRENCY [kb:sampleapp::var::init.initBlockPrefCurrency].
- The table "Dim Products (Translated)" is marked as a lookup table that no field of its own shows [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated)]. The formula of "Prod Dsc (Translated)" names the column PROD_DESC of "Dim Products (Translated)" [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Dsc (Translated)].
- The formula of "Prod Dsc (Translated)" uses WEBLANGUAGE [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Dsc (Translated)]. The section Values set per user or for the whole system says that WEBLANGUAGE is used by name and not defined in the repository (section Values set per user or for the whole system; no row identifier).
- The level of detail of the source "SAMP_OFFICES_D" of Dim Offices names "Office Detail" in "Office Hierarchy" [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D]. The drill path "Office Hierarchy" holds the level "Office Detail" [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Office Detail].
- The level of detail of the source "SAMP_PRODUCTS_D" of Dim Products is printed as GROUPBYLEVEL naming the level "Product Detail" of "Products Hierararchy" [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D]. The drill path "Products Hierararchy" holds the level "Product Detail" [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Product Detail].
- The physical key SAMP_PRODUCTS_D_Key, made of PROD_KEY, has no primary-key status recorded [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D.key.SAMP_PRODUCTS_D_Key]. The logical key SAMP_PRODUCTS_D_Key of Dim Products is recorded as primary key: true [kb:sampleapp::bmm::SAMPLESALES.Dim Products.key.SAMP_PRODUCTS_D_Key].
- The level of detail of the source "LTS Time Day" of Dim Time names "Dim Time Detail" in "Time Hierarchy" [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day]. The drill path holds the level "Dim Time Detail" [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Dim Time Detail].
- The level of detail of the source "LTS Time Month" of Dim Time names "Month" in "Time Hierarchy" [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month]. The drill path holds the level "Month" [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Month].
- The physical column REVENUE of SAMP_REVENUE_A is mapped by the Fact Revenue fields Revenue (EUR), Revenue (GBP) and Revenue (INR) [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.REVENUE]. The source "Aggregate Revenue" of Fact Revenue maps those three measures to REVENUE alone [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map8].
- The physical column REVENUE of SAMP_REVENUE_A_MTH is mapped by the field Revenue of Fact Revenue, and the printout gives no multiplication for it [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH.REVENUE]. In the source SAMP_REVENUE_F of Fact Revenue, Revenue (EUR), Revenue (GBP) and Revenue (INR) are REVENUE with 0.76, 0.62 and 54.68 [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map15].
- The physical column REVENUE of SAMP_REVENUE_A_YR is mapped by the field Revenue of Fact Revenue [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.REVENUE]. The table source that reads this table is named "Aggregate Revenue by Year" (no row identifier). The source "Aggregate Revenue" of Fact Revenue maps REVENUE alone [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map8].
- The foreign key SAMP_REVENUE_A_YR_Foreign Key points from BILL_YEAR_KEY to the column CAL_YEAR of SAMP_TIME_MTH_D [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.SAMP_REVENUE_A_YR_Foreign Key]. The key SAMP_TIME_MTH_D_Key#1 is made of the column CAL_YEAR [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.key.SAMP_TIME_MTH_D_Key#1].
- The write permissions on the fields Revenue and Units of Fact Target are held by BI Author Role [kb:sampleapp::sec::obj.ObjPriv_1500:18131355661677.o0]. The field Revenue of Fact Target is recorded as writeable [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Revenue].

## Open questions

These are the points the export could not settle. Each says how to find the answer and ends with an empty answer line. Write the answer on that line, or tell the agent; the document will then be updated.

### Q1. What name do report authors see for the table "Dim Time"?
Raised in: overview
Why it matters: the name shown to users for the table Dim Time is recorded as the formula VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time), not as a text. The value of that name at run time is not recorded.
Assumed meanwhile: nothing. The table is called Dim Time in this document, and the formula is quoted exactly.
How to get the answer: log in to OBIEE as a report author, open the subject area Sample Sales, and bring back the name shown for the table whose fields are the time fields. Bring it back once for each language the users work in, if there are several.
Answer:

### Q2. What do the measures Revenue and Units of "Fact Target" hold, and what happens to a value a user types in?
Raised in: table-02-fact-target
Why it matters: both measures are recorded as writeable (writeable: true) and are read from the columns REVENUE and UNITS of the database table SAMP_TARGETS_F. Whether typed values are written back to that table, and what a target is measured against, is not recorded.
Assumed meanwhile: nothing. The measures are described as recorded: summed, writeable, from SAMP_TARGETS_F.
How to get the answer: in the OBIEE Administration Tool, open the business table Fact Target and bring back what the properties of the columns Revenue and Units show about writing. Then run this query against the schema SAMPLESALES and bring back the result and the date of the newest row if the table has one: select count(*), sum(REVENUE), sum(UNITS) from SAMP_TARGETS_F.
Answer:

### Q3. Which fields read the lookup table "Dim Products (Translated)", and for which languages?
Raised in: table-05-dim-products-translated
Why it matters: the table is marked as a lookup table and none of its 3 columns is shown to report authors. Its unit does not say which field of another table reads it, nor which values LANG_ID holds.
Assumed meanwhile: nothing. The table is described as recorded.
How to get the answer: run this query against the schema SAMPLESALES and bring back the rows: select LANG_ID, count(*) from SAMP_PRODUCTS_D_TRANSLATION group by LANG_ID. In the OBIEE Administration Tool, open the business table Dim Products and bring back the expression of each column whose name ends in (Translated).
Answer:

### Q4. Is the key EMP_PARENT_CHILD_Key the primary key of the database table EMP_PARENT_CHILD?
Raised in: dbtable-02-emp-parent-child
Why it matters: the table is the relationship table of a parent-child hierarchy, and its key EMP_PARENT_CHILD_Key is made of the column MEMBER_KEY [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD.key.EMP_PARENT_CHILD_Key]. The repository does not say whether a physical key is the primary key, so the document cannot say which key is primary.
Assumed meanwhile: nothing. The section gives the key and its column as the repository records them, and states that the primary key is not recorded.
How to get the answer: in the OBIEE Administration Tool, open the physical table EMP_PARENT_CHILD under xe.SAMPLESALES and look at its keys: note whether EMP_PARENT_CHILD_Key is marked as the primary key. If the table exists in the database, look up its constraints in the schema SAMPLESALES and bring back the name, the type and the columns of each constraint on EMP_PARENT_CHILD.
Answer:

### Q5. What are the fixed numbers 0.76, 0.62 and 54.68 in the source SAMP_REVENUE_F for Revenue (EUR), Revenue (GBP) and Revenue (INR), and why are they not used in the source Aggregate Revenue?
Raised in: table-01-fact-revenue
Why it matters: in the source "SAMP_REVENUE_F" the three measures are the database column REVENUE multiplied by 0.76, 0.62 and 54.68; in the source "Aggregate Revenue" they are the column REVENUE of SAMP_REVENUE_A with no multiplication. As recorded, the same measure gives different numbers depending on the source OBIEE picks. Where the three fixed numbers come from is not recorded.
Assumed meanwhile: nothing. Both mappings are described exactly as recorded, and no currency meaning is stated.
How to get the answer: in the OBIEE Administration Tool, open the business table Fact Revenue and look at the column mapping of Revenue (EUR), Revenue (GBP) and Revenue (INR) in the source SAMP_REVENUE_F and in the source Aggregate Revenue; bring back both expressions for each measure. Then bring back the rate table or document, if one exists in the repository or in the database, that holds 0.76, 0.62 and 54.68, and the date each rate applied.
Answer:

### Q6. What value does the session variable PREFERRED_CURRENCY hold for a user at run time, and what does the field Preferred Currency show for any value other than gc1, gc2 or gc3?
Raised in: table-01-fact-revenue
Why it matters: the field "Preferred Currency" is a formula that reads NQ_SESSION."PREFERRED_CURRENCY" and names the values 'gc1', 'gc2' and 'gc3'. The printout records no run-time value for the variable and no result for any other value, so it cannot be said which measure a user sees.
Assumed meanwhile: nothing. The formula is quoted exactly in the section; no run-time value is stated.
How to get the answer: log in to OBIEE as a report author and run this statement where OBIEE lets you issue logical SQL, then bring back the value: select VALUEOF(NQ_SESSION.PREFERRED_CURRENCY) from "Sample Sales". Repeat it for a user whose currency preference is different, and bring back the value and what the field Preferred Currency shows for it.
Answer:

### Q7. Which of the sources that hold Revenue and Units does OBIEE use for a query, given that only the source "Aggregate Revenue" has a priority group?
Raised in: table-01-fact-revenue
Why it matters: Revenue and Units are each mapped in four of the five sources. Only "Aggregate Revenue" records a priority group, 1; the other sources record it as not recorded. Which source gives the figure a report shows is therefore not recorded, and the same measure may come from different tables.
Assumed meanwhile: nothing. Each source's priority group is quoted as recorded; no choice between sources is stated.
How to get the answer: in the OBIEE Administration Tool, open the business table Fact Revenue and bring back the priority group and the content of each of its four table sources that hold Revenue. Then turn on query logging, run a report on Revenue by Time Hierarchy at the Year level and by Month level, and bring back the physical SQL OBIEE sends and the name of the table it reads.
Answer:

### Q8. What query is the table source "FactCrossJoin" of Fact Revenue, and what does the measure Preserve hold?
Raised in: table-01-fact-revenue
Why it matters: the measure Preserve is mapped only from "FactCrossJoin", which the printout describes as a query kept in the repository and not a database table. The query text is not in the printout, so what Preserve holds, and its MAX rule, cannot be described.
Assumed meanwhile: nothing. The mapping and the rule are quoted exactly; no content of the query is stated.
How to get the answer: in the OBIEE Administration Tool, open the physical table FactCrossJoin in the Physical layer and bring back the select statement it holds, if one is shown, and the definition of its column Preserve. Then bring back the connection pool it uses.
Answer:
### Q9. What does the field Sequence hold, and is it meant to be shown to report authors?
Raised in: table-03-dim-offices
Why it matters: The field Sequence is mapped from the database column SAMP_OFFICES_D.SEQUENCE, type DOUBLE, precision 15, nullable true [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#map8]. The export says it is not shown to report authors: NO (it has no presentation column in this subject area) [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Sequence]. No business meaning is recorded for it, and whether a report should show it is not recorded.
Assumed meanwhile: nothing. The mapping is described exactly as recorded, and no meaning is stated.
How to get the answer: Run this query against the schema SAMPLESALES and bring back the result: select count(*), count(distinct SEQUENCE), min(SEQUENCE), max(SEQUENCE) from SAMP_OFFICES_D. Then, in the OBIEE Administration Tool, open the business table Dim Offices and bring back the description of the field Sequence, if one is set, and whether a presentation column for Sequence exists in the subject area Sample Sales.
Answer:

### Q10. What do the columns Attribute 1, Attribute 2 and Sequence of the business table Dim Products hold, and are they meant to stay hidden from report authors?
Raised in: table-04-dim-products
Why it matters: the three columns are not shown to report authors in the subject area Sample Sales [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Attribute 1] [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Attribute 2] [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Sequence]. The source "SAMP_PRODUCTS_D" maps them from the database columns ATTRIBUTE_1, ATTRIBUTE_2 and SEQUENCE [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map0] [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map1] [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map8]. The export records no description of what they hold.
Assumed meanwhile: nothing. The three mappings are described as recorded, and no meaning is stated for them.
How to get the answer: In the OBIEE Administration Tool, open the business table "Dim Products" and read the description, if any, of each of the columns "Attribute 1", "Attribute 2" and "Sequence". Then run this query against the schema SAMPLESALES and bring back the values: select ATTRIBUTE_1, ATTRIBUTE_2, SEQUENCE from SAMP_PRODUCTS_D fetch first 20 rows only. Bring back the descriptions found, or say that there are none.
Answer:

### Q11. What does the field "Distance" of Dim Sales Rep hold, and what does a report author read from it?
Raised in: table-06-dim-sales-rep
Why it matters: The field "Distance" is shown to report authors in the presentation table Dim Sales Rep [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Distance], and is mapped from the database column EMP_PARENT_CHILD.DISTANCE, type INT, nullable not stated [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map4]. The printout says nothing about what a value of that column stands for. The other four fields of the table are read from EMPLOYEE.
Assumed meanwhile: nothing. The mapping is described exactly as recorded, and no meaning is stated for the field.
How to get the answer: In the OBIEE Administration Tool, open the business model SAMPLESALES, the business table Dim Sales Rep and its logical column Distance, and bring back any description or note recorded on that column. Then log in to OBIEE as a report author, run this statement where OBIEE lets you issue logical SQL: select "Dim Sales Rep"."Distance" from "Sample Sales"; and bring back the values it returns. Then run this query against the schema SAMPLESALES: select DISTANCE, count(*) from EMP_PARENT_CHILD group by DISTANCE; and bring back the values and counts, with any document that says what the values count.
Answer:

### Q12. What does one row of Dim Sales Rep stand for, given that the source "LTS Employee" is grouped at the level "Detail" of "Sales Rep Hierarchy"?
Raised in: table-06-dim-sales-rep
Why it matters: The level of detail of the source "LTS Employee" is printed as GROUPBYLEVEL("SAMPLESALES"."Sales Rep Hierarchy"."Detail") [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee]. The printout does not say what a row of Dim Sales Rep stands for at that level, nor what the level "Detail" of "Sales Rep Hierarchy" holds.
Assumed meanwhile: nothing. The level is quoted exactly, and no meaning is stated for it.
How to get the answer: In the OBIEE Administration Tool, open the business model SAMPLESALES and the drill path "Sales Rep Hierarchy", and bring back its levels and the name of the level "Detail". Then log in to OBIEE as a report author, run this statement where OBIEE lets you issue logical SQL: select "Dim Sales Rep"."Employee ID" from "Sample Sales"; and bring back the number of rows it returns. Then run this query against the schema SAMPLESALES: select count(*), count(distinct EMP_ID) from EMPLOYEE; and bring back both numbers.
Answer:

### Q13. What values sit behind the displayed names of the six fields of Dim Time, and what name does each field show to report authors?
Raised in: table-07-dim-time
Why it matters: The name shown to users for Calendar Date is `VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time_Calendar_Date)` [kb:sampleapp::pres::Sample Sales.Dim Time.Calendar Date]. The names of Per Name Half, Per Name Month, Per Name Qtr, Per Name Week and Per Name Year are formulas of the same form [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Half] [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Month] [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Qtr] [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Week] [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Year]. The printout does not say what any of these values holds, so the name each field shows is not stated.
Assumed meanwhile: nothing. The six formulas are quoted exactly in the section, and no name shown to report authors is stated beyond the formula.
How to get the answer: In the OBIEE Administration Tool, look up the six variables named CN_Sample_Sales_Dim_Time_Calendar_Date, CN_Sample_Sales_Dim_Time_Per_Name_Half, CN_Sample_Sales_Dim_Time_Per_Name_Month, CN_Sample_Sales_Dim_Time_Per_Name_Qtr, CN_Sample_Sales_Dim_Time_Per_Name_Week and CN_Sample_Sales_Dim_Time_Per_Name_Year, and bring back for each its default and the query that sets it, if one is defined. Then log in to OBIEE as a report author, run select VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time_Calendar_Date) from "Sample Sales" and the same statement for the other five names, and bring back the six values and the name each field shows.
Answer:

### Q14. Is the physical key SAMP_PRODUCTS_D_Key, made of PROD_KEY, the primary key of the table SAMP_PRODUCTS_D in the database?
Raised in: dbtable-05-samp-products-d
Why it matters: the repository declares the key SAMP_PRODUCTS_D_Key on the column PROD_KEY of SAMP_PRODUCTS_D, and 4 foreign keys of this subject area point at exactly that column. The repository does not say whether a physical key is the primary key, so for this key it is not recorded. The same doubt is open for the key of EMP_PARENT_CHILD (Q4).
Assumed meanwhile: nothing. The key is described exactly as the repository records it; its primary-key status is not stated.
How to get the answer: in the OBIEE Administration Tool, open the physical table SAMP_PRODUCTS_D under xe.SAMPLESALES and find the key SAMP_PRODUCTS_D_Key; bring back what it says about being the primary key, or that it says nothing about it. Then run this statement against the schema SAMPLESALES and bring back the rows it returns: select constraint_name, constraint_type from user_constraints where table_name = 'SAMP_PRODUCTS_D' and constraint_type = 'P'. Bring back the columns of any primary key found.
Answer:

### Q15. What does one row of the database table SAMP_REVENUE_A_MTH stand for, and what do its columns BILL_MTH_KEY, DISCNT_VALUE, REVENUE and UNITS hold?
Raised in: dbtable-08-samp-revenue-a-mth
Why it matters: The repository gives this table no object name and no key (listed in the unit without a row identifier). Its four columns are mapped to fields of Fact Revenue: BILL_MTH_KEY [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH.BILL_MTH_KEY], DISCNT_VALUE [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH.DISCNT_VALUE], Revenue [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH.REVENUE] and Units [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH.UNITS]. The export does not say what one row stands for.
Assumed meanwhile: nothing. The four columns are described as recorded, and no meaning of a row is stated.
How to get the answer: In the OBIEE Administration Tool, open the source "Aggregate Revenue By Month" of the business table "Fact Revenue" and note the expression its column mappings show for each of its columns. Then run this query against the schema SAMPLESALES: select * from SAMP_REVENUE_A_MTH where rownum <= 20. Bring back the rows it returns, and any written description of the table that exists, with its date.
Answer:

### Q16. Which column or columns identify one row of the database table SAMP_REVENUE_A_YR?
Raised in: dbtable-09-samp-revenue-a-yr
Why it matters: the repository declares no key for this table, so the export does not say which of its 4 columns identify a row [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR].
Assumed meanwhile: nothing. The section records the table with no key recorded, and states no key.
How to get the answer: in the OBIEE Administration Tool, open the physical table SAMP_REVENUE_A_YR under xe and SAMPLESALES and look for any key defined on it; bring back the key's name and its columns, or the fact that there is none. Then, in the database, look in the schema SAMPLESALES for a primary key or unique constraint on the table SAMP_REVENUE_A_YR, and bring back its columns.
Answer:

### Q17. Which column or columns identify one row of SAMP_TARGETS_F?
Raised in: dbtable-11-samp-targets-f
Why it matters: the repository declares no key for SAMP_TARGETS_F, so nothing in the repository says which column(s) identify a row [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F]. The table is read by the table source SAMP_TARGETS_F of the business table Fact Target (listed in the unit without a row identifier), and it has five columns, BILL_MTH_KEY, OFFICE_KEY, PROD_KEY, REVENUE and UNITS.
Assumed meanwhile: nothing. The section states that no key is recorded and names no column that identifies a row.
How to get the answer: in the OBIEE Administration Tool, open the physical table SAMP_TARGETS_F of the database xe, schema SAMPLESALES, and check whether any key or unique index is defined on it in the database itself. Then run this query against the schema SAMPLESALES and bring back the rows it returns, if any: select BILL_MTH_KEY, OFFICE_KEY, PROD_KEY, count(*) from SAMP_TARGETS_F group by BILL_MTH_KEY, OFFICE_KEY, PROD_KEY having count(*) > 1. Bring back the result of the database check and the list of columns that identify one row, if any.
Answer:

### Q18. Is the physical key SAMP_TIME_DAY_D_Key of the database table SAMP_TIME_DAY_D its primary key?
Raised in: dbtable-12-samp-time-day-d
Why it matters: the repository declares the key SAMP_TIME_DAY_D_Key on the column CALENDAR_DATE and does not say whether it is the primary key. Without that answer the section cannot say which key of this table is the primary key.
Assumed meanwhile: nothing. The key is described as the repository gives it, with no primary-key status.
How to get the answer: in the OBIEE Administration Tool, open the physical table SAMP_TIME_DAY_D, look at its key SAMP_TIME_DAY_D_Key, and note whether the key is marked as the primary key. Also run this statement against the schema SAMPLESALES and bring back the rows: select constraint_name, constraint_type from all_constraints where table_name = 'SAMP_TIME_DAY_D'. Bring back the key's name, the column it is made of and whether it is marked as primary.
Answer:

### Q19. Are the keys SAMP_TIME_MTH_D_Key (made of MTH_KEY) and SAMP_TIME_MTH_D_Key#1 (made of CAL_YEAR) of the database table SAMP_TIME_MTH_D primary keys?
Raised in: dbtable-13-samp-time-mth-d
Why it matters: the repository does not say whether a physical key is the primary key [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D]. The table has two keys, SAMP_TIME_MTH_D_Key [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.key.SAMP_TIME_MTH_D_Key] and SAMP_TIME_MTH_D_Key#1 [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.key.SAMP_TIME_MTH_D_Key#1]. Whether either is the primary key is not stated, so a builder of the new tables cannot take it from the export. The same doubt is open for the keys of SAMP_PRODUCTS_D (open question Q14) and EMP_PARENT_CHILD (open question Q4).
Assumed meanwhile: nothing. Both keys are described as the export gives them; no primary-key status is stated.
How to get the answer: in the OBIEE Administration Tool, open the physical table SAMP_TIME_MTH_D of the database xe.SAMPLESALES and look at its two keys. Bring back, for each key, its name, the columns it is made of, and whether it is the primary key.
Answer:

### Q20. What do the multiplicities in brackets on the business-model joins mean, such as (n..n) and (0..1)?
Raised in: joins
Why it matters: the join between Fact Revenue and Dim Offices prints (n..n) on the Fact Revenue side and (0..1) on the Dim Offices side [kb:sampleapp::bmm::joins.Relationship_2004:2111353851711]. The join between Dim Time and Fact Revenue prints (0..1) and (0..n) [kb:sampleapp::bmm::joins.Relationship_2004:11091353928666]. The printout says only that the number in brackets is its side's multiplicity; it does not say what the values mean for a join.
Assumed meanwhile: nothing. The multiplicities are copied as printed in the section How the tables relate and are not interpreted.
How to get the answer: In the OBIEE Administration Tool, open the business model SAMPLESALES and look at the join between Fact Revenue and Dim Offices, noting the multiplicity shown on each side. Bring back the value shown on each side, and any documentation or notes that say what each value (0..1, 0..n, n..n) means for a join.
Answer:

### Q21. Which levels of the Sales Rep Hierarchy do report authors see, and which column is shown for it?
Raised in: hierarchies
Why it matters: the drill path "Sales Rep Hierarchy" has 2 levels, "Total (grand total)" and "Detail" [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy]. Its presentation hierarchy in "Dim Sales Rep" is recorded as levels: 0; shown by column: Employee Name [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Sales Rep Hierarchy]. As recorded, it cannot be said whether report authors see both levels, neither, or another set.
Assumed meanwhile: nothing. The two levels and the presentation line are described exactly as recorded, and no presentation level is stated.
How to get the answer: in the OBIEE Administration Tool, open the presentation table "Dim Sales Rep" and its hierarchy "Sales Rep Hierarchy", and bring back the levels that hierarchy lists and the column it shows. Then log in to OBIEE as a report author, open a query on the subject area "Sample Sales" that includes Employee Name, and bring back which levels of "Sales Rep Hierarchy" the list offers.
Answer:

### Q22. What value does WEBLANGUAGE hold for a user at run time, and what sets it?
Raised in: variables
Why it matters: the column "Prod Dsc (Translated)" of the business table Dim Products uses the name WEBLANGUAGE, which is used by name, not defined in the repository (no row identifier). The variables of this subject area that the repository defines do not include it, so as recorded the name cannot be traced to a variable or an init block.
Assumed meanwhile: nothing. The name is shown as printed, and no value is stated.
How to get the answer: in the OBIEE Administration Tool, search the whole repository, including its variables, for WEBLANGUAGE and bring back every place where it is defined. Then log in to OBIEE as a report author, run this statement where OBIEE lets you issue logical SQL, and bring back the value: select VALUEOF(NQ_SESSION.WEBLANGUAGE) from "Sample Sales". If the statement fails, bring back the error text.
Answer:

### Q23. Which roles hold the read permissions on the fields Revenue and Units of the table Fact Target?
Raised in: security
Why it matters: The export records read permissions on Revenue and Units of Fact Target under the privilege packages PrivPack_4209:18141355661677 and PrivPack_4209:18181355661677 [kb:sampleapp::sec::obj.ObjPriv_1500:18161355661677.o0] [kb:sampleapp::sec::obj.ObjPriv_1500:18161355661677.o1] [kb:sampleapp::sec::obj.ObjPriv_1500:18201355661677.o0]. For each of these rows the printout says "no role is recorded in this subject area's database for that privilege package". The write permissions on Revenue and Units under PrivPack_4209:18101355661677 are held by BI Author Role [kb:sampleapp::sec::obj.ObjPriv_1500:18131355661677.o0] [kb:sampleapp::sec::obj.ObjPriv_1500:18131355661677.o1]. As recorded, the export names no role for the read permissions.
Assumed meanwhile: nothing. Each row is described as recorded, and no role is stated for the read permissions.
How to get the answer: In the OBIEE Administration Tool, open the business model SAMPLESALES and find the permissions on the fields Revenue and Units of the table Fact Target. For each of the privilege packages PrivPack_4209:18141355661677 and PrivPack_4209:18181355661677, bring back the names of the roles that hold it, and of any users granted those roles. If a package is held by no role, bring back that fact for that package.
Answer:

### Q24. Which users hold the role BI Author Role, the role that holds the write permissions on Fact Target Revenue and Units?
Raised in: security
Why it matters: BI Author Role holds the write permissions on the fields Revenue and Units of Fact Target [kb:sampleapp::sec::obj.ObjPriv_1500:18131355661677.o0] [kb:sampleapp::sec::obj.ObjPriv_1500:18131355661677.o1]. The export gives the role its display name, its name in the repository, its guid BIAuthor and its query privilege [kb:sampleapp::sec::pkg.PrivPack_4209:18101355661677.q0]. No member of BI Author Role is recorded in this export. Open question Q2 asks what the target measures hold and what happens to typed values; it does not ask who holds the role.
Assumed meanwhile: nothing. The role and its permissions are described as recorded, and no member is stated.
How to get the answer: In the OBIEE Administration Tool, open the role BI Author Role (guid BIAuthor) and bring back the users and groups listed as its members. Also bring back the query privilege QueryPriv_4204:18331355753308 and confirm that it belongs to the privilege package PrivPack_4209:18101355661677.
Answer:

### Q25. Which reports and dashboards use Sample Sales, and what calculated columns, filters and prompts do they define?
Raised in: reports
Why it matters: The estate has no Web Catalog half, so reports and dashboards were not examined, and calculations, filters and prompts defined inside reports are unknown (listed in the unit without a row identifier). Without them the document describes the tables and measures of Sample Sales but none of the reports built on them.
Assumed meanwhile: nothing. The section states only that reports were not examined and that their calculations, filters and prompts are unknown; no report is described.
How to get the answer: Extract the Web Catalog half of the estate sampleapp, so that its reports and dashboards are read. Then run the reports unit for the area Sample Sales again and bring back every report and dashboard it lists, with its calculated columns, filters and prompts, each exactly as recorded.
Answer:

### Q26. Is the init block text that the export did not read part of the query of PREFERRED_CURRENCY?
Raised in: gaps
Why it matters: the totals list 2 occurrences of InitBlock Value#text, and 2 occurrences of the element Value in InitBlock, that the export did not read, over the whole estate. The printout does not say which init blocks these belong to. The variables section of this document gives the query of the init block for PREFERRED_CURRENCY, so it is not known whether that query is complete.
Assumed meanwhile: nothing. The variables section is not changed, and the unread text is stated here as the printout gives it.
How to get the answer: in the repository file of the OBIEE Administration Tool, list every init block with the text of its Value element, and bring back each one that has text. Say which of them is the init block for PREFERRED_CURRENCY, and whether its Value text is the query given in the variables section of this document.
Answer:

## Answered questions

Questions that have been answered. Statements that rest on an answer carry the question's number in their marker.

## Not described

Rows of the Knowledge Base that this document deliberately leaves out, each with the reason.

Nothing was left out: every required row is described above.

## Questions the export answered

Questions raised while one section was written and settled by a later section. Their numbers are not used again.

None.
