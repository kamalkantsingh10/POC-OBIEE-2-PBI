Status: reviewed 2026-12-11 (8 findings corrected, 0 turned into questions, 8 questions open; reviewed in the same session as the writing)

# Sample Sales — the semantic model as it exists today

**What this is.** A plain-language description of the Sample Sales subject area in OBIEE: what report authors see, what each number is, how the tables relate, where the data comes from and what the database tables hold. It describes the existing system only.

**How to read it.** Statements of fact end with a marker in square brackets. The marker names the row of the Knowledge Base the statement came from, so any statement can be checked. A marker that starts with "answer" means the statement rests on an answer a person gave, not on OBIEE. Text shown as code is copied from OBIEE exactly. Where the export does not settle something, the text points to a numbered open question near the end; each says how to find the answer and has an empty answer line for you.

| | |
|---|---|
| Subject area | Sample Sales |
| Estate | sampleapp |
| Knowledge Base extracted | 2026-12-11T00:00:00Z |
| Reports and dashboards | not examined: the estate has no Web Catalog half (listed in the unit without a row identifier) |

## The model in one page

Sample Sales is built on the business model SAMPLESALES [kb:sampleapp::pres::Sample Sales]. Report authors see six tables: Dim Offices, Dim Products, Dim Sales Rep, Dim Time, Fact Revenue and Fact Target (see the section What report authors see). Behind them are seven business tables, twelve sources, 63 logical columns of which 11 are measures, and thirteen database tables holding 113 columns and 8 keys (counts, carrying no marker). The business tables have 7 business-model joins; the database tables have 3 complex joins and 14 foreign keys [kb:sampleapp::phys::joins.Complex Join].

Database tables (the keys are as the repository records them; "none" means no key is recorded):

| Database table | Columns | Key | Read by |
|---|---|---|---|
| EMPLOYEE | 4 | EMP_ID [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE] | Dim Sales Rep |
| EMP_PARENT_CHILD | 4 | EMP_PARENT_CHILD_Key on MEMBER_KEY [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD] | Dim Sales Rep |
| FactCrossJoin (a query, not a table) | 1 | none [kb:sampleapp::phys::xe.SAMPLESALES.FactCrossJoin.def.DefaultMulDB] | Fact Revenue |
| SAMP_OFFICES_D | 10 | SAMP_OFFICES_D_Key on OFFICE_KEY [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D.key.SAMP_OFFICES_D_Key] | Dim Offices |
| SAMP_PRODUCTS_D | 11 | SAMP_PRODUCTS_D_Key on PROD_KEY [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D.key.SAMP_PRODUCTS_D_Key] | Dim Products |
| SAMP_PRODUCTS_D_TRANSLATION | 3 | PK_PROD_TRANS1 on LANG_ID, PROD_KEY [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.key.PK_PROD_TRANS1] | Dim Products (Translated) |
| SAMP_REVENUE_A | 5 | none [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.def.DefaultMulDB] | Fact Revenue |
| SAMP_REVENUE_A_MTH | 4 | none [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH] | Fact Revenue |
| SAMP_REVENUE_A_YR | 4 | none [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR] | Fact Revenue |
| SAMP_REVENUE_F | 12 | none [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F] | Fact Revenue |
| SAMP_TARGETS_F | 5 | none [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F] | Fact Target |
| SAMP_TIME_DAY_D | 14 | SAMP_TIME_DAY_D_Key on CALENDAR_DATE [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.key.SAMP_TIME_DAY_D_Key] | Dim Time |
| SAMP_TIME_MTH_D | 36 | SAMP_TIME_MTH_D_Key on MTH_KEY [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.key.SAMP_TIME_MTH_D_Key] and SAMP_TIME_MTH_D_Key#1 on CAL_YEAR [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.key.SAMP_TIME_MTH_D_Key#1] | Dim Time |

Five things to know before relying on a number:

1. The measures Revenue (EUR), Revenue (GBP) and Revenue (INR) are the column REVENUE multiplied by fixed numbers in one source and unmultiplied in another; the numbers' origin is not recorded (open question Q1) [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map14].
2. Only the source "Aggregate Revenue" of Fact Revenue records a priority group (1), so the export does not settle which source a query uses (open question Q2) [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue].
3. Both measures of Fact Target are writeable, and what a typed value holds is not recorded (open question Q4) [kb:sampleapp::bmm::SAMPLESALES.Fact Target].
4. Some display names and one formula depend on session values that the repository does not define or does not explain (open questions Q5, Q8 and Q9) [kb:sampleapp::var::init.initBlockPrefCurrency].
5. The field Distance of Dim Sales Rep comes from EMP_PARENT_CHILD, and what the distance counts is not recorded (open question Q6) [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map4].

Not examined: reports and dashboards (no Web Catalog half in the estate), and 95 kinds of source content that the export did not read (see the section What the export did not capture).

Open questions: 8 (Q1, Q2, Q4, Q5, Q6, Q7, Q8 and Q9). Question Q3 was settled by the export (see the section Questions the export answered).

## What report authors see

The subject area is "Sample Sales", built on the business model SAMPLESALES [kb:sampleapp::pres::Sample Sales]. Its other name, an alias, is `SAMPLESALES` [kb:sampleapp::pres::Sample Sales].

When a query names no measure, OBIEE uses "Fact Target"."Revenue" [kb:sampleapp::pres::Sample Sales] (the implicit fact column).

Report authors see six tables. Their fields and the business tables behind them:

| Table | Fields | Business table behind it | Evidence |
|---|---|---|---|
| Dim Offices | 9 | "Dim Offices" | [kb:sampleapp::pres::Sample Sales.Dim Offices] |
| Dim Products | 9 | "Dim Products" | [kb:sampleapp::pres::Sample Sales.Dim Products] |
| Dim Sales Rep | 5 | "Dim Sales Rep" | [kb:sampleapp::pres::Sample Sales.Dim Sales Rep] |
| Dim Time | 6 | "Dim Time" | [kb:sampleapp::pres::Sample Sales.Dim Time] |
| Fact Revenue | 15 | "Fact Revenue" | [kb:sampleapp::pres::Sample Sales.Fact Revenue] |
| Fact Target | 5 | "Fact Target" | [kb:sampleapp::pres::Sample Sales.Fact Target] |

The name report authors see for the table Dim Time is a formula, not a plain name: `VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time)` [kb:sampleapp::pres::Sample Sales.Dim Time].

Counts for this subject area, as counted from its tables (counts carry no marker):

- presentation tables: 6; presentation columns: 49, of which 8 are measures;
- logical tables described: 7; logical columns: 63, of which 11 are measures (those not shown to report authors are described with their logical table);
- logical table sources: 12;
- database tables: 13, with 113 columns in all (every column of each table, mapped or not) and 8 keys;
- business-model joins: 7; database joins: 17;
- dimensions (drill paths): 4; hierarchies offered to report authors: 4;
- variables: 1;
- security rows: 7;
- reports built on the subject area: 0; dashboards placing them: 0; saved filters they use: 0;
- errors about objects of the subject area: 0;
- kinds of source content not read: 95.

Estate-wide items that are not in this subject area's database (counts from the manifest, carrying no marker; no unit describes them): object permissions whose target was not recorded: 2; init blocks that set no variable used here: 1; variables that no expression here names: 1. Role privileges of packages that no permission here goes through: 0.

### What was examined

The estate is "sampleapp". The halves of the estate extracted are the repository (rpd). The estate has no Web Catalog half, so reports and dashboards were not examined (listed in the unit without a row identifier). The Knowledge Base was extracted at 2026-12-11T00:00:00Z, with extractor version 0.1.0.

## Fact Revenue

Fact Revenue is a business table of the business model SAMPLESALES [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue]. It has 22 columns, of which 9 are measures and 7 are not shown to report authors in this subject area; it has 5 sources. The export records no key for it, so the statement "Keys: not recorded" applies (same marker).

Report authors see 15 fields of this table in the presentation table Fact Revenue (see the section What report authors see).

### Keys

Keys: not recorded. The repository declares no key for this business table [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue].

### Measures

| Measure | How it is summarised | Can be typed into | In sources | Evidence |
|---|---|---|---|---|
| All Months Revenue | `SUM("SAMPLESALES"."Fact Revenue"."All Months Revenue")`, the default rule | no | 2 of 5: "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.All Months Revenue] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.All Months Revenue#aggr0] [kb:sampleapp::pres::Sample Sales.Fact Revenue.All Months Revenue] |
| All Products Revenue | `SUM("SAMPLESALES"."Fact Revenue"."All Products Revenue")`, the default rule | no | 2 of 5: "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.All Products Revenue] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.All Products Revenue#aggr0] [kb:sampleapp::pres::Sample Sales.Fact Revenue.All Products Revenue] |
| Discnt Value | `SUM("SAMPLESALES"."Fact Revenue"."Discnt Value")`, the default rule | no | 2 of 5: "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Discnt Value] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Discnt Value#aggr0] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Discnt Value] |
| Preserve | `MAX("SAMPLESALES"."Fact Revenue"."Preserve")`, the default rule | no | 1 of 5: "FactCrossJoin" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Preserve] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Preserve#aggr0] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Preserve] |
| Revenue | `SUM("SAMPLESALES"."Fact Revenue"."Revenue")`, the default rule | no | 4 of 5: "Aggregate Revenue By Month", "Aggregate Revenue by Year", "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue#aggr0] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Revenue] |
| Units | `SUM("SAMPLESALES"."Fact Revenue"."Units")`, the default rule | no | 4 of 5: "Aggregate Revenue By Month", "Aggregate Revenue by Year", "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Units] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Units#aggr0] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Units] |

Measures not shown to report authors are in the section below.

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
| Preferred Currency | 0 of 5; a formula, quoted exactly here: `INDEXCOL( CASE  VALUEOF(NQ_SESSION."PREFERRED_CURRENCY") WHEN 'gc1' THEN 0 WHEN 'gc2' THEN 1 WHEN 'gc3' THEN 2 END , "SAMPLESALES"."Fact Revenue"."Revenue", "SAMPLESALES"."Fact Revenue"."Revenue (EUR)", "SAMPLESALES"."Fact Revenue"."Revenue (GBP)")` | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Preferred Currency] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Preferred Currency] |
| Prod Key | 2 of 5: "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Prod Key] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Prod Key] |

### Measures and fields report authors do not see

| Column | Kind | In sources | Evidence |
|---|---|---|---|
| BILL_MTH_KEY | field | 1 of 5: "Aggregate Revenue By Month" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.BILL_MTH_KEY] |
| BILL_YEAR_KEY | field | 1 of 5: "Aggregate Revenue by Year" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.BILL_YEAR_KEY] |
| DISCNT_VALUE | field | 2 of 5: "Aggregate Revenue By Month", "Aggregate Revenue by Year" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.DISCNT_VALUE] |
| Revenue (EUR) | measure, `SUM("SAMPLESALES"."Fact Revenue"."Revenue (EUR)")`, the default rule | 2 of 5: "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (EUR)] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (EUR)#aggr0] |
| Revenue (GBP) | measure, `SUM("SAMPLESALES"."Fact Revenue"."Revenue (GBP)")`, the default rule | 2 of 5: "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (GBP)] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (GBP)#aggr0] |
| Revenue (INR) | measure, `SUM("SAMPLESALES"."Fact Revenue"."Revenue (INR)")`, the default rule | 2 of 5: "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (INR)] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (INR)#aggr0] |
| Sales Employee Key | field | 1 of 5: "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Sales Employee Key] |

Revenue (EUR), Revenue (GBP) and Revenue (INR) are multiplied in one source only (open question Q1).

### Where the data comes from

#### Source "Aggregate Revenue"

Active: true. Priority group: 1. Level of detail: `GROUPBYLEVEL("SAMPLESALES"."Time Hierarchy"."Month", "SAMPLESALES"."Products Hierararchy"."Product Detail")` [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue]. The source reads one table, so it makes no join. No content filter is recorded for this source.

Database table read: SAMP_REVENUE_A, in xe.SAMPLESALES, type none (see the section Database table SAMP_REVENUE_A) [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#table0].

Mapping:

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Bill Mth Key | SAMP_REVENUE_A.BILL_MTH_KEY | DOUBLE, 15, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map0] |
| Discnt Value | SAMP_REVENUE_A.DISCNT_VALUE | DOUBLE, 7, scale 2, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map1] |
| Prod Key | SAMP_REVENUE_A.PROD_KEY | DOUBLE, 15, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map2] |
| Revenue | SAMP_REVENUE_A.REVENUE | DOUBLE, 8, scale 2, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map3] |
| Units | SAMP_REVENUE_A.UNITS | DOUBLE, 15, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map4] |
| All Products Revenue | SAMP_REVENUE_A.REVENUE | DOUBLE, 8, scale 2, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map5] |
| All Months Revenue | SAMP_REVENUE_A.REVENUE | DOUBLE, 8, scale 2, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map6] |
| Revenue (GBP) | SAMP_REVENUE_A.REVENUE | DOUBLE, 8, scale 2, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map7] |
| Revenue (EUR) | SAMP_REVENUE_A.REVENUE | DOUBLE, 8, scale 2, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map8] |
| Revenue (INR) | SAMP_REVENUE_A.REVENUE | DOUBLE, 8, scale 2, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map9] |

#### Source "Aggregate Revenue By Month"

Active: true. Priority group: not recorded (empty; it does not mean lowest). Level of detail: `GROUPBYLEVEL("SAMPLESALES"."Time Hierarchy"."Month")` [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue By Month]. The source reads one table, so it makes no join. No content filter is recorded for this source.

Database table read: SAMP_REVENUE_A_MTH, in xe.SAMPLESALES, type none (see the section Database table SAMP_REVENUE_A_MTH) [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue By Month#table0].

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Revenue | SAMP_REVENUE_A_MTH.REVENUE | DOUBLE, 22, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue By Month#map0] |
| Units | SAMP_REVENUE_A_MTH.UNITS | DOUBLE, 22, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue By Month#map1] |
| BILL_MTH_KEY | SAMP_REVENUE_A_MTH.BILL_MTH_KEY | DOUBLE, 22, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue By Month#map2] |
| DISCNT_VALUE | SAMP_REVENUE_A_MTH.DISCNT_VALUE | DOUBLE, 22, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue By Month#map3] |

#### Source "Aggregate Revenue by Year"

Active: true. Priority group: not recorded (empty; it does not mean lowest). Level of detail: `GROUPBYLEVEL("SAMPLESALES"."Time Hierarchy"."Year")` [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue by Year]. The source reads one table, so it makes no join. No content filter is recorded for this source.

Database table read: SAMP_REVENUE_A_YR, in xe.SAMPLESALES, type none (see the section Database table SAMP_REVENUE_A_YR) [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue by Year#table0].

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Revenue | SAMP_REVENUE_A_YR.REVENUE | DOUBLE, 22, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue by Year#map0] |
| Units | SAMP_REVENUE_A_YR.UNITS | DOUBLE, 22, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue by Year#map1] |
| DISCNT_VALUE | SAMP_REVENUE_A_YR.DISCNT_VALUE | DOUBLE, 22, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue by Year#map2] |
| BILL_YEAR_KEY | SAMP_REVENUE_A_YR.BILL_YEAR_KEY | DOUBLE, not recorded, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue by Year#map3] |

#### Source "FactCrossJoin"

Active: true. Priority group: not recorded (empty; it does not mean lowest). Level of detail: not recorded; the repository gives this source no level of detail [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.FactCrossJoin]. The source reads one table, so it makes no join. No content filter is recorded for this source.

Database table read: FactCrossJoin, in xe.SAMPLESALES, type select: not a database table but a query kept in the repository (see the section Database table FactCrossJoin) [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.FactCrossJoin#table0].

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Preserve | FactCrossJoin.Preserve | DOUBLE, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.FactCrossJoin#map0] |

#### Source "SAMP_REVENUE_F"

Active: true. Priority group: not recorded (empty; it does not mean lowest). Level of detail: `GROUPBYLEVEL("SAMPLESALES"."Sales Rep Hierarchy"."Detail", "SAMPLESALES"."Time Hierarchy"."Dim Time Detail", "SAMPLESALES"."Office Hierarchy"."Office Detail", "SAMPLESALES"."Products Hierararchy"."Product Detail")` [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F]. The source reads one table, so it makes no join. No content filter is recorded for this source.

Database table read: SAMP_REVENUE_F, in xe.SAMPLESALES, type none (see the section Database table SAMP_REVENUE_F) [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#table0].

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Bill Day Dt | SAMP_REVENUE_F.BILL_DAY_DT | DATE, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map0] |
| Bill Mth Key | SAMP_REVENUE_F.BILL_MTH_KEY | DOUBLE, 15, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map1] |
| Units | SAMP_REVENUE_F.UNITS | DOUBLE, 15, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map10] |
| All Products Revenue | SAMP_REVENUE_F.REVENUE | DOUBLE, 7, scale 2, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map11] |
| All Months Revenue | SAMP_REVENUE_F.REVENUE | DOUBLE, 7, scale 2, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map12] |
| Sales Employee Key | SAMP_REVENUE_F.EMPLOYEE_KEY | INT, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map13] |
| Revenue (GBP) | `"xe".""."SAMPLESALES"."SAMP_REVENUE_F"."REVENUE" * 0.62` | DOUBLE, 7, scale 2, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map14] |
| Revenue (EUR) | `"xe".""."SAMPLESALES"."SAMP_REVENUE_F"."REVENUE" * 0.76` | DOUBLE, 7, scale 2, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map15] |
| Revenue (INR) | `"xe".""."SAMPLESALES"."SAMP_REVENUE_F"."REVENUE" * 54.68` | DOUBLE, 7, scale 2, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map16] |
| Discnt Value | SAMP_REVENUE_F.DISCNT_VALUE | DOUBLE, 6, scale 2, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map2] |
| Office Key | SAMP_REVENUE_F.OFFICE_KEY | DOUBLE, 15, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map3] |
| Order Day Dt | SAMP_REVENUE_F.ORDER_DAY_DT | DATETIME, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map4] |
| Order Number | SAMP_REVENUE_F.ORDER_NUMBER | DOUBLE, 15, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map5] |
| Order Status | SAMP_REVENUE_F.ORDER_STATUS | VARCHAR, 11, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map6] |
| Order Type | SAMP_REVENUE_F.ORDER_TYPE | VARCHAR, 8, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map7] |
| Prod Key | SAMP_REVENUE_F.PROD_KEY | DOUBLE, 15, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map8] |
| Revenue | SAMP_REVENUE_F.REVENUE | DOUBLE, 7, scale 2, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map9] |

### Points to note

- The same measure Revenue is mapped from the column REVENUE in four sources; the source "SAMP_REVENUE_F" maps Revenue (EUR), Revenue (GBP) and Revenue (INR) from REVENUE multiplied by 0.76, 0.62 and 54.68, while the source "Aggregate Revenue" maps them from REVENUE with no multiplication (open question Q1) [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map14].
- Only the source "Aggregate Revenue" records a priority group (1); the other four sources record none, and the printout says that an empty group does not mean the lowest (open question Q2) [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue].
- The measure Preserve is mapped only from the query-defined table FactCrossJoin, which is kept as a query and not as a database table (see the section Database table FactCrossJoin) [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.FactCrossJoin#table0].
- Preferred Currency is a formula that reads the session value PREFERRED_CURRENCY and names the measures Revenue, Revenue (EUR) and Revenue (GBP); it is in no source [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Preferred Currency]. The session value is described in the section Values set per user or for the whole system.

## Fact Target

Fact Target is a business table of the business model SAMPLESALES [kb:sampleapp::bmm::SAMPLESALES.Fact Target]. It has 5 columns, of which 2 are measures; it has 1 source. The export records no key for it: "Keys: not recorded" (the same marker).

Report authors see its five fields in the presentation table Fact Target (see the section What report authors see).

### Keys

Keys: not recorded. The repository declares no key for this business table [kb:sampleapp::bmm::SAMPLESALES.Fact Target].

### Measures

| Measure | How it is summarised | Can be typed into | In sources | Evidence |
|---|---|---|---|---|
| Revenue | `SUM("SAMPLESALES"."Fact Target"."Revenue")`, the default rule | yes | 1 of 1: "SAMP_TARGETS_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Revenue] [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Revenue#aggr0] [kb:sampleapp::pres::Sample Sales.Fact Target.Revenue] |
| Units | `SUM("SAMPLESALES"."Fact Target"."Units")`, the default rule | yes | 1 of 1: "SAMP_TARGETS_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Units] [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Units#aggr0] [kb:sampleapp::pres::Sample Sales.Fact Target.Units] |

Both measures are writeable (the repository says so for each). What a typed value holds, and what happens to it, is open question Q4.

### Fields

| Field | In sources | Evidence |
|---|---|---|
| Bill Mth Key | 1 of 1: "SAMP_TARGETS_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Bill Mth Key] [kb:sampleapp::pres::Sample Sales.Fact Target.Bill Mth Key] |
| Office Key | 1 of 1: "SAMP_TARGETS_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Office Key] [kb:sampleapp::pres::Sample Sales.Fact Target.Office Key] |
| Prod Key | 1 of 1: "SAMP_TARGETS_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Prod Key] [kb:sampleapp::pres::Sample Sales.Fact Target.Prod Key] |

### Where the data comes from

#### Source "SAMP_TARGETS_F"

Active: true. Priority group: not recorded (empty; it does not mean lowest). Level of detail: `GROUPBYLEVEL("SAMPLESALES"."Time Hierarchy"."Dim Time Detail", "SAMPLESALES"."Office Hierarchy"."Office Detail", "SAMPLESALES"."Products Hierararchy"."Product Detail")` [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F]. The source reads one table, so it makes no join. No content filter is recorded for this source.

Database table read: SAMP_TARGETS_F, in xe.SAMPLESALES, type none (see the section Database table SAMP_TARGETS_F) [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#table0].

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Bill Mth Key | SAMP_TARGETS_F.BILL_MTH_KEY | DOUBLE, 15, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#map0] |
| Office Key | SAMP_TARGETS_F.OFFICE_KEY | DOUBLE, 15, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#map1] |
| Prod Key | SAMP_TARGETS_F.PROD_KEY | DOUBLE, 15, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#map2] |
| Revenue | SAMP_TARGETS_F.REVENUE | DOUBLE, 8, scale 2, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#map3] |
| Units | SAMP_TARGETS_F.UNITS | DOUBLE, 15, true | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#map4] |

### Points to note

- The source of Fact Target names the drill-path levels Dim Time Detail, Office Detail and Product Detail, and no level of "Sales Rep Hierarchy" [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F]. This is set beside the source of Fact Revenue, see the section Observations across sections.

## Dim Offices

Dim Offices is a business table of the business model SAMPLESALES [kb:sampleapp::bmm::SAMPLESALES.Dim Offices]. It has 10 columns, none of them a measure; 1 of them is not shown to report authors in this subject area, and it has 1 source.

Its one key is the primary key SAMP_OFFICES_D_Key, made of the column "Office Key" [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.key.SAMP_OFFICES_D_Key].

### Keys

| Key | Primary key (as recorded) | Fields | Evidence |
|---|---|---|---|
| SAMP_OFFICES_D_Key | true | Office Key | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.key.SAMP_OFFICES_D_Key] |

### Measures

This table has no measures.

### Fields

| Field | In sources | Evidence |
|---|---|---|
| Area Name | 1 of 1: "SAMP_OFFICES_D" | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Area Name] [kb:sampleapp::pres::Sample Sales.Dim Offices.Area Name] |
| Company | 1 of 1: "SAMP_OFFICES_D" | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Company] [kb:sampleapp::pres::Sample Sales.Dim Offices.Company] |
| Company Key | 1 of 1: "SAMP_OFFICES_D" | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Company Key] [kb:sampleapp::pres::Sample Sales.Dim Offices.Company Key] |
| Department | 1 of 1: "SAMP_OFFICES_D" | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Department] [kb:sampleapp::pres::Sample Sales.Dim Offices.Department] |
| Dept Key | 1 of 1: "SAMP_OFFICES_D" | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Dept Key] [kb:sampleapp::pres::Sample Sales.Dim Offices.Dept Key] |
| Office Dsc | 1 of 1: "SAMP_OFFICES_D" | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Office Dsc] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Dsc] |
| Office Key | 1 of 1: "SAMP_OFFICES_D" | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Office Key] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Key] |
| Org Key | 1 of 1: "SAMP_OFFICES_D" | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Org Key] [kb:sampleapp::pres::Sample Sales.Dim Offices.Org Key] |
| Organization | 1 of 1: "SAMP_OFFICES_D" | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Organization] [kb:sampleapp::pres::Sample Sales.Dim Offices.Organization] |

### Fields report authors do not see

| Field | In sources | Evidence |
|---|---|---|
| Sequence | 1 of 1: "SAMP_OFFICES_D" | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Sequence] |

### Where the data comes from

#### Source "SAMP_OFFICES_D"

Active: true. Priority group: not recorded (empty; it does not mean lowest). Level of detail: `GROUPBYLEVEL("SAMPLESALES"."Office Hierarchy"."Office Detail")` [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D]. The source reads one table, so it makes no join. No content filter is recorded for this source.

Database table read: SAMP_OFFICES_D, in xe.SAMPLESALES, type none (see the section Database table SAMP_OFFICES_D) [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#table0].

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Company | SAMP_OFFICES_D.COMPANY | VARCHAR, 14, true | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#map0] |
| Company Key | SAMP_OFFICES_D.COMPANY_KEY | DOUBLE, 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#map1] |
| Department | SAMP_OFFICES_D.DEPARTMENT | VARCHAR, 25, true | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#map2] |
| Dept Key | SAMP_OFFICES_D.DEPT_KEY | DOUBLE, 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#map3] |
| Office Dsc | SAMP_OFFICES_D.OFFICE_DSC | VARCHAR, 17, true | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#map4] |
| Office Key | SAMP_OFFICES_D.OFFICE_KEY | DOUBLE, 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#map5] |
| Org Key | SAMP_OFFICES_D.ORG_KEY | DOUBLE, 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#map6] |
| Organization | SAMP_OFFICES_D.ORGANIZATION | VARCHAR, 18, true | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#map7] |
| Sequence | SAMP_OFFICES_D.SEQUENCE | DOUBLE, 15, true | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#map8] |
| Area Name | SAMP_OFFICES_D.AREA_NAME | VARCHAR, 25, true | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#map9] |

### Points to note

- Office Key is the primary key of Dim Offices and is mapped from SAMP_OFFICES_D.OFFICE_KEY, whose nullable flag is not stated [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.key.SAMP_OFFICES_D_Key].

## Dim Products

Dim Products is a business table of the business model SAMPLESALES [kb:sampleapp::bmm::SAMPLESALES.Dim Products]. It has 12 columns, none of them a measure; 3 of them are not shown to report authors in this subject area. It has 1 source.

Its one key is the primary key SAMP_PRODUCTS_D_Key, made of the column "Prod Key" [kb:sampleapp::bmm::SAMPLESALES.Dim Products.key.SAMP_PRODUCTS_D_Key].

### Keys

| Key | Primary key (as recorded) | Fields | Evidence |
|---|---|---|---|
| SAMP_PRODUCTS_D_Key | true | Prod Key | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.key.SAMP_PRODUCTS_D_Key] |

### Measures

This table has no measures.

### Fields

| Field | In sources | Evidence |
|---|---|---|
| Brand | 1 of 1: "SAMP_PRODUCTS_D" | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Brand] [kb:sampleapp::pres::Sample Sales.Dim Products.Brand] |
| Brand Key | 1 of 1: "SAMP_PRODUCTS_D" | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Brand Key] [kb:sampleapp::pres::Sample Sales.Dim Products.Brand Key] |
| Lob | 1 of 1: "SAMP_PRODUCTS_D"; its identifier is held by the logical column "Lob Key" (OBIEE's descriptor ID: this column is the text shown, filters use that one) | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Lob] [kb:sampleapp::pres::Sample Sales.Dim Products.Lob] |
| Lob Key | 1 of 1: "SAMP_PRODUCTS_D" | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Lob Key] [kb:sampleapp::pres::Sample Sales.Dim Products.Lob Key] |
| Prod Dsc | 1 of 1: "SAMP_PRODUCTS_D"; its identifier is held by the logical column "Prod Key" (OBIEE's descriptor ID: this column is the text shown, filters use that one) | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Dsc] [kb:sampleapp::pres::Sample Sales.Dim Products.Prod Dsc] |
| Prod Dsc (Translated) | 0 of 1; a formula, quoted exactly here: `Lookup(SPARSE   "SAMPLESALES"."Dim Products (Translated)"."PROD_DESC" ,  "SAMPLESALES"."Dim Products"."Prod Dsc"  , "SAMPLESALES"."Dim Products"."Prod Key", VALUEOF(NQ_SESSION.WEBLANGUAGE) )` | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Dsc (Translated)] [kb:sampleapp::pres::Sample Sales.Dim Products.Prod Dsc (Translated)] |
| Prod Key | 1 of 1: "SAMP_PRODUCTS_D" | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Key] [kb:sampleapp::pres::Sample Sales.Dim Products.Prod Key] |
| Type | 1 of 1: "SAMP_PRODUCTS_D"; its identifier is held by the logical column "Type Key" (OBIEE's descriptor ID: this column is the text shown, filters use that one) | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Type] [kb:sampleapp::pres::Sample Sales.Dim Products.Type] |
| Type Key | 1 of 1: "SAMP_PRODUCTS_D" | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Type Key] [kb:sampleapp::pres::Sample Sales.Dim Products.Type Key] |

### Fields report authors do not see

| Field | In sources | Evidence |
|---|---|---|
| Attribute 1 | 1 of 1: "SAMP_PRODUCTS_D" | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Attribute 1] |
| Attribute 2 | 1 of 1: "SAMP_PRODUCTS_D" | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Attribute 2] |
| Sequence | 1 of 1: "SAMP_PRODUCTS_D" | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Sequence] |

Prod Dsc (Translated) reads the translated names through the logical table Dim Products (Translated) and the session value WEBLANGUAGE (open question Q5).

### Where the data comes from

#### Source "SAMP_PRODUCTS_D"

Active: true. Priority group: not recorded (empty; it does not mean lowest). Level of detail: `GROUPBYLEVEL("SAMPLESALES"."Products Hierararchy"."Product Detail")` [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D]. The source reads one table, so it makes no join. No content filter is recorded for this source.

Database table read: SAMP_PRODUCTS_D, in xe.SAMPLESALES, type none (see the section Database table SAMP_PRODUCTS_D) [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#table0].

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Attribute 1 | SAMP_PRODUCTS_D.ATTRIBUTE_1 | VARCHAR, 7, true | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map0] |
| Attribute 2 | SAMP_PRODUCTS_D.ATTRIBUTE_2 | VARCHAR, 6, true | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map1] |
| Type Key | SAMP_PRODUCTS_D.TYPE_KEY | DOUBLE, 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map10] |
| Brand | SAMP_PRODUCTS_D.BRAND | VARCHAR, 8, true | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map2] |
| Brand Key | SAMP_PRODUCTS_D.BRAND_KEY | DOUBLE, 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map3] |
| Lob | SAMP_PRODUCTS_D.LOB | VARCHAR, 13, true | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map4] |
| Lob Key | SAMP_PRODUCTS_D.LOB_KEY | DOUBLE, 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map5] |
| Prod Dsc | SAMP_PRODUCTS_D.PROD_DSC | VARCHAR, 26, true | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map6] |
| Prod Key | SAMP_PRODUCTS_D.PROD_KEY | DOUBLE, 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map7] |
| Sequence | SAMP_PRODUCTS_D.SEQUENCE | DOUBLE, 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map8] |
| Type | SAMP_PRODUCTS_D.TYPE | VARCHAR, 12, true | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map9] |

### Points to note

- Three text fields are shown with an identifier held by another column: Lob, Prod Dsc and Type (see the table above) [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Lob].

## Dim Products (Translated)

Dim Products (Translated) is a business table of the business model SAMPLESALES, marked as a lookup table: it is read through the LOOKUP function, typically for translated names, and is not joined like a dimension [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated)]. It has 3 columns, none of them a measure, all 3 not shown to report authors in this subject area, and 1 source.

### Keys

| Key | Primary key (as recorded) | Fields | Evidence |
|---|---|---|---|
| PK_PROD_TRANS1 | true | PROD_KEY, LANG_ID | [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).key.PK_PROD_TRANS1] |

### Measures

This table has no measures.

### Fields report authors do not see

| Field | In sources | Evidence |
|---|---|---|
| LANG_ID | 1 of 1: "SAMP_PRODUCTS_D_TRANSLATION" | [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).LANG_ID] |
| PROD_DESC | 1 of 1: "SAMP_PRODUCTS_D_TRANSLATION" | [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).PROD_DESC] |
| PROD_KEY | 1 of 1: "SAMP_PRODUCTS_D_TRANSLATION" | [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).PROD_KEY] |

### Where the data comes from

#### Source "SAMP_PRODUCTS_D_TRANSLATION"

Active: true. Priority group: not recorded (empty; it does not mean lowest). Level of detail: not recorded; the repository gives this source no level of detail [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).src.SAMP_PRODUCTS_D_TRANSLATION]. The source reads one table, so it makes no join. No content filter is recorded for this source.

Database table read: SAMP_PRODUCTS_D_TRANSLATION, in xe.SAMPLESALES, type none (see the section Database table SAMP_PRODUCTS_D_TRANSLATION) [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).src.SAMP_PRODUCTS_D_TRANSLATION#table0].

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| LANG_ID | SAMP_PRODUCTS_D_TRANSLATION.LANG_ID | VARCHAR, 2, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).src.SAMP_PRODUCTS_D_TRANSLATION#map0] |
| PROD_DESC | SAMP_PRODUCTS_D_TRANSLATION.PROD_DESC | VARCHAR, 50, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).src.SAMP_PRODUCTS_D_TRANSLATION#map1] |
| PROD_KEY | SAMP_PRODUCTS_D_TRANSLATION.PROD_KEY | DOUBLE, 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).src.SAMP_PRODUCTS_D_TRANSLATION#map2] |

### Points to note

- The lookup table's key is PROD_KEY with LANG_ID [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).key.PK_PROD_TRANS1].

## Dim Sales Rep

Dim Sales Rep is a business table of the business model SAMPLESALES [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep]. It has 5 columns, none of them a measure, and all 5 are shown to report authors. It has 1 source.

Its one key is EMP_ID, made of the column "Employee ID" [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.key.EMP_ID].

### Keys

| Key | Primary key (as recorded) | Fields | Evidence |
|---|---|---|---|
| EMP_ID | true | Employee ID | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.key.EMP_ID] |

### Measures

This table has no measures.

### Fields

| Field | In sources | Evidence |
|---|---|---|
| Distance | 1 of 1: "LTS Employee" | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.Distance] [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Distance] |
| Employee ID | 1 of 1: "LTS Employee" | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.Employee ID] [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Employee ID] |
| Employee Name | 1 of 1: "LTS Employee" | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.Employee Name] [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Employee Name] |
| Manager ID | 1 of 1: "LTS Employee" | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.Manager ID] [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Manager ID] |
| Office ID | 1 of 1: "LTS Employee" | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.Office ID] [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Office ID] |

### Fields report authors do not see

No field of this table is hidden from report authors.

### Where the data comes from

#### Source "LTS Employee"

Active: true. Priority group: not recorded (empty; it does not mean lowest). Level of detail: `GROUPBYLEVEL("SAMPLESALES"."Sales Rep Hierarchy"."Detail")` [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee]. Parent-child hierarchy: the relationships are held in the physical table EMP_PARENT_CHILD, its closure table; the section Database table EMP_PARENT_CHILD names the member, parent, distance and leaf columns. No content filter is recorded for this source.

The source reads two tables and joins them:

Database tables read: EMPLOYEE and EMP_PARENT_CHILD, both in xe.SAMPLESALES, type none (see the sections Database table EMPLOYEE and Database table EMP_PARENT_CHILD) [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#table0] [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#table1].

Joins:

| Listed under | From | To | Join type | Cardinality | On | Evidence |
|---|---|---|---|---|---|---|
| EMPLOYEE | EMPLOYEE | EMP_PARENT_CHILD | Inner | ONE TO MANY | foreign key "EMP_PARENT_CHILD_FKey": "EMP_PARENT_CHILD" ("ANCESTOR_KEY") = "EMPLOYEE" ("EMP_ID") | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#table0.join0] |
| EMP_PARENT_CHILD | EMP_PARENT_CHILD | EMPLOYEE | Inner | MANY TO ONE | foreign key "EMP_PARENT_CHILD_FKey": "EMP_PARENT_CHILD" ("ANCESTOR_KEY") = "EMPLOYEE" ("EMP_ID") | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#table1.join0] |

Mapping:

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Employee ID | EMPLOYEE.EMP_ID | DOUBLE, 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map0] |
| Employee Name | EMPLOYEE.EMP_NAME | VARCHAR, 40, true | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map1] |
| Manager ID | EMPLOYEE.MANAGER_ID | DOUBLE, 15, true | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map2] |
| Office ID | EMPLOYEE.OFFICE_ID | DOUBLE, 15, true | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map3] |
| Distance | EMP_PARENT_CHILD.DISTANCE | INT, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map4] |

### Points to note

- The field Distance comes from the relationship table EMP_PARENT_CHILD and not from EMPLOYEE; what the distance counts is not recorded (open question Q6) [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map4].

## Dim Time

Dim Time is a business table of the business model SAMPLESALES [kb:sampleapp::bmm::SAMPLESALES.Dim Time]. It has 6 columns, none of them a measure, and all 6 are shown to report authors. It has 2 sources.

Its one key is the primary key SAMP_TIME_DAY_D_Key, made of the column "Calendar Date" [kb:sampleapp::bmm::SAMPLESALES.Dim Time.key.SAMP_TIME_DAY_D_Key].

### Keys

| Key | Primary key (as recorded) | Fields | Evidence |
|---|---|---|---|
| SAMP_TIME_DAY_D_Key | true | Calendar Date | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.key.SAMP_TIME_DAY_D_Key] |

### Measures

This table has no measures.

### Fields

The names that report authors see for these fields are formulas that read a session value, quoted exactly here (the same form for each field, with the field's own name in the variable).

| Field | In sources | Name shown to users | Evidence |
|---|---|---|---|
| Calendar Date | 1 of 2: "LTS Time Day" | `VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time_Calendar_Date)` | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Calendar Date] [kb:sampleapp::pres::Sample Sales.Dim Time.Calendar Date] |
| Per Name Half | 2 of 2: "LTS Time Day", "LTS Time Month" | `VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time_Per_Name_Half)` | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Half] [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Half] |
| Per Name Month | 2 of 2: "LTS Time Day", "LTS Time Month" | `VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time_Per_Name_Month)` | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Month] [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Month] |
| Per Name Qtr | 2 of 2: "LTS Time Day", "LTS Time Month" | `VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time_Per_Name_Qtr)` | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Qtr] [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Qtr] |
| Per Name Week | 1 of 2: "LTS Time Day" | `VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time_Per_Name_Week)` | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Week] [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Week] |
| Per Name Year | 2 of 2: "LTS Time Day", "LTS Time Month" | `VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time_Per_Name_Year)` | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Year] [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Year] |

### Fields report authors do not see

No field of this table is hidden from report authors.

### Where the data comes from

#### Source "LTS Time Day"

Active: true. Priority group: not recorded (empty; it does not mean lowest). Level of detail: `GROUPBYLEVEL("SAMPLESALES"."Time Hierarchy"."Dim Time Detail")` [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day]. The source reads one table, so it makes no join. No content filter is recorded for this source.

Database table read: SAMP_TIME_DAY_D, in xe.SAMPLESALES, type none (see the section Database table SAMP_TIME_DAY_D) [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#table0].

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Per Name Year | SAMP_TIME_DAY_D.PER_NAME_YEAR | VARCHAR, 4, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map0] |
| Per Name Week | SAMP_TIME_DAY_D.PER_NAME_WEEK | VARCHAR, 12, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map1] |
| Per Name Half | SAMP_TIME_DAY_D.PER_NAME_HALF | VARCHAR, 8, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map2] |
| Per Name Month | SAMP_TIME_DAY_D.PER_NAME_MONTH | VARCHAR, 9, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map3] |
| Per Name Qtr | SAMP_TIME_DAY_D.PER_NAME_QTR | VARCHAR, 7, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map4] |
| Calendar Date | SAMP_TIME_DAY_D.CALENDAR_DATE | DATE, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map5] |

#### Source "LTS Time Month"

Active: true. Priority group: not recorded (empty; it does not mean lowest). Level of detail: `GROUPBYLEVEL("SAMPLESALES"."Time Hierarchy"."Month")` [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month]. The source reads one table, so it makes no join. No content filter is recorded for this source.

Database table read: SAMP_TIME_MTH_D, in xe.SAMPLESALES, type none (see the section Database table SAMP_TIME_MTH_D) [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month#table0].

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Per Name Year | SAMP_TIME_MTH_D.PER_NAME_YEAR | VARCHAR, 4, true | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month#map0] |
| Per Name Half | SAMP_TIME_MTH_D.PER_NAME_HALF | VARCHAR, 8, true | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month#map1] |
| Per Name Month | SAMP_TIME_MTH_D.PER_NAME_MONTH | VARCHAR, 9, true | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month#map2] |
| Per Name Qtr | SAMP_TIME_MTH_D.PER_NAME_QTR | VARCHAR, 7, true | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month#map3] |

### Points to note

- Calendar Date and Per Name Week are mapped only from the source "LTS Time Day" [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Calendar Date] [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Week]. Per Name Year, Per Name Half, Per Name Month and Per Name Qtr are mapped from both sources [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Year].

## Database table EMPLOYEE

EMPLOYEE is a database table in xe.SAMPLESALES, type none; it is not an alias of another table [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE]. The repository lists 4 columns for it, all 4 mapped by a field of this subject area, and 1 key.

Not recorded: no SQL and no separate object name is recorded for this table (see the same marker above).

This table has no special role.

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | EMP_ID | DOUBLE | 15 | not recorded | not stated | `samplesales` | Dim Sales Rep, Employee ID | [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE.EMP_ID] |
| 2 | EMP_NAME | VARCHAR | 40 | not recorded | true | `samplesales` | Dim Sales Rep, Employee Name | [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE.EMP_NAME] |
| 3 | MANAGER_ID | DOUBLE | 15 | not recorded | true | `samplesales` | Dim Sales Rep, Manager ID | [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE.MANAGER_ID] |
| 4 | OFFICE_ID | DOUBLE | 15 | not recorded | true | `samplesales` | Dim Sales Rep, Office ID | [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE.OFFICE_ID] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

The repository does not say whether a physical key is the primary key.

| Key | Columns | Evidence |
|---|---|---|
| EMP_ID | EMP_ID | [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE.key.EMP_ID] |

### Foreign keys and joins

- From the table EMPLOYEE, the join named Complex Join#2 from "FactCrossJoin" to this table; stated in full in the section How the tables relate.
- The foreign key EMP_PARENT_CHILD_FKey from "EMP_PARENT_CHILD" ("ANCESTOR_KEY") to this table ("EMP_ID"); stated in full in the section How the tables relate.

### Read by

The source "LTS Employee" of the business table Dim Sales Rep (listed in the unit without a row identifier).

## Database table EMP_PARENT_CHILD

EMP_PARENT_CHILD is a database table in xe.SAMPLESALES, type none; it is not an alias of another table [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD]. It is the relationship table of a parent-child hierarchy: one row per member and ancestor. The repository names MEMBER_KEY as the member column, ANCESTOR_KEY as the parent (ancestor) column, DISTANCE as the distance column (steps between the two) and IS_LEAF as the leaf-flag column [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD]. The repository lists 4 columns, 1 of them mapped by a field of this subject area, and 1 key.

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

The repository does not say whether a physical key is the primary key.

| Key | Columns | Evidence |
|---|---|---|
| EMP_PARENT_CHILD_Key | MEMBER_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD.key.EMP_PARENT_CHILD_Key] |

### Foreign keys and joins

- The foreign key EMP_PARENT_CHILD_FKey from this table ("ANCESTOR_KEY") to "EMPLOYEE" ("EMP_ID"); stated in full in the section How the tables relate.
- The foreign key SAMP_REVENUE_F_FKey#4 from "SAMP_REVENUE_F" ("EMPLOYEE_KEY") to this table ("MEMBER_KEY"); stated in full in the section How the tables relate.

### Read by

The source "LTS Employee" of the business table Dim Sales Rep (listed in the unit without a row identifier).

## Database table FactCrossJoin

FactCrossJoin is a table of xe.SAMPLESALES whose type is select: it is not a database table but a query kept in the repository [kb:sampleapp::phys::xe.SAMPLESALES.FactCrossJoin]. It is not an alias of another table. The repository lists 1 column for it, mapped by 1 field of this subject area, and no key.

Its SQL, for the database type DefaultMulDB, is `select 1 Preserve from dual` [kb:sampleapp::phys::xe.SAMPLESALES.FactCrossJoin.def.DefaultMulDB].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | Preserve | DOUBLE | not recorded | not recorded | not stated | not recorded | Fact Revenue, Preserve | [kb:sampleapp::phys::xe.SAMPLESALES.FactCrossJoin.Preserve] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

Keys: not recorded. The repository declares no key for this table, so nothing in the repository says which column or columns identify a row.

### Foreign keys and joins

- Three complex joins start at this table: Complex Join to "SAMP_OFFICES_D", Complex Join#1 to "SAMP_PRODUCTS_D" and Complex Join#2 to "EMPLOYEE"; stated in full in the section How the tables relate.

### Read by

The source "FactCrossJoin" of the business table Fact Revenue (listed in the unit without a row identifier).

## Database table SAMP_OFFICES_D

SAMP_OFFICES_D is a database table in xe.SAMPLESALES, type none; it is not an alias of another table [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D]. The repository lists 10 columns for it, all 10 mapped by a field of this subject area, and 1 key.

Not recorded: no SQL and no separate object name is recorded for this table (see the same marker above).

This table has no special role.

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
| 9 | SEQUENCE | DOUBLE | 15 | not recorded | true | `samplesales` | Dim Offices, Sequence | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D.SEQUENCE] |
| 10 | AREA_NAME | VARCHAR | 25 | not recorded | true | not recorded | Dim Offices, Area Name | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D.AREA_NAME] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

The repository does not say whether a physical key is the primary key.

| Key | Columns | Evidence |
|---|---|---|
| SAMP_OFFICES_D_Key | OFFICE_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D.key.SAMP_OFFICES_D_Key] |

The repository counts 2 foreign keys of this subject area that point at the column OFFICE_KEY.

### Foreign keys and joins

- A complex join from "FactCrossJoin" to this table; stated in full in the section How the tables relate.
- The foreign key SAMP_REVENUE_F_FKey#1 from "SAMP_REVENUE_F" ("OFFICE_KEY") to this table ("OFFICE_KEY"); stated in full in the section How the tables relate.
- The foreign key SAMP_TARGETS_F_FKey#1 from "SAMP_TARGETS_F" ("OFFICE_KEY") to this table ("OFFICE_KEY"); stated in full in the section How the tables relate.

### Read by

The source "SAMP_OFFICES_D" of the business table Dim Offices (listed in the unit without a row identifier).

## Database table SAMP_PRODUCTS_D

SAMP_PRODUCTS_D is a database table in xe.SAMPLESALES, type none; it is not an alias of another table [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D]. The repository lists 11 columns for it, all 11 mapped by a field of this subject area, and 1 key.

Not recorded: no SQL and no separate object name is recorded for this table (see the same marker above).

This table has no special role.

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

### Keys

The repository does not say whether a physical key is the primary key.

| Key | Columns | Evidence |
|---|---|---|
| SAMP_PRODUCTS_D_Key | PROD_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D.key.SAMP_PRODUCTS_D_Key] |

The repository counts 4 foreign keys of this subject area that point at the column PROD_KEY.

### Foreign keys and joins

- A complex join from "FactCrossJoin" to this table; stated in full in the section How the tables relate.
- The foreign key SAMP_PRODUCTS_D_TRANSLATION_FKey from "SAMP_PRODUCTS_D_TRANSLATION" ("PROD_KEY") to this table ("PROD_KEY"); stated in full in the section How the tables relate.
- The foreign key SAMP_REVENUE_A_FKey#1 from "SAMP_REVENUE_A" ("PROD_KEY") to this table ("PROD_KEY"); stated in full in the section How the tables relate.
- The foreign key SAMP_REVENUE_F_FKey#2 from "SAMP_REVENUE_F" ("PROD_KEY") to this table ("PROD_KEY"); stated in full in the section How the tables relate.
- The foreign key SAMP_TARGETS_F_FKey#2 from "SAMP_TARGETS_F" ("PROD_KEY") to this table ("PROD_KEY"); stated in full in the section How the tables relate.

### Read by

The source "SAMP_PRODUCTS_D" of the business table Dim Products (listed in the unit without a row identifier).

## Database table SAMP_PRODUCTS_D_TRANSLATION

SAMP_PRODUCTS_D_TRANSLATION is a database table in xe.SAMPLESALES, type none; it is not an alias of another table [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION]. The repository lists 3 columns for it, all 3 mapped by a field of this subject area, and 1 key.

Its object in the database, for the database type DefaultMulDB, is `SAMP_PRODUCTS_D_TRANSLATION` [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.def.DefaultMulDB].

This table has no special role.

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | LANG_ID | VARCHAR | 2 | not recorded | not stated | `samplesales` | Dim Products (Translated), LANG_ID | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.LANG_ID] |
| 2 | PROD_DESC | VARCHAR | 50 | not recorded | not stated | `samplesales` | Dim Products (Translated), PROD_DESC | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.PROD_DESC] |
| 3 | PROD_KEY | DOUBLE | 15 | not recorded | not stated | `samplesales` | Dim Products (Translated), PROD_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.PROD_KEY] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

The repository does not say whether a physical key is the primary key.

| Key | Columns | Evidence |
|---|---|---|
| PK_PROD_TRANS1 | LANG_ID, PROD_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.key.PK_PROD_TRANS1] |

The repository counts no foreign key of this subject area that points at exactly these columns.

### Foreign keys and joins

- The foreign key SAMP_PRODUCTS_D_TRANSLATION_FKey from this table ("PROD_KEY") to "SAMP_PRODUCTS_D" ("PROD_KEY"); stated in full in the section How the tables relate.

### Read by

The source "SAMP_PRODUCTS_D_TRANSLATION" of the business table Dim Products (Translated) (listed in the unit without a row identifier).

## Database table SAMP_REVENUE_A

SAMP_REVENUE_A is a database table in xe.SAMPLESALES, type none; it is not an alias of another table [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A]. Its object in the database, for the database type DefaultMulDB, is `SAMP_REVENUE_A` [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.def.DefaultMulDB]. The repository lists 5 columns for it, all 5 mapped by a field of this subject area, and no key.

This table has no special role.

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | BILL_MTH_KEY | DOUBLE | 15 | not recorded | true | `samplesales` | Fact Revenue, Bill Mth Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.BILL_MTH_KEY] |
| 2 | DISCNT_VALUE | DOUBLE | 7 | 2 | true | `samplesales` | Fact Revenue, Discnt Value | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.DISCNT_VALUE] |
| 3 | PROD_KEY | DOUBLE | 15 | not recorded | true | `samplesales` | Fact Revenue, Prod Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.PROD_KEY] |
| 4 | REVENUE | DOUBLE | 8 | 2 | true | `samplesales` | Fact Revenue, Revenue; All Products Revenue; All Months Revenue; Revenue (GBP); Revenue (EUR); Revenue (INR) | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.REVENUE] |
| 5 | UNITS | DOUBLE | 15 | not recorded | true | `samplesales` | Fact Revenue, Units | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.UNITS] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

Keys: not recorded. The repository declares no key for this table, so nothing in the repository says which column or columns identify a row.

### Foreign keys and joins

- The foreign key SAMP_REVENUE_A_FKey from this table ("BILL_MTH_KEY") to "SAMP_TIME_MTH_D" ("MTH_KEY"); stated in full in the section How the tables relate.
- The foreign key SAMP_REVENUE_A_FKey#1 from this table ("PROD_KEY") to "SAMP_PRODUCTS_D" ("PROD_KEY"); stated in full in the section How the tables relate.

### Read by

The source "Aggregate Revenue" of the business table Fact Revenue (listed in the unit without a row identifier).

## Database table SAMP_REVENUE_A_MTH

SAMP_REVENUE_A_MTH is a database table in xe.SAMPLESALES, type none; it is not an alias of another table [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH]. The repository lists 4 columns for it, all 4 mapped by a field of this subject area, and no key.

Not recorded: no SQL and no separate object name is recorded for this table (see the same marker above).

This table has no special role.

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | BILL_MTH_KEY | DOUBLE | 22 | not recorded | true | `samplesales` | Fact Revenue, BILL_MTH_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH.BILL_MTH_KEY] |
| 2 | DISCNT_VALUE | DOUBLE | 22 | not recorded | true | `samplesales` | Fact Revenue, DISCNT_VALUE | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH.DISCNT_VALUE] |
| 3 | REVENUE | DOUBLE | 22 | not recorded | true | `samplesales` | Fact Revenue, Revenue | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH.REVENUE] |
| 4 | UNITS | DOUBLE | 22 | not recorded | true | `samplesales` | Fact Revenue, Units | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH.UNITS] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

Keys: not recorded. The repository declares no key for this table, so nothing in the repository says which column or columns identify a row.

### Foreign keys and joins

- The foreign key SAMP_REVENUE_A_MTH_Foreign Key from this table ("BILL_MTH_KEY") to "SAMP_TIME_MTH_D" ("MTH_KEY"); stated in full in the section How the tables relate.

### Read by

The source "Aggregate Revenue By Month" of the business table Fact Revenue (listed in the unit without a row identifier).

## Database table SAMP_REVENUE_A_YR

SAMP_REVENUE_A_YR is a database table in xe.SAMPLESALES, type none; it is not an alias of another table [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR]. Its object in the database, for the database type DefaultMulDB, is `SAMP_REVENUE_A_YR` [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.def.DefaultMulDB]. The repository lists 4 columns for it, all 4 mapped by a field of this subject area, and no key.

This table has no special role.

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | BILL_YEAR_KEY | DOUBLE | not recorded | not recorded | true | not recorded | Fact Revenue, BILL_YEAR_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.BILL_YEAR_KEY] |
| 2 | DISCNT_VALUE | DOUBLE | 22 | not recorded | true | `samplesales` | Fact Revenue, DISCNT_VALUE | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.DISCNT_VALUE] |
| 3 | REVENUE | DOUBLE | 22 | not recorded | true | `samplesales` | Fact Revenue, Revenue | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.REVENUE] |
| 4 | UNITS | DOUBLE | 22 | not recorded | true | `samplesales` | Fact Revenue, Units | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.UNITS] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

Keys: not recorded. The repository declares no key for this table, so nothing in the repository says which column or columns identify a row.

### Foreign keys and joins

- The foreign key SAMP_REVENUE_A_YR_Foreign Key from this table ("BILL_YEAR_KEY") to "SAMP_TIME_MTH_D" ("CAL_YEAR"); stated in full in the section How the tables relate. The foreign key points to a table whose name is SAMP_TIME_MTH_D (open question Q7).

### Read by

The source "Aggregate Revenue by Year" of the business table Fact Revenue (listed in the unit without a row identifier).

## Database table SAMP_REVENUE_F

SAMP_REVENUE_F is a database table in xe.SAMPLESALES, type none; it is not an alias of another table [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F]. Its object in the database, for the database type DefaultMulDB, is `SAMP_REVENUE_F` [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.def.DefaultMulDB]. The repository lists 12 columns for it, all 12 mapped by a field of this subject area, and no key.

This table has no special role.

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
| 10 | REVENUE | DOUBLE | 7 | 2 | true | `samplesales` | Fact Revenue, All Products Revenue; All Months Revenue; Revenue (GBP); Revenue (EUR); Revenue (INR); Revenue | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.REVENUE] |
| 11 | UNITS | DOUBLE | 15 | not recorded | true | `samplesales` | Fact Revenue, Units | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.UNITS] |
| 12 | EMPLOYEE_KEY | INT | not recorded | not recorded | not stated | not recorded | Fact Revenue, Sales Employee Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.EMPLOYEE_KEY] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

Keys: not recorded. The repository declares no key for this table, so nothing in the repository says which column or columns identify a row.

### Foreign keys and joins

- The foreign key SAMP_REVENUE_F_FKey from this table ("BILL_MTH_KEY") to "SAMP_TIME_MTH_D" ("MTH_KEY"); stated in full in the section How the tables relate.
- The foreign key SAMP_REVENUE_F_FKey#1 from this table ("OFFICE_KEY") to "SAMP_OFFICES_D" ("OFFICE_KEY"); stated in full in the section How the tables relate.
- The foreign key SAMP_REVENUE_F_FKey#2 from this table ("PROD_KEY") to "SAMP_PRODUCTS_D" ("PROD_KEY"); stated in full in the section How the tables relate.
- The foreign key SAMP_REVENUE_F_FKey#3 from this table ("BILL_DAY_DT") to "SAMP_TIME_DAY_D" ("CALENDAR_DATE"); stated in full in the section How the tables relate.
- The foreign key SAMP_REVENUE_F_FKey#4 from this table ("EMPLOYEE_KEY") to "EMP_PARENT_CHILD" ("MEMBER_KEY"); stated in full in the section How the tables relate.

### Read by

The source "SAMP_REVENUE_F" of the business table Fact Revenue (listed in the unit without a row identifier).

## Database table SAMP_TARGETS_F

SAMP_TARGETS_F is a database table in xe.SAMPLESALES, type none; it is not an alias of another table [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F]. Its object in the database, for the database type DefaultMulDB, is `SAMP_TARGETS_F` [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.def.DefaultMulDB]. The repository lists 5 columns for it, all 5 mapped by a field of this subject area, and no key.

This table has no special role.

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | BILL_MTH_KEY | DOUBLE | 15 | not recorded | true | `samplesales` | Fact Target, Bill Mth Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.BILL_MTH_KEY] |
| 2 | OFFICE_KEY | DOUBLE | 15 | not recorded | true | `samplesales` | Fact Target, Office Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.OFFICE_KEY] |
| 3 | PROD_KEY | DOUBLE | 15 | not recorded | true | `samplesales` | Fact Target, Prod Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.PROD_KEY] |
| 4 | REVENUE | DOUBLE | 8 | 2 | true | `samplesales` | Fact Target, Revenue | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.REVENUE] |
| 5 | UNITS | DOUBLE | 15 | not recorded | true | `samplesales` | Fact Target, Units | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.UNITS] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

Keys: not recorded. The repository declares no key for this table, so nothing in the repository says which column or columns identify a row.

### Foreign keys and joins

- The foreign key SAMP_TARGETS_F_FKey from this table ("BILL_MTH_KEY") to "SAMP_TIME_MTH_D" ("MTH_KEY"); stated in full in the section How the tables relate.
- The foreign key SAMP_TARGETS_F_FKey#1 from this table ("OFFICE_KEY") to "SAMP_OFFICES_D" ("OFFICE_KEY"); stated in full in the section How the tables relate.
- The foreign key SAMP_TARGETS_F_FKey#2 from this table ("PROD_KEY") to "SAMP_PRODUCTS_D" ("PROD_KEY"); stated in full in the section How the tables relate.

### Read by

The source "SAMP_TARGETS_F" of the business table Fact Target (listed in the unit without a row identifier).

## Database table SAMP_TIME_DAY_D

SAMP_TIME_DAY_D is a database table in xe.SAMPLESALES, type none; it is not an alias of another table [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D]. Its object in the database, for the database type DefaultMulDB, is `SAMP_TIME_DAY_D` [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.def.DefaultMulDB]. The repository lists 14 columns for it, 6 of them mapped by a field of this subject area, and 1 key.

This table has no special role.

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

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled. Here no column has nullable recorded as true.

### Keys

The repository does not say whether a physical key is the primary key.

| Key | Columns | Evidence |
|---|---|---|
| SAMP_TIME_DAY_D_Key | CALENDAR_DATE | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.key.SAMP_TIME_DAY_D_Key] |

The repository counts 1 foreign key of this subject area that points at the column CALENDAR_DATE.

### Foreign keys and joins

- The foreign key SAMP_REVENUE_F_FKey#3 from "SAMP_REVENUE_F" ("BILL_DAY_DT") to this table ("CALENDAR_DATE"); stated in full in the section How the tables relate.

### Read by

The source "LTS Time Day" of the business table Dim Time (listed in the unit without a row identifier).

## Database table SAMP_TIME_MTH_D

SAMP_TIME_MTH_D is a database table in xe.SAMPLESALES, type none; it is not an alias of another table [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D]. The repository lists 36 columns for it, 4 of them mapped by a field of this subject area, and 2 keys.

Not recorded: no SQL and no separate object name is recorded for this table (see the same marker above).

This table has no special role.

### Columns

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

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

The repository does not say whether a physical key is the primary key.

| Key | Columns | Evidence |
|---|---|---|
| SAMP_TIME_MTH_D_Key | MTH_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.key.SAMP_TIME_MTH_D_Key] |
| SAMP_TIME_MTH_D_Key#1 | CAL_YEAR | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.key.SAMP_TIME_MTH_D_Key#1] |

The repository counts 4 foreign keys of this subject area that point at the column MTH_KEY, and 1 that points at CAL_YEAR.

### Foreign keys and joins

- The foreign key SAMP_REVENUE_A_FKey from "SAMP_REVENUE_A" ("BILL_MTH_KEY") to this table ("MTH_KEY"); stated in full in the section How the tables relate.
- The foreign key SAMP_REVENUE_A_MTH_Foreign Key from "SAMP_REVENUE_A_MTH" ("BILL_MTH_KEY") to this table ("MTH_KEY"); stated in full in the section How the tables relate.
- The foreign key SAMP_REVENUE_A_YR_Foreign Key from "SAMP_REVENUE_A_YR" ("BILL_YEAR_KEY") to this table ("CAL_YEAR"); stated in full in the section How the tables relate (open question Q7).
- The foreign key SAMP_REVENUE_F_FKey from "SAMP_REVENUE_F" ("BILL_MTH_KEY") to this table ("MTH_KEY"); stated in full in the section How the tables relate.
- The foreign key SAMP_TARGETS_F_FKey from "SAMP_TARGETS_F" ("BILL_MTH_KEY") to this table ("MTH_KEY"); stated in full in the section How the tables relate.

### Read by

The source "LTS Time Month" of the business table Dim Time (listed in the unit without a row identifier).

## How the tables relate

### Business-model joins

Each row is one join between two business tables, listed once. The numbers in brackets are the multiplicities as the repository prints them.

| From | Rows (as printed) | To | Rows (as printed) | Join type | Evidence |
|---|---|---|---|---|---|
| Dim Time | 0..1 | Fact Target | 0..n | Inner | [kb:sampleapp::bmm::joins.Relationship_2004:11061353928600] |
| Dim Time | 0..1 | Fact Revenue | 0..n | Inner | [kb:sampleapp::bmm::joins.Relationship_2004:11091353928666] |
| Dim Sales Rep | 1..1 | Fact Revenue | 0..n | Inner | [kb:sampleapp::bmm::joins.Relationship_2004:17511354089145] |
| Fact Revenue | n..n | Dim Offices | 0..1 | Inner | [kb:sampleapp::bmm::joins.Relationship_2004:2111353851711] |
| Fact Revenue | n..n | Dim Products | 0..1 | Inner | [kb:sampleapp::bmm::joins.Relationship_2004:2141353851711] |
| Fact Target | n..n | Dim Offices | 0..1 | Inner | [kb:sampleapp::bmm::joins.Relationship_2004:2301353851711] |
| Fact Target | n..n | Dim Products | 0..1 | Inner | [kb:sampleapp::bmm::joins.Relationship_2004:2331353851711] |

### Database joins

The database joins of this subject area: three complex joins from FactCrossJoin, and fourteen foreign keys. The cardinality and the join condition are copied as printed; where the printout gives no cardinality for a foreign key, it is "not recorded". The columns are typed in the section of their database table.

| Kind | Name | From table (column) | To table (column) | Cardinality (as printed) | Evidence |
|---|---|---|---|---|---|
| Complex join | Complex Join | FactCrossJoin | SAMP_OFFICES_D | ONE TO ONE; join condition `1=1` | [kb:sampleapp::phys::joins.Complex Join] |
| Complex join | Complex Join#1 | FactCrossJoin | SAMP_PRODUCTS_D | ONE TO ONE; join condition `1=1` | [kb:sampleapp::phys::joins.Complex Join#1] |
| Complex join | Complex Join#2 | FactCrossJoin | EMPLOYEE | ONE TO ONE; join condition `1=1` | [kb:sampleapp::phys::joins.Complex Join#2] |
| Foreign key | EMP_PARENT_CHILD_FKey | EMP_PARENT_CHILD (ANCESTOR_KEY) | EMPLOYEE (EMP_ID) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD.EMP_PARENT_CHILD_FKey] |
| Foreign key | SAMP_PRODUCTS_D_TRANSLATION_FKey | SAMP_PRODUCTS_D_TRANSLATION (PROD_KEY) | SAMP_PRODUCTS_D (PROD_KEY) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.SAMP_PRODUCTS_D_TRANSLATION_FKey] |
| Foreign key | SAMP_REVENUE_A_FKey | SAMP_REVENUE_A (BILL_MTH_KEY) | SAMP_TIME_MTH_D (MTH_KEY) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.SAMP_REVENUE_A_FKey] |
| Foreign key | SAMP_REVENUE_A_FKey#1 | SAMP_REVENUE_A (PROD_KEY) | SAMP_PRODUCTS_D (PROD_KEY) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.SAMP_REVENUE_A_FKey#1] |
| Foreign key | SAMP_REVENUE_A_MTH_Foreign Key | SAMP_REVENUE_A_MTH (BILL_MTH_KEY) | SAMP_TIME_MTH_D (MTH_KEY) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH.SAMP_REVENUE_A_MTH_Foreign Key] |
| Foreign key | SAMP_REVENUE_A_YR_Foreign Key | SAMP_REVENUE_A_YR (BILL_YEAR_KEY) | SAMP_TIME_MTH_D (CAL_YEAR) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.SAMP_REVENUE_A_YR_Foreign Key] (open question Q7) |
| Foreign key | SAMP_REVENUE_F_FKey | SAMP_REVENUE_F (BILL_MTH_KEY) | SAMP_TIME_MTH_D (MTH_KEY) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.SAMP_REVENUE_F_FKey] |
| Foreign key | SAMP_REVENUE_F_FKey#1 | SAMP_REVENUE_F (OFFICE_KEY) | SAMP_OFFICES_D (OFFICE_KEY) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.SAMP_REVENUE_F_FKey#1] |
| Foreign key | SAMP_REVENUE_F_FKey#2 | SAMP_REVENUE_F (PROD_KEY) | SAMP_PRODUCTS_D (PROD_KEY) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.SAMP_REVENUE_F_FKey#2] |
| Foreign key | SAMP_REVENUE_F_FKey#3 | SAMP_REVENUE_F (BILL_DAY_DT) | SAMP_TIME_DAY_D (CALENDAR_DATE) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.SAMP_REVENUE_F_FKey#3] |
| Foreign key | SAMP_REVENUE_F_FKey#4 | SAMP_REVENUE_F (EMPLOYEE_KEY) | EMP_PARENT_CHILD (MEMBER_KEY) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.SAMP_REVENUE_F_FKey#4] |
| Foreign key | SAMP_TARGETS_F_FKey | SAMP_TARGETS_F (BILL_MTH_KEY) | SAMP_TIME_MTH_D (MTH_KEY) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.SAMP_TARGETS_F_FKey] |
| Foreign key | SAMP_TARGETS_F_FKey#1 | SAMP_TARGETS_F (OFFICE_KEY) | SAMP_OFFICES_D (OFFICE_KEY) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.SAMP_TARGETS_F_FKey#1] |
| Foreign key | SAMP_TARGETS_F_FKey#2 | SAMP_TARGETS_F (PROD_KEY) | SAMP_PRODUCTS_D (PROD_KEY) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.SAMP_TARGETS_F_FKey#2] |

A foreign key pairs its columns with the columns of the key it points at, in the order given.

## Drill paths

The four drill paths of the business model are offered to report authors, one per dimension. The Sales Rep Hierarchy is a parent-child drill path; the other three have levels.

### Office Hierarchy

Levels, from the top down: Dim Offices Total, Company, Organization, Department, Office Detail. The default root level is Dim Offices Total [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy]. It is not marked as a time dimension: not recorded.

| Level | Level above | Level(s) below | Key column | Keys (name; fields; primary and drill-down as recorded) | Member count as recorded | Shown to report authors as | Evidence |
|---|---|---|---|---|---|---|---|
| Dim Offices Total (grand total) | none recorded (a top level) | Company | none recorded | none recorded | 1 | Dim Offices Total | [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Dim Offices Total] |
| Company | Dim Offices Total | Organization | "Dim Offices"."Company" | Company; "Dim Offices"."Company"; primary key not recorded; drill-down true [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Company.key.Company]. Company Key; "Dim Offices"."Company Key"; primary key true; drill-down not recorded [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Company.key.Company Key] | 1 | Company, showing the column Company | [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Company] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy.Company.0] |
| Organization | Company | Department | "Dim Offices"."Organization" | Org Key; "Dim Offices"."Org Key"; primary key true; drill-down not recorded [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Organization.key.Org Key]. Organization; "Dim Offices"."Organization"; primary key not recorded; drill-down true [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Organization.key.Organization] | 1 | Organization, showing the column Organization | [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Organization] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy.Organization.0] |
| Department | Organization | Office Detail | "Dim Offices"."Department" | Department; "Dim Offices"."Department"; primary key not recorded; drill-down true [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Department.key.Department]. Dept Key; "Dim Offices"."Dept Key"; primary key true; drill-down not recorded [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Department.key.Dept Key] | 1 | Department, showing the column Department | [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Department] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy.Department.0] |
| Office Detail | Department | none recorded (a lowest level) | "Dim Offices"."Office Dsc" | Office Dsc; "Dim Offices"."Office Dsc"; primary key not recorded; drill-down true [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Office Detail.key.Office Dsc]. Office Key; "Dim Offices"."Office Key"; primary key true; drill-down not recorded [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Office Detail.key.Office Key] | 1 | Office Detail, showing the column Office Dsc | [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Office Detail] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy.Office Detail.0] |

Offered to report authors: yes, as the hierarchy Office Hierarchy in the presentation table Dim Offices, with 5 levels [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy].

### Products Hierararchy

The name of this drill path is printed as "Products Hierararchy" [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy]. Levels, from the top down: Dim Products Total, Brand, Line Of Business, Products Type, Product Detail. The default root level is Dim Products Total. It is not marked as a time dimension: not recorded.

| Level | Level above | Level(s) below | Key column | Keys | Member count as recorded | Shown to report authors as | Evidence |
|---|---|---|---|---|---|---|---|
| Dim Products Total (grand total) | none recorded (a top level) | Brand | none recorded | none recorded | 1 | Dim Products Total | [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Dim Products Total] [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy.Dim Products Total] |
| Brand | Dim Products Total | Line Of Business | "Dim Products"."Brand" | Brand; "Dim Products"."Brand"; primary key true; drill-down true [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Brand.key.Brand] | 1 | Brand, showing the column Brand | [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Brand] [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy.Brand.0] |
| Line Of Business | Brand | Products Type | "Dim Products"."Lob" | Lob; "Dim Products"."Lob"; primary key true; drill-down true [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Line Of Business.key.Lob] | 1 | Line Of Business, showing the column Lob | [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Line Of Business] [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy.Line Of Business.0] |
| Products Type | Line Of Business | Product Detail | "Dim Products"."Type" | Type; "Dim Products"."Type"; primary key true; drill-down true [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Products Type.key.Type] | 1 | Products Type, showing the column Type | [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Products Type] [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy.Products Type.0] |
| Product Detail | Products Type | none recorded (a lowest level) | "Dim Products"."Prod Dsc" | Dim Products Detail_Key; "Dim Products"."Prod Dsc"; primary key true; drill-down true [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Product Detail.key.Dim Products Detail_Key]. Dim Products Detail_Key1; "Dim Products"."Prod Key"; primary key not recorded; drill-down not recorded [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Product Detail.key.Dim Products Detail_Key1] | 1 | Product Detail, showing the column Prod Dsc | [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Product Detail] [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy.Product Detail.0] |

Offered to report authors: yes, as the hierarchy Products Hierararchy in the presentation table Dim Products, with 5 levels [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy].

### Sales Rep Hierarchy (parent-child)

This is a parent-child drill path: kind parent-child, the depth is not fixed, and it has 2 levels. The default root level is Total. It is not marked as a time dimension: not recorded [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy].

Its parent-child relationships are held in the physical table EMP_PARENT_CHILD, named by the table source "LTS Employee" of the business table Dim Sales Rep. The member, parent, distance and leaf columns of that table are in the section Database table EMP_PARENT_CHILD; the relationship is stated in the section Dim Sales Rep.

| Level | Level above | Level(s) below | Key column | Keys | Member count as recorded | Shown to report authors as | Evidence |
|---|---|---|---|---|---|---|---|
| Total (grand total) | none recorded (a top level) | Detail | none recorded | none recorded | 1 | no presentation level is recorded | [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy.Total] |
| Detail | Total | none recorded (a lowest level) | "Dim Sales Rep"."Employee ID" | EMP_ID; "Dim Sales Rep"."Employee ID"; primary key true; drill-down true [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy.Detail.key.EMP_ID] | 1 | no presentation level is recorded | [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy.Detail] |

Offered to report authors: the hierarchy Sales Rep Hierarchy is offered in the presentation table Dim Sales Rep, but with 0 levels; the column it shows is Employee Name [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Sales Rep Hierarchy] The presentation hierarchy is therefore not offered as levels; see the section Dim Sales Rep for its columns.

### Time Hierarchy

Levels, from the top down: Dim Time Total, Year, Half Year, Quarter, Month, Week, Dim Time Detail. The default root level is Dim Time Total. It is marked as a time dimension: true [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy].

| Level | Level above | Level(s) below | Key column | Keys | Member count as recorded | Shown to report authors as | Evidence |
|---|---|---|---|---|---|---|---|
| Dim Time Total (grand total) | none recorded (a top level) | Year | none recorded | none recorded | 1 | Dim Time Total | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Dim Time Total] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Dim Time Total] |
| Year | Dim Time Total | Half Year | "Dim Time"."Per Name Year" | Per Name Year; "Dim Time"."Per Name Year"; primary key true; chronological key true; drill-down true [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Year.key.Per Name Year] | 2 | Year, showing the column Per Name Year | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Year] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Year.0] |
| Half Year | Year | Quarter | "Dim Time"."Per Name Half" | Per Name Half; "Dim Time"."Per Name Half"; primary key true; chronological key true; drill-down true [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Half Year.key.Per Name Half] | 180 | Half Year, showing the column Per Name Half | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Half Year] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Half Year.0] |
| Quarter | Half Year | Month | "Dim Time"."Per Name Qtr" | Per Name Qtr; "Dim Time"."Per Name Qtr"; primary key true; chronological key true; drill-down true [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Quarter.key.Per Name Qtr] | 270 | Quarter, showing the column Per Name Qtr | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Quarter] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Quarter.0] |
| Month | Quarter | Week | "Dim Time"."Per Name Month" | Per Name Month; "Dim Time"."Per Name Month"; primary key true; chronological key true; drill-down true [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Month.key.Per Name Month] | 322 | Month, showing the column Per Name Month | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Month] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Month.0] |
| Week | Month | Dim Time Detail | "Dim Time"."Per Name Week" | Per Name Week; "Dim Time"."Per Name Week"; primary key true; chronological key true; drill-down true [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Week.key.Per Name Week] | 350 | Week, showing the column Per Name Week | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Week] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Week.0] |
| Dim Time Detail | Week | none recorded (a lowest level) | "Dim Time"."Calendar Date" | Dim Time Detail_Key; "Dim Time"."Calendar Date"; primary key true; chronological key true; drill-down true [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Dim Time Detail.key.Dim Time Detail_Key] | 365 | Dim Time Detail, showing the column Calendar Date | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Dim Time Detail] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Dim Time Detail.0] |

Offered to report authors: yes, as the hierarchy Time Hierarchy in the presentation table Dim Time, with 7 levels [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy].

## Values set per user or for the whole system

The repository defines one variable that this subject area uses.

### PREFERRED_CURRENCY

PREFERRED_CURRENCY is a session variable: a value per user, set at login [kb:sampleapp::var::PREFERRED_CURRENCY]. Its security mask is `2`, and its default value is `'gc1'` [kb:sampleapp::var::PREFERRED_CURRENCY]. It is set by the init block initBlockPrefCurrency, and it is used by the logical column "Preferred Currency" of Fact Revenue, which is a formula (see the section Fact Revenue).

The init block initBlockPrefCurrency: session true; enabled not recorded; refresh period not recorded. Its query, exactly, is `select 'VALUEOF(NQ_SESSION.PREFERED_CURRENCY)' from dual` [kb:sampleapp::var::init.initBlockPrefCurrency]. The query reads no table of user settings and names PREFERED_CURRENCY, with one R, which the repository does not define (open question Q8).

### Names used but not defined in the repository

The expressions, display-name formulas, filters and SQL texts of this subject area use the names below inside VALUEOF(...). A name the repository does not define can be a session variable the server sets itself, or one set outside the repository; the repository does not say which. Each name is stated as used by name, not defined in the repository. These names carry no row identifier.

| Name | Used in |
|---|---|
| CN_Sample_Sales_Dim_Time | presentation table "Dim Time" |
| CN_Sample_Sales_Dim_Time_Calendar_Date | presentation column "Dim Time"."Calendar Date" |
| CN_Sample_Sales_Dim_Time_Per_Name_Half | presentation column "Dim Time"."Per Name Half" |
| CN_Sample_Sales_Dim_Time_Per_Name_Month | presentation column "Dim Time"."Per Name Month" |
| CN_Sample_Sales_Dim_Time_Per_Name_Qtr | presentation column "Dim Time"."Per Name Qtr" |
| CN_Sample_Sales_Dim_Time_Per_Name_Week | presentation column "Dim Time"."Per Name Week" |
| CN_Sample_Sales_Dim_Time_Per_Name_Year | presentation column "Dim Time"."Per Name Year" |
| PREFERED_CURRENCY | init block "initBlockPrefCurrency" |
| WEBLANGUAGE | logical column "Dim Products"."Prod Dsc (Translated)" |

PREFERRED_CURRENCY is used in the logical column "Fact Revenue"."Preferred Currency", and the repository defines it (see above). What the variables hold at run time is not recorded: see the open questions Q5, Q8 and Q9.

## Security

### Row filters

The repository records no row filter for the table sources of this subject area.

### Permissions on objects

Each permission is on a presentation column of Fact Target, and is held by the roles of its privilege package.

| Permission | On | Privilege package | Held by | Evidence |
|---|---|---|---|---|
| write | presentation column "Fact Target"."Revenue" | `sampleapp::sec::pkg.PrivPack_4209:18101355661677` | BI Author Role | [kb:sampleapp::sec::obj.ObjPriv_1500:18131355661677.o0] |
| write | presentation column "Fact Target"."Units" | `sampleapp::sec::pkg.PrivPack_4209:18101355661677` | BI Author Role | [kb:sampleapp::sec::obj.ObjPriv_1500:18131355661677.o1] |
| read | presentation column "Fact Target"."Revenue" | `sampleapp::sec::pkg.PrivPack_4209:18141355661677` | no role is recorded in this subject area's database for that privilege package | [kb:sampleapp::sec::obj.ObjPriv_1500:18161355661677.o0] |
| read | presentation column "Fact Target"."Units" | `sampleapp::sec::pkg.PrivPack_4209:18141355661677` | no role is recorded in this subject area's database for that privilege package | [kb:sampleapp::sec::obj.ObjPriv_1500:18161355661677.o1] |
| read | presentation column "Fact Target"."Revenue" | `sampleapp::sec::pkg.PrivPack_4209:18181355661677` | no role is recorded in this subject area's database for that privilege package | [kb:sampleapp::sec::obj.ObjPriv_1500:18201355661677.o0] |
| write | presentation column "Fact Target"."Revenue" | `sampleapp::sec::pkg.PrivPack_4209:18181355661677` | no role is recorded in this subject area's database for that privilege package | [kb:sampleapp::sec::obj.ObjPriv_1500:18211355661677.o0] |

### Roles

One role holds a privilege package in this subject area; one role and one query privilege per line:

- role display name: BI Author Role; role name in the repository: 6D7874D30FD9EC2E7C15CF8DD0C61529AF3BDCAD955E5AD1372E6D902B14F0A9 3FA146A018E99435FCE83B3F7BDDBF5A30BAF7BEF918C3AFAA354A94E310F903; role guid: BIAuthor; query privilege: `QueryPriv_4204:18331355753308`; of privilege package: `PrivPack_4209:18101355661677`; kind: query_privilege [kb:sampleapp::sec::pkg.PrivPack_4209:18101355661677.q0]

## Reports built on this subject area

The estate has no Web Catalog half, so reports and dashboards were not examined. Calculations, filters and prompts defined inside reports are unknown. The counts of the overview are therefore 0 reports and 0 dashboards placing this subject area, and they say nothing about reports that may exist.

## What the export did not capture

Errors: none. The extraction recorded no error about an object of this subject area.

Totals of source content that no table holds (computed from the rows of the table of unparsed content; each row is one attribute, element or text of one kind of object, and its occurrences count over the whole estate, not only this subject area):

- all kinds together: 95 rows, 1769 occurrences;
- unread attributes: 78 rows, 1674 occurrences;
- unread elements: 15 rows, 91 occurrences;
- unread text: 2 rows, 4 occurrences.

Content not read, by kind and object type (counts over the whole estate; rows, occurrences in all, and what was not read, with how often each occurs):

| Kind | In | Rows | Occurrences | What was not read |
|---|---|---|---|---|
| unread attribute | Dimension | 7 | 179 | LogicalLevel@isFDUC (x22); LogicalLevel@levelConst (x22); RefLogicalColumn@logicalColumnRef (x34); RefLogicalLevel@logicalLevelRef (x1) |
| unread attribute | Group | 4 | 14 | Group@displayName (x5); Group@guid (x5); RefGroup@groupRef (x2) |
| unread attribute | InitBlock | 5 | 9 | DBMapItem@name (x2); InitBlock@connectionPoolRef (x2); InitBlock@isRowWiseInit (x1); RefVariable@variableRef (x2) |
| unread attribute | LogicalTable | 13 | 177 | LogicalColumn@isDerived (x2); MeasureDefn@isCommutative (x13); RefLogicalTableSource@logicalTableSourceRef (x17); RefObject@objectTypeId (x19) |
| unread attribute | LogicalTableSource | 12 | 894 | RefObject@objectTypeId (x206) |
| unread attribute | ObjectPrivilege | 3 | 22 | RefObject@objectTypeId (x8) |
| unread attribute | PhysicalTable | 10 | 89 | PhysicalColumn@lastUpdated (x2); PhysicalColumn@rowCount (x2); PhysicalTable@cacheExpiry (x1); PhysicalTable@iconIndex (x4); PhysicalTable@isCacheable (x4); PhysicalTable@lastUpdated (x4); PhysicalTable@rowCount (x4) |
| unread attribute | PresentationCatalog | 4 | 26 | PresentationCatalog@hasDispDescription (x3); PresentationCatalog@hasDispName (x3); RefPresentationTable@presentationTableRef (x10) |
| unread attribute | PresentationHierarchy | 6 | 87 | PresentationHierarchy@hasDispDescription (x5); PresentationHierarchy@hasDispName (x5); PresentationLevel@containerRef (x20); PresentationLevel@hasDispDescription (x20); PresentationLevel@hasDispName (x20) |
| unread attribute | PresentationTable | 6 | 148 | PresentationColumn@hasDispDescription (x59); PresentationColumn@hasDispName (x59); PresentationTable@hasDispDescription (x10); PresentationTable@hasDispName (x10); RefPresentationHierarchy@presentationHierarchyRef (x5) |
| unread attribute | PrivilegePackage | 2 | 4 | PrivilegePackage@userRef (x3); QueryPrivilegeMapping@databaseRef (x1) |
| unread element | Dimension | 4 | 54 | RefLogicalColumn (x34); RefLogicalColumns (x18); RefLogicalLevel (x1); RefPreferredDrillDown (x1) |
| unread element | Group | 3 | 6 | Description (x2); RefChildGroups (x2); RefGroup (x2) |
| unread element | InitBlock | 4 | 8 | DBMapItem (x2); RefVariable (x2); RefVariables (x2); Value (x2) |
| unread element | PresentationCatalog | 2 | 13 | RefPresentationTable (x10); RefTables (x3) |
| unread element | PresentationTable | 2 | 10 | RefHierarchies (x5); RefPresentationHierarchy (x5) |
| unread text | Group | 1 | 2 | Description#text (x2) |
| unread text | InitBlock | 1 | 2 | Value#text (x2) |

Identifiers that were not read, while the content of their elements is read. They are counted in the totals above, and no meaning is missing from the content the Knowledge Base holds:

- attribute @mdsid, identifier of: AggrRule (x13), ComplexJoin (x4), Expr (x116), FragmentContent (x17), GroupBy (x17), LogicalColumnExpr (x95), LogicalComplexJoin (x9), LogicalKey (x32), MeasureDefn (x13), ObjectPrivilege (x6), PhysicalForeignKey (x18), PhysicalKey (x14), WhereClause (x17);
- attribute @name, identifier of: Expr (x116), FragmentContent (x17), GroupBy (x17), LogicalColumnExpr (x95), MeasureDefn (x13), WhereClause (x17);
- attribute @refId, identifier of: RefColumn (x36), RefGroup (x2), RefLogicalColumn (x70), RefLogicalLevel (x18), RefLogicalTableSource (x17), RefObject (x234), RefPresentationColumn (x17), RefPresentationHierarchy (x5), RefPresentationTable (x10), RefVariable (x2).

What was left out of this subject area's database (the manifest; whole object types that have no reader, counted in objects):

- errors of the estate that are not about an object of this subject area: 0;
- rows of unparsed content about whole object types or files with no reader, or about kinds of object this subject area does not hold: 15 (15 unmodelled_type);
- rows that are here only so that a reference from another row resolves: 0.

| Kind | Object type | Rows | Occurrences |
|---|---|---|---|
| unmodelled type | LogicalSourceFolder | 11 | 11 |
| unmodelled type | QueryPrivilege | 1 | 1 |
| unmodelled type | User | 3 | 3 |

## Observations across sections

- The source "SAMP_REVENUE_F" of Fact Revenue names the level "Sales Rep Hierarchy" Detail in its level of detail [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F]; the source "SAMP_TARGETS_F" of Fact Target names no level of that drill path [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F].
- The drill path Sales Rep Hierarchy has the levels Total and Detail [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy.Detail]; the presentation hierarchy Sales Rep Hierarchy in the presentation table Dim Sales Rep records 0 levels [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Sales Rep Hierarchy].
- The formula of "Preferred Currency" reads PREFERRED_CURRENCY [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Preferred Currency]; the init block initBlockPrefCurrency sets it by a query that names PREFERED_CURRENCY [kb:sampleapp::var::init.initBlockPrefCurrency]; the name PREFERED_CURRENCY is used by name and not defined in the repository (section Values set per user or for the whole system; no row identifier).
- The foreign key SAMP_REVENUE_A_YR_Foreign Key points at the column CAL_YEAR of SAMP_TIME_MTH_D [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.SAMP_REVENUE_A_YR_Foreign Key]; the export records CAL_YEAR as a key of that table, SAMP_TIME_MTH_D_Key#1 [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.key.SAMP_TIME_MTH_D_Key#1].
- The business table Dim Products (Translated) reads its translated names with WEBLANGUAGE [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Dsc (Translated)]; WEBLANGUAGE is used by name and not defined in the repository (section Values set per user or for the whole system; no row identifier).

## Open questions

These are the points the export could not settle. Each says how to find the answer and ends with an empty answer line. Write the answer on that line, or tell the agent; the document will then be updated.
### Q1. What do "Revenue (EUR)", "Revenue (GBP)" and "Revenue (INR)" hold, and why are they multiplied in one source only?
Raised in: table-01-fact-revenue
Why it matters: In the source "SAMP_REVENUE_F" the three measures are the database column REVENUE multiplied by 0.76, 0.62 and 54.68. In the source "Aggregate Revenue" they are the column REVENUE with no multiplication. As recorded, the same measure gives different numbers depending on the source OBIEE picks. Where the three fixed numbers come from is not recorded.
Assumed meanwhile: nothing. Both mappings are described exactly as recorded, and no currency meaning is stated.
How to get the answer: In the OBIEE Administration Tool, open the business table "Fact Revenue", then open its sources "SAMP_REVENUE_F" and "Aggregate Revenue", and note the expression mapped to each of the three measures. Then run select sum(REVENUE) from SAMP_REVENUE_F and select sum(REVENUE) from SAMP_REVENUE_A against the schema SAMPLESALES, and bring back both totals. For the numbers 0.76, 0.62 and 54.68, bring back the rate table or document they were taken from, if there is one, and the date they applied.
Answer:

### Q2. Which source does OBIEE use for Revenue when several sources are active and only one records a priority group?
Raised in: table-01-fact-revenue
Why it matters: Five sources of Fact Revenue are active. The export records a priority group of 1 for "Aggregate Revenue" and none for the other four, and the printout says an empty group does not mean the lowest. As recorded, the export does not settle which source a query uses.
Assumed meanwhile: nothing. No source is said to be chosen first.
How to get the answer: In the OBIEE Administration Tool, open the business table "Fact Revenue" and look at the priority group of each of its five sources. Then run a query in OBIEE that shows Revenue by Year, and bring back the physical SQL OBIEE sends to the database, from its query log if one is kept, and the name of the source it was built from.
Answer:

### Q4. What do the measures Revenue and Units of Fact Target hold, and what happens to a value a user types into them?
Raised in: table-02-fact-target
Why it matters: Both measures of Fact Target are writeable, so a user can type values into them. The export says that, but does not say what the target values are, where a typed value goes, or whether it changes the database table SAMP_TARGETS_F.
Assumed meanwhile: nothing. The measures and their sum rule are described exactly as recorded, and no meaning of a typed value is stated.
How to get the answer: In the OBIEE Administration Tool, open the business table "Fact Target" and check the write-back setting of each of its measures Revenue and Units. Then find out whether any table, process or report receives the values typed in OBIEE: bring back its name, and a typed value with the row it changed in the database, if such a row exists.
Answer:

### Q5. Which language does the session value WEBLANGUAGE hold for a user, and how is it set?
Raised in: table-04-dim-products
Why it matters: The field "Prod Dsc (Translated)" is a lookup of the translated product names that reads the session value WEBLANGUAGE. The export records the formula and the translated table, but not what WEBLANGUAGE holds for a user, so it is not recorded which translated name a report author sees.
Assumed meanwhile: nothing. The formula is quoted exactly, and no language is stated.
How to get the answer: In the OBIEE Administration Tool, find the session variable WEBLANGUAGE and its initialisation block, and copy the query it runs. Then log in to OBIEE as a report author, run select VALUEOF(NQ_SESSION.WEBLANGUAGE) from "Sample Sales", and bring back the value, and the language choices offered to users, if any.
Answer:

### Q6. What does the distance in the parent-child table EMP_PARENT_CHILD count, and what does the field Distance of Dim Sales Rep show?
Raised in: table-06-dim-sales-rep
Why it matters: The field Distance is mapped from the column DISTANCE of EMP_PARENT_CHILD, which the export records as the relationship table of the parent-child hierarchy "Sales Rep Hierarchy". The export does not say what the number in DISTANCE counts, so a reader cannot tell what a value of Distance means for a sales rep.
Assumed meanwhile: nothing. The mapping is quoted exactly, and no meaning of the distance is stated.
How to get the answer: In the OBIEE Administration Tool, open the drill path "Sales Rep Hierarchy" and check how its parent-child relationship is set up. Then run select distinct DISTANCE from EMP_PARENT_CHILD against the schema SAMPLESALES, and bring back the values with one example pair of employees for each value from the table itself.
Answer:

### Q7. Why does the foreign key of SAMP_REVENUE_A_YR point at SAMP_TIME_MTH_D, and what is the year key compared with?
Raised in: dbtable-09-samp-revenue-a-yr
Why it matters: The export records the foreign key SAMP_REVENUE_A_YR_Foreign Key from BILL_YEAR_KEY of SAMP_REVENUE_A_YR to CAL_YEAR of SAMP_TIME_MTH_D. The table named by the key is SAMP_TIME_MTH_D (see the section Database table SAMP_TIME_MTH_D). As recorded, the key of the table SAMP_REVENUE_A_YR is linked to that table, and the export does not say whether this is intended.
Assumed meanwhile: nothing. The key is quoted as recorded, and no intention is stated.
How to get the answer: In the OBIEE Administration Tool, open the physical foreign key SAMP_REVENUE_A_YR_Foreign Key, and note the tables and columns it names. Then check in the database, against the schema SAMPLESALES, which table holds the column CAL_YEAR and whether it is SAMP_TIME_MTH_D, and bring back the result and the name of the table the designers intended, if it is written down.
Answer:

### Q8. What value does PREFERRED_CURRENCY hold for a user at run time, and how is it changed?
Raised in: variables
Why it matters: The field "Preferred Currency" of Fact Revenue is a formula that reads PREFERRED_CURRENCY. Its default is 'gc1'. The init block initBlockPrefCurrency sets it by a query that reads no table of user settings and names PREFERED_CURRENCY, with one R, which the repository does not define. As recorded, it cannot be said whether any user ever gets another value than the default.
Assumed meanwhile: nothing. The default and the query are quoted exactly in the section, and no run-time value is stated.
How to get the answer: In the OBIEE Administration Tool, open the session variable PREFERRED_CURRENCY and its init block initBlockPrefCurrency, and check the query it runs against the spelling of the variable name. Then log in to OBIEE as a report author, run select VALUEOF(NQ_SESSION.PREFERRED_CURRENCY) from "Sample Sales", and bring back the value, and the currency choices offered to the user, if any.
Answer:

### Q9. Where do the display-name variables of Dim Time hold their values?
Raised in: variables
Why it matters: The display names of the table Dim Time and of six of its fields are formulas that use seven names beginning CN_Sample_Sales_Dim_Time inside VALUEOF(...). The repository does not define these names, and the export does not say whether the server sets them, or where they are set. As recorded, the names report authors see cannot be traced to a value.
Assumed meanwhile: nothing. The names are quoted as used, and no value is stated.
How to get the answer: In the OBIEE Administration Tool, search the repository for each name CN_Sample_Sales_Dim_Time, and note whether any variable or init block defines it. Then log in to OBIEE as a report author, run select VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time_Per_Name_Year) from "Sample Sales", and bring back the value it returns and the place where it is set, if you can find one.
Answer:

## Answered questions

Questions that have been answered. Statements that rest on an answer carry the question's number in their marker.

## Not described

Rows of the Knowledge Base that this document deliberately leaves out, each with the reason.

Nothing was left out: every required row is described above.

## Questions the export answered

Questions raised while one section was written and settled by a later section. Their numbers are not used again.
### Q3. What does the query-defined table FactCrossJoin hold, and what does the measure Preserve take from it?
Raised in: table-01-fact-revenue
Settled by: the query recorded for FactCrossJoin is `select 1 Preserve from dual` [kb:sampleapp::phys::xe.SAMPLESALES.FactCrossJoin.def.DefaultMulDB]. See the section Database table FactCrossJoin.
