Status: reviewed 2026-12-11 (23 findings corrected, 0 turned into questions, 3 questions open; reviewed in the same session as the writing)

# Pilot Sales — the semantic model as it exists today

**What this is.** A plain-language description of the Pilot Sales subject area in OBIEE: what report authors see, what each number is, how the tables relate, where the data comes from and what the database tables hold. It describes the existing system only.

**How to read it.** Statements of fact end with a marker in square brackets. The marker names the row of the Knowledge Base the statement came from, so any statement can be checked. A marker that starts with "answer" means the statement rests on an answer a person gave, not on OBIEE. Text shown as code is copied from OBIEE exactly. Where the export does not settle something, the text points to a numbered open question near the end; each says how to find the answer and has an empty answer line for you. The section Findings, before the questions, lists what the export shows and that possibly needs a decision before migrating; each says how to check and has an empty closing line for you.

| | |
|---|---|
| Subject area | Pilot Sales |
| Estate | pilot-estate (the estate named in the overview; no row identifier) |
| Knowledge Base extracted | 2026-12-11T20:34:28Z (the manifest; no row identifier) |
| Reports and dashboards | the repository and the catalog were extracted; the reports and the dashboard of this subject area are described in their own sections; 62 kinds of source content were not read (see "What the export did not capture") |

## The model in one page

The subject area is built on the business model "Pilot Sales BM" [kb:pilot-estate::pres::Pilot Sales]. Report authors see four tables: Date, Product, Region and Sales Facts, with 13 fields in all, of which 3 are measures [kb:pilot-estate::pres::Pilot Sales.Sales Facts]. The three measures are Cost, Revenue and Units Sold, each summed; Gross Margin is a field calculated from Revenue and Cost [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales]. The business tables are Fact Sales, Dim Date, Dim Product and Dim Region. Fact Sales joins to each of the three dimension tables [kb:pilot-estate::bmm::joins.Fact Sales - Dim Date] [kb:pilot-estate::bmm::joins.Fact Sales - Dim Product] [kb:pilot-estate::bmm::joins.Fact Sales - Dim Region].

Database tables, all in Pilot Warehouse.PILOT_DW:

| Database table | Columns | Key (as recorded) | Read by |
|---|---|---|---|
| W_DATE_D | 4 | W_DATE_D_PK, on DATE_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.key.W_DATE_D_PK] | Dim Date [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.src.W_DATE_D] |
| W_PRODUCT_D | 5 | W_PRODUCT_D_PK, on PRODUCT_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.key.W_PRODUCT_D_PK] | Dim Product [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D] |
| W_REGION_D | 3 | W_REGION_D_PK, on REGION_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.key.W_REGION_D_PK] | Dim Region [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.src.W_REGION_D] |
| W_SALES_F | 6 | none recorded [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F] | Fact Sales [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F] |

Things a reader must know before relying on a number:

- The source of Fact Sales reads only W_SALES_F and W_REGION_D. The business model joins Fact Sales to Dim Date and Dim Product as well, and the foreign keys exist, but the export does not say how that join is made: open question Q1 [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table1].
- A row filter is set on the source of Fact Sales; its text names ROLES and PILOT_VIEWER_REGION inside VALUEOF(...). The variable is set by an init block whose query reads PILOT_DW.W_REGION_ACCESS, a table outside the four tables of this subject area [kb:pilot-estate::var::init.Pilot Viewer Region]. Open questions Q2 and Q3.
- The report "margin by month" has a calculated column "Margin %" for which the export records no link to a presentation column [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.4].
- Finding F1: the logical keys of the three dimension tables are made of the fields Month, Product and Region, and the physical keys are made of DATE_KEY, PRODUCT_KEY and REGION_KEY [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.key.Dim Date Key] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.key.W_DATE_D_PK].

**Not examined.** 62 kinds of source content were not read, 321 occurrences over the whole estate; they are listed under "What the export did not capture" (the export's list of gaps; no row identifier). No error was recorded about an object of this subject area.

**Open.** 1 finding (F1), no closed finding; 3 open questions (Q1 to Q3).

## What report authors see

The subject area "Pilot Sales" is built on the business model "Pilot Sales BM" [kb:pilot-estate::pres::Pilot Sales]. The implicit fact column, the measure OBIEE uses when a query names no measure, is "none recorded" [kb:pilot-estate::pres::Pilot Sales]. The setting "auto-aggregate" is `true` [kb:pilot-estate::pres::Pilot Sales].

Report authors see four tables. Each is a presentation table whose fields come from one business table:

| Table | Fields | Business table behind it | Evidence |
|---|---|---|---|
| Date | 3 | "Dim Date" | [kb:pilot-estate::pres::Pilot Sales.Date] |
| Product | 4 | "Dim Product" | [kb:pilot-estate::pres::Pilot Sales.Product] |
| Region | 2 | "Dim Region" | [kb:pilot-estate::pres::Pilot Sales.Region] |
| Sales Facts | 4 | "Fact Sales" | [kb:pilot-estate::pres::Pilot Sales.Sales Facts] |

### Counts

These counts are counted from the tables of this subject area. They have no row identifier, so they carry no marker:

- presentation tables: 4; presentation columns: 13, of which measures: 3
- business tables described: 4; business-table columns: 13, of which measures: 3 (the measures not shown to report authors are described with their business table)
- business-table sources: 4
- database tables: 4; their columns (every column of each table, mapped or not): 18; their keys: 3
- business-model joins: 3; database joins: 3
- drill paths (dimensions): 1; hierarchies offered to report authors: 1
- variables: 1
- security rows: 3
- reports built on the subject area: 5; dashboards placing them: 1
- saved filters used: 0
- errors about objects of the subject area: 0
- kinds of source content not read: 62 (listed under "What the export did not capture")

### Estate-wide items outside this subject area's database

These counts come from the manifest and have no row identifier. No section describes them. Object permissions whose target was not recorded: 0. Role privileges of packages that no permission here goes through: 0. Init blocks that set no variable used here: 0. Variables that no expression here names: 0.

### What was examined

The estate is "pilot-estate". The halves extracted are the repository and the catalog, and the Knowledge Base was extracted at 2026-12-11T20:34:28Z, by extractor version 0.1.0 (the manifest; no row identifier). The export records 62 kinds of source content that were not read; they are listed under "What the export did not capture".

## Business table Fact Sales

Fact Sales is a business table of the business model "Pilot Sales BM" [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales]. It has 4 columns, 3 of them measures, and one table source [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales]. Its keys are not recorded: the repository declares no key for this business table.

### Keys

Keys: not recorded.

### Measures

| Measure | How it is summarised | Can be typed into | In sources | Evidence |
|---|---|---|---|---|
| Cost | `SUM("Pilot Sales BM"."Fact Sales"."Cost")`, the default rule | no | 1 of 1: W_SALES_F | [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Cost] [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Cost#aggr0] |
| Revenue | `SUM("Pilot Sales BM"."Fact Sales"."Revenue")`, the default rule | no | 1 of 1: W_SALES_F | [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Revenue] [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Revenue#aggr0] |
| Units Sold | `SUM("Pilot Sales BM"."Fact Sales"."Units Sold")`, the default rule | no | 1 of 1: W_SALES_F | [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Units Sold] [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Units Sold#aggr0] |

The three measures are shown to report authors in the presentation table Sales Facts under the same names [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Cost] [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Revenue] [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Units Sold].

### Fields

| Field | In sources | Evidence |
|---|---|---|
| Gross Margin | 0 of 1: none | [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Gross Margin] |

Gross Margin is not a measure. Its formula, exactly, is `"Pilot Sales BM"."Fact Sales"."Revenue" - "Pilot Sales BM"."Fact Sales"."Cost"` [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Gross Margin]. It is shown to report authors in the presentation table Sales Facts [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Gross Margin].

### Measures and fields report authors do not see

No column of this business table is hidden from report authors (not shown to report authors in this subject area: 0).

### Where the data comes from

#### Source "W_SALES_F"

The source is active: true [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F]. Its priority group is not recorded (empty; it does not mean lowest) [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F]. The repository gives this source no level of detail. Its content filter (where) is:

```
Position(';Pilot Regional Viewer;' in ';' || VALUEOF(NQ_SESSION.ROLES) || ';') = 0 OR "Pilot Warehouse"."PILOT_DW"."W_REGION_D"."REGION_NAME" = VALUEOF(NQ_SESSION."PILOT_VIEWER_REGION")
```

[kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F] A row filter restricts this source; it is stated in the section Security.

The source reads these database tables (each has its own section):

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| W_SALES_F | Pilot Warehouse.PILOT_DW | none | [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table0] |
| W_REGION_D | Pilot Warehouse.PILOT_DW | none | [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table1] |

See the sections Database table W_SALES_F and Database table W_REGION_D. For W_REGION_D the export says that no column of this source is mapped from it, and that the source still joins it.

The join the source makes between them:

| Listed under | From | To | Join type | Cardinality | On | Evidence |
|---|---|---|---|---|---|---|
| W_SALES_F | W_SALES_F | W_REGION_D | Inner | MANY TO ONE | foreign key "W_SALES_F_FK_REGION": "W_SALES_F" ("REGION_KEY") = "W_REGION_D" ("REGION_KEY") | [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table0.join0] |

The mapping of the source:

| Field | Database column | Type, nullable | Evidence |
|---|---|---|---|
| Revenue | W_SALES_F.SALES_AMT | DOUBLE, nullable true | [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#map0] |
| Units Sold | W_SALES_F.UNITS_SOLD | DOUBLE, nullable true | [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#map1] |
| Cost | W_SALES_F.COST_AMT | DOUBLE, nullable true | [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#map2] |

### Points to note

- The content filter of the source names the role "Pilot Regional Viewer" and the name PILOT_VIEWER_REGION inside VALUEOF(...) (see the sections Security and Values set per user or for the whole system) [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F].

## Business table Dim Date

Dim Date is a business table of the business model "Pilot Sales BM" [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date]. It has 3 columns, none of them a measure, and one table source [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date].

### Keys

| Key | Primary key (as recorded) | Fields | Evidence |
|---|---|---|---|
| Dim Date Key | true | Month | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.key.Dim Date Key] |

### Measures

This business table has no measures.

### Fields

| Field | In sources | Evidence |
|---|---|---|
| Month | 1 of 1: W_DATE_D | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.Month] |
| Quarter | 1 of 1: W_DATE_D | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.Quarter] |
| Year | 1 of 1: W_DATE_D | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.Year] |

The three fields are shown to report authors in the presentation table Date under the same names [kb:pilot-estate::pres::Pilot Sales.Date.Month] [kb:pilot-estate::pres::Pilot Sales.Date.Quarter] [kb:pilot-estate::pres::Pilot Sales.Date.Year].

### Measures and fields report authors do not see

No column of this business table is hidden from report authors (not shown to report authors in this subject area: 0).

### Where the data comes from

#### Source "W_DATE_D"

The source is active: true [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.src.W_DATE_D]. Its priority group is not recorded (empty; it does not mean lowest), and the repository gives it no level of detail. It reads one database table, so it makes no join. It reads:

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| W_DATE_D | Pilot Warehouse.PILOT_DW | none | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.src.W_DATE_D#table0] |

See the section Database table W_DATE_D.

The mapping of the source:

| Field | Database column | Type, nullable | Evidence |
|---|---|---|---|
| Year | W_DATE_D.CAL_YEAR | INT, nullable true | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.src.W_DATE_D#map0] |
| Quarter | W_DATE_D.CAL_QUARTER | VARCHAR, nullable true | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.src.W_DATE_D#map1] |
| Month | W_DATE_D.CAL_MONTH | VARCHAR, nullable true | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.src.W_DATE_D#map2] |

### Points to note

- The key Dim Date Key is recorded as primary and is made of the field Month alone, not of Year or Quarter as well [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.key.Dim Date Key]. The physical key of the database table is on DATE_KEY (see the section Database table W_DATE_D).

## Business table Dim Product

Dim Product is a business table of the business model "Pilot Sales BM" [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product]. It has 4 columns, none of them a measure, and one table source [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product].

### Keys

| Key | Primary key (as recorded) | Fields | Evidence |
|---|---|---|---|
| Dim Product Key | true | Product | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.key.Dim Product Key] |

### Measures

This business table has no measures.

### Fields

| Field | In sources | Evidence |
|---|---|---|
| Brand | 1 of 1: W_PRODUCT_D | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.Brand] |
| Pack Size | 1 of 1: W_PRODUCT_D | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.Pack Size] |
| Product | 1 of 1: W_PRODUCT_D | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.Product] |
| Product Line | 1 of 1: W_PRODUCT_D | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.Product Line] |

The four fields are shown to report authors in the presentation table Product under the same names [kb:pilot-estate::pres::Pilot Sales.Product.Brand] [kb:pilot-estate::pres::Pilot Sales.Product.Pack Size] [kb:pilot-estate::pres::Pilot Sales.Product.Product] [kb:pilot-estate::pres::Pilot Sales.Product.Product Line].

### Measures and fields report authors do not see

No column of this business table is hidden from report authors (not shown to report authors in this subject area: 0).

### Where the data comes from

#### Source "W_PRODUCT_D"

The source is active: true [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D]. Its priority group is not recorded (empty; it does not mean lowest), and the repository gives it no level of detail. It reads one database table, so it makes no join. It reads:

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| W_PRODUCT_D | Pilot Warehouse.PILOT_DW | none | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D#table0] |

See the section Database table W_PRODUCT_D.

The mapping of the source:

| Field | Database column | Type, nullable | Evidence |
|---|---|---|---|
| Product Line | W_PRODUCT_D.PRODUCT_LINE | VARCHAR, nullable true | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D#map0] |
| Brand | W_PRODUCT_D.BRAND_NAME | VARCHAR, nullable true | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D#map1] |
| Product | W_PRODUCT_D.PRODUCT_NAME | VARCHAR, nullable true | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D#map2] |
| Pack Size | W_PRODUCT_D.PACK_SIZE | VARCHAR, nullable true | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D#map3] |

### Points to note

- The key Dim Product Key is recorded as primary and is made of the field Product, the product name, alone [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.key.Dim Product Key]. The physical key of the database table is on PRODUCT_KEY (see the section Database table W_PRODUCT_D).

## Business table Dim Region

Dim Region is a business table of the business model "Pilot Sales BM" [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region]. It has 2 columns, none of them a measure, and one table source [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region].

### Keys

| Key | Primary key (as recorded) | Fields | Evidence |
|---|---|---|---|
| Dim Region Key | true | Region | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.key.Dim Region Key] |

### Measures

This business table has no measures.

### Fields

| Field | In sources | Evidence |
|---|---|---|
| Country | 1 of 1: W_REGION_D | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.Country] |
| Region | 1 of 1: W_REGION_D | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.Region] |

The two fields are shown to report authors in the presentation table Region under the same names [kb:pilot-estate::pres::Pilot Sales.Region.Country] [kb:pilot-estate::pres::Pilot Sales.Region.Region].

### Measures and fields report authors do not see

No column of this business table is hidden from report authors (not shown to report authors in this subject area: 0).

### Where the data comes from

#### Source "W_REGION_D"

The source is active: true [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.src.W_REGION_D]. Its priority group is not recorded (empty; it does not mean lowest), and the repository gives it no level of detail. It reads one database table, so it makes no join. It reads:

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| W_REGION_D | Pilot Warehouse.PILOT_DW | none | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.src.W_REGION_D#table0] |

See the section Database table W_REGION_D.

The mapping of the source:

| Field | Database column | Type, nullable | Evidence |
|---|---|---|---|
| Region | W_REGION_D.REGION_NAME | VARCHAR, nullable true | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.src.W_REGION_D#map0] |
| Country | W_REGION_D.COUNTRY_NAME | VARCHAR, nullable true | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.src.W_REGION_D#map1] |

### Points to note

- The key Dim Region Key is recorded as primary and is made of the field Region, the region name, alone [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.key.Dim Region Key].
- No field of this business table is mapped from the column REGION_KEY of W_REGION_D; the source maps only REGION_NAME and COUNTRY_NAME [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.src.W_REGION_D]. The source of Fact Sales joins W_REGION_D on that column (see the section Business table Fact Sales).

## Database table W_DATE_D

W_DATE_D is a database table in Pilot Warehouse.PILOT_DW, type "none"; it is not an alias of another table [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D]. The repository lists 4 columns for it, 3 of them mapped by a field of this subject area, and 1 key [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D]. Its object in the database, for the database type DefaultMulDB, is `W_DATE_D` [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.def.DefaultMulDB].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | DATE_KEY | INT | not recorded | not recorded | true | not recorded | not mapped by any field of this subject area | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.DATE_KEY] |
| 2 | CAL_YEAR | INT | not recorded | not recorded | true | not recorded | Dim Date, Year | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.CAL_YEAR] |
| 3 | CAL_QUARTER | VARCHAR | not recorded | not recorded | true | not recorded | Dim Date, Quarter | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.CAL_QUARTER] |
| 4 | CAL_MONTH | VARCHAR | not recorded | not recorded | true | not recorded | Dim Date, Month | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.CAL_MONTH] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled. Here every column is recorded as true.

### Keys

| Key | Columns | Evidence |
|---|---|---|
| W_DATE_D_PK | DATE_KEY | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.key.W_DATE_D_PK] |

The repository does not say whether this physical key is the primary key. The logical key of Dim Date is made of the field Month, not of DATE_KEY (see the section Business table Dim Date).

### Foreign keys and joins

- The foreign key W_SALES_F_FK_DATE runs from the database table W_SALES_F, column DATE_KEY, to this table, column DATE_KEY; stated in full in the section How the tables relate.

### Read by

- The source "W_DATE_D" of the business table Dim Date (see the section Business table Dim Date). No other source of this subject area reads this table.

## Database table W_PRODUCT_D

W_PRODUCT_D is a database table in Pilot Warehouse.PILOT_DW, type "none"; it is not an alias of another table [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D]. The repository lists 5 columns for it, 4 of them mapped by a field of this subject area, and 1 key [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D]. Its object in the database, for the database type DefaultMulDB, is `W_PRODUCT_D` [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.def.DefaultMulDB].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | PRODUCT_KEY | INT | not recorded | not recorded | true | not recorded | not mapped by any field of this subject area | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.PRODUCT_KEY] |
| 2 | PRODUCT_LINE | VARCHAR | not recorded | not recorded | true | not recorded | Dim Product, Product Line | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.PRODUCT_LINE] |
| 3 | BRAND_NAME | VARCHAR | not recorded | not recorded | true | not recorded | Dim Product, Brand | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.BRAND_NAME] |
| 4 | PRODUCT_NAME | VARCHAR | not recorded | not recorded | true | not recorded | Dim Product, Product | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.PRODUCT_NAME] |
| 5 | PACK_SIZE | VARCHAR | not recorded | not recorded | true | not recorded | Dim Product, Pack Size | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.PACK_SIZE] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled. Here every column is recorded as true.

### Keys

| Key | Columns | Evidence |
|---|---|---|
| W_PRODUCT_D_PK | PRODUCT_KEY | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.key.W_PRODUCT_D_PK] |

The repository does not say whether this physical key is the primary key. The logical key of Dim Product is made of the field Product, not of PRODUCT_KEY (see the section Business table Dim Product).

### Foreign keys and joins

- The foreign key W_SALES_F_FK_PRODUCT runs from the database table W_SALES_F, column PRODUCT_KEY, to this table, column PRODUCT_KEY; stated in full in the section How the tables relate.

### Read by

- The source "W_PRODUCT_D" of the business table Dim Product (see the section Business table Dim Product). No other source of this subject area reads this table.

## Database table W_REGION_D

W_REGION_D is a database table in Pilot Warehouse.PILOT_DW, type "none"; it is not an alias of another table [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D]. The repository lists 3 columns for it, 2 of them mapped by a field of this subject area, and 1 key [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D]. Its object in the database, for the database type DefaultMulDB, is `W_REGION_D` [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.def.DefaultMulDB].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | REGION_KEY | INT | not recorded | not recorded | true | not recorded | not mapped by any field of this subject area | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.REGION_KEY] |
| 2 | REGION_NAME | VARCHAR | not recorded | not recorded | true | not recorded | Dim Region, Region | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.REGION_NAME] |
| 3 | COUNTRY_NAME | VARCHAR | not recorded | not recorded | true | not recorded | Dim Region, Country | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.COUNTRY_NAME] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled. Here every column is recorded as true.

### Keys

| Key | Columns | Evidence |
|---|---|---|
| W_REGION_D_PK | REGION_KEY | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.key.W_REGION_D_PK] |

The repository does not say whether this physical key is the primary key. The logical key of Dim Region is made of the field Region, not of REGION_KEY (see the section Business table Dim Region).

### Foreign keys and joins

- The foreign key W_SALES_F_FK_REGION runs from the database table W_SALES_F, column REGION_KEY, to this table, column REGION_KEY; stated in full in the section How the tables relate.

### Read by

- The source "W_REGION_D" of the business table Dim Region (see the section Business table Dim Region). The source of the business table Fact Sales that joins this table is described in the section Business table Fact Sales.

## Database table W_SALES_F

W_SALES_F is a database table in Pilot Warehouse.PILOT_DW, type "none"; it is not an alias of another table [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F]. The repository lists 6 columns for it, 3 of them mapped by a field of this subject area, and no key [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F]. Its object in the database, for the database type DefaultMulDB, is `W_SALES_F` [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.def.DefaultMulDB].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | DATE_KEY | INT | not recorded | not recorded | true | not recorded | not mapped by any field of this subject area | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.DATE_KEY] |
| 2 | PRODUCT_KEY | INT | not recorded | not recorded | true | not recorded | not mapped by any field of this subject area | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.PRODUCT_KEY] |
| 3 | REGION_KEY | INT | not recorded | not recorded | true | not recorded | not mapped by any field of this subject area | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.REGION_KEY] |
| 4 | SALES_AMT | DOUBLE | not recorded | not recorded | true | not recorded | Fact Sales, Revenue | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.SALES_AMT] |
| 5 | UNITS_SOLD | DOUBLE | not recorded | not recorded | true | not recorded | Fact Sales, Units Sold | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.UNITS_SOLD] |
| 6 | COST_AMT | DOUBLE | not recorded | not recorded | true | not recorded | Fact Sales, Cost | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.COST_AMT] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled. Here every column is recorded as true.

### Keys

Keys: not recorded. The repository declares no key for this table.

### Foreign keys and joins

- The foreign key W_SALES_F_FK_DATE runs from this table, column DATE_KEY, to the database table W_DATE_D, column DATE_KEY; stated in full in the section How the tables relate.
- The foreign key W_SALES_F_FK_PRODUCT runs from this table, column PRODUCT_KEY, to the database table W_PRODUCT_D, column PRODUCT_KEY; stated in full in the section How the tables relate.
- The foreign key W_SALES_F_FK_REGION runs from this table, column REGION_KEY, to the database table W_REGION_D, column REGION_KEY; stated in full in the section How the tables relate.

### Read by

- The source "W_SALES_F" of the business table Fact Sales (see the section Business table Fact Sales).

## How the tables relate

### Business-model joins

| From | Rows (as printed) | To | Rows (as printed) | Join type | Evidence |
|---|---|---|---|---|---|
| Fact Sales | 0..n | Dim Date | 1..1 | Inner | [kb:pilot-estate::bmm::joins.Fact Sales - Dim Date] |
| Fact Sales | 0..n | Dim Product | 1..1 | Inner | [kb:pilot-estate::bmm::joins.Fact Sales - Dim Product] |
| Fact Sales | 0..n | Dim Region | 1..1 | Inner | [kb:pilot-estate::bmm::joins.Fact Sales - Dim Region] |

The business-model joins are all of Fact Sales to each of the three dimension tables; no join is recorded between two dimension tables.

### Database joins

These are the foreign keys between the database tables of this subject area. The cardinality is not recorded for any of them in the export. The type of each column is in the section of its database table.

| Kind | Name | From table (column) | To table (column) | Cardinality | Evidence |
|---|---|---|---|---|---|
| foreign key | W_SALES_F_FK_DATE | W_SALES_F (DATE_KEY) | W_DATE_D (DATE_KEY) | not recorded | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.W_SALES_F_FK_DATE] |
| foreign key | W_SALES_F_FK_PRODUCT | W_SALES_F (PRODUCT_KEY) | W_PRODUCT_D (PRODUCT_KEY) | not recorded | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.W_SALES_F_FK_PRODUCT] |
| foreign key | W_SALES_F_FK_REGION | W_SALES_F (REGION_KEY) | W_REGION_D (REGION_KEY) | not recorded | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.W_SALES_F_FK_REGION] |

The source of Fact Sales makes its own join between its two database tables, W_SALES_F and W_REGION_D, on the same REGION_KEY columns (see the section Business table Fact Sales). The export does not say how the foreign keys to W_DATE_D and W_PRODUCT_D are used by the source (open question Q1).

## Drill paths

### Date Hierarchy

The drill path "Date Hierarchy" of the business model "Pilot Sales BM" has levels, not a parent-child structure. Its path, from the top down, is Year, Quarter, Month [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy]. It is not marked as a time dimension (false). Its default root level is Year [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy]. Report authors are offered it: the presentation table Date holds the hierarchy "Date Hierarchy" with the same three levels [kb:pilot-estate::pres::Pilot Sales.Date.Date Hierarchy].

| Level | Level above | Level(s) below | Key column | Keys (name; fields; primary and drill-down as recorded) | Member count as recorded | Shown to report authors as | Evidence |
|---|---|---|---|---|---|---|---|
| Year | none recorded (a top level) | Quarter | "Dim Date"."Year" | Year Key; Year; primary true; drill-down true; chronological key not recorded | 5 | level Year, showing column Year | [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Year] [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Year.key.Year Key] [kb:pilot-estate::pres::Pilot Sales.Date.Date Hierarchy.Year] |
| Quarter | Year | Month | "Dim Date"."Quarter" | Quarter Key; Quarter; primary true; drill-down true; chronological key not recorded | 20 | level Quarter, showing column Quarter | [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Quarter] [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Quarter.key.Quarter Key] [kb:pilot-estate::pres::Pilot Sales.Date.Date Hierarchy.Quarter] |
| Month | Quarter | none recorded (a lowest level) | "Dim Date"."Month" | Month Key; Month; primary true; drill-down true; chronological key not recorded | 60 | level Month, showing column Month | [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Month] [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Month.key.Month Key] [kb:pilot-estate::pres::Pilot Sales.Date.Date Hierarchy.Month] |

The subject area has one drill path (dimensions: 1) and one hierarchy offered to report authors (hierarchies offered: 1), both Date Hierarchy (counted in the section What report authors see).

## Values set per user or for the whole system

The repository defines one variable that this subject area uses: PILOT_VIEWER_REGION [kb:pilot-estate::var::PILOT_VIEWER_REGION]. It is a session variable, a value set per user at login. Its default value is `'All Regions'` [kb:pilot-estate::var::PILOT_VIEWER_REGION]. It is set by the init block "Pilot Viewer Region", which is enabled, is a session block, and has a refresh period of 0 [kb:pilot-estate::var::init.Pilot Viewer Region]. The query of that init block, exactly as extracted, is:

```
SELECT REGION_NAME
FROM PILOT_DW.W_REGION_ACCESS
WHERE VIEWER_KEY = VALUEOF(NQ_SESSION.USER)
```

[kb:pilot-estate::var::init.Pilot Viewer Region] This query reads the table PILOT_DW.W_REGION_ACCESS, which is not one of the four database tables of this subject area (the four database tables of this subject area are described in their own sections). What a user receives in the variable at run time is not recorded: open question Q2.

### Names used but not defined in the repository

The expressions, filters and queries of this subject area name the following inside VALUEOF(...). Each is listed with whether the repository defines it and where it is used. A name the repository does not define can be a value the server sets itself, or one set outside the repository; the repository does not say which. Its status is therefore stated as "used by name, not defined in the repository".

| Name | Defined in the repository | Used in | Evidence |
|---|---|---|---|
| PILOT_VIEWER_REGION | yes, see above | security rule on W_SALES_F; table source W_SALES_F | no row identifier |
| ROLES | no: used by name, not defined in the repository | security rule on W_SALES_F; table source W_SALES_F | no row identifier |
| USER | no: used by name, not defined in the repository | init block "Pilot Viewer Region" | no row identifier |

Whether ROLES and USER are set by OBIEE itself or by something outside the repository is not recorded: open question Q3.

## Security

### Row filters

One row filter restricts the source "W_SALES_F" of the business table Fact Sales. Its filter, exactly, is:

```
Position(';Pilot Regional Viewer;' in ';' || VALUEOF(NQ_SESSION.ROLES) || ';') = 0 OR "Pilot Warehouse"."PILOT_DW"."W_REGION_D"."REGION_NAME" = VALUEOF(NQ_SESSION."PILOT_VIEWER_REGION")
```

[kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#filter] The filter names the names ROLES and PILOT_VIEWER_REGION inside VALUEOF(...); see the section Values set per user or for the whole system and open question Q3.

### Permissions on objects

| Permission | On | Privilege package | Held by | Evidence |
|---|---|---|---|---|
| read | subject area "Pilot Sales" | Pilot Viewer Package | Pilot Regional Viewer | [kb:pilot-estate::sec::obj.Pilot Viewer Read.o0] |

### Roles that hold a privilege package

| Role (display name) | Role name in the repository | Role guid | Query privilege | Privilege package | Kind | Evidence |
|---|---|---|---|---|---|---|
| Pilot Regional Viewer | Pilot Regional Viewer | not recorded in the repository | Pilot Viewer Query Limits | Pilot Viewer Package | query_privilege | [kb:pilot-estate::sec::pkg.Pilot Viewer Package.q0] |

## Reports on dashboard "sales overview"

The dashboard "sales overview" has the catalog path `pilot sales/_portal/sales overview/dashboard layout` and lists 2 pages, both of which place a report built on this subject area [kb:pilot-estate::cat::pilot sales/_portal/sales overview/dashboard layout].

### Pages of the dashboard

| Page | Name | Catalog path | Listed by the dashboard as | Places | Evidence |
|---|---|---|---|---|---|
| 0 | monthly | `pilot sales/_portal/sales overview/monthly` | `Monthly` | the reports revenue by month and margin by month, and the dashboard prompt `/shared/Pilot Sales/Prompts/Year Prompt` | [kb:pilot-estate::cat::pilot sales/_portal/sales overview/monthly] [kb:pilot-estate::cat::pilot sales/_portal/sales overview/dashboard layout#page0] |
| 1 | by product | `pilot sales/_portal/sales overview/by product` | `By Product` | the reports revenue by product and units by region | [kb:pilot-estate::cat::pilot sales/_portal/sales overview/by product] [kb:pilot-estate::cat::pilot sales/_portal/sales overview/dashboard layout#page1] |

The dashboard prompt on page 0 is placed with the reference case_normalised, and its prompt target is pilot-estate::cat::pilot sales/prompts/year prompt [kb:pilot-estate::cat::pilot sales/_portal/sales overview/monthly#item2]. The condition it sets has no operator (none) and refers to `/shared/Pilot Sales/Prompts/Year Prompt` [kb:pilot-estate::cat::pilot sales/_portal/sales overview/monthly#gfilter0].

### Report "margin by month"

Catalog path `pilot sales/reports/margin by month`. One criteria block, on the subject area `"Pilot Sales"` [kb:pilot-estate::cat::pilot sales/reports/margin by month]. Five columns:

| # | Id | Is | Formula | Shows as | Matched to a presentation column | Source state | Evidence |
|---|---|---|---|---|---|---|---|
| 0 | c0 | plain column | `"Date"."Year"` | "Date"."Year" | exact | sourced | [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.0] |
| 1 | c1 | plain column | `"Date"."Month"` | "Date"."Month" | exact | sourced | [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.1] |
| 2 | c2 | plain column | `"Sales Facts"."Revenue"` | "Sales Facts"."Revenue" | exact | sourced | [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.2] |
| 3 | c3 | plain column | `"Sales Facts"."Gross Margin"` | "Sales Facts"."Gross Margin" | exact | computed, not sourced | [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.3] |
| 4 | c4 | CALCULATION, heading `Margin %` | `("Sales Facts"."Revenue" - "Sales Facts"."Cost") / "Sales Facts"."Revenue" * 100` | no presentation column recorded (the formula names "Sales Facts"."Revenue" and "Sales Facts"."Cost") | no match recorded | no source state recorded | [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.4] |

The report's filter is prompted (operator prompted; expression type sawx:special) and contains one expression, `"Date"."Year"`, with no operator [kb:pilot-estate::cat::pilot sales/reports/margin by month#f0.0] [kb:pilot-estate::cat::pilot sales/reports/margin by month#f0.1]. The report has two views: a compound view that arranges one other view and is bound to no column, and a table view bound to 5 columns [kb:pilot-estate::cat::pilot sales/reports/margin by month#view0] [kb:pilot-estate::cat::pilot sales/reports/margin by month#view1].

Column 4 is the calculation. Its formula names "Sales Facts"."Revenue" and "Sales Facts"."Cost", and the export records no link of it to a presentation column.

### Report "revenue by month"

Catalog path `pilot sales/reports/revenue by month`. One criteria block, on the subject area `"Pilot Sales"` [kb:pilot-estate::cat::pilot sales/reports/revenue by month]. Four columns, all plain columns, all matched exactly to a presentation column and sourced:

| # | Id | Formula | Evidence |
|---|---|---|---|
| 0 | c0 | `"Date"."Year"` | [kb:pilot-estate::cat::pilot sales/reports/revenue by month#c0.0] |
| 1 | c1 | `"Date"."Month"` | [kb:pilot-estate::cat::pilot sales/reports/revenue by month#c0.1] |
| 2 | c2 | `"Sales Facts"."Revenue"` | [kb:pilot-estate::cat::pilot sales/reports/revenue by month#c0.2] |
| 3 | c3 | `"Sales Facts"."Units Sold"` | [kb:pilot-estate::cat::pilot sales/reports/revenue by month#c0.3] |

Its filter is an and of two parts [kb:pilot-estate::cat::pilot sales/reports/revenue by month#f0.0]: a prompted filter on `"Date"."Year"` [kb:pilot-estate::cat::pilot sales/reports/revenue by month#f0.2]; and an equal comparison of the expression `"Region"."Country"` with the string `Freedonia` [kb:pilot-estate::cat::pilot sales/reports/revenue by month#f0.3] [kb:pilot-estate::cat::pilot sales/reports/revenue by month#f0.4] [kb:pilot-estate::cat::pilot sales/reports/revenue by month#f0.5]. The report has a compound view and a table view bound to 4 columns [kb:pilot-estate::cat::pilot sales/reports/revenue by month#view1].

### Report "revenue by product"

Catalog path `pilot sales/reports/revenue by product`. One criteria block, on the subject area `"Pilot Sales"` [kb:pilot-estate::cat::pilot sales/reports/revenue by product]. Five columns, all plain columns, all matched exactly and sourced:

| # | Id | Formula | Evidence |
|---|---|---|---|
| 0 | c0 | `"Product"."Product Line"` | [kb:pilot-estate::cat::pilot sales/reports/revenue by product#c0.0] |
| 1 | c1 | `"Product"."Brand"` | [kb:pilot-estate::cat::pilot sales/reports/revenue by product#c0.1] |
| 2 | c2 | `"Product"."Product"` | [kb:pilot-estate::cat::pilot sales/reports/revenue by product#c0.2] |
| 3 | c3 | `"Sales Facts"."Revenue"` | [kb:pilot-estate::cat::pilot sales/reports/revenue by product#c0.3] |
| 4 | c4 | `"Sales Facts"."Units Sold"` | [kb:pilot-estate::cat::pilot sales/reports/revenue by product#c0.4] |

Its filter is prompted (operator prompted; expression type sawx:special), on `"Product"."Product Line"` [kb:pilot-estate::cat::pilot sales/reports/revenue by product#f0.0] [kb:pilot-estate::cat::pilot sales/reports/revenue by product#f0.1]. Its prompt is a multi-select column prompt, with the operator `in`, asking about `"Product"."Product Line"` [kb:pilot-estate::cat::pilot sales/reports/revenue by product#p0]. The report has a compound view and a table view bound to 5 columns [kb:pilot-estate::cat::pilot sales/reports/revenue by product#view1].

### Report "units by region"

Catalog path `pilot sales/reports/units by region`. One criteria block, on the subject area `"Pilot Sales"` [kb:pilot-estate::cat::pilot sales/reports/units by region]. Three columns, all plain columns, all matched exactly and sourced:

| # | Id | Formula | Evidence |
|---|---|---|---|
| 0 | c0 | `"Region"."Region"` | [kb:pilot-estate::cat::pilot sales/reports/units by region#c0.0] |
| 1 | c1 | `"Product"."Product Line"` | [kb:pilot-estate::cat::pilot sales/reports/units by region#c0.1] |
| 2 | c2 | `"Sales Facts"."Units Sold"` | [kb:pilot-estate::cat::pilot sales/reports/units by region#c0.2] |

The report has no filter and no prompt. It has a compound view and a table view bound to 3 columns [kb:pilot-estate::cat::pilot sales/reports/units by region#view1].

## Reports not placed on a dashboard

One report in the catalog folder `pilot sales/reports` is not placed on any dashboard of this subject area: the report "quarterly revenue draft", at the catalog path `pilot sales/reports/quarterly revenue draft` [kb:pilot-estate::cat::pilot sales/reports/quarterly revenue draft]. It has one criteria block, on the subject area `"Pilot Sales"` [kb:pilot-estate::cat::pilot sales/reports/quarterly revenue draft#criteria0]. It has three plain columns, all matched exactly to a presentation column and sourced:

| # | Id | Formula | Evidence |
|---|---|---|---|
| 0 | c0 | `"Date"."Year"` | [kb:pilot-estate::cat::pilot sales/reports/quarterly revenue draft#c0.0] |
| 1 | c1 | `"Date"."Quarter"` | [kb:pilot-estate::cat::pilot sales/reports/quarterly revenue draft#c0.1] |
| 2 | c2 | `"Sales Facts"."Revenue"` | [kb:pilot-estate::cat::pilot sales/reports/quarterly revenue draft#c0.2] |

The report has no filter and no prompt. It has a compound view and a table view bound to 3 columns [kb:pilot-estate::cat::pilot sales/reports/quarterly revenue draft#view1].

## What the export did not capture

### Errors

The extraction recorded no error about an object of this subject area.

### Totals

The export holds 62 rows of source content that no table of the Knowledge Base holds, with 321 occurrences in the source over the whole estate, not only in this subject area. Of the 62 rows, 55 are unread attributes (309 occurrences), 6 are unread elements (11 occurrences) and 1 is unread text (1 occurrence). These totals are counted from the table of unparsed content and have no row identifier.

### Content that was not read

One line per kind of gap and kind of object, over the whole estate. The number in brackets after each item is how often it occurs.

| Kind | In | Rows (identifiers included) | Occurrences | What was not read |
|---|---|---|---|---|
| unread attribute | InitBlock | 1 | 1 | InitBlock@connectionPoolRef (x1) |
| unread attribute | LogicalTable | 11 | 50 | RefLogicalTableSource@logicalTableSourceRef (x5); RefObject@objectTypeId (x6) |
| unread attribute | LogicalTableSource | 12 | 161 | ColumnMapping@name (x15); RefObject@objectTypeId (x31) |
| unread attribute | PresentationCatalog | 2 | 10 | RefPresentationTable@presentationTableRef (x5) |
| unread attribute | PresentationHierarchy | 2 | 6 | PresentationLevel@containerRef (x3) |
| unread attribute | {com.siebel.analytics.web/dashboard/v1.1}dashboard | 2 | 4 | {com.siebel.analytics.web/dashboard/v1.1}dashboardPageRef@hidden (x2); {com.siebel.analytics.web/dashboard/v1.1}dashboardPageRef@type (x2) |
| unread attribute | {com.siebel.analytics.web/dashboard/v1.1}dashboardPage | 5 | 15 | {com.siebel.analytics.web/dashboard/v1.1}dashboardColumn@name (x3); {com.siebel.analytics.web/dashboard/v1.1}dashboardPage@isEmpty (x2); {com.siebel.analytics.web/dashboard/v1.1}dashboardSection@name (x5); {com.siebel.analytics.web/dashboard/v1.1}globalFilterView@name (x1); {com.siebel.analytics.web/dashboard/v1.1}reportView@name (x4) |
| unread attribute | {com.siebel.analytics.web/report/v1.1}report | 10 | 41 | {com.siebel.analytics.web/report/v1.1}criteria@withinHierarchy (x5); {com.siebel.analytics.web/report/v1.1}criteria@{http://www.w3.org/2001/XMLSchema-instance}type (x5); {com.siebel.analytics.web/report/v1.1}edge@axis (x5); {com.siebel.analytics.web/report/v1.1}edgeLayer@type (x20); {com.siebel.analytics.web/report/v1.1}prompt@columnID (x1); {com.siebel.analytics.web/report/v1.1}prompt@required (x1); {com.siebel.analytics.web/report/v1.1}prompt@subjectArea (x1); {com.siebel.analytics.web/report/v1.1}promptSource@{http://www.w3.org/2001/XMLSchema-instance}type (x1); {com.siebel.analytics.web/report/v1.1}prompts@scope (x1); {com.siebel.analytics.web/report/v1.1}prompts@subjectArea (x1) |
| unread element | PresentationCatalog | 2 | 7 | RefPresentationTable (x5); RefTables (x2) |
| unread element | {com.siebel.analytics.web/report/v1.1}report | 4 | 4 | {com.siebel.analytics.web/report/v1.1}caption (x1); {com.siebel.analytics.web/report/v1.1}label (x1); {com.siebel.analytics.web/report/v1.1}promptSource (x1); {com.siebel.analytics.web/report/v1.1}text (x1) |
| unread text | {com.siebel.analytics.web/report/v1.1}report | 1 | 1 | {com.siebel.analytics.web/report/v1.1}text#text (x1) |

These are only named and counted: no statement is made about what they hold.

### Identifiers that were not read

These identifiers were not read, while the content of their elements is read, and they are counted in the totals above. Each is only an internal identifier or internal name of an element whose content the Knowledge Base holds, so no meaning is missing. They are not content that was not read.

- attribute @mdsid, identifier of: AggrRule (x4), ColumnMapping (x15), Expr (x21), Join (x1), Link (x6), LogicalColumnExpr (x15), LogicalComplexJoin (x3), LogicalKey (x6), MeasureDefn (x4), ObjectPrivilege (x1), PhysicalForeignKey (x3), PhysicalKey (x3), WhereClause (x1)
- attribute @name, identifier of: Expr (x21), LogicalColumnExpr (x15), MeasureDefn (x4), WhereClause (x1)
- attribute @refId, identifier of: RefLogicalColumn (x6), RefLogicalLevel (x2), RefLogicalTableSource (x5), RefObject (x38), RefPresentationColumn (x3), RefPresentationTable (x5)

### Left out of the database

Two whole types of object have no reader, so nothing of them is in the Knowledge Base. The count is of objects. No row identifier.

```
unmodelled_type | QueryPrivilege | 1 | 1
unmodelled_type | {com.siebel.analytics.web/report/v1.1}view | 1 | 1
```

No row that exists only so that a reference resolves was found in this subject area.

## Observations across sections

- The source "W_SALES_F" of Fact Sales reads the database table W_REGION_D and maps no column from it [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table1]; the database table W_REGION_D holds the column REGION_KEY, which no field maps [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.REGION_KEY] (to set beside the section Business table Dim Region).
- The business-model field Gross Margin of Fact Sales is mapped in 0 of 1 sources [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Gross Margin]; the report "margin by month" uses "Sales Facts"."Gross Margin" as a computed column that is not sourced [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.3] (to set beside the section Business table Fact Sales and the section Reports on dashboard "sales overview").

## Findings

### F1. The logical keys of the three dimension tables are made of the fields Month, Product and Region, while the physical keys are made of DATE_KEY, PRODUCT_KEY and REGION_KEY: a possible mismatch
Kind: possible key mismatch
Found in: table-02-dim-date, table-03-dim-product, table-04-dim-region, dbtable-01-w-date-d, dbtable-02-w-product-d, dbtable-03-w-region-d
What the export shows: the logical key "Dim Date Key" of Dim Date is made of the field Month [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.key.Dim Date Key]; the physical key W_DATE_D_PK of W_DATE_D is made of the column DATE_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.key.W_DATE_D_PK] (section Database table W_DATE_D). The logical key "Dim Product Key" of Dim Product is made of the field Product [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.key.Dim Product Key]; the physical key W_PRODUCT_D_PK of W_PRODUCT_D is made of the column PRODUCT_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.key.W_PRODUCT_D_PK] (section Database table W_PRODUCT_D). The logical key "Dim Region Key" of Dim Region is made of the field Region [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.key.Dim Region Key]; the physical key W_REGION_D_PK of W_REGION_D is made of the column REGION_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.key.W_REGION_D_PK] (section Database table W_REGION_D). The three foreign keys of W_SALES_F point at the columns DATE_KEY, PRODUCT_KEY and REGION_KEY (section Database table W_SALES_F).
Why it may matter: the repository records each logical key as primary. If the logical keys were meant to identify the same rows as the physical keys, they are built from different columns, and the same would be carried into the new platform.
How to check: in the OBIEE Administration Tool, open each business table (Dim Date, Dim Product, Dim Region) and its key, and bring back the key's columns as recorded there. Then bring back the same for the physical keys W_DATE_D_PK, W_PRODUCT_D_PK and W_REGION_D_PK. Record whether the logical keys were chosen on purpose.
Closing:

## Closed findings

## Open questions

These are the points the export could not settle. Each says how to find the answer and ends with an empty answer line. Write the answer on that line, or tell the agent; the document will then be updated.
### Q1. Are the foreign keys from W_SALES_F to W_DATE_D and to W_PRODUCT_D used by the Fact Sales source, which reads only W_SALES_F and W_REGION_D?
Raised in: joins
Why it matters: the business model joins Fact Sales to Dim Date and to Dim Product (section How the tables relate). The database holds foreign keys from W_SALES_F to W_DATE_D and to W_PRODUCT_D [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.W_SALES_F_FK_DATE] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.W_SALES_F_FK_PRODUCT]. But the source "W_SALES_F" of Fact Sales lists only the database tables W_SALES_F and W_REGION_D [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table0] [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table1]. As recorded, no source reads W_DATE_D or W_PRODUCT_D with Fact Sales, so the export cannot show how a figure of Fact Sales is joined to a date or a product.
Assumed meanwhile: nothing. The joins and sources are described exactly as recorded, and no join is inferred.
How to get the answer: in the OBIEE Administration Tool, open the business table Fact Sales and its source W_SALES_F, and bring back the list of database tables the source uses, and whether W_DATE_D and W_PRODUCT_D appear in it. Then, in the subject area Pilot Sales, run a report that shows Revenue by Month and by Brand with query logging switched on, and bring back the physical SQL that the log records for it, and the names of the database tables that SQL reads.
Answer:

### Q2. What value does PILOT_VIEWER_REGION hold for a user at run time, and does the table PILOT_DW.W_REGION_ACCESS hold the rows that give it?
Raised in: variables
Why it matters: the variable PILOT_VIEWER_REGION is used in the content filter of the source "W_SALES_F" of Fact Sales [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F]. The default is `'All Regions'` [kb:pilot-estate::var::PILOT_VIEWER_REGION]. The init block that sets it reads the table PILOT_DW.W_REGION_ACCESS, which is not among the database tables of this subject area [kb:pilot-estate::var::init.Pilot Viewer Region]. As recorded, it cannot be said which region a given user receives, or whether the table exists in the database the export describes.
Assumed meanwhile: nothing. The default and the query are described exactly as recorded, and no run-time value is stated.
How to get the answer: in the database that holds PILOT_DW, check whether the table W_REGION_ACCESS exists and bring back its columns and rows. Then in the OBIEE Administration Tool, bring back the init block "Pilot Viewer Region" and its query. Log in to the subject area Pilot Sales as two different report authors and, where OBIEE lets you issue logical SQL, run select VALUEOF(NQ_SESSION.PILOT_VIEWER_REGION) from "Pilot Sales" for each, and bring back both values.
Answer:

### Q3. Are the names ROLES and USER set by OBIEE itself, or by something outside the repository?
Raised in: variables
Why it matters: the security rule on W_SALES_F and the source W_SALES_F use VALUEOF(NQ_SESSION.ROLES) [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F]; the init block "Pilot Viewer Region" uses VALUEOF(NQ_SESSION.USER) [kb:pilot-estate::var::init.Pilot Viewer Region]. The repository defines neither name. As recorded, the export cannot show where these values come from, and so whether the row filter and the variable work as described.
Assumed meanwhile: nothing. The names are reported as used by name and not defined in the repository, as in the section Values set per user or for the whole system.
How to get the answer: in the OBIEE Administration Tool, search the repository for any session variable or initialization block that defines ROLES or USER under another spelling, and bring back what is found, or say that nothing is found. Then log in as a report author and, where OBIEE lets you issue logical SQL, run select VALUEOF(NQ_SESSION.ROLES), VALUEOF(NQ_SESSION.USER) from "Pilot Sales", and bring back the values.
Answer:

## Answered questions

Questions that have been answered. Statements that rest on an answer carry the question's number in their marker.

## Not described

Rows of the Knowledge Base that this document deliberately leaves out, each with the reason.
Nothing was left out: every required row is described above.

## Questions the export answered

Questions raised while one section was written and settled by a later section. Their numbers are not used again.
None.
