Status: draft, not reviewed

# Sample Sales — the semantic model as it exists today

**What this is.** A plain-language description of the Sample Sales subject area in OBIEE: what report authors see, how the tables relate, where the data comes from and what the database tables hold. It describes the existing system only.

**Not examined.** Reports and dashboards were not examined, because the estate has no Web Catalog half (the manifest; no row identifier). Saved calculations, filters and prompts inside them are therefore unknown.

**Open.** 6 findings, each closed by the reader's `Closing:` line, and 32 open questions, each with an empty answer line.

## The model in one page

The subject area is built on the business model SAMPLESALES and shows six presentation tables to report authors [kb:sampleapp::pres::Sample Sales]. Seven business tables are described (section What report authors see; no row identifier). The business model has seven joins [kb:sampleapp::bmm::joins.Relationship_2004:11061353928600], and the database has 17 joins [kb:sampleapp::phys::joins.Complex Join].

| Database table | Columns | Key | Read by |
|---|---|---|---|
| EMPLOYEE | 4 | EMP_ID; primary key not stated [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE] | Dim Sales Rep, source "LTS Employee" |
| EMP_PARENT_CHILD | 4 | EMP_PARENT_CHILD_Key on MEMBER_KEY; primary key not stated [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD] | Dim Sales Rep, source "LTS Employee" |
| FactCrossJoin | 1 | none recorded [kb:sampleapp::phys::xe.SAMPLESALES.FactCrossJoin] | Fact Revenue, source "FactCrossJoin" |
| SAMP_OFFICES_D | 10 | SAMP_OFFICES_D_Key on OFFICE_KEY; primary key not stated [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D] | Dim Offices, source SAMP_OFFICES_D |
| SAMP_PRODUCTS_D | 11 | SAMP_PRODUCTS_D_Key on PROD_KEY; primary key not stated [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D] | Dim Products, source SAMP_PRODUCTS_D |
| SAMP_PRODUCTS_D_TRANSLATION | 3 | PK_PROD_TRANS1 on LANG_ID and PROD_KEY; primary key not stated [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION] | Dim Products (Translated) |
| SAMP_REVENUE_A | 5 | none recorded [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A] | Fact Revenue, source "Aggregate Revenue" |
| SAMP_REVENUE_A_MTH | 4 | none recorded [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH] | Fact Revenue, source "Aggregate Revenue By Month" |
| SAMP_REVENUE_A_YR | 4 | none recorded [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR] | Fact Revenue, source "Aggregate Revenue by Year" |
| SAMP_REVENUE_F | 12 | none recorded [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F] | Fact Revenue, source SAMP_REVENUE_F |
| SAMP_TARGETS_F | 5 | none recorded [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F] | Fact Target, source SAMP_TARGETS_F |
| SAMP_TIME_DAY_D | 14 | SAMP_TIME_DAY_D_Key on CALENDAR_DATE; primary key not stated [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D] | Dim Time, source "LTS Time Day" |
| SAMP_TIME_MTH_D | 36 | SAMP_TIME_MTH_D_Key on MTH_KEY and SAMP_TIME_MTH_D_Key#1 on CAL_YEAR; primary key not stated [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D] | Dim Time, source "LTS Time Month" |

Three things to know before relying on a number:

- Revenue (EUR), Revenue (GBP) and Revenue (INR) are multiplied in one source and not in the other (finding F1).
- Most database keys are recorded without saying whether they are the primary key, and six database tables have no key recorded.
- Reports and dashboards were not examined.

Findings: 6 open. Questions: 32 open.

## What report authors see

The subject area is Sample Sales. It is built on the business model SAMPLESALES. Its other names (aliases): `SAMPLESALES` [kb:sampleapp::pres::Sample Sales]. The measure OBIEE uses when a query names no measure is `"Fact Target"."Revenue"` [kb:sampleapp::pres::Sample Sales].

The subject area has six presentation tables, each with the business tables behind its columns:

| Table | Fields | Business table behind it | Evidence |
|---|---|---|---|
| Dim Offices | 9 | Dim Offices | [kb:sampleapp::pres::Sample Sales.Dim Offices] |
| Dim Products | 9 | Dim Products | [kb:sampleapp::pres::Sample Sales.Dim Products] |
| Dim Sales Rep | 5 | Dim Sales Rep | [kb:sampleapp::pres::Sample Sales.Dim Sales Rep] |
| Dim Time | 6 | Dim Time; name shown to users (display name): `VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time)` | [kb:sampleapp::pres::Sample Sales.Dim Time] |
| Fact Revenue | 15 | Fact Revenue | [kb:sampleapp::pres::Sample Sales.Fact Revenue] |
| Fact Target | 5 | Fact Target | [kb:sampleapp::pres::Sample Sales.Fact Target] |

The name shown to users for the presentation table Dim Time is a formula, not a fixed name (open question Q2).

### Counts

These counts have no row identifier, so they carry no marker.

- presentation tables: 6
- presentation columns: 49; of which measures: 8
- logical tables described: 7
- logical columns: 63; of which measures (those not shown to report authors are described with their logical table): 11
- logical table sources: 12
- physical tables: 13
- their columns (every column of each table, mapped or not): 113
- their keys: 8
- business-model joins: 7
- physical joins: 17
- dimensions (drill paths): 4
- hierarchies offered to report authors: 4
- variables: 1
- security rows: 7
- reports built on the subject area: 0
- dashboards placing them: 0
- saved filters they use: 0
- errors about objects of the subject area: 0
- kinds of source content not read: 95

The estate-wide items below are not in this subject area's database. No unit describes them and this document does not cover them. They are counts from the manifest, with no row identifier:

- object permissions whose target was not recorded: 2
- role privileges of packages that no permission here goes through: 0
- init blocks that set no variable used here: 1
- variables that no expression here names: 1

### What was examined

The estate is sampleapp. The halves of the estate extracted: rpd. The estate has no Web Catalog half, so reports and dashboards were not examined. The Knowledge Base was extracted at 2026-12-11T00:00:00Z, with extractor version 0.1.0. This block has no row identifier.

Beside the counts of 0 for reports built on the subject area and for dashboards placing them, the statement above applies: reports and dashboards were not examined (open question Q1).

## Fact Revenue

Fact Revenue is a business table of the business model SAMPLESALES. The repository lists 22 columns for it, of which 9 are measures, and 7 are not shown to report authors in this subject area. The repository declares 5 table sources for it, described under "Where the data comes from" below [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue].

### Keys

Keys: not recorded. The repository declares no key for this logical table [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue].

### Measures

| Measure | How it is summarised | Can be typed into | In sources | Evidence |
|---|---|---|---|---|
| All Months Revenue | ` SUM("SAMPLESALES"."Fact Revenue"."All Months Revenue")`; is the default rule: yes | no | 2 of 5: "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.All Months Revenue] [kb:sampleapp::pres::Sample Sales.Fact Revenue.All Months Revenue] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.All Months Revenue#aggr0] |
| All Products Revenue | ` SUM("SAMPLESALES"."Fact Revenue"."All Products Revenue")`; is the default rule: yes | no | 2 of 5: "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.All Products Revenue] [kb:sampleapp::pres::Sample Sales.Fact Revenue.All Products Revenue] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.All Products Revenue#aggr0] |
| Discnt Value | ` SUM("SAMPLESALES"."Fact Revenue"."Discnt Value")`; is the default rule: yes | no | 2 of 5: "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Discnt Value] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Discnt Value] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Discnt Value#aggr0] |
| Preserve | ` MAX("SAMPLESALES"."Fact Revenue"."Preserve")`; is the default rule: yes | no | 1 of 5: "FactCrossJoin" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Preserve] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Preserve] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Preserve#aggr0] |
| Revenue | ` SUM("SAMPLESALES"."Fact Revenue"."Revenue")`; is the default rule: yes | no | 4 of 5: "Aggregate Revenue By Month", "Aggregate Revenue by Year", "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Revenue] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue#aggr0] |
| Units | ` SUM("SAMPLESALES"."Fact Revenue"."Units")`; is the default rule: yes | no | 4 of 5: "Aggregate Revenue By Month", "Aggregate Revenue by Year", "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Units] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Units] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Units#aggr0] |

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
| Preferred Currency | 0 of 5 table sources; it is a formula, given below the table | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Preferred Currency] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Preferred Currency] |
| Prod Key | 2 of 5: "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Prod Key] [kb:sampleapp::pres::Sample Sales.Fact Revenue.Prod Key] |

The field Preferred Currency has a formula (calculated from other logical objects) [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Preferred Currency]:

```
 INDEXCOL( CASE  VALUEOF(NQ_SESSION."PREFERRED_CURRENCY") WHEN 'gc1' THEN 0 WHEN 'gc2' THEN 1 WHEN 'gc3' THEN 2 END , "SAMPLESALES"."Fact Revenue"."Revenue", "SAMPLESALES"."Fact Revenue"."Revenue (EUR)", "SAMPLESALES"."Fact Revenue"."Revenue (GBP)")
```

### Measures and fields report authors do not see

Measures:

| Measure | How it is summarised | Can be typed into | In sources | Evidence |
|---|---|---|---|---|
| Revenue (EUR) | ` SUM("SAMPLESALES"."Fact Revenue"."Revenue (EUR)")`; is the default rule: yes | no | 2 of 5: "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (EUR)] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (EUR)#aggr0] |
| Revenue (GBP) | ` SUM("SAMPLESALES"."Fact Revenue"."Revenue (GBP)")`; is the default rule: yes | no | 2 of 5: "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (GBP)] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (GBP)#aggr0] |
| Revenue (INR) | ` SUM("SAMPLESALES"."Fact Revenue"."Revenue (INR)")`; is the default rule: yes | no | 2 of 5: "Aggregate Revenue", "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (INR)] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue (INR)#aggr0] |

Fields:

| Field | In sources | Evidence |
|---|---|---|
| BILL_MTH_KEY | 1 of 5: "Aggregate Revenue By Month" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.BILL_MTH_KEY] |
| BILL_YEAR_KEY | 1 of 5: "Aggregate Revenue by Year" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.BILL_YEAR_KEY] |
| DISCNT_VALUE | 2 of 5: "Aggregate Revenue By Month", "Aggregate Revenue by Year" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.DISCNT_VALUE] |
| Sales Employee Key | 1 of 5: "SAMP_REVENUE_F" | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Sales Employee Key] |

### Where the data comes from

The five table sources are described in turn.

#### Source "Aggregate Revenue"

- Active: true. Priority group: 1. Level of detail (grain; the source's group by): ` GROUPBYLEVEL("SAMPLESALES"."Time Hierarchy"."Month", "SAMPLESALES"."Products Hierararchy"."Product Detail")` [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue]
- No content filter is recorded for this source.

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| SAMP_REVENUE_A | xe.SAMPLESALES | none | see the section Database table SAMP_REVENUE_A [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#table0] |

This source reads one table, so it makes no join [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue].

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Bill Mth Key | SAMP_REVENUE_A.BILL_MTH_KEY | type DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map0] |
| Discnt Value | SAMP_REVENUE_A.DISCNT_VALUE | type DOUBLE, precision 7, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map1] |
| Prod Key | SAMP_REVENUE_A.PROD_KEY | type DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map2] |
| Revenue | SAMP_REVENUE_A.REVENUE | type DOUBLE, precision 8, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map3] |
| Units | SAMP_REVENUE_A.UNITS | type DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map4] |
| All Products Revenue | SAMP_REVENUE_A.REVENUE | type DOUBLE, precision 8, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map5] |
| All Months Revenue | SAMP_REVENUE_A.REVENUE | type DOUBLE, precision 8, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map6] |
| Revenue (GBP) | SAMP_REVENUE_A.REVENUE | type DOUBLE, precision 8, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map7] |
| Revenue (EUR) | SAMP_REVENUE_A.REVENUE | type DOUBLE, precision 8, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map8] |
| Revenue (INR) | SAMP_REVENUE_A.REVENUE | type DOUBLE, precision 8, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map9] |

#### Source "Aggregate Revenue By Month"

- Active: true. Priority group: not recorded (empty; it does not mean lowest). Level of detail (grain; the source's group by): ` GROUPBYLEVEL("SAMPLESALES"."Time Hierarchy"."Month")` [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue By Month]
- No content filter is recorded for this source.

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| SAMP_REVENUE_A_MTH | xe.SAMPLESALES | none | see the section Database table SAMP_REVENUE_A_MTH [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue By Month#table0] |

This source reads one table, so it makes no join [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue By Month].

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Revenue | SAMP_REVENUE_A_MTH.REVENUE | type DOUBLE, precision 22, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue By Month#map0] |
| Units | SAMP_REVENUE_A_MTH.UNITS | type DOUBLE, precision 22, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue By Month#map1] |
| BILL_MTH_KEY | SAMP_REVENUE_A_MTH.BILL_MTH_KEY | type DOUBLE, precision 22, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue By Month#map2] |
| DISCNT_VALUE | SAMP_REVENUE_A_MTH.DISCNT_VALUE | type DOUBLE, precision 22, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue By Month#map3] |

#### Source "Aggregate Revenue by Year"

- Active: true. Priority group: not recorded (empty; it does not mean lowest). Level of detail (grain; the source's group by): ` GROUPBYLEVEL("SAMPLESALES"."Time Hierarchy"."Year")` [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue by Year]
- No content filter is recorded for this source.

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| SAMP_REVENUE_A_YR | xe.SAMPLESALES | none | see the section Database table SAMP_REVENUE_A_YR [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue by Year#table0] |

This source reads one table, so it makes no join [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue by Year].

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Revenue | SAMP_REVENUE_A_YR.REVENUE | type DOUBLE, precision 22, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue by Year#map0] |
| Units | SAMP_REVENUE_A_YR.UNITS | type DOUBLE, precision 22, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue by Year#map1] |
| DISCNT_VALUE | SAMP_REVENUE_A_YR.DISCNT_VALUE | type DOUBLE, precision 22, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue by Year#map2] |
| BILL_YEAR_KEY | SAMP_REVENUE_A_YR.BILL_YEAR_KEY | type DOUBLE, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue by Year#map3] |

#### Source "FactCrossJoin"

- Active: true. Priority group: not recorded (empty; it does not mean lowest). Level of detail: not recorded: the repository gives this source no level of detail [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.FactCrossJoin]
- No content filter is recorded for this source.

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| FactCrossJoin | xe.SAMPLESALES | select (not a database table: it is a query kept in the repository) | see the section Database table FactCrossJoin [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.FactCrossJoin#table0] |

This source reads one table, so it makes no join [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.FactCrossJoin].

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Preserve | FactCrossJoin.Preserve | type DOUBLE, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.FactCrossJoin#map0] |

#### Source "SAMP_REVENUE_F"

- Active: true. Priority group: not recorded (empty; it does not mean lowest). Level of detail (grain; the source's group by): ` GROUPBYLEVEL("SAMPLESALES"."Sales Rep Hierarchy"."Detail", "SAMPLESALES"."Time Hierarchy"."Dim Time Detail", "SAMPLESALES"."Office Hierarchy"."Office Detail", "SAMPLESALES"."Products Hierararchy"."Product Detail")` [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F]
- No content filter is recorded for this source.

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| SAMP_REVENUE_F | xe.SAMPLESALES | none | see the section Database table SAMP_REVENUE_F [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#table0] |

This source reads one table, so it makes no join [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F].

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Bill Day Dt | SAMP_REVENUE_F.BILL_DAY_DT | type DATE, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map0] |
| Bill Mth Key | SAMP_REVENUE_F.BILL_MTH_KEY | type DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map1] |
| Discnt Value | SAMP_REVENUE_F.DISCNT_VALUE | type DOUBLE, precision 6, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map2] |
| Office Key | SAMP_REVENUE_F.OFFICE_KEY | type DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map3] |
| Order Day Dt | SAMP_REVENUE_F.ORDER_DAY_DT | type DATETIME, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map4] |
| Order Number | SAMP_REVENUE_F.ORDER_NUMBER | type DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map5] |
| Order Status | SAMP_REVENUE_F.ORDER_STATUS | type VARCHAR, precision 11, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map6] |
| Order Type | SAMP_REVENUE_F.ORDER_TYPE | type VARCHAR, precision 8, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map7] |
| Prod Key | SAMP_REVENUE_F.PROD_KEY | type DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map8] |
| Revenue | SAMP_REVENUE_F.REVENUE | type DOUBLE, precision 7, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map9] |
| Units | SAMP_REVENUE_F.UNITS | type DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map10] |
| All Products Revenue | SAMP_REVENUE_F.REVENUE | type DOUBLE, precision 7, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map11] |
| All Months Revenue | SAMP_REVENUE_F.REVENUE | type DOUBLE, precision 7, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map12] |
| Sales Employee Key | SAMP_REVENUE_F.EMPLOYEE_KEY | type INT, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map13] |
| Revenue (GBP) | `"xe".""."SAMPLESALES"."SAMP_REVENUE_F"."REVENUE" * 0.62` | type DOUBLE, precision 7, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map14] |
| Revenue (EUR) | `"xe".""."SAMPLESALES"."SAMP_REVENUE_F"."REVENUE" * 0.76` | type DOUBLE, precision 7, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map15] |
| Revenue (INR) | `"xe".""."SAMPLESALES"."SAMP_REVENUE_F"."REVENUE" * 54.68` | type DOUBLE, precision 7, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map16] |

### Points to note

- Revenue (EUR), Revenue (GBP) and Revenue (INR) are each mapped in two sources, and the two mappings differ: in "SAMP_REVENUE_F" each is the database column REVENUE multiplied by a number, and in "Aggregate Revenue" each is the database column REVENUE with no multiplication [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map15] [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map8]. Where the numbers 0.76, 0.62 and 54.68 come from is not recorded (open question Q3).
- The field Preferred Currency is a formula and is mapped in none of the five table sources [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Preferred Currency]. It names the variable PREFERRED_CURRENCY through VALUEOF(NQ_SESSION.PREFERRED_CURRENCY), and the value a user holds at run time is not recorded (open question Q4).
- The measure Preserve is mapped only from the source "FactCrossJoin", which is a query kept in the repository [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.FactCrossJoin#table0]. No query text for it is recorded in this unit, and the meaning of Preserve is not recorded (open question Q5).
- Only the source "Aggregate Revenue" has a priority group recorded (1) [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue]. The other four sources have it not recorded [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F]. Which source is used when more than one can answer a query is not recorded here (open question Q6).

## Fact Target

The business table "Fact Target" is in the business model SAMPLESALES [kb:sampleapp::bmm::SAMPLESALES.Fact Target]. The printout counts 5 columns (counted), of which measures: 2, and not shown to report authors in this subject area: 0 [kb:sampleapp::bmm::SAMPLESALES.Fact Target]. The repository declares 1 table source for it [kb:sampleapp::bmm::SAMPLESALES.Fact Target].

### Keys

Keys: not recorded. The repository declares no key for this business table. [kb:sampleapp::bmm::SAMPLESALES.Fact Target]

### Measures

Report authors see both measures in the table Fact Target: Revenue [kb:sampleapp::pres::Sample Sales.Fact Target.Revenue] and Units [kb:sampleapp::pres::Sample Sales.Fact Target.Units].

| Measure | How it is summarised | Can be typed into | In sources | Evidence |
|---|---|---|---|---|
| Revenue | ` SUM("SAMPLESALES"."Fact Target"."Revenue")`; is the default rule: yes | yes | 1 of 1: SAMP_TARGETS_F | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Revenue]; [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Revenue#aggr0] |
| Units | ` SUM("SAMPLESALES"."Fact Target"."Units")`; is the default rule: yes | yes | 1 of 1: SAMP_TARGETS_F | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Units]; [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Units#aggr0] |

No description of what Revenue and Units hold is recorded in the export (open question Q7).

### Fields

Report authors see the fields Bill Mth Key [kb:sampleapp::pres::Sample Sales.Fact Target.Bill Mth Key], Office Key [kb:sampleapp::pres::Sample Sales.Fact Target.Office Key] and Prod Key [kb:sampleapp::pres::Sample Sales.Fact Target.Prod Key] in the table Fact Target.

| Field | In sources | Evidence |
|---|---|---|
| Bill Mth Key | 1 of 1: SAMP_TARGETS_F; not a measure | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Bill Mth Key] |
| Office Key | 1 of 1: SAMP_TARGETS_F; not a measure | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Office Key] |
| Prod Key | 1 of 1: SAMP_TARGETS_F; not a measure | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Prod Key] |

### Measures and fields report authors do not see

The printout counts 0 columns not shown to report authors in this subject area [kb:sampleapp::bmm::SAMPLESALES.Fact Target].

### Where the data comes from

#### Source "SAMP_TARGETS_F"

The source is active: true [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F]. Its priority group: not recorded (empty; it does not mean lowest) [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F].

The level of detail (grain), exactly [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F]:

```
 GROUPBYLEVEL("SAMPLESALES"."Time Hierarchy"."Dim Time Detail", "SAMPLESALES"."Office Hierarchy"."Office Detail", "SAMPLESALES"."Products Hierararchy"."Product Detail")
```

No content filter is recorded for this source.

Database tables it reads:

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| SAMP_TARGETS_F | xe.SAMPLESALES | none | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#table0]; see the section Database table SAMP_TARGETS_F |

This source reads one table, so it makes no join [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F].

Mapping:

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Bill Mth Key | SAMP_TARGETS_F.BILL_MTH_KEY | type DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#map0] |
| Office Key | SAMP_TARGETS_F.OFFICE_KEY | type DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#map1] |
| Prod Key | SAMP_TARGETS_F.PROD_KEY | type DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#map2] |
| Revenue | SAMP_TARGETS_F.REVENUE | type DOUBLE, precision 8, scale 2, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#map3] |
| Units | SAMP_TARGETS_F.UNITS | type DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#map4] |

### Points to note

- The business table Fact Target has no key recorded [kb:sampleapp::bmm::SAMPLESALES.Fact Target].
- The measure Revenue is mapped from SAMP_TARGETS_F.REVENUE with type DOUBLE, precision 8, scale 2 [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#map3]. In this export the other four mapped columns show precision 15 and no scale [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#map0]; [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#map1]; [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#map2]; [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#map4].

## Dim Offices

Dim Offices is a business table in the business model SAMPLESALES. The repository declares 1 table source for it. It has 10 columns (counted), of which 0 are measures and 1 is not shown to report authors in this subject area [kb:sampleapp::bmm::SAMPLESALES.Dim Offices].

### Keys

| Key | Primary key (as recorded) | Fields | Evidence |
|---|---|---|---|
| SAMP_OFFICES_D_Key | true | Office Key | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.key.SAMP_OFFICES_D_Key] |

### Measures

This table has no measures [kb:sampleapp::bmm::SAMPLESALES.Dim Offices].

### Fields

Every field below is recorded as not a measure.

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

Sequence is shown to report authors: NO (it has no presentation column in this subject area) [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Sequence].

| Field | In sources | Evidence |
|---|---|---|
| Sequence | 1 of 1: SAMP_OFFICES_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Sequence] |

### Where the data comes from

#### Source "SAMP_OFFICES_D"

Active: true; priority group: not recorded (empty; it does not mean lowest); level of detail (grain; the source's group by): `GROUPBYLEVEL("SAMPLESALES"."Office Hierarchy"."Office Detail")` [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D].

No content filter is recorded for this source.

Database tables it reads:

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| SAMP_OFFICES_D (see the section Database table SAMP_OFFICES_D) | xe.SAMPLESALES | none | [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#table0] |

Joins: This source reads one table, so it makes no join [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D].

Mapping:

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

- The source has no priority group recorded [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D].
- Sequence is mapped in this source to SAMP_OFFICES_D.SEQUENCE and is shown to report authors as NO [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D#map8] [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.Sequence].

## Dim Products

Dim Products is a business table in the business model SAMPLESALES [kb:sampleapp::bmm::SAMPLESALES.Dim Products]. It has 12 columns (counted), of which 0 are measures and 3 are not shown to report authors in this subject area [kb:sampleapp::bmm::SAMPLESALES.Dim Products]. It has 1 table source, described below [kb:sampleapp::bmm::SAMPLESALES.Dim Products].

### Keys

| Key | Primary key (as recorded) | Fields | Evidence |
|---|---|---|---|
| SAMP_PRODUCTS_D_Key | true | Prod Key | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.key.SAMP_PRODUCTS_D_Key] |

### Measures

This table has no measures [kb:sampleapp::bmm::SAMPLESALES.Dim Products].

### Fields

| Field | In sources | Evidence |
|---|---|---|
| Brand | 1 of 1: SAMP_PRODUCTS_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Brand] [kb:sampleapp::pres::Sample Sales.Dim Products.Brand] |
| Brand Key | 1 of 1: SAMP_PRODUCTS_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Brand Key] [kb:sampleapp::pres::Sample Sales.Dim Products.Brand Key] |
| Lob | 1 of 1: SAMP_PRODUCTS_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Lob] [kb:sampleapp::pres::Sample Sales.Dim Products.Lob] |
| Lob Key | 1 of 1: SAMP_PRODUCTS_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Lob Key] [kb:sampleapp::pres::Sample Sales.Dim Products.Lob Key] |
| Prod Dsc | 1 of 1: SAMP_PRODUCTS_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Dsc] [kb:sampleapp::pres::Sample Sales.Dim Products.Prod Dsc] |
| Prod Dsc (Translated) | 0 of 1 table sources (formula, below) | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Dsc (Translated)] [kb:sampleapp::pres::Sample Sales.Dim Products.Prod Dsc (Translated)] |
| Prod Key | 1 of 1: SAMP_PRODUCTS_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Key] [kb:sampleapp::pres::Sample Sales.Dim Products.Prod Key] |
| Type | 1 of 1: SAMP_PRODUCTS_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Type] [kb:sampleapp::pres::Sample Sales.Dim Products.Type] |
| Type Key | 1 of 1: SAMP_PRODUCTS_D | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Type Key] [kb:sampleapp::pres::Sample Sales.Dim Products.Type Key] |

Three fields show a text whose identifier is held by another logical column. The printout words this as "OBIEE's descriptor ID: this column is the text shown, filters use that one":

- Lob: its identifier is held by "Dim Products"."Lob Key" [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Lob]
- Prod Dsc: its identifier is held by "Dim Products"."Prod Key" [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Dsc]
- Type: its identifier is held by "Dim Products"."Type Key" [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Type]

The field Prod Dsc (Translated) is a formula, calculated from other logical objects. It is quoted exactly [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Dsc (Translated)]:

```
Lookup(SPARSE   "SAMPLESALES"."Dim Products (Translated)"."PROD_DESC" ,  "SAMPLESALES"."Dim Products"."Prod Dsc"  , "SAMPLESALES"."Dim Products"."Prod Key", VALUEOF(NQ_SESSION.WEBLANGUAGE) ) 
```

What VALUEOF(NQ_SESSION.WEBLANGUAGE) holds at run time is not recorded (open question Q8).

### Measures and fields report authors do not see

| Field | In sources | Evidence |
|---|---|---|
| Attribute 1 | 1 of 1: SAMP_PRODUCTS_D; shown to report authors: NO (it has no presentation column in this subject area) | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Attribute 1] |
| Attribute 2 | 1 of 1: SAMP_PRODUCTS_D; shown to report authors: NO (it has no presentation column in this subject area) | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Attribute 2] |
| Sequence | 1 of 1: SAMP_PRODUCTS_D; shown to report authors: NO (it has no presentation column in this subject area) | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Sequence] |

### Where the data comes from

#### Source "SAMP_PRODUCTS_D"

Active: true. Priority group: not recorded (empty; it does not mean lowest). Level of detail (grain): ` GROUPBYLEVEL("SAMPLESALES"."Products Hierararchy"."Product Detail")` [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D].

No parent-child hierarchy is recorded for this source.

No content filter is recorded for this source.

Database tables this source reads:

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| SAMP_PRODUCTS_D | xe.SAMPLESALES | none | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#table0]; see the section Database table SAMP_PRODUCTS_D |

This source reads one table, so it makes no join.

Mapping from database columns:

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Attribute 1 | SAMP_PRODUCTS_D.ATTRIBUTE_1 | VARCHAR, precision 7, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map0] |
| Attribute 2 | SAMP_PRODUCTS_D.ATTRIBUTE_2 | VARCHAR, precision 6, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map1] |
| Type Key | SAMP_PRODUCTS_D.TYPE_KEY | DOUBLE, precision 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map10] |
| Brand | SAMP_PRODUCTS_D.BRAND | VARCHAR, precision 8, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map2] |
| Brand Key | SAMP_PRODUCTS_D.BRAND_KEY | DOUBLE, precision 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map3] |
| Lob | SAMP_PRODUCTS_D.LOB | VARCHAR, precision 13, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map4] |
| Lob Key | SAMP_PRODUCTS_D.LOB_KEY | DOUBLE, precision 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map5] |
| Prod Dsc | SAMP_PRODUCTS_D.PROD_DSC | VARCHAR, precision 26, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map6] |
| Prod Key | SAMP_PRODUCTS_D.PROD_KEY | DOUBLE, precision 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map7] |
| Sequence | SAMP_PRODUCTS_D.SEQUENCE | DOUBLE, precision 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map8] |
| Type | SAMP_PRODUCTS_D.TYPE | VARCHAR, precision 12, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Products.src.SAMP_PRODUCTS_D#map9] |

### Points to note

- The logical column Prod Dsc (Translated) is mapped from no database column in this source (0 of 1 table sources) [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Dsc (Translated)]. Its formula reads the column PROD_DESC of the business table "Dim Products (Translated)" [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Dsc (Translated)], and what VALUEOF(NQ_SESSION.WEBLANGUAGE) holds at run time is not recorded (open question Q8).

## Dim Products (Translated)

The business table "Dim Products (Translated)" is in the business model SAMPLESALES. It is marked as a lookup table (read through the LOOKUP function, typically for translated names; not joined like a dimension): true. It has 3 columns, 0 measures and 1 source, as its line counts them [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated)].

### Keys

| Key | Primary key (as recorded) | Fields | Evidence |
|---|---|---|---|
| PK_PROD_TRANS1 | true | PROD_KEY, LANG_ID | [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).key.PK_PROD_TRANS1] |

### Measures

This table has no measures [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated)].

### Fields

No field of this table is shown to report authors in this subject area: the printout counts 3 columns, and all 3 are not shown [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated)].

### Measures and fields report authors do not see

The 3 columns below are fields, not measures, and none is shown to report authors in this subject area.

| Field | In sources | Evidence |
|---|---|---|
| LANG_ID | 1 of 1: SAMP_PRODUCTS_D_TRANSLATION | [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).LANG_ID] |
| PROD_DESC | 1 of 1: SAMP_PRODUCTS_D_TRANSLATION | [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).PROD_DESC] |
| PROD_KEY | 1 of 1: SAMP_PRODUCTS_D_TRANSLATION | [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).PROD_KEY] |

### Where the data comes from

#### Source "SAMP_PRODUCTS_D_TRANSLATION"

Active: true. Priority group: not recorded (empty; it does not mean lowest). Level of detail: not recorded: the repository gives this source no level of detail. [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).src.SAMP_PRODUCTS_D_TRANSLATION]

No parent-child hierarchy is recorded for this source.

No content filter is recorded for this source.

Database tables this source reads:

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| SAMP_PRODUCTS_D_TRANSLATION (see the section Database table SAMP_PRODUCTS_D_TRANSLATION) | xe.SAMPLESALES | none | [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).src.SAMP_PRODUCTS_D_TRANSLATION#table0] |

This source reads one table, so it makes no join [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).src.SAMP_PRODUCTS_D_TRANSLATION].

Mapping:

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| LANG_ID | SAMP_PRODUCTS_D_TRANSLATION.LANG_ID | VARCHAR, precision 2, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).src.SAMP_PRODUCTS_D_TRANSLATION#map0] |
| PROD_DESC | SAMP_PRODUCTS_D_TRANSLATION.PROD_DESC | VARCHAR, precision 50, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).src.SAMP_PRODUCTS_D_TRANSLATION#map1] |
| PROD_KEY | SAMP_PRODUCTS_D_TRANSLATION.PROD_KEY | DOUBLE, precision 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).src.SAMP_PRODUCTS_D_TRANSLATION#map2] |

### Points to note

- None of the 3 columns is shown to report authors in this subject area [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated)].
- The source has no level of detail recorded [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).src.SAMP_PRODUCTS_D_TRANSLATION].
- Which LANG_ID value is used at run time is not recorded for this table (open question Q9).

## Dim Sales Rep

Dim Sales Rep is a business table of the business model SAMPLESALES. It has 5 columns (as counted), 0 measures and 1 table source [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep].

### Keys

| Key | Primary key (as recorded) | Fields | Evidence |
|---|---|---|---|
| EMP_ID | true | Employee ID | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.key.EMP_ID] |

### Measures

This table has no measures. [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep]

### Fields

| Field | In sources | Evidence |
|---|---|---|
| Distance | 1 of 1: "LTS Employee" | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.Distance] [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Distance] |
| Employee ID | 1 of 1: "LTS Employee" | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.Employee ID] [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Employee ID] |
| Employee Name | 1 of 1: "LTS Employee" | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.Employee Name] [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Employee Name] |
| Manager ID | 1 of 1: "LTS Employee" | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.Manager ID] [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Manager ID] |
| Office ID | 1 of 1: "LTS Employee" | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.Office ID] [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Office ID] |

### Measures and fields report authors do not see

This table has 0 columns that are not shown to report authors in this subject area. [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep]

### Where the data comes from

#### Source "LTS Employee"

The source is active: true. Its priority group is not recorded (empty; it does not mean lowest). Its level of detail is `GROUPBYLEVEL("SAMPLESALES"."Sales Rep Hierarchy"."Detail")`. The relationships are held in the physical table "EMP_PARENT_CHILD" (its closure table; the unit of that physical table names the member, parent, distance and leaf columns; see the section Database table EMP_PARENT_CHILD). The source is built on 2 physical tables (more than one, so the source joins them) [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee].

No content filter is recorded for this source.

Database tables read by this source:

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| EMPLOYEE (see the section Database table EMPLOYEE) | xe.SAMPLESALES | none | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#table0] |
| EMP_PARENT_CHILD (see the section Database table EMP_PARENT_CHILD) | xe.SAMPLESALES | none | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#table1] |

Joins between them:

| Listed under | From | To | Join type | Cardinality | On | Evidence |
|---|---|---|---|---|---|---|
| EMPLOYEE | EMPLOYEE | EMP_PARENT_CHILD | Inner | ONE TO MANY | foreign key "EMP_PARENT_CHILD_FKey": "EMP_PARENT_CHILD" ("ANCESTOR_KEY") = "EMPLOYEE" ("EMP_ID") | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#table0.join0] |
| EMP_PARENT_CHILD | EMP_PARENT_CHILD | EMPLOYEE | Inner | MANY TO ONE | foreign key "EMP_PARENT_CHILD_FKey": "EMP_PARENT_CHILD" ("ANCESTOR_KEY") = "EMPLOYEE" ("EMP_ID") | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#table1.join0] |

Mapping of the fields:

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Employee ID | EMPLOYEE.EMP_ID | type DOUBLE, precision 15, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map0] |
| Employee Name | EMPLOYEE.EMP_NAME | type VARCHAR, precision 40, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map1] |
| Manager ID | EMPLOYEE.MANAGER_ID | type DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map2] |
| Office ID | EMPLOYEE.OFFICE_ID | type DOUBLE, precision 15, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map3] |
| Distance | EMP_PARENT_CHILD.DISTANCE | type INT, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map4] |

### Points to note

- The field Distance is the only field mapped from EMP_PARENT_CHILD; the other four fields are mapped from EMPLOYEE [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map4] [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map0].
- The join between the two tables is on ANCESTOR_KEY of EMP_PARENT_CHILD and EMP_ID of EMPLOYEE [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#table1.join0].
- The export does not say what the field Distance holds (open question Q10).

## Dim Time

Dim Time is a business table in the business model SAMPLESALES. The repository counts 6 columns for it, of which 0 are measures and 0 are not shown to report authors in this subject area, and lists 2 table sources for it [kb:sampleapp::bmm::SAMPLESALES.Dim Time].

### Keys

| Key | Primary key (as recorded) | Fields | Evidence |
|---|---|---|---|
| SAMP_TIME_DAY_D_Key | true | Calendar Date | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.key.SAMP_TIME_DAY_D_Key] |

### Measures

This table has no measures [kb:sampleapp::bmm::SAMPLESALES.Dim Time].

### Fields

| Field | In sources | Evidence |
|---|---|---|
| Calendar Date | 1 of 2: "LTS Time Day" | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Calendar Date] |
| Per Name Half | 2 of 2: "LTS Time Day", "LTS Time Month" | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Half] |
| Per Name Month | 2 of 2: "LTS Time Day", "LTS Time Month" | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Month] |
| Per Name Qtr | 2 of 2: "LTS Time Day", "LTS Time Month" | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Qtr] |
| Per Name Week | 1 of 2: "LTS Time Day" | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Week] |
| Per Name Year | 2 of 2: "LTS Time Day", "LTS Time Month" | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Year] |

Each field is shown to report authors in the presentation table Dim Time. The name shown to users (display name) of each field is quoted exactly below. What these names show at run time is open question Q2.

| Field | Shown to report authors as | Name shown to users (display name) | Evidence |
|---|---|---|---|
| Calendar Date | Calendar Date | `VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time_Calendar_Date)` | [kb:sampleapp::pres::Sample Sales.Dim Time.Calendar Date] |
| Per Name Half | Per Name Half | `VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time_Per_Name_Half)` | [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Half] |
| Per Name Month | Per Name Month | `VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time_Per_Name_Month)` | [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Month] |
| Per Name Qtr | Per Name Qtr | `VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time_Per_Name_Qtr)` | [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Qtr] |
| Per Name Week | Per Name Week | `VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time_Per_Name_Week)` | [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Week] |
| Per Name Year | Per Name Year | `VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time_Per_Name_Year)` | [kb:sampleapp::pres::Sample Sales.Dim Time.Per Name Year] |

### Measures and fields report authors do not see

None. Not shown to report authors in this subject area: 0 [kb:sampleapp::bmm::SAMPLESALES.Dim Time].

### Where the data comes from

This table has 2 table sources: "LTS Time Day" and "LTS Time Month".

#### Source "LTS Time Day"

- Active: true [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day]
- Priority group: not recorded (empty; it does not mean lowest) [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day]
- Level of detail (grain): `GROUPBYLEVEL("SAMPLESALES"."Time Hierarchy"."Dim Time Detail")` [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day]
- Content filter: No content filter is recorded for this source.

Database tables: this source reads one table, see the section Database table SAMP_TIME_DAY_D.

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| SAMP_TIME_DAY_D | xe.SAMPLESALES | none | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#table0] |

Joins: This source reads one table, so it makes no join [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day].

Mapping:

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Per Name Year | SAMP_TIME_DAY_D.PER_NAME_YEAR | type VARCHAR, precision 4, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map0] |
| Per Name Week | SAMP_TIME_DAY_D.PER_NAME_WEEK | type VARCHAR, precision 12, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map1] |
| Per Name Half | SAMP_TIME_DAY_D.PER_NAME_HALF | type VARCHAR, precision 8, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map2] |
| Per Name Month | SAMP_TIME_DAY_D.PER_NAME_MONTH | type VARCHAR, precision 9, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map3] |
| Per Name Qtr | SAMP_TIME_DAY_D.PER_NAME_QTR | type VARCHAR, precision 7, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map4] |
| Calendar Date | SAMP_TIME_DAY_D.CALENDAR_DATE | type DATE, nullable not stated | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map5] |

#### Source "LTS Time Month"

- Active: true [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month]
- Priority group: not recorded (empty; it does not mean lowest) [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month]
- Level of detail (grain): `GROUPBYLEVEL("SAMPLESALES"."Time Hierarchy"."Month")` [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month]
- Content filter: No content filter is recorded for this source.

Database tables: this source reads one table, see the section Database table SAMP_TIME_MTH_D.

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| SAMP_TIME_MTH_D | xe.SAMPLESALES | none | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month#table0] |

Joins: This source reads one table, so it makes no join [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month].

Mapping:

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Per Name Year | SAMP_TIME_MTH_D.PER_NAME_YEAR | type VARCHAR, precision 4, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month#map0] |
| Per Name Half | SAMP_TIME_MTH_D.PER_NAME_HALF | type VARCHAR, precision 8, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month#map1] |
| Per Name Month | SAMP_TIME_MTH_D.PER_NAME_MONTH | type VARCHAR, precision 9, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month#map2] |
| Per Name Qtr | SAMP_TIME_MTH_D.PER_NAME_QTR | type VARCHAR, precision 7, nullable true | [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month#map3] |

### Points to note

- Calendar Date and Per Name Week are mapped in one table source only, "LTS Time Day" [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Calendar Date] [kb:sampleapp::bmm::SAMPLESALES.Dim Time.Per Name Week].
- The two table sources name different levels: "Dim Time Detail" in "LTS Time Day" and "Month" in "LTS Time Month", both under the drill path "Time Hierarchy" [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day] [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month].
- For Per Name Year, Per Name Half, Per Name Month and Per Name Qtr, the printout records nullable true in "LTS Time Month" [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Month#map0] and "nullable not stated" in "LTS Time Day" [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day#map0].
- Priority group is not recorded for either table source, so the printout does not say which source is used when both can answer a query (open question Q6).

## Database table EMPLOYEE

EMPLOYEE is a database table in xe.SAMPLESALES, type none; it is not an alias of a physical table [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE]. The repository lists 4 columns for it, of which 4 are mapped by a logical column of this subject area, and 1 key [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE].

Object in the database: not recorded (no SQL and no separate object name) [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | EMP_ID | DOUBLE | 15 | not recorded | not stated | `samplesales` | "Dim Sales Rep"."Employee ID" | [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE.EMP_ID] |
| 2 | EMP_NAME | VARCHAR | 40 | not recorded | true | `samplesales` | "Dim Sales Rep"."Employee Name" | [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE.EMP_NAME] |
| 3 | MANAGER_ID | DOUBLE | 15 | not recorded | true | `samplesales` | "Dim Sales Rep"."Manager ID" | [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE.MANAGER_ID] |
| 4 | OFFICE_ID | DOUBLE | 15 | not recorded | true | `samplesales` | "Dim Sales Rep"."Office ID" | [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE.OFFICE_ID] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled. The printout says the export writes nullable only as true, never as false, so the column EMP_ID is most likely not nullable, but neither the file nor the repository proves the constraint in the database [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE.EMP_ID] (open question Q11).

### Keys

| Key | Columns | Evidence |
|---|---|---|
| EMP_ID | EMP_ID | [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE.key.EMP_ID] |

The repository does not say whether a physical key is the primary key [kb:sampleapp::phys::xe.SAMPLESALES.EMPLOYEE.key.EMP_ID] (open question Q11). Foreign keys of this subject area that point at exactly these columns: 1 (see below).

### Foreign keys and joins

- Complex Join#2: from FactCrossJoin to EMPLOYEE; stated in full in the section How the tables relate (open question Q5).
- EMP_PARENT_CHILD_FKey: from EMP_PARENT_CHILD, column ANCESTOR_KEY, to EMPLOYEE, column EMP_ID; stated in full in the section How the tables relate (open question Q10).

### Read by

The source "LTS Employee" of the business table Dim Sales Rep (listed in the unit without a row identifier); see the section Dim Sales Rep.

## Database table EMP_PARENT_CHILD

EMP_PARENT_CHILD is a database table in xe.SAMPLESALES, type "none", and it is not an alias of another table [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD]. It is the relationship table of a parent-child hierarchy: one row per member and ancestor [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD]. Its member column is "MEMBER_KEY", its parent (ancestor) column is "ANCESTOR_KEY", its distance column (steps between the two) is "DISTANCE", and its leaf-flag column is "IS_LEAF" [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD].

The repository lists 4 columns for the table, of which 1 is mapped by a field of this subject area; the table has 1 key [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD]. Of the 4 columns, 3 are not mapped (see the Columns table below).

Its object in the database, for the database type DefaultMulDB, is `EMP_PARENT_CHILD` [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD.def.DefaultMulDB].

What the table and the field DISTANCE mean is open (open question Q10). What the values of IS_LEAF are is open (open question Q12).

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

Foreign keys of this subject area that point at exactly these columns: 1 [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD.key.EMP_PARENT_CHILD_Key].

### Foreign keys and joins

- EMP_PARENT_CHILD_FKey: from this table, column ANCESTOR_KEY, to the table EMPLOYEE, column EMP_ID; stated in full in the section How the tables relate.
- SAMP_REVENUE_F_FKey#4: from the table SAMP_REVENUE_F, column EMPLOYEE_KEY, to this table, column MEMBER_KEY; stated in full in the section How the tables relate.

### Read by

The source "LTS Employee" of the business table Dim Sales Rep (listed in the unit without a row identifier). See the section Dim Sales Rep.

## Database table FactCrossJoin

FactCrossJoin is a physical table in xe.SAMPLESALES, of type select: the repository keeps it as a query, not as a database table. It is not an alias of another physical table. The repository lists 1 column for it, of which 1 is mapped by a logical column of this subject area, and 0 keys [kb:sampleapp::phys::xe.SAMPLESALES.FactCrossJoin].

Its query for the database type DefaultMulDB is `select 1 Preserve from dual` [kb:sampleapp::phys::xe.SAMPLESALES.FactCrossJoin.def.DefaultMulDB].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | Preserve | DOUBLE | not recorded | not recorded | not stated | not recorded | Fact Revenue, Preserve | [kb:sampleapp::phys::xe.SAMPLESALES.FactCrossJoin.Preserve] |

A precision, scale or external name that is not printed is "not recorded"; that does not mean 0 or no [kb:sampleapp::phys::xe.SAMPLESALES.FactCrossJoin.Preserve].

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled. The printout adds that the column is most likely not nullable, but that neither the file nor the repository proves the constraint in the database [kb:sampleapp::phys::xe.SAMPLESALES.FactCrossJoin.Preserve].

The printout does not say what the column Preserve holds (open question Q5).

### Keys

Keys: not recorded. The repository declares no key for this table, so nothing in the repository says which column or columns identify a row. The repository does not say whether a physical key is the primary key [kb:sampleapp::phys::xe.SAMPLESALES.FactCrossJoin].

### Foreign keys and joins

- Complex Join (kind complex_join): from this table to "SAMP_OFFICES_D". Stated in full in the section How the tables relate.
- Complex Join#1 (kind complex_join): from this table to "SAMP_PRODUCTS_D". Stated in full in the section How the tables relate.
- Complex Join#2 (kind complex_join): from this table to "EMPLOYEE". Stated in full in the section How the tables relate.

### Read by

The source "FactCrossJoin" of the business table Fact Revenue reads this table (no row identifier here; see the section Fact Revenue).

## Database table SAMP_OFFICES_D

SAMP_OFFICES_D is a physical table in xe.SAMPLESALES, of type none; it is not an alias of another physical table. The repository lists 10 columns for it, 10 of them mapped by a logical column of this subject area, and 1 key [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D].

Object in the database: Not recorded: no SQL and no separate object name. The repository knows the table only by the name above [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D]. Which database object this is, is open question Q13.

### Columns

A precision, scale or external name that the export does not print is "not recorded"; that does not mean 0 or no.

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

| Key | Columns | Evidence |
|---|---|---|
| SAMP_OFFICES_D_Key | OFFICE_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D.key.SAMP_OFFICES_D_Key] |

Foreign keys of this subject area that point at exactly these columns: 2 [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_OFFICES_D.key.SAMP_OFFICES_D_Key].

The repository does not say whether a physical key is the primary key (the printout's note to the keys; no row identifier). Open question Q14 asks this.

### Foreign keys and joins

- Complex Join (kind complex_join): from FactCrossJoin to SAMP_OFFICES_D. Stated in full in the section How the tables relate. The query of FactCrossJoin is open question Q5.
- Foreign key SAMP_REVENUE_F_FKey#1: from SAMP_REVENUE_F (column OFFICE_KEY) to SAMP_OFFICES_D (column OFFICE_KEY). Stated in full in the section How the tables relate.
- Foreign key SAMP_TARGETS_F_FKey#1: from SAMP_TARGETS_F (column OFFICE_KEY) to SAMP_OFFICES_D (column OFFICE_KEY). Stated in full in the section How the tables relate.

### Read by

The table source SAMP_OFFICES_D of the business table Dim Offices (no row identifier here: the source is stated in the section Dim Offices).

## Database table SAMP_PRODUCTS_D

SAMP_PRODUCTS_D is a database table in xe.SAMPLESALES, type none; it is not an alias of another table. The repository lists 11 columns for it, of which 11 are mapped by a logical column of this subject area, and 1 key [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D].

Its object in the database: Not recorded: no SQL and no separate object name. The repository knows the table only by the name SAMP_PRODUCTS_D (listed in the unit without a row identifier). This is open question Q16.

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

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled. The export writes nullable only as true, never as false, and neither the file nor the repository proves the constraint in the database (listed in the unit without a row identifier; open question Q15).

### Keys

| Key | Columns | Evidence |
|---|---|---|
| SAMP_PRODUCTS_D_Key | PROD_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D.key.SAMP_PRODUCTS_D_Key] |

The repository does not say whether a physical key is the primary key [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D.key.SAMP_PRODUCTS_D_Key]; this is open question Q15. Foreign keys of this subject area that point at exactly these columns: 4 [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D.key.SAMP_PRODUCTS_D_Key].

### Foreign keys and joins

- Complex join Complex Join#1, from FactCrossJoin to this table: stated in full in the section How the tables relate.
- Foreign key SAMP_PRODUCTS_D_TRANSLATION_FKey, from SAMP_PRODUCTS_D_TRANSLATION, column PROD_KEY, to column PROD_KEY of this table: stated in full in the section How the tables relate.
- Foreign key SAMP_REVENUE_A_FKey#1, from SAMP_REVENUE_A, column PROD_KEY, to column PROD_KEY of this table: stated in full in the section How the tables relate.
- Foreign key SAMP_REVENUE_F_FKey#2, from SAMP_REVENUE_F, column PROD_KEY, to column PROD_KEY of this table: stated in full in the section How the tables relate.
- Foreign key SAMP_TARGETS_F_FKey#2, from SAMP_TARGETS_F, column PROD_KEY, to column PROD_KEY of this table: stated in full in the section How the tables relate.

### Read by

The source SAMP_PRODUCTS_D of the business table Dim Products reads this table (no row identifier here; see the section Dim Products).

## Database table SAMP_PRODUCTS_D_TRANSLATION

SAMP_PRODUCTS_D_TRANSLATION is a database table in xe.SAMPLESALES, type none; it is not an alias of another table [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION]. The repository lists 3 columns for it, all 3 mapped by a logical column of this subject area, and 1 key [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION].

Its object in the database, for the database type DefaultMulDB, is `SAMP_PRODUCTS_D_TRANSLATION` [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.def.DefaultMulDB].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | LANG_ID | VARCHAR | 2 | not recorded | not stated | `samplesales` | Dim Products (Translated), LANG_ID | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.LANG_ID] |
| 2 | PROD_DESC | VARCHAR | 50 | not recorded | not stated | `samplesales` | Dim Products (Translated), PROD_DESC | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.PROD_DESC] |
| 3 | PROD_KEY | DOUBLE | 15 | not recorded | not stated | `samplesales` | Dim Products (Translated), PROD_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.PROD_KEY] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

The repository does not say whether a physical key is the primary key [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.key.PK_PROD_TRANS1].

| Key | Columns | Evidence |
|---|---|---|
| PK_PROD_TRANS1 | LANG_ID, PROD_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.key.PK_PROD_TRANS1] |

Foreign keys of this subject area that point at exactly these columns: 0 [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.key.PK_PROD_TRANS1].

### Foreign keys and joins

SAMP_PRODUCTS_D_TRANSLATION_FKey runs from this table, column PROD_KEY, to SAMP_PRODUCTS_D, column PROD_KEY; stated in full in the section How the tables relate.

### Read by

Source SAMP_PRODUCTS_D_TRANSLATION, of the business table Dim Products (Translated); no row identifier here, the source is stated in the section for that business table.

## Database table SAMP_REVENUE_A

SAMP_REVENUE_A is a database table in xe.SAMPLESALES, type "none"; it is not an alias of another table. The repository lists 5 columns for it, 5 of them mapped by a logical column of this subject area, and 0 keys [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A]. Its object in the database, for the database type DefaultMulDB, is `SAMP_REVENUE_A` [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.def.DefaultMulDB].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | BILL_MTH_KEY | DOUBLE | 15 | not recorded | true | `samplesales` | Fact Revenue, Bill Mth Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.BILL_MTH_KEY] |
| 2 | DISCNT_VALUE | DOUBLE | 7 | 2 | true | `samplesales` | Fact Revenue, Discnt Value | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.DISCNT_VALUE] |
| 3 | PROD_KEY | DOUBLE | 15 | not recorded | true | `samplesales` | Fact Revenue, Prod Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.PROD_KEY] |
| 4 | REVENUE | DOUBLE | 8 | 2 | true | `samplesales` | Fact Revenue, Revenue; Fact Revenue, All Products Revenue; Fact Revenue, All Months Revenue; Fact Revenue, Revenue (GBP); Fact Revenue, Revenue (EUR); Fact Revenue, Revenue (INR) (open question Q3) | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.REVENUE] |
| 5 | UNITS | DOUBLE | 15 | not recorded | true | `samplesales` | Fact Revenue, Units | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.UNITS] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

Keys: not recorded. The repository declares no key for this table, so nothing in the repository says which column(s) identify a row [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A]. The repository does not say whether a physical key is the primary key [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A]. (open question Q18)

### Foreign keys and joins

- SAMP_REVENUE_A_FKey: from BILL_MTH_KEY of this table to MTH_KEY of SAMP_TIME_MTH_D; stated in full in the section How the tables relate.
- SAMP_REVENUE_A_FKey#1: from PROD_KEY of this table to PROD_KEY of SAMP_PRODUCTS_D; stated in full in the section How the tables relate.

### Read by

- The source "Aggregate Revenue" of the business table Fact Revenue reads this table (no row identifier; see the section Fact Revenue).

## Database table SAMP_REVENUE_A_MTH

SAMP_REVENUE_A_MTH is a database table in xe.SAMPLESALES, type "none"; it is not an alias of another table. The repository lists 4 columns for it, 4 of them mapped by a logical column of this subject area, and 0 keys [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH]. Its object in the database: Not recorded: no SQL and no separate object name. The repository knows the table only by the name above [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | BILL_MTH_KEY | DOUBLE | 22 | not recorded | true | `samplesales` | Fact Revenue, BILL_MTH_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH.BILL_MTH_KEY] |
| 2 | DISCNT_VALUE | DOUBLE | 22 | not recorded | true | `samplesales` | Fact Revenue, DISCNT_VALUE | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH.DISCNT_VALUE] |
| 3 | REVENUE | DOUBLE | 22 | not recorded | true | `samplesales` | Fact Revenue, Revenue | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH.REVENUE] |
| 4 | UNITS | DOUBLE | 22 | not recorded | true | `samplesales` | Fact Revenue, Units | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH.UNITS] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled. Scale is not recorded for any column of this table.

### Keys

Keys: not recorded. The repository declares no key for this table, so nothing in the repository says which column(s) identify a row [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH] (open question Q19).

### Foreign keys and joins

- Foreign key SAMP_REVENUE_A_MTH_Foreign Key, from this table, column BILL_MTH_KEY, to the table SAMP_TIME_MTH_D, column MTH_KEY. Stated in full in the section How the tables relate.

### Read by

- Source "Aggregate Revenue By Month" of the business table Fact Revenue (no row identifier here: see the section Fact Revenue).

## Database table SAMP_REVENUE_A_YR

SAMP_REVENUE_A_YR is a database table in xe.SAMPLESALES, type "none"; it is not an alias of another table [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR]. The repository lists 4 columns for it, of which 4 are mapped by a logical column of this subject area, and 0 keys [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR]. Its object in the database, for the database type DefaultMulDB, is `SAMP_REVENUE_A_YR` [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.def.DefaultMulDB].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | BILL_YEAR_KEY | DOUBLE | not recorded | not recorded | true | not recorded | "Fact Revenue"."BILL_YEAR_KEY" | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.BILL_YEAR_KEY] |
| 2 | DISCNT_VALUE | DOUBLE | 22 | not recorded | true | `samplesales` | "Fact Revenue"."DISCNT_VALUE" | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.DISCNT_VALUE] |
| 3 | REVENUE | DOUBLE | 22 | not recorded | true | `samplesales` | "Fact Revenue"."Revenue" | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.REVENUE] |
| 4 | UNITS | DOUBLE | 22 | not recorded | true | `samplesales` | "Fact Revenue"."Units" | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.UNITS] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

Keys: not recorded. The repository declares no key for this table, so nothing in the repository says which column(s) identify a row. The repository does not say whether a physical key is the primary key [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR]. (open question Q20)

### Foreign keys and joins

Foreign key SAMP_REVENUE_A_YR_Foreign Key: from this table, column BILL_YEAR_KEY, to SAMP_TIME_MTH_D, column CAL_YEAR. Stated in full in the section How the tables relate.

### Read by

The table source "Aggregate Revenue by Year" of the business table Fact Revenue reads this table (no row identifier here; see the section Fact Revenue).

## Database table SAMP_REVENUE_F

SAMP_REVENUE_F is a database table in xe.SAMPLESALES, type: none; it is not an alias of another table. The repository lists columns for it (counted): 12; of which mapped by a logical column of this subject area: 12; keys: 0 [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F]. Its object in the database, for database type DefaultMulDB, is `SAMP_REVENUE_F` [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.def.DefaultMulDB].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | BILL_DAY_DT | DATE | not recorded | not recorded | true | not recorded | Fact Revenue: Bill Day Dt | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.BILL_DAY_DT] |
| 2 | BILL_MTH_KEY | DOUBLE | 15 | not recorded | true | samplesales | Fact Revenue: Bill Mth Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.BILL_MTH_KEY] |
| 3 | DISCNT_VALUE | DOUBLE | 6 | 2 | true | samplesales | Fact Revenue: Discnt Value | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.DISCNT_VALUE] |
| 4 | OFFICE_KEY | DOUBLE | 15 | not recorded | true | samplesales | Fact Revenue: Office Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.OFFICE_KEY] |
| 5 | ORDER_DAY_DT | DATETIME | not recorded | not recorded | true | samplesales | Fact Revenue: Order Day Dt | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.ORDER_DAY_DT] |
| 6 | ORDER_NUMBER | DOUBLE | 15 | not recorded | true | samplesales | Fact Revenue: Order Number | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.ORDER_NUMBER] |
| 7 | ORDER_STATUS | VARCHAR | 11 | not recorded | true | samplesales | Fact Revenue: Order Status | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.ORDER_STATUS] |
| 8 | ORDER_TYPE | VARCHAR | 8 | not recorded | true | samplesales | Fact Revenue: Order Type | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.ORDER_TYPE] |
| 9 | PROD_KEY | DOUBLE | 15 | not recorded | true | samplesales | Fact Revenue: Prod Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.PROD_KEY] |
| 10 | REVENUE | DOUBLE | 7 | 2 | true | samplesales | Fact Revenue: All Products Revenue, All Months Revenue, Revenue (GBP), Revenue (EUR), Revenue (INR), Revenue | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.REVENUE] |
| 11 | UNITS | DOUBLE | 15 | not recorded | true | samplesales | Fact Revenue: Units | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.UNITS] |
| 12 | EMPLOYEE_KEY | INT | not recorded | not recorded | not stated | not recorded | Fact Revenue: Sales Employee Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.EMPLOYEE_KEY] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

The column REVENUE is mapped by six fields of Fact Revenue, including Revenue (GBP), Revenue (EUR) and Revenue (INR) [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.REVENUE]. What those mappings hold is open question Q3; see the section Fact Revenue.

### Keys

Keys: not recorded. The repository declares no key for this table, so nothing in the repository says which column(s) identify a row [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F]. The repository does not say whether a physical key is the primary key. Which columns identify a row, and whether EMPLOYEE_KEY may be empty, is open question Q21.

### Foreign keys and joins

These lines only point; they carry no marker. Each is stated in full in the section How the tables relate.

- SAMP_REVENUE_F_FKey: from BILL_MTH_KEY of this table to MTH_KEY of SAMP_TIME_MTH_D.
- SAMP_REVENUE_F_FKey#1: from OFFICE_KEY of this table to OFFICE_KEY of SAMP_OFFICES_D.
- SAMP_REVENUE_F_FKey#2: from PROD_KEY of this table to PROD_KEY of SAMP_PRODUCTS_D.
- SAMP_REVENUE_F_FKey#3: from BILL_DAY_DT of this table to CALENDAR_DATE of SAMP_TIME_DAY_D.
- SAMP_REVENUE_F_FKey#4: from EMPLOYEE_KEY of this table to MEMBER_KEY of EMP_PARENT_CHILD. For the table EMP_PARENT_CHILD, see open question Q10.

### Read by

The source SAMP_REVENUE_F of the business table Fact Revenue (no row identifier here: each source is stated in the unit of its logical table; see the section Fact Revenue).

## Database table SAMP_TARGETS_F

Database table SAMP_TARGETS_F sits in xe.SAMPLESALES, type "none"; it is not an alias of another table. The repository lists 5 columns for it, 5 of them mapped by a logical column of this subject area, and no key is recorded [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F]. Its object in the database, for the database type DefaultMulDB, is `SAMP_TARGETS_F` [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.def.DefaultMulDB].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | BILL_MTH_KEY | DOUBLE | 15 | not recorded | true | `samplesales` | Fact Target, Bill Mth Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.BILL_MTH_KEY] |
| 2 | OFFICE_KEY | DOUBLE | 15 | not recorded | true | `samplesales` | Fact Target, Office Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.OFFICE_KEY] |
| 3 | PROD_KEY | DOUBLE | 15 | not recorded | true | `samplesales` | Fact Target, Prod Key | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.PROD_KEY] |
| 4 | REVENUE | DOUBLE | 8 | 2 | true | `samplesales` | Fact Target, Revenue | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.REVENUE] |
| 5 | UNITS | DOUBLE | 15 | not recorded | true | `samplesales` | Fact Target, Units | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.UNITS] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

The columns REVENUE and UNITS are mapped by the measures Revenue and Units of Fact Target [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.REVENUE] [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.UNITS]. What those measures hold is open (open question Q7).

### Keys

Keys: not recorded. The repository declares no key for this table, so nothing in the repository says which column or columns identify a row (open question Q22). The repository does not say whether a physical key is the primary key. [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F]

### Foreign keys and joins

- SAMP_TARGETS_F_FKey: from BILL_MTH_KEY of this table to MTH_KEY of SAMP_TIME_MTH_D; stated in full in the section How the tables relate.
- SAMP_TARGETS_F_FKey#1: from OFFICE_KEY of this table to OFFICE_KEY of SAMP_OFFICES_D; stated in full in the section How the tables relate.
- SAMP_TARGETS_F_FKey#2: from PROD_KEY of this table to PROD_KEY of SAMP_PRODUCTS_D; stated in full in the section How the tables relate.

### Read by

The source SAMP_TARGETS_F of the business table Fact Target (no row identifier here; see the section Fact Target).

## Database table SAMP_TIME_DAY_D

SAMP_TIME_DAY_D is a database table in xe.SAMPLESALES, type "none"; it is not an alias of another table [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D]. The repository lists 14 columns for it, 6 of them mapped by a field of this subject area, and 1 key [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D]. Its object in the database, for the database type DefaultMulDB, is `SAMP_TIME_DAY_D` [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.def.DefaultMulDB].

### Columns

Where the export does not print a precision or an external name, the table says "not recorded"; that does not mean 0 or no. No scale is recorded for any column of this table.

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

The repository does not say whether a physical key is the primary key [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.key.SAMP_TIME_DAY_D_Key].

| Key | Columns | Evidence |
|---|---|---|
| SAMP_TIME_DAY_D_Key | CALENDAR_DATE | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.key.SAMP_TIME_DAY_D_Key] |

One foreign key of this subject area points at exactly these columns; it is listed under Foreign keys and joins below [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.key.SAMP_TIME_DAY_D_Key]. Whether the key is the primary key, and whether CALENDAR_DATE may be empty, are open (open question Q23).

### Foreign keys and joins

- SAMP_REVENUE_F_FKey#3 runs from the database table SAMP_REVENUE_F, column BILL_DAY_DT, to this table, column CALENDAR_DATE; stated in full in the section How the tables relate.

### Read by

- The source LTS Time Day, of the business table Dim Time, reads this table (no row identifier here; the source is stated in the section Dim Time).

## Database table SAMP_TIME_MTH_D

SAMP_TIME_MTH_D is a database table in xe.SAMPLESALES, type "none"; an alias of a physical table: no. The repository lists 36 columns for it, of which 4 are mapped by a logical column of this subject area, and 2 keys [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D].

**Object in the database:** Not recorded: no SQL and no separate object name. The repository knows the table only by the name above (listed in the unit without a row identifier). (open question Q24)

### Columns

A scale the repository does not print is written as not recorded; this does not mean 0 or no (listed in the unit without a row identifier).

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

No business meaning of these columns is recorded for this table (open question Q26).

### Keys

The repository does not say whether a physical key is the primary key (listed in the unit without a row identifier). (open question Q25)

| Key | Columns | Evidence |
|---|---|---|
| SAMP_TIME_MTH_D_Key | MTH_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.key.SAMP_TIME_MTH_D_Key] |
| SAMP_TIME_MTH_D_Key#1 | CAL_YEAR | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.key.SAMP_TIME_MTH_D_Key#1] |

Foreign keys of this subject area that point at exactly these columns: 4 for SAMP_TIME_MTH_D_Key [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.key.SAMP_TIME_MTH_D_Key]; 1 for SAMP_TIME_MTH_D_Key#1 [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.key.SAMP_TIME_MTH_D_Key#1].

### Foreign keys and joins

- From SAMP_REVENUE_A (BILL_MTH_KEY) to SAMP_TIME_MTH_D (MTH_KEY), foreign key SAMP_REVENUE_A_FKey. Stated in full in the section How the tables relate.
- From SAMP_REVENUE_A_MTH (BILL_MTH_KEY) to SAMP_TIME_MTH_D (MTH_KEY), foreign key SAMP_REVENUE_A_MTH_Foreign Key. Stated in full in the section How the tables relate.
- From SAMP_REVENUE_A_YR (BILL_YEAR_KEY) to SAMP_TIME_MTH_D (CAL_YEAR), foreign key SAMP_REVENUE_A_YR_Foreign Key. Stated in full in the section How the tables relate.
- From SAMP_REVENUE_F (BILL_MTH_KEY) to SAMP_TIME_MTH_D (MTH_KEY), foreign key SAMP_REVENUE_F_FKey. Stated in full in the section How the tables relate.
- From SAMP_TARGETS_F (BILL_MTH_KEY) to SAMP_TIME_MTH_D (MTH_KEY), foreign key SAMP_TARGETS_F_FKey. Stated in full in the section How the tables relate.

### Read by

The source "LTS Time Month" of the business table Dim Time (listed in the unit without a row identifier; see the section Dim Time).

## How the tables relate

This section lists the joins between the business tables, then the foreign keys and joins between the database tables. Multiplicity is copied as printed, in brackets after each table.

### Business-model joins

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

The types, precision and nullable setting of these columns are not in this section; they are in the section of each database table, for example see the section Database table EMPLOYEE. For the foreign keys the cardinality is not recorded.

| Kind | Name | From table (column) | To table (column) | Cardinality | Evidence |
|---|---|---|---|---|---|
| complex_join | Complex Join | FactCrossJoin (no column printed) | SAMP_OFFICES_D (no column printed) | ONE TO ONE; join condition `1=1` | [kb:sampleapp::phys::joins.Complex Join] |
| complex_join | Complex Join#1 | FactCrossJoin (no column printed) | SAMP_PRODUCTS_D (no column printed) | ONE TO ONE; join condition `1=1` | [kb:sampleapp::phys::joins.Complex Join#1] |
| complex_join | Complex Join#2 | FactCrossJoin (no column printed) | EMPLOYEE (no column printed) | ONE TO ONE; join condition `1=1` | [kb:sampleapp::phys::joins.Complex Join#2] |
| foreign_key | EMP_PARENT_CHILD_FKey | EMP_PARENT_CHILD (ANCESTOR_KEY) | EMPLOYEE (EMP_ID) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD.EMP_PARENT_CHILD_FKey] |
| foreign_key | SAMP_PRODUCTS_D_TRANSLATION_FKey | SAMP_PRODUCTS_D_TRANSLATION (PROD_KEY) | SAMP_PRODUCTS_D (PROD_KEY) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.SAMP_PRODUCTS_D_TRANSLATION_FKey] |
| foreign_key | SAMP_REVENUE_A_FKey | SAMP_REVENUE_A (BILL_MTH_KEY) | SAMP_TIME_MTH_D (MTH_KEY) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.SAMP_REVENUE_A_FKey] |
| foreign_key | SAMP_REVENUE_A_FKey#1 | SAMP_REVENUE_A (PROD_KEY) | SAMP_PRODUCTS_D (PROD_KEY) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.SAMP_REVENUE_A_FKey#1] |
| foreign_key | SAMP_REVENUE_A_MTH_Foreign Key | SAMP_REVENUE_A_MTH (BILL_MTH_KEY) | SAMP_TIME_MTH_D (MTH_KEY) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH.SAMP_REVENUE_A_MTH_Foreign Key] |
| foreign_key | SAMP_REVENUE_A_YR_Foreign Key | SAMP_REVENUE_A_YR (BILL_YEAR_KEY) | SAMP_TIME_MTH_D (CAL_YEAR) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.SAMP_REVENUE_A_YR_Foreign Key] |
| foreign_key | SAMP_REVENUE_F_FKey | SAMP_REVENUE_F (BILL_MTH_KEY) | SAMP_TIME_MTH_D (MTH_KEY) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.SAMP_REVENUE_F_FKey] |
| foreign_key | SAMP_REVENUE_F_FKey#1 | SAMP_REVENUE_F (OFFICE_KEY) | SAMP_OFFICES_D (OFFICE_KEY) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.SAMP_REVENUE_F_FKey#1] |
| foreign_key | SAMP_REVENUE_F_FKey#2 | SAMP_REVENUE_F (PROD_KEY) | SAMP_PRODUCTS_D (PROD_KEY) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.SAMP_REVENUE_F_FKey#2] |
| foreign_key | SAMP_REVENUE_F_FKey#3 | SAMP_REVENUE_F (BILL_DAY_DT) | SAMP_TIME_DAY_D (CALENDAR_DATE) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.SAMP_REVENUE_F_FKey#3] |
| foreign_key | SAMP_REVENUE_F_FKey#4 | SAMP_REVENUE_F (EMPLOYEE_KEY) | EMP_PARENT_CHILD (MEMBER_KEY) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.SAMP_REVENUE_F_FKey#4] |
| foreign_key | SAMP_TARGETS_F_FKey | SAMP_TARGETS_F (BILL_MTH_KEY) | SAMP_TIME_MTH_D (MTH_KEY) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.SAMP_TARGETS_F_FKey] |
| foreign_key | SAMP_TARGETS_F_FKey#1 | SAMP_TARGETS_F (OFFICE_KEY) | SAMP_OFFICES_D (OFFICE_KEY) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.SAMP_TARGETS_F_FKey#1] |
| foreign_key | SAMP_TARGETS_F_FKey#2 | SAMP_TARGETS_F (PROD_KEY) | SAMP_PRODUCTS_D (PROD_KEY) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TARGETS_F.SAMP_TARGETS_F_FKey#2] |

The three joins from FactCrossJoin have the join condition `1=1` and the cardinality ONE TO ONE, as printed (open question Q27). The query of the table FactCrossJoin is open question Q5, see the section Database table FactCrossJoin.

## Drill paths

The business model SAMPLESALES has four drill paths: Office Hierarchy, Products Hierararchy, Sales Rep Hierarchy and Time Hierarchy [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy] [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy] [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy] [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy]. Each is set out below with its kind, its levels from the top down, and the presentation hierarchy that report authors are offered. Four presentation hierarchies are listed, one for each drill path [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy] [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy] [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Sales Rep Hierarchy] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy]. A dimension that the presentation list does not name is not offered to report authors in this subject area (the printout's heading for that list; no row identifier).

### Drill path Office Hierarchy

Kind: levels. Levels: 5. Marked as a time dimension: not recorded. Default root level: Dim Offices Total. Business model: SAMPLESALES [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy].

Path, top down: Dim Offices Total (grand total), Company, Organization, Department, Office Detail [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy].

| Level | Level above | Level(s) below | Key column | Keys | Member count as recorded | Shown to report authors as | Evidence |
|---|---|---|---|---|---|---|---|
| 0: Dim Offices Total (grand total) | none recorded (a top level) | "Company" | none recorded | No key is recorded for this level. | 1 | Presentation level 0, "Dim Offices Total". No column shown is recorded for this level. | [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Dim Offices Total] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy.Dim Offices Total] |
| 1: Company | "Dim Offices Total" | "Organization" | "Dim Offices"."Company" | "Company": primary key of the level: not recorded; chronological key: not recorded; used for drill-down: true; made of column(s) "Dim Offices"."Company". "Company Key": primary key of the level: true; chronological key: not recorded; used for drill-down: not recorded; made of column(s) "Dim Offices"."Company Key". | 1 | Presentation level 1, "Company"; shows the column "Company" | [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Company] [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Company.key.Company] [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Company.key.Company Key] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy.Company] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy.Company.0] |
| 2: Organization | "Company" | "Department" | "Dim Offices"."Organization" | "Org Key": primary key of the level: true; chronological key: not recorded; used for drill-down: not recorded; made of column(s) "Dim Offices"."Org Key". "Organization": primary key of the level: not recorded; chronological key: not recorded; used for drill-down: true; made of column(s) "Dim Offices"."Organization". | 1 | Presentation level 2, "Organization"; shows the column "Organization" | [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Organization] [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Organization.key.Org Key] [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Organization.key.Organization] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy.Organization] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy.Organization.0] |
| 3: Department | "Organization" | "Office Detail" | "Dim Offices"."Department" | "Department": primary key of the level: not recorded; chronological key: not recorded; used for drill-down: true; made of column(s) "Dim Offices"."Department". "Dept Key": primary key of the level: true; chronological key: not recorded; used for drill-down: not recorded; made of column(s) "Dim Offices"."Dept Key". | 1 | Presentation level 3, "Department"; shows the column "Department" | [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Department] [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Department.key.Department] [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Department.key.Dept Key] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy.Department] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy.Department.0] |
| 4: Office Detail | "Department" | none recorded (a lowest level) | "Dim Offices"."Office Dsc" | "Office Dsc": primary key of the level: not recorded; chronological key: not recorded; used for drill-down: true; made of column(s) "Dim Offices"."Office Dsc". "Office Key": primary key of the level: true; chronological key: not recorded; used for drill-down: not recorded; made of column(s) "Dim Offices"."Office Key". | 1 | Presentation level 4, "Office Detail"; shows the column "Office Dsc" | [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Office Detail] [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Office Detail.key.Office Dsc] [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Office Detail.key.Office Key] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy.Office Detail] [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy.Office Detail.0] |

Offered to report authors: yes. The presentation hierarchy Office Hierarchy is in the presentation table Dim Offices, with 5 levels [kb:sampleapp::pres::Sample Sales.Dim Offices.Office Hierarchy]. Two keys are recorded on each of the levels Company, Organization, Department and Office Detail; see open question Q29.

### Drill path Products Hierararchy

Kind: levels. Levels: 5. Marked as a time dimension: not recorded. Default root level: Dim Products Total. Business model: SAMPLESALES [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy].

Path, top down: Dim Products Total (grand total), Brand, Line Of Business, Products Type, Product Detail [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy].

| Level | Level above | Level(s) below | Key column | Keys | Member count as recorded | Shown to report authors as | Evidence |
|---|---|---|---|---|---|---|---|
| 0: Dim Products Total (grand total) | none recorded (a top level) | "Brand" | none recorded | No key is recorded for this level. | 1 | Presentation level 0, "Dim Products Total". No column shown is recorded for this level. | [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Dim Products Total] [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy.Dim Products Total] |
| 1: Brand | "Dim Products Total" | "Line Of Business" | "Dim Products"."Brand" | "Brand": primary key of the level: true; chronological key: not recorded; used for drill-down: true; made of column(s) "Dim Products"."Brand". | 1 | Presentation level 1, "Brand"; shows the column "Brand" | [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Brand] [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Brand.key.Brand] [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy.Brand] [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy.Brand.0] |
| 2: Line Of Business | "Brand" | "Products Type" | "Dim Products"."Lob" | "Lob": primary key of the level: true; chronological key: not recorded; used for drill-down: true; made of column(s) "Dim Products"."Lob". | 1 | Presentation level 2, "Line Of Business"; shows the column "Lob" | [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Line Of Business] [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Line Of Business.key.Lob] [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy.Line Of Business] [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy.Line Of Business.0] |
| 3: Products Type | "Line Of Business" | "Product Detail" | "Dim Products"."Type" | "Type": primary key of the level: true; chronological key: not recorded; used for drill-down: true; made of column(s) "Dim Products"."Type". | 1 | Presentation level 3, "Products Type"; shows the column "Type" | [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Products Type] [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Products Type.key.Type] [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy.Products Type] [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy.Products Type.0] |
| 4: Product Detail | "Products Type" | none recorded (a lowest level) | "Dim Products"."Prod Dsc" | "Dim Products Detail_Key": primary key of the level: true; chronological key: not recorded; used for drill-down: true; made of column(s) "Dim Products"."Prod Dsc". "Dim Products Detail_Key1": primary key of the level: not recorded; chronological key: not recorded; used for drill-down: not recorded; made of column(s) "Dim Products"."Prod Key". | 1 | Presentation level 4, "Product Detail"; shows the column "Prod Dsc" | [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Product Detail] [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Product Detail.key.Dim Products Detail_Key] [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Product Detail.key.Dim Products Detail_Key1] [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy.Product Detail] [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy.Product Detail.0] |

Offered to report authors: yes. The presentation hierarchy Products Hierararchy is in the presentation table Dim Products, with 5 levels [kb:sampleapp::pres::Sample Sales.Dim Products.Products Hierararchy]. Two keys are recorded on the level Product Detail; see open question Q29.

### Drill path Sales Rep Hierarchy

Kind: parent-child (value based: the depth is not fixed). Levels: 2. Marked as a time dimension: not recorded. Default root level: Total. Business model: SAMPLESALES [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy].

Path, top down: Total (grand total), Detail [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy].

The parent-child relationships are held in: physical table "EMP_PARENT_CHILD", named by table source "LTS Employee" of logical table "Dim Sales Rep" [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy]. The member, parent, distance and leaf columns of that table are in the section Database table EMP_PARENT_CHILD.

| Level | Level above | Level(s) below | Key column | Keys | Member count as recorded | Shown to report authors as | Evidence |
|---|---|---|---|---|---|---|---|
| 0: Total (grand total) | none recorded (a top level) | "Detail" | none recorded | No key is recorded for this level. | 1 | No presentation level is recorded for this level. | [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy.Total] |
| 1: Detail | "Total" | none recorded (a lowest level) | "Dim Sales Rep"."Employee ID" | "EMP_ID": primary key of the level: true; chronological key: not recorded; used for drill-down: true; made of column(s) "Dim Sales Rep"."Employee ID". | 1 | No presentation level is recorded for this level. | [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy.Detail] [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy.Detail.key.EMP_ID] |

Offered to report authors: yes, but only as a column. The presentation hierarchy Sales Rep Hierarchy is in the presentation table Dim Sales Rep, has 0 levels, and is shown by the column Employee Name [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Sales Rep Hierarchy]. Open question Q28 asks what a report author can do with it.

### Drill path Time Hierarchy

Kind: levels. Levels: 7. Marked as a time dimension: true. Default root level: Dim Time Total. Business model: SAMPLESALES [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy].

Path, top down: Dim Time Total (grand total), Year, Half Year, Quarter, Month, Week, Dim Time Detail [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy].

| Level | Level above | Level(s) below | Key column | Keys | Member count as recorded | Shown to report authors as | Evidence |
|---|---|---|---|---|---|---|---|
| 0: Dim Time Total (grand total) | none recorded (a top level) | "Year" | none recorded | No key is recorded for this level. | 1 | Presentation level 0, "Dim Time Total". No column shown is recorded for this level. | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Dim Time Total] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Dim Time Total] |
| 1: Year | "Dim Time Total" | "Half Year" | "Dim Time"."Per Name Year" | "Per Name Year": primary key of the level: true; chronological key: true; used for drill-down: true; made of column(s) "Dim Time"."Per Name Year". | 2 | Presentation level 1, "Year"; shows the column "Per Name Year" | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Year] [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Year.key.Per Name Year] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Year] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Year.0] |
| 2: Half Year | "Year" | "Quarter" | "Dim Time"."Per Name Half" | "Per Name Half": primary key of the level: true; chronological key: true; used for drill-down: true; made of column(s) "Dim Time"."Per Name Half". | 180 | Presentation level 2, "Half Year"; shows the column "Per Name Half" | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Half Year] [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Half Year.key.Per Name Half] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Half Year] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Half Year.0] |
| 3: Quarter | "Half Year" | "Month" | "Dim Time"."Per Name Qtr" | "Per Name Qtr": primary key of the level: true; chronological key: true; used for drill-down: true; made of column(s) "Dim Time"."Per Name Qtr". | 270 | Presentation level 3, "Quarter"; shows the column "Per Name Qtr" | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Quarter] [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Quarter.key.Per Name Qtr] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Quarter] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Quarter.0] |
| 4: Month | "Quarter" | "Week" | "Dim Time"."Per Name Month" | "Per Name Month": primary key of the level: true; chronological key: true; used for drill-down: true; made of column(s) "Dim Time"."Per Name Month". | 322 | Presentation level 4, "Month"; shows the column "Per Name Month" | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Month] [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Month.key.Per Name Month] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Month] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Month.0] |
| 5: Week | "Month" | "Dim Time Detail" | "Dim Time"."Per Name Week" | "Per Name Week": primary key of the level: true; chronological key: true; used for drill-down: true; made of column(s) "Dim Time"."Per Name Week". | 350 | Presentation level 5, "Week"; shows the column "Per Name Week" | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Week] [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Week.key.Per Name Week] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Week] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Week.0] |
| 6: Dim Time Detail | "Week" | none recorded (a lowest level) | "Dim Time"."Calendar Date" | "Dim Time Detail_Key": primary key of the level: true; chronological key: true; used for drill-down: true; made of column(s) "Dim Time"."Calendar Date". | 365 | Presentation level 6, "Dim Time Detail"; shows the column "Calendar Date" | [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Dim Time Detail] [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy.Dim Time Detail.key.Dim Time Detail_Key] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Dim Time Detail] [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy.Dim Time Detail.0] |

Offered to report authors: yes. The presentation hierarchy Time Hierarchy is in the presentation table Dim Time, with 7 levels [kb:sampleapp::pres::Sample Sales.Dim Time.Time Hierarchy].

## Values set per user or for the whole system

The repository defines one variable that this subject area uses, and this subject area uses ten names that the repository defines in the case of one of them only. The names used and not defined in the repository are listed in the unit without a row identifier.

### PREFERRED_CURRENCY

- Kind: session variable, a value set per user at login [kb:sampleapp::var::PREFERRED_CURRENCY]
- Security mask: `2` [kb:sampleapp::var::PREFERRED_CURRENCY]
- Default value: `'gc1'` [kb:sampleapp::var::PREFERRED_CURRENCY]
- Set by the query of the init block "initBlockPrefCurrency": session: true; enabled: not recorded; refresh period: not recorded [kb:sampleapp::var::init.initBlockPrefCurrency]
- The query of that init block, exactly: `select 'VALUEOF(NQ_SESSION.PREFERED_CURRENCY)' from dual` [kb:sampleapp::var::init.initBlockPrefCurrency]
- Pointed at by (a placeholder of the formula stands for it): logical column "Preferred Currency" (formula) [kb:sampleapp::var::PREFERRED_CURRENCY]
- No run-time value is recorded for this variable (open question Q4).

### Names used in this subject area

| Name | In the repository | Used in | Evidence |
|---|---|---|---|
| `CN_Sample_Sales_Dim_Time` | used by name, not defined in the repository | table that report authors see "Dim Time" | (listed in the unit without a row identifier); open question Q31 |
| `CN_Sample_Sales_Dim_Time_Calendar_Date` | used by name, not defined in the repository | field that report authors see "Calendar Date" of the table "Dim Time" | (listed in the unit without a row identifier); open question Q31 |
| `CN_Sample_Sales_Dim_Time_Per_Name_Half` | used by name, not defined in the repository | field that report authors see "Per Name Half" of the table "Dim Time" | (listed in the unit without a row identifier); open question Q31 |
| `CN_Sample_Sales_Dim_Time_Per_Name_Month` | used by name, not defined in the repository | field that report authors see "Per Name Month" of the table "Dim Time" | (listed in the unit without a row identifier); open question Q31 |
| `CN_Sample_Sales_Dim_Time_Per_Name_Qtr` | used by name, not defined in the repository | field that report authors see "Per Name Qtr" of the table "Dim Time" | (listed in the unit without a row identifier); open question Q31 |
| `CN_Sample_Sales_Dim_Time_Per_Name_Week` | used by name, not defined in the repository | field that report authors see "Per Name Week" of the table "Dim Time" | (listed in the unit without a row identifier); open question Q31 |
| `CN_Sample_Sales_Dim_Time_Per_Name_Year` | used by name, not defined in the repository | field that report authors see "Per Name Year" of the table "Dim Time" | (listed in the unit without a row identifier); open question Q31 |
| `PREFERED_CURRENCY` | used by name, not defined in the repository | init block "initBlockPrefCurrency" | (listed in the unit without a row identifier); open question Q30 |
| `PREFERRED_CURRENCY` | defined in the repository (see above) | logical column "Fact Revenue"."Preferred Currency" | [kb:sampleapp::var::PREFERRED_CURRENCY]; the use is listed in the unit without a row identifier |
| `WEBLANGUAGE` | used by name, not defined in the repository | logical column "Dim Products"."Prod Dsc (Translated)" | (listed in the unit without a row identifier); open question Q8 |

## Security

### Row filters

The repository records no row filter for the table sources of this subject area (listed in the unit without a row identifier).

### Permissions on objects

Each permission below is held by the roles listed in the last column, through its privilege package. Where the printout records no role, the text is repeated as printed.

| Permission | On | Privilege package | Held by | Evidence |
|---|---|---|---|---|
| write | presentation column "Fact Target"."Revenue" | `sampleapp::sec::pkg.PrivPack_4209:18101355661677` | BI Author Role (6D7874D30FD9EC2E7C15CF8DD0C61529AF3BDCAD955E5AD1372E6D902B14F0A9 3FA146A018E99435FCE83B3F7BDDBF5A30BAF7BEF918C3AFAA354A94E310F903) | [kb:sampleapp::sec::obj.ObjPriv_1500:18131355661677.o0] |
| write | presentation column "Fact Target"."Units" | `sampleapp::sec::pkg.PrivPack_4209:18101355661677` | BI Author Role (6D7874D30FD9EC2E7C15CF8DD0C61529AF3BDCAD955E5AD1372E6D902B14F0A9 3FA146A018E99435FCE83B3F7BDDBF5A30BAF7BEF918C3AFAA354A94E310F903) | [kb:sampleapp::sec::obj.ObjPriv_1500:18131355661677.o1] |
| read | presentation column "Fact Target"."Revenue" | `sampleapp::sec::pkg.PrivPack_4209:18141355661677` | no role is recorded in this subject area's database for that privilege package | [kb:sampleapp::sec::obj.ObjPriv_1500:18161355661677.o0] |
| read | presentation column "Fact Target"."Units" | `sampleapp::sec::pkg.PrivPack_4209:18141355661677` | no role is recorded in this subject area's database for that privilege package | [kb:sampleapp::sec::obj.ObjPriv_1500:18161355661677.o1] |
| read | presentation column "Fact Target"."Revenue" | `sampleapp::sec::pkg.PrivPack_4209:18181355661677` | no role is recorded in this subject area's database for that privilege package | [kb:sampleapp::sec::obj.ObjPriv_1500:18201355661677.o0] |
| write | presentation column "Fact Target"."Revenue" | `sampleapp::sec::pkg.PrivPack_4209:18181355661677` | no role is recorded in this subject area's database for that privilege package (open question Q32) | [kb:sampleapp::sec::obj.ObjPriv_1500:18211355661677.o0] |

### Roles that hold a privilege package

- BI Author Role (name in the repository: 6D7874D30FD9EC2E7C15CF8DD0C61529AF3BDCAD955E5AD1372E6D902B14F0A9 3FA146A018E99435FCE83B3F7BDDBF5A30BAF7BEF918C3AFAA354A94E310F903; guid: BIAuthor); query privilege `QueryPriv_4204:18331355753308`; of privilege package `PrivPack_4209:18101355661677`; kind: query_privilege [kb:sampleapp::sec::pkg.PrivPack_4209:18101355661677.q0]

## Reports built on this subject area

The estate has no Web Catalog half, so reports and dashboards were not examined (listed in the unit without a row identifier). Calculations, filters and prompts defined inside reports are unknown (listed in the unit without a row identifier); see open question Q1.

No report is recorded for this subject area in this unit.

## What the export did not capture

**Errors.** None: the extraction recorded no error about an object of this subject area. (listed in the unit without a row identifier)

**Totals.** Computed from the rows of the table unparsed in this subject area's database (listed in the unit without a row identifier):
- kind: all kinds together; rows: 95; occurrences in the source: 1769
- kind: unread_attribute; rows: 78; occurrences in the source: 1674
- kind: unread_element; rows: 15; occurrences in the source: 91
- kind: unread_text; rows: 2; occurrences in the source: 4

**Source content that no table holds, by kind of gap and kind of object, over the whole estate.** The table unparsed; no row identifier (listed in the unit without a row identifier). A row is one attribute, element or text of one kind of object; its occurrences are how often it is in the source over the whole estate, not only in this subject area. In "What was not read", each entry is followed by how often it occurs.

| Kind of gap | Kind of object | Rows (identifiers included) | Occurrences in all | What was not read | Evidence |
|---|---|---|---|---|---|
| unread_attribute | Dimension | 7 | 179 | LogicalLevel@isFDUC (x22); LogicalLevel@levelConst (x22); RefLogicalColumn@logicalColumnRef (x34); RefLogicalLevel@logicalLevelRef (x1) | no row identifier |
| unread_attribute | Group | 4 | 14 | Group@displayName (x5); Group@guid (x5); RefGroup@groupRef (x2) | no row identifier |
| unread_attribute | InitBlock | 5 | 9 | DBMapItem@name (x2); InitBlock@connectionPoolRef (x2); InitBlock@isRowWiseInit (x1); RefVariable@variableRef (x2) | no row identifier |
| unread_attribute | LogicalTable | 13 | 177 | LogicalColumn@isDerived (x2); MeasureDefn@isCommutative (x13); RefLogicalTableSource@logicalTableSourceRef (x17); RefObject@objectTypeId (x19) | no row identifier |
| unread_attribute | LogicalTableSource | 12 | 894 | RefObject@objectTypeId (x206) | no row identifier |
| unread_attribute | ObjectPrivilege | 3 | 22 | RefObject@objectTypeId (x8) | no row identifier |
| unread_attribute | PhysicalTable | 10 | 89 | PhysicalColumn@lastUpdated (x2); PhysicalColumn@rowCount (x2); PhysicalTable@cacheExpiry (x1); PhysicalTable@iconIndex (x4); PhysicalTable@isCacheable (x4); PhysicalTable@lastUpdated (x4); PhysicalTable@rowCount (x4) | no row identifier |
| unread_attribute | PresentationCatalog | 4 | 26 | PresentationCatalog@hasDispDescription (x3); PresentationCatalog@hasDispName (x3); RefPresentationTable@presentationTableRef (x10) | no row identifier |
| unread_attribute | PresentationHierarchy | 6 | 87 | PresentationHierarchy@hasDispDescription (x5); PresentationHierarchy@hasDispName (x5); PresentationLevel@containerRef (x20); PresentationLevel@hasDispDescription (x20); PresentationLevel@hasDispName (x20) | no row identifier |
| unread_attribute | PresentationTable | 6 | 148 | PresentationColumn@hasDispDescription (x59); PresentationColumn@hasDispName (x59); PresentationTable@hasDispDescription (x10); PresentationTable@hasDispName (x10); RefPresentationHierarchy@presentationHierarchyRef (x5) | no row identifier |
| unread_attribute | PrivilegePackage | 2 | 4 | PrivilegePackage@userRef (x3); QueryPrivilegeMapping@databaseRef (x1) | no row identifier |
| unread_element | Dimension | 4 | 54 | RefLogicalColumn (x34); RefLogicalColumns (x18); RefLogicalLevel (x1); RefPreferredDrillDown (x1) | no row identifier |
| unread_element | Group | 3 | 6 | Description (x2); RefChildGroups (x2); RefGroup (x2) | no row identifier |
| unread_element | InitBlock | 4 | 8 | DBMapItem (x2); RefVariable (x2); RefVariables (x2); Value (x2) | no row identifier |
| unread_element | PresentationCatalog | 2 | 13 | RefPresentationTable (x10); RefTables (x3) | no row identifier |
| unread_element | PresentationTable | 2 | 10 | RefHierarchies (x5); RefPresentationHierarchy (x5) | no row identifier |
| unread_text | Group | 1 | 2 | Description#text (x2) | no row identifier |
| unread_text | InitBlock | 1 | 2 | Value#text (x2) | no row identifier |

**Identifiers that were not read, while the content of their elements is read.** No row identifier. They are counted in the totals above. Each is only an internal identifier or internal name of an element whose content the Knowledge Base holds, so no meaning is missing; they are not reported as content that was not read.

| Attribute | Identifier of (occurrences as printed) | Evidence |
|---|---|---|
| @mdsid | AggrRule (x13); ComplexJoin (x4); Expr (x116); FragmentContent (x17); GroupBy (x17); LogicalColumnExpr (x95); LogicalComplexJoin (x9); LogicalKey (x32); MeasureDefn (x13); ObjectPrivilege (x6); PhysicalForeignKey (x18); PhysicalKey (x14); WhereClause (x17) | no row identifier |
| @name | Expr (x116); FragmentContent (x17); GroupBy (x17); LogicalColumnExpr (x95); MeasureDefn (x13); WhereClause (x17) | no row identifier |
| @refId | RefColumn (x36); RefGroup (x2); RefLogicalColumn (x70); RefLogicalLevel (x18); RefLogicalTableSource (x17); RefObject (x234); RefPresentationColumn (x17); RefPresentationHierarchy (x5); RefPresentationTable (x10); RefVariable (x2) | no row identifier |

**What was left out of this subject area's database (the manifest).** No row identifier. An "unmodelled_type" is a whole type of object that has no reader: nothing of such an object is in the Knowledge Base, and its count is of objects. For the other kinds the count is of occurrences.
- errors of the estate that are not about an object of this subject area: 0
- rows of unparsed about whole object types or files with no reader, or about kinds of object this subject area does not hold: 15 (15 unmodelled_type); left out per kind | object type | rows | occurrences: (exactly as extracted, between fence lines below: block 1)
- rows that are here only so that a reference from another row resolves (for example the table at the far end of a join): 0

| Kind | Object type | Rows | Occurrences | Evidence |
|---|---|---|---|---|
| unmodelled_type | LogicalSourceFolder | 11 | 11 | no row identifier |
| unmodelled_type | QueryPrivilege | 1 | 1 | no row identifier |
| unmodelled_type | User | 3 | 3 | no row identifier |

## Observations across sections

- The overview counts 7 business tables described (section What report authors see; no row identifier), and the presentation table Dim Offices shows the business table Dim Offices through its field Area Name [kb:sampleapp::pres::Sample Sales.Dim Offices.Area Name].
- The source "SAMP_REVENUE_F" of Fact Revenue maps the field Sales Employee Key from its column EMPLOYEE_KEY [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map13]; the foreign key SAMP_REVENUE_F_FKey#4 runs from the database table SAMP_REVENUE_F, column EMPLOYEE_KEY, to MEMBER_KEY of EMP_PARENT_CHILD (section Database table EMP_PARENT_CHILD; no row identifier).
- The source SAMP_OFFICES_D of Dim Offices has the level of detail GROUPBYLEVEL("SAMPLESALES"."Office Hierarchy"."Office Detail") [kb:sampleapp::bmm::SAMPLESALES.Dim Offices.src.SAMP_OFFICES_D]; the drill path "Office Hierarchy" is named in the drill-path units [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy].
- The logical column Prod Dsc (Translated) of Dim Products has a formula that reads the column PROD_DESC of the business table "Dim Products (Translated)" [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Dsc (Translated)]; the logical column PROD_DESC is mapped from the database column SAMP_PRODUCTS_D_TRANSLATION.PROD_DESC, VARCHAR precision 50 [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).src.SAMP_PRODUCTS_D_TRANSLATION#map1].
- The source "LTS Employee" of Dim Sales Rep is recorded at the level of detail GROUPBYLEVEL("SAMPLESALES"."Sales Rep Hierarchy"."Detail") [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee]; the source "SAMP_REVENUE_F" of Fact Revenue names the drill path "Sales Rep Hierarchy" in its level of detail [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F].
- The source "LTS Time Day" of Dim Time names the level "Dim Time Detail" of the drill path "Time Hierarchy" [kb:sampleapp::bmm::SAMPLESALES.Dim Time.src.LTS Time Day]; the source SAMP_REVENUE_F of Fact Revenue also names "Time Hierarchy" in its level of detail [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F].
- The column REVENUE of SAMP_REVENUE_A is mapped by "Fact Revenue"."Revenue (GBP)", "Fact Revenue"."Revenue (EUR)" and "Fact Revenue"."Revenue (INR)", among others [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.REVENUE]; the column REVENUE of SAMP_REVENUE_A_YR is mapped by "Fact Revenue"."Revenue" [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR.REVENUE].

## Findings

### F2. The level of detail of the sources of Fact Revenue names a drill path "Products Hierararchy": a possible misspelling
Kind: possible misspelling
Found in: table-01-fact-revenue
What the export shows: the level of detail of the source "SAMP_REVENUE_F" names the drill paths "Sales Rep Hierarchy", "Time Hierarchy", "Office Hierarchy" and "Products Hierararchy" [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F]; the level of detail of the source "Aggregate Revenue" names "Products Hierararchy" [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue].
Why it may matter: the drill path is spelt "Hierararchy" in these two sources, while the other drill paths named here end in "Hierarchy" (see finding F5).
How to check: in the OBIEE Administration Tool, open the drill path that these levels of detail name and compare its name with the spelling in the level of detail of each source.
Closing:

### F3. The level of detail of the source SAMP_TARGETS_F names "Products Hierararchy": a possible misspelling of the same name
Kind: a name one letter away from another name
Found in: table-02-fact-target
What the export shows: the level of detail of the source SAMP_TARGETS_F names "Products Hierararchy" [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F]; the drill path of the subject area is named "Products Hierararchy" [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy] (section Drill paths).
Why it may matter: the two sides carry the same spelling, so the doubt is whether that spelling is the one intended (see finding F5).
How to check: in the OBIEE Administration Tool, compare the name of the drill path with the level of detail of the source SAMP_TARGETS_F of Fact Target.
Closing:

### F4. Fact Revenue and Fact Target are at different multiplicities in their joins to Dim Time and Dim Offices: a possible inconsistency
Kind: multiplicity of one table differs between its joins
Found in: joins
What the export shows: "Fact Revenue" is (0..n) in its join with Dim Time [kb:sampleapp::bmm::joins.Relationship_2004:11091353928666] and (n..n) in its join with Dim Offices [kb:sampleapp::bmm::joins.Relationship_2004:2111353851711]; "Fact Target" is (0..n) in its join with Dim Time [kb:sampleapp::bmm::joins.Relationship_2004:11061353928600] and (n..n) in its join with Dim Offices [kb:sampleapp::bmm::joins.Relationship_2004:2301353851711].
Why it may matter: the same fact table is recorded with two different multiplicities, which a person may need to decide on before the joins are rebuilt.
How to check: in the OBIEE Administration Tool, open the four joins named here and compare their multiplicities with the keys of Dim Time and Dim Offices.
Closing:

### F5. The drill path "Products Hierararchy" differs in its ending from the other drill paths: a possible misspelling
Kind: possible misspelling
Found in: hierarchies
What the export shows: the drill path is named "Products Hierararchy" [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy], while the drill paths "Office Hierarchy", "Sales Rep Hierarchy" and "Time Hierarchy" end in "Hierarchy" [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy] [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy] [kb:sampleapp::bmm::SAMPLESALES.Time Hierarchy].
Why it may matter: a drill path named with a different spelling may not be the one that the levels of detail of the sources name.
How to check: in the OBIEE Administration Tool, list the drill paths of the business model SAMPLESALES and confirm the intended spelling of the product drill path.
Closing:

### F6. The query of the init block initBlockPrefCurrency names PREFERED_CURRENCY, while the repository defines PREFERRED_CURRENCY: a possible misspelling
Kind: possible misspelling
Found in: variables
What the export shows: the repository defines the variable PREFERRED_CURRENCY [kb:sampleapp::var::PREFERRED_CURRENCY]; the query of the init block "initBlockPrefCurrency" reads `select 'VALUEOF(NQ_SESSION.PREFERED_CURRENCY)' from dual` [kb:sampleapp::var::init.initBlockPrefCurrency], and PREFERED_CURRENCY, with one R, is listed as used by name and not defined in the repository (section Values set per user or for the whole system; no row identifier).
Why it may matter: if the query was meant to set PREFERRED_CURRENCY, no value may be set for that variable (open question Q30).
How to check: in the OBIEE Administration Tool, open the init block initBlockPrefCurrency and check its query and its variable target. Then log in as a report author and run select VALUEOF(NQ_SESSION.PREFERRED_CURRENCY) from "Sample Sales" where OBIEE lets you issue logical SQL, and bring back the value.
Closing:

## Closed findings

### F1. Revenue (EUR), Revenue (GBP) and Revenue (INR) are multiplied in one source and not in the other: a possible inconsistency
Kind: same measure mapped differently in two sources
Found in: table-01-fact-revenue
What the export shows: Revenue (EUR) is the database column REVENUE multiplied by 0.76 in the source "SAMP_REVENUE_F" [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map15] and the column REVENUE with no multiplication in the source "Aggregate Revenue" [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map8]; Revenue (GBP) is multiplied by 0.62 in "SAMP_REVENUE_F" [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map14] and not in "Aggregate Revenue" [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map7]; Revenue (INR) is multiplied by 54.68 in "SAMP_REVENUE_F" [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.SAMP_REVENUE_F#map16] and not in "Aggregate Revenue" [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.src.Aggregate Revenue#map9].
Why it may matter: a query on one of these measures can be answered from either source (open question Q6), so the figure may depend on which source is used.
How to check: in the OBIEE Administration Tool, open the logical table Fact Revenue and compare the mapping of each measure in the two sources. Then ask the owner of the figures which multipliers are intended. Open question Q3 asks the same.
Closed: 2026-12-11
Resolution: it is a typing mistake in the repository and will be corrected before migration

## Open questions

These are the points the export could not settle. Each says how to find the answer and ends with an empty answer line. Write the answer on that line, or tell the agent; the document will then be updated.
### Q1. How many reports and dashboards are built on the subject area Sample Sales, and what are they?
Raised in: overview
Why it matters: the printout counts 0 reports built on the subject area and 0 dashboards placing them (counted). It also states that the estate has no Web Catalog half, so reports and dashboards were not examined (from the manifest; no row identifier). As recorded, the 0 counts cannot be read as none.
Assumed meanwhile: nothing. The 0 counts are stated as printed, with the statement that reports and dashboards were not examined beside them; no report or dashboard is named.
How to get the answer: extract the Web Catalog half of the estate sampleapp, if it can be extracted. Then bring back the number of reports and dashboards that place the subject area Sample Sales, with the name and folder of each.
Answer:

### Q2. What value does the session variable CN_Sample_Sales_Dim_Time hold for a report author at run time, and what name does that give the presentation table Dim Time?
Raised in: overview
Why it matters: the name shown to users for the presentation table Dim Time is, as recorded, the formula `VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time)`. The printout gives no value for the session variable, so the name a report author sees cannot be stated.
Assumed meanwhile: nothing. The formula is quoted exactly in the section; no value and no name is stated.
How to get the answer: log in to OBIEE as a report author, run select VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time) from "Sample Sales" where OBIEE lets you issue logical SQL, and bring back the value. Then bring back the name the report author sees for the presentation table Dim Time. In the OBIEE Administration Tool, look for the variable CN_Sample_Sales_Dim_Time in the repository, and bring back its definition, or say that the repository does not define it.
See also: table-07-dim-time, the other five session variables that give the display names of the fields of Dim Time.
Answer:

### Q3. Where do the multipliers 0.76, 0.62 and 54.68 in the source "SAMP_REVENUE_F" come from, and which of the two mappings of Revenue (EUR), Revenue (GBP) and Revenue (INR) is meant?
Raised in: table-01-fact-revenue
Why it matters: In the source "SAMP_REVENUE_F" the measures Revenue (EUR), Revenue (GBP) and Revenue (INR) are the database column REVENUE multiplied by 0.76, 0.62 and 54.68. In the source "Aggregate Revenue" the same three measures are mapped from the database column REVENUE of SAMP_REVENUE_A with no multiplication. Where the three numbers come from is not recorded, and the two sources define the same measures in two different ways.
Assumed meanwhile: nothing. Both mappings are described exactly as recorded, and no currency meaning is stated.
How to get the answer: In the OBIEE Administration Tool, open the business table "Fact Revenue" and bring back the mapping of Revenue (EUR), Revenue (GBP) and Revenue (INR) in the source "SAMP_REVENUE_F" and in the source "Aggregate Revenue". Then run these two queries against the schema SAMPLESALES and bring back both totals: select sum(REVENUE) from SAMP_REVENUE_A, and select sum(REVENUE) from SAMP_REVENUE_F. For the numbers 0.76, 0.62 and 54.68, bring back the rate table or document they were taken from, if there is one, and the date they applied.
Answer:

### Q4. What value does PREFERRED_CURRENCY hold for a user at run time, and what do 'gc1', 'gc2' and 'gc3' stand for?
Raised in: table-01-fact-revenue
Why it matters: The field "Preferred Currency" is a formula, calculated from other logical objects. It reads PREFERRED_CURRENCY through VALUEOF(NQ_SESSION.PREFERRED_CURRENCY) and names the measures Revenue, Revenue (EUR) and Revenue (GBP). The value a user holds at run time, and what the values 'gc1', 'gc2' and 'gc3' stand for, are not recorded in this unit.
Assumed meanwhile: nothing. The formula is quoted exactly in the section; no run-time value is stated.
How to get the answer: Log in to OBIEE as a report author, run this statement where OBIEE lets you issue logical SQL, and bring back the value: select VALUEOF(NQ_SESSION.PREFERRED_CURRENCY) from "Sample Sales". If the user's own settings offer a currency choice, change it, log out and in, run the statement again, and bring back the new value. Also bring back the list of choices offered, and the document, if there is one, that says what 'gc1', 'gc2' and 'gc3' stand for.
Answer:

### Q5. What query is the table source "FactCrossJoin" kept as in the repository, and what does the measure Preserve hold?
Raised in: table-01-fact-revenue
Why it matters: The measure Preserve is mapped only from the source "FactCrossJoin", which the repository keeps as a query of type select, not as a database table. No query text for it is recorded in this unit, and the meaning of the measure Preserve is not recorded either.
Assumed meanwhile: nothing. The mapping and the rule MAX are described exactly as recorded.
How to get the answer: In the OBIEE Administration Tool, open the business table "Fact Revenue", open its source "FactCrossJoin" and bring back the query it holds, exactly as written. Then, if OBIEE lets you, run that query against the schema SAMPLESALES and bring back its column names and the first ten rows, and bring back any description the repository holds for the measure Preserve.
Answer:

### Q6. Which table source of "Fact Revenue" does OBIEE use when more than one of them can answer a query, given that only the source "Aggregate Revenue" has a priority group recorded?
Raised in: table-01-fact-revenue
Why it matters: Five table sources are declared for Fact Revenue. The priority group is 1 for "Aggregate Revenue" and not recorded for the other four. Revenue and Units are each mapped in four of the five sources. Which source a query uses when two or more can answer it is not recorded in this unit.
Assumed meanwhile: nothing. The priority groups are stated as printed.
How to get the answer: In the OBIEE Administration Tool, open the business table "Fact Revenue" and bring back the priority group and the level of detail of each of its five table sources. Then run one report that shows Units and one that shows Revenue, and, from the query log where OBIEE keeps one, bring back which physical table each one reads.
See also: table-07-dim-time, the two table sources of Dim Time, which have no priority group recorded.
Answer:

### Q7. What do the measures Revenue and Units of the business table Fact Target hold?
Raised in: table-02-fact-target
Why it matters: Revenue is mapped from the database column SAMP_TARGETS_F.REVENUE [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#map3] and Units from SAMP_TARGETS_F.UNITS [kb:sampleapp::bmm::SAMPLESALES.Fact Target.src.SAMP_TARGETS_F#map4]. The business table is named "Fact Target". No description of either measure is recorded in the export, so what the figures are is not recorded.
Assumed meanwhile: nothing. Both mappings and the summary rule for each measure are quoted in the section; no meaning is stated.
How to get the answer: In the OBIEE Administration Tool, open the business table Fact Target and bring back any description recorded for it and for the measures Revenue and Units. Then run this query against the schema SAMPLESALES and bring back the rows: select REVENUE, UNITS, BILL_MTH_KEY, OFFICE_KEY, PROD_KEY from SAMP_TARGETS_F where rownum <= 10
Answer:

### Q8. What value does WEBLANGUAGE hold for a user at run time, and which text does "Prod Dsc (Translated)" show for that value?
Raised in: table-04-dim-products
Why it matters: the logical column Prod Dsc (Translated) is a formula that calls VALUEOF(NQ_SESSION.WEBLANGUAGE) [kb:sampleapp::bmm::SAMPLESALES.Dim Products.Prod Dsc (Translated)]. This unit's printout states no run-time value for WEBLANGUAGE, so it is not recorded which translation of a product a user gets.
Assumed meanwhile: nothing. The formula is quoted exactly in the section; no run-time value and no translated text is stated.
How to get the answer: in the OBIEE Administration Tool, find the session variable WEBLANGUAGE and bring back its default and the query that sets it, if one is recorded. Then log in as a report author, run select VALUEOF(NQ_SESSION.WEBLANGUAGE) from "Sample Sales" where OBIEE lets you issue logical SQL, and bring back the value. Then run select "Dim Products"."Prod Key", "Dim Products"."Prod Dsc (Translated)" from "Sample Sales" for three products, and bring back the text shown for each.
Answer:

### Q9. Which LANG_ID value is used at run time to choose the translated text of a product, and how is it set?
Raised in: table-05-dim-products-translated
Why it matters: the business table "Dim Products (Translated)" has the columns LANG_ID, PROD_DESC and PROD_KEY, and its key PK_PROD_TRANS1 is made of PROD_KEY and LANG_ID [kb:sampleapp::bmm::SAMPLESALES.Dim Products (Translated).key.PK_PROD_TRANS1]. The printout does not state which LANG_ID value a user's query reads, so it is not recorded which translation of a product is shown.
Assumed meanwhile: nothing. The key and the mapping of LANG_ID are described exactly as recorded; no language is stated.
How to get the answer: in the OBIEE Administration Tool, open the physical table SAMP_PRODUCTS_D_TRANSLATION and bring back the rows that exist for one product, with their LANG_ID values, by running select LANG_ID, PROD_KEY, PROD_DESC from SAMP_PRODUCTS_D_TRANSLATION where rownum <= 10 against the schema SAMPLESALES. Then bring back the value of the session variable WEBLANGUAGE that selects a row, as in question Q8, and say which LANG_ID it matches.
Answer:

### Q10. What does the field Distance hold, and what do the rows of the closure table EMP_PARENT_CHILD stand for?
Raised in: table-06-dim-sales-rep
Why it matters: the field "Distance" of the business table Dim Sales Rep is mapped from the database column EMP_PARENT_CHILD.DISTANCE in the source "LTS Employee" [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#map4]. The source joins EMP_PARENT_CHILD to EMPLOYEE on ANCESTOR_KEY and EMP_ID [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee#table1.join0], and the printout calls EMP_PARENT_CHILD its closure table [kb:sampleapp::bmm::SAMPLESALES.Dim Sales Rep.src.LTS Employee]. The export records the mapping and the join, but not what a value of DISTANCE, or a row of the closure table, stands for.
Assumed meanwhile: nothing. The mapping and the join are described exactly as recorded, and no meaning of Distance is stated.
How to get the answer: in the OBIEE Administration Tool, open the logical column Distance of the business table Dim Sales Rep and check that it is mapped from the column DISTANCE of EMP_PARENT_CHILD in the source "LTS Employee". Then, where OBIEE lets you issue logical SQL, run a query that shows Employee ID, Employee Name and Distance for a few employees, and bring back the rows. Then, in the schema SAMPLESALES, select the rows of EMP_PARENT_CHILD for the same employees and bring them back, together with any document in the database or in the estate that says what DISTANCE counts, and the date it applies from.
Answer:

### Q11. Which primary key and which nullable settings does the database hold for the table EMPLOYEE?
Raised in: dbtable-01-employee
Why it matters: the repository records one key, EMP_ID, on EMPLOYEE and does not say whether it is the primary key. The export writes nullable for EMP_ID as "not stated" and for EMP_NAME, MANAGER_ID and OFFICE_ID as true, and it writes nullable only when it is true, so neither the file nor the repository shows whether the database itself declares any of these columns as not nullable.
Assumed meanwhile: nothing. The key and the nullable settings are described exactly as recorded, and no primary key and no constraint is stated.
How to get the answer: In the database, look at the table EMPLOYEE in the schema SAMPLESALES and bring back its primary key, if one is defined, and the columns that make it up; then, for each of EMP_ID, EMP_NAME, MANAGER_ID and OFFICE_ID, bring back whether the database declares it as not nullable. Then in the OBIEE Administration Tool, open the physical table EMPLOYEE in the schema xe.SAMPLESALES, bring back the key it lists and whether that key is recorded as primary, and set the two results side by side.
Answer:

### Q12. What do the values of the column IS_LEAF hold, and what does each value mean?
Raised in: dbtable-02-emp-parent-child
Why it matters: the printout names IS_LEAF as the leaf-flag column of the table EMP_PARENT_CHILD [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD], and states no values for it and no meaning for them. The column is mapped by no field of this subject area [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD.IS_LEAF].
Assumed meanwhile: nothing. The column is described only by its name, its type and its mapping, as recorded.
How to get the answer: against the schema SAMPLESALES, run select IS_LEAF, count(*) from EMP_PARENT_CHILD group by IS_LEAF and bring back the result. Then look for any description or document that defines the flag, and bring back its text, if one exists.
Answer:

### Q13. Which database object does the physical table SAMP_OFFICES_D stand for: a table, a view or a query, and under what name?
Raised in: dbtable-04-samp-offices-d
Why it matters: the export records no SQL and no separate object name for the physical table SAMP_OFFICES_D; the repository knows it only by its name. The export does not say which object in the database holds its ten columns.
Assumed meanwhile: nothing. The section describes the table by its name and columns only.
How to get the answer: in the OBIEE Administration Tool, open the physical table SAMP_OFFICES_D under xe.SAMPLESALES and note whether an object name or a query is given for its database type. Then, in the database, run select owner, object_name, object_type from all_objects where object_name = 'SAMP_OFFICES_D' and bring back the rows. Also run select column_name, data_type from all_tab_columns where table_name = 'SAMP_OFFICES_D' and bring back the rows, to compare them with the ten columns in the section.
Answer:

### Q14. Is the key SAMP_OFFICES_D_Key the primary key of the table, and which of its key columns may be left empty?
Raised in: dbtable-04-samp-offices-d
Why it matters: the repository does not say whether a physical key is the primary key. The key is made of the column OFFICE_KEY. The four DOUBLE columns COMPANY_KEY, DEPT_KEY, OFFICE_KEY and ORG_KEY show nullable "not stated", and the export records nullable only when it is true, so the export does not say whether they may be empty.
Assumed meanwhile: nothing. "Not stated" and "does not say" are kept as printed.
How to get the answer: in the OBIEE Administration Tool, open the physical table SAMP_OFFICES_D and its key SAMP_OFFICES_D_Key, and note whether the key is marked as a primary key. Then, in the database, run select constraint_name, constraint_type, column_name from all_cons_columns where table_name = 'SAMP_OFFICES_D' and bring back the rows. Also run select column_name, nullable from all_tab_columns where table_name = 'SAMP_OFFICES_D' and bring back the rows.
Answer:

### Q15. Is SAMP_PRODUCTS_D_Key the primary key of the database table SAMP_PRODUCTS_D, and can its column PROD_KEY hold empty values?
Raised in: dbtable-05-samp-products-d
Why it matters: The repository declares the key SAMP_PRODUCTS_D_Key on PROD_KEY, and four foreign keys of this subject area point at exactly that column. The repository does not say whether the key is the primary key, and the nullable setting of PROD_KEY is "not stated": neither the file nor the repository proves whether the database allows empty values.
Assumed meanwhile: nothing. The key and its columns are described exactly as recorded, and no primary key or empty-value rule is stated.
How to get the answer: In the database, in the schema SAMPLESALES, look at the table SAMP_PRODUCTS_D and bring back whether a primary key is defined on it, which columns that key covers, and whether the column PROD_KEY allows empty values. If the database shows no such key, bring back that too.
Answer:

### Q16. Which database object does the physical table SAMP_PRODUCTS_D stand for?
Raised in: dbtable-05-samp-products-d
Why it matters: The repository records no SQL and no separate object name for the table; it is known only by the name SAMP_PRODUCTS_D in xe.SAMPLESALES. The same doubt as open question Q13, for SAMP_OFFICES_D, applies to this table.
Assumed meanwhile: nothing. The table is described by the name the repository gives it, and no object name or query is stated.
How to get the answer: In the OBIEE Administration Tool, open the physical table SAMP_PRODUCTS_D and bring back the object name or query it shows for the database type in use. Then, in the database, check the schema SAMPLESALES for a table, view or query of that name and bring back what it is.
Answer:

### Q17. Is PK_PROD_TRANS1 the primary key of SAMP_PRODUCTS_D_TRANSLATION in the database, and may LANG_ID or PROD_KEY hold an empty value?
Raised in: dbtable-06-samp-products-d-translation
Why it matters: The repository lists the key PK_PROD_TRANS1 on LANG_ID and PROD_KEY and does not say whether it is the primary key [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.key.PK_PROD_TRANS1]. The nullable setting of LANG_ID, PROD_DESC and PROD_KEY is "not stated" [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.LANG_ID] [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.PROD_DESC] [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION.PROD_KEY].
Assumed meanwhile: nothing. The key and the nullable settings are described exactly as recorded.
How to get the answer: In the database, in the schema SAMPLESALES, look at the constraints on the table SAMP_PRODUCTS_D_TRANSLATION and bring back whether PK_PROD_TRANS1 is a primary key and which columns it covers. Then run select count(*) from SAMPLESALES.SAMP_PRODUCTS_D_TRANSLATION where LANG_ID is null or PROD_KEY is null and bring back the count. In the OBIEE Administration Tool, open the physical table SAMP_PRODUCTS_D_TRANSLATION under xe and bring back its key PK_PROD_TRANS1 and the nullable setting of each column, if the tool shows one.
Answer:

### Q18. Does the database table SAMP_REVENUE_A have a primary key, and which column or columns identify a row in it?
Raised in: dbtable-07-samp-revenue-a
Why it matters: the repository records no key for SAMP_REVENUE_A [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A]. Its five columns are listed without a key, and its two foreign keys leave the table from BILL_MTH_KEY and PROD_KEY (no row identifier). As recorded, nothing in the repository says which column(s) identify a row, and a table built from this one would need to know.
Assumed meanwhile: nothing. The section states that no key is recorded and names no key column.
How to get the answer: in the OBIEE Administration Tool, open the physical table SAMP_REVENUE_A in the database xe.SAMPLESALES and look at the keys it lists. Then run this query against the database and bring back every row it returns, with the constraint type and the column: select c.constraint_type, cc.column_name from all_constraints c join all_cons_columns cc on c.constraint_name = cc.constraint_name and c.owner = cc.owner where c.owner = 'SAMPLESALES' and c.table_name = 'SAMP_REVENUE_A'.
Answer:

### Q19. Which database object stands for SAMP_REVENUE_A_MTH, and which of its columns identify a row?
Raised in: dbtable-08-samp-revenue-a-mth
Why it matters: the export records for SAMP_REVENUE_A_MTH no SQL, no separate object name and no key, and the table has 4 columns, all mapped by Fact Revenue [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_MTH]. Without the object name or a key, the export does not say which database object the table is or what identifies a row in it.
Assumed meanwhile: nothing. The table is described with no object name and no key, as the export records them.
How to get the answer: in the OBIEE Administration Tool, open the physical table SAMP_REVENUE_A_MTH in the database xe.SAMPLESALES and bring back the object name or query it shows for the database type in use, and any key it defines with its columns and whether it is the primary key. Then, in the database itself, look at the table SAMP_REVENUE_A_MTH in the schema SAMPLESALES and bring back its primary key constraint, if one exists, and the columns it is made of.
Answer:

### Q20. Which columns identify a row of the database table SAMP_REVENUE_A_YR, since the repository declares no key for it?
Raised in: dbtable-09-samp-revenue-a-yr
Why it matters: the repository lists 4 columns for SAMP_REVENUE_A_YR [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A_YR] and declares no key for it, so nothing in the repository says which column(s) identify a row. Someone who builds the new table from it needs to know this.
Assumed meanwhile: nothing. The table is described with no key, as the repository records it; no row identifier is stated.
How to get the answer: In the OBIEE Administration Tool, open the physical table SAMP_REVENUE_A_YR under the database xe and the schema SAMPLESALES, and bring back any keys it lists. Then run select count(*) from SAMP_REVENUE_A_YR against the schema SAMPLESALES and bring back the number of rows. For each column in turn (BILL_YEAR_KEY, DISCNT_VALUE, REVENUE, UNITS), run select count(distinct COLUMN) from SAMP_REVENUE_A_YR and bring back the count. Say which column, or which combination of columns, gives the same count as the number of rows.
Answer:

### Q21. Which columns of SAMP_REVENUE_F identify a row in the database, and may EMPLOYEE_KEY be empty?
Raised in: dbtable-10-samp-revenue-f
Why it matters: The repository declares keys: 0 for the table [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F], so nothing in the repository says which column(s) identify a row. Its column EMPLOYEE_KEY is type INT with nullable: not stated [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_F.EMPLOYEE_KEY], and it is the from column of the foreign key SAMP_REVENUE_F_FKey#4 (no row identifier; see the section Database table SAMP_REVENUE_F, foreign keys and joins).
Assumed meanwhile: nothing. No key and no nullable setting is stated beyond the printed "not recorded" and "not stated".
How to get the answer: In the OBIEE Administration Tool, open the physical table SAMP_REVENUE_F and bring back any key defined on it with its columns, and the nullable setting of the column EMPLOYEE_KEY. Then, in the database, against the schema SAMPLESALES, run select count(*) from SAMP_REVENUE_F where EMPLOYEE_KEY is null and bring back the number. If the database holds a primary key on this table, bring back its columns as well.
Answer:

### Q22. Which column or columns identify a row of the database table SAMP_TARGETS_F, and is a key defined for it in the database?
Raised in: dbtable-11-samp-targets-f
Why it matters: No key is recorded for SAMP_TARGETS_F, so the export does not say which column or columns identify a row. Its three foreign keys, SAMP_TARGETS_F_FKey, SAMP_TARGETS_F_FKey#1 and SAMP_TARGETS_F_FKey#2, start from BILL_MTH_KEY, OFFICE_KEY and PROD_KEY, and all five of its columns are recorded as nullable: true.
Assumed meanwhile: nothing. The section states that no key is recorded and gives no identifying column.
How to get the answer: In the database, look at the table SAMP_TARGETS_F in the schema SAMPLESALES and bring back every primary key or unique constraint it has, with its columns. Then run this query against the schema and bring back the count: select count(*) from SAMP_TARGETS_F where BILL_MTH_KEY is null or OFFICE_KEY is null or PROD_KEY is null.
Answer:

### Q23. Is SAMP_TIME_DAY_D_Key the primary key of SAMP_TIME_DAY_D, and may CALENDAR_DATE be empty?
Raised in: dbtable-12-samp-time-day-d
Why it matters: the key SAMP_TIME_DAY_D_Key is made of the column CALENDAR_DATE [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.key.SAMP_TIME_DAY_D_Key]; the repository does not say whether the key is the primary key, and the nullable setting of CALENDAR_DATE is "not stated" [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_DAY_D.CALENDAR_DATE]. One foreign key, SAMP_REVENUE_F_FKey#3, points at this column from the database table SAMP_REVENUE_F, column BILL_DAY_DT. As recorded, it cannot be said whether a row of SAMP_TIME_DAY_D can have no value in CALENDAR_DATE.
Assumed meanwhile: nothing. The key and the nullable setting are described exactly as recorded, and no primary key is stated.
How to get the answer: In the OBIEE Administration Tool, open the physical table SAMP_TIME_DAY_D in the schema SAMPLESALES and look at its key SAMP_TIME_DAY_D_Key and its column CALENDAR_DATE. Bring back whether the key is marked as the primary key, and whether the column is marked as nullable. Then run this statement against the schema SAMPLESALES and bring back the number it returns: select count(*) from SAMP_TIME_DAY_D where CALENDAR_DATE is null. If the database itself can be queried for its constraints on SAMP_TIME_DAY_D, bring back the primary key and not-null constraints it holds on that table.
Answer:

### Q24. Which database object stands for SAMP_TIME_MTH_D?
Raised in: dbtable-13-samp-time-mth-d
Why it matters: The repository records no SQL and no separate object name for SAMP_TIME_MTH_D (listed in the unit without a row identifier), so the export does not show which database object the table stands for. The table has 36 columns and 2 keys [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D]. As recorded, a builder cannot tell where these columns and keys come from in the database.
Assumed meanwhile: nothing. The section describes the table by its name, its columns and its keys only.
How to get the answer: In the OBIEE Administration Tool, open the table SAMP_TIME_MTH_D under the database xe, and bring back the object name or query it holds for each database type, and whether it is a table, a view or a query. Then run this query against the schema SAMPLESALES and bring back the result: select count(*) from SAMP_TIME_MTH_D. Bring back also the list of objects in SAMPLESALES whose name is SAMP_TIME_MTH_D.
Answer:

### Q25. Is SAMP_TIME_MTH_D_Key, or SAMP_TIME_MTH_D_Key#1, the primary key of SAMP_TIME_MTH_D, and may the columns MTH_KEY or CAL_YEAR be empty?
Raised in: dbtable-13-samp-time-mth-d
Why it matters: The repository declares the key SAMP_TIME_MTH_D_Key on MTH_KEY [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.key.SAMP_TIME_MTH_D_Key] and the key SAMP_TIME_MTH_D_Key#1 on CAL_YEAR [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.key.SAMP_TIME_MTH_D_Key#1], and does not say whether either is the primary key. Four foreign keys of this subject area point at MTH_KEY and one at CAL_YEAR. As recorded, it is not known whether either key is the primary key, or whether MTH_KEY or CAL_YEAR may hold an empty value.
Assumed meanwhile: nothing. The keys are described as recorded, with no primary key stated.
How to get the answer: In the OBIEE Administration Tool, open the table SAMP_TIME_MTH_D under the database xe and bring back, for each of its two keys, whether it is marked as the primary key. Then run these queries against the schema SAMPLESALES and bring back the results: select count(*) from SAMP_TIME_MTH_D where MTH_KEY is null; select count(*) from SAMP_TIME_MTH_D where CAL_YEAR is null; select count(*), count(distinct MTH_KEY) from SAMP_TIME_MTH_D.
Answer:

### Q26. What do the columns of SAMP_TIME_MTH_D hold?
Raised in: dbtable-13-samp-time-mth-d
Why it matters: The repository gives the name, type and precision of each of the 36 columns and says that 4 of them are mapped by fields of Dim Time [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D], but records no meaning for any column. Columns that no field maps, such as LOADED [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.LOADED] and MONTH_AGO_WID [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_TIME_MTH_D.MONTH_AGO_WID], are as recorded names only.
Assumed meanwhile: nothing. No meaning is given for any column.
How to get the answer: In the OBIEE Administration Tool, open the table SAMP_TIME_MTH_D under the database xe and bring back any description the repository holds for its columns. Then run this query against the schema SAMPLESALES and bring back ten of its rows: select LOADED, BEG_OF_QTR_WID, MONTH_AGO_WID, QUARTER_AGO_WID, YEAR_AGO_WID, MTH_KEY from SAMP_TIME_MTH_D.
Answer:

### Q27. Why do the three joins from FactCrossJoin have the join condition `1=1`, and why is each recorded as ONE TO ONE?
Raised in: joins
Why it matters: The three joins from FactCrossJoin to SAMP_OFFICES_D, SAMP_PRODUCTS_D and EMPLOYEE each have the join condition `1=1` and the cardinality ONE TO ONE [kb:sampleapp::phys::joins.Complex Join] [kb:sampleapp::phys::joins.Complex Join#1] [kb:sampleapp::phys::joins.Complex Join#2]. As recorded, no column is named on either side of these joins, and no reason for the fixed condition is stated.
Assumed meanwhile: nothing. The three joins are described exactly as recorded; no meaning is given to the condition or to the cardinality.
How to get the answer: In the OBIEE Administration Tool, open the physical table FactCrossJoin and each of its three complex joins, Complex Join, Complex Join#1 and Complex Join#2. Bring back the join expression and the cardinality each one holds, and any note in the repository on why the condition is fixed.
Answer:

### Q28. What can a report author do with the Sales Rep Hierarchy, which the presentation table Dim Sales Rep shows only as the column Employee Name, with no levels?
Raised in: hierarchies
Why it matters: The drill path Sales Rep Hierarchy is parent-child and has 2 levels, Total and Detail [kb:sampleapp::bmm::SAMPLESALES.Sales Rep Hierarchy]. Its presentation hierarchy in Dim Sales Rep has 0 levels and is shown by the column Employee Name [kb:sampleapp::pres::Sample Sales.Dim Sales Rep.Sales Rep Hierarchy]. The printout does not say whether a report author can drill through the parent-child relationships, or how the members appear to a report author.
Assumed meanwhile: Nothing. The section describes the presentation only as the printout gives it, and no drilling is described.
How to get the answer: Log in to OBIEE as a report author. Build an analysis on the subject area Sample Sales that uses the column Employee Name of the presentation table Dim Sales Rep, and bring back what the analysis offers for drilling on that column and the rows it shows.
Answer:

### Q29. Which key of a level identifies its members when a report author drills, where a level has two keys?
Raised in: hierarchies
Why it matters: Five levels have two keys each, and in each pair one key is marked as the primary key of the level and the other is marked not recorded: Company "Company" [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Company.key.Company] and "Company Key" [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Company.key.Company Key]; Organization "Org Key" [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Organization.key.Org Key] and "Organization" [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Organization.key.Organization]; Department "Department" [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Department.key.Department] and "Dept Key" [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Department.key.Dept Key]; Office Detail "Office Dsc" [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Office Detail.key.Office Dsc] and "Office Key" [kb:sampleapp::bmm::SAMPLESALES.Office Hierarchy.Office Detail.key.Office Key]; and Product Detail "Dim Products Detail_Key" [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Product Detail.key.Dim Products Detail_Key] and "Dim Products Detail_Key1" [kb:sampleapp::bmm::SAMPLESALES.Products Hierararchy.Product Detail.key.Dim Products Detail_Key1]. The drill-down flag falls on one key of each pair, or is not recorded. The printout does not say which key a drill uses to identify a member.
Assumed meanwhile: Nothing. Both keys of each level are stated as recorded in the section, with their columns and flags.
How to get the answer: In the OBIEE Administration Tool, open the drill path Office Hierarchy and, for each of the levels Company, Organization, Department and Office Detail, bring back the key marked for drill-down and the key marked as the primary key of the level. Do the same for the level Product Detail of the drill path Products Hierararchy. Then bring back which key OBIEE uses to identify a member at each level, if the tool shows it.
Answer:

### Q30. Does the init block initBlockPrefCurrency set PREFERRED_CURRENCY, given that its query names PREFERED_CURRENCY, which the repository does not define?
Raised in: variables
Why it matters: the init block "initBlockPrefCurrency" has the query `select 'VALUEOF(NQ_SESSION.PREFERED_CURRENCY)' from dual` [kb:sampleapp::var::init.initBlockPrefCurrency]. The repository defines PREFERRED_CURRENCY, and the logical column "Preferred Currency" (formula) is pointed at by it [kb:sampleapp::var::PREFERRED_CURRENCY]. The name PREFERED_CURRENCY is spelt without the second R of PREFERRED_CURRENCY, and is listed as used by name and not defined in the repository (listed in the unit without a row identifier).
Assumed meanwhile: nothing. The query and both names are quoted exactly in the section; no value is stated for PREFERRED_CURRENCY.
How to get the answer: in the OBIEE Administration Tool, open the init block initBlockPrefCurrency and bring back its query and the variable it sets, if any. Then log in as a report author, run select VALUEOF(NQ_SESSION.PREFERRED_CURRENCY) from "Sample Sales" where OBIEE lets you issue logical SQL, and bring back the value.
Answer:

### Q31. What sets the seven names that start with CN_Sample_Sales_Dim_Time, which the repository does not define, and what values do they hold?
Raised in: variables
Why it matters: the table "Dim Time" that report authors see and its fields "Calendar Date", "Per Name Half", "Per Name Month", "Per Name Qtr", "Per Name Week" and "Per Name Year" use these seven names, and the repository does not define any of them (listed in the unit without a row identifier). Whether OBIEE sets them, and to what, is not recorded.
Assumed meanwhile: nothing. The seven names are quoted exactly in the section; no value is stated for them.
How to get the answer: in the OBIEE Administration Tool, search the repository for each of the seven names and bring back the variable or init block that defines it, if one exists. Then log in as a report author and run, where OBIEE lets you issue logical SQL, select VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time) from "Sample Sales", and the same with each of the other six names, and bring back each value.
Answer:

### Q32. Which roles, if any, hold the privilege packages for which the repository records no role, and so who may read or write "Fact Target"."Revenue" and "Fact Target"."Units" through them?
Raised in: security
Why it matters: The repository records four permissions on the presentation columns "Fact Target"."Revenue" and "Fact Target"."Units" through the privilege packages `sampleapp::sec::pkg.PrivPack_4209:18141355661677` and `sampleapp::sec::pkg.PrivPack_4209:18181355661677`, and for each the printout says that no role is recorded in this subject area's database for that privilege package [kb:sampleapp::sec::obj.ObjPriv_1500:18161355661677.o0] [kb:sampleapp::sec::obj.ObjPriv_1500:18161355661677.o1] [kb:sampleapp::sec::obj.ObjPriv_1500:18201355661677.o0] [kb:sampleapp::sec::obj.ObjPriv_1500:18211355661677.o0]. The only role recorded in this unit holds `PrivPack_4209:18101355661677` [kb:sampleapp::sec::pkg.PrivPack_4209:18101355661677.q0]. As recorded, it cannot be said who holds the four permissions.
Assumed meanwhile: nothing. The four permissions are described exactly as recorded, and no role is stated for them.
How to get the answer: In the OBIEE Administration Tool, look at the permissions set on the presentation columns "Fact Target"."Revenue" and "Fact Target"."Units", and bring back the names of the application roles that hold the privilege packages PrivPack_4209:18141355661677 and PrivPack_4209:18181355661677 on them, or the statement that no role does. Bring back each name as the repository shows it.
Answer:

## Answered questions

Questions that have been answered. Statements that rest on an answer carry the question's number in their marker.

## Not described

Rows of the Knowledge Base that this document deliberately leaves out, each with the reason.
Nothing was left out: every required row is described above.

## Questions the export answered

Questions raised while one section was written and settled by a later section. Their numbers are not used again.
None.
