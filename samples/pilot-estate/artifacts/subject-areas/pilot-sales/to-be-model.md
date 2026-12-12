Status: reviewed 2026-12-12 (18 findings corrected, 0 turned into questions, 8 questions open)

# Pilot Sales — shared design: new tables and the semantic model

**What this is.** A like-for-like design of the new tables and views and of one semantic model for the subject area "Pilot Sales", covering the whole subject area; each item says whether a migrated tab uses it. Every report on the subject area uses these items. Everything marked "Proposal" is a suggestion to be signed; nothing here has been agreed.

**How to read it.** A statement that ends with a marker in square brackets is a fact from the OBIEE export; the marker names its row. Text shown as code is copied from OBIEE exactly. "Missing" means the export does not hold it. Each item has an identifier (T01, T01.C03, R01, M01, H01, S01) that a tab's design cites and that never changes once reviewed. Names and types follow `custom_instructions/to-be-design.md` (last changed 2026-12-12) where its rules are set: the scope, the reporting views named vw_ plus the OBIEE table name in lower case, and the view columns in lower case are applied; the target platform and the type words are not set yet, so the platform-neutral words are used; semantic model names are OBIEE's presentation names (not set yet by the team).

| | |
|---|---|
| Subject area | Pilot Sales |
| As-is document | as-is.md, Status: reviewed 2026-12-11 (23 findings corrected, 0 turned into questions, 3 questions open; reviewed in the same session as the writing) |
| Tabs that use it | 2 (sales overview: monthly; sales overview: by product) |
| Storage mode | missing (open question Q8) |
| Gold names | 18 of 22 in gold-names.csv; 4 missing (W_REGION_D: its table and three columns; open question Q7) |
| Knowledge Base extracted | 2026-12-11T22:26:40Z |

## The design in one page

Items, by kind: 4 new tables or views (T01 to T04), 3 relationships (R01 to R03), 5 measures (M01 to M05), 1 hierarchy (H01), 2 security rules (S01, S02).

| # | New table or view | Columns | Key | Read by |
|---|---|---|---|---|
| 1 | T01 vw_w_date_d, over gold dim_calendar | 4 | date_key (primary key not stated) | Dim Date |
| 2 | T02 vw_w_product_d, over gold dim_product | 5 | product_key (primary key not stated) | Dim Product |
| 3 | T03 vw_w_region_d, over gold name missing | 3 | region_key (primary key not stated) | Dim Region; joined by Fact Sales inside its source |
| 4 | T04 vw_w_sales_f, over gold fact_sales | 6 | missing | Fact Sales |

The semantic model has four model tables: Fact Sales (measures M01 Cost, M02 Gross Margin, M03 Revenue, M04 Units Sold, M05 Margin %), Dim Date (the date table, with the hierarchy H01 Date Hierarchy), Dim Product and Dim Region. Relationships R01 to R03 have no proposal of cardinality or direction yet: R01 and R02 wait for Q5, and R03 waits for Q3. The row filter of the source of Fact Sales (S01) and the read permission on the subject area (S02) wait for Q2 and Q6.

Items used by a tab: all four tables, all five measures, the hierarchy and both security rules. The one presentation column no tab uses is Pack Size, carried by Dim Product.

The decisions open that matter most: Q2 (which rows a user sees, and where that filter lives: it depends on per-user values OBIEE sets at login), Q5 (whether the fact relates to Dim Date and Dim Product, since its source does not read those tables), and Q4 (the date column of Dim Date, which the model needs, and whether W_DATE_D holds one row per day).

What is missing most often: the key of a table (W_SALES_F has none in the export, Q1; the primary keys are not stated for the others), the date column (Q4), and the gold names (Q7).

Proposals for Data Engineering: none proposed. No candidate of the team's rules for heavy logic was found in the subject area.

Open questions: 8 (Q1 to Q8).

## What this design covers

The subject area is "Pilot Sales", built on the business model "Pilot Sales BM" [kb:pilot-estate::pres::Pilot Sales]. Its implicit fact column (the measure OBIEE uses when a query names none) is "none recorded" [kb:pilot-estate::pres::Pilot Sales]. Its auto-aggregate setting is `true` [kb:pilot-estate::pres::Pilot Sales].

The subject area has four presentation tables that report authors see. Every one of them has columns that a tab uses, so all four are "Used by a tab: yes":

| # | Table report authors see | Columns | Used by a tab | Evidence |
|---|---|---|---|---|
| 1 | Date | 3 | yes | logical table "Dim Date" [kb:pilot-estate::pres::Pilot Sales.Date] |
| 2 | Product | 4 | yes | logical table "Dim Product" [kb:pilot-estate::pres::Pilot Sales.Product] |
| 3 | Region | 2 | yes | logical table "Dim Region" [kb:pilot-estate::pres::Pilot Sales.Region] |
| 4 | Sales Facts | 4 | yes | logical table "Fact Sales" [kb:pilot-estate::pres::Pilot Sales.Sales Facts] |

Counts, as the export holds them: 4 presentation tables; 13 presentation columns, of which 3 are measures; 4 logical tables; 13 logical columns; 4 logical table sources; 4 physical tables with 18 columns and 3 keys; 3 business-model joins and 3 physical joins; 1 drill path and 1 hierarchy offered to report authors; 1 variable; 3 security rows; 5 reports built on the subject area, placed by 1 dashboard.

Not in this subject area's database, and not described here: none of the estate-wide items that the manifest counts is non-zero (object permissions with no recorded target, role privileges, init blocks and variables that no expression here names: all 0).

What the printout says was not examined: 62 kinds of source content not read.

The export was read on 2026-12-11T22:26:40Z (estate pilot-estate, extractor version 0.1.0).

## New tables and views

One table or view per database table of the subject area, like for like, column by column, each column with the old column it comes from. Each is a proposal to be signed by Data Engineering. Names and types follow the team's rules where they are set (see the opening); what the export does not hold is "missing".

### T01. vw_w_date_d
Used by a tab: yes

Proposal (not from OBIEE; to be signed): a reporting view vw_w_date_d over the gold table dim_calendar, replacing the database table W_DATE_D in Pilot Warehouse.PILOT_DW, type none, not an alias [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D]. Its object in the old database is `W_DATE_D` [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.def.DefaultMulDB]. As-is: section "Database table W_DATE_D".

| Item | Column | Type | Empty allowed | Comes from | Reads from gold |
|---|---|---|---|---|---|
| T01.C01 | date_key | whole number | yes, as recorded | DATE_KEY, the old column [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.DATE_KEY] | date_key |
| T01.C02 | cal_year | whole number | yes, as recorded | CAL_YEAR [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.CAL_YEAR] | calendar_year |
| T01.C03 | cal_quarter | text, length: missing | yes, as recorded | CAL_QUARTER [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.CAL_QUARTER] | calendar_quarter |
| T01.C04 | cal_month | text, length: missing | yes, as recorded | CAL_MONTH [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.CAL_MONTH] | calendar_month |

Key: W_DATE_D_PK, made of DATE_KEY (T01.C01) [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.key.W_DATE_D_PK]. Proposal (not from OBIEE; to be signed): the view's key is date_key. Whether this key is the primary key: missing (the repository does not say).
Links: W_SALES_F_FK_DATE, from the view of W_SALES_F to this view (see Relationships).
Read by: the source "W_DATE_D" of the business table Dim Date (see the Dim Date design).
Missing for this table: indexes, partitioning, volumes, how and when it is loaded. Precision and external name of each column: not recorded in the export.

### T02. vw_w_product_d
Used by a tab: yes

Proposal (not from OBIEE; to be signed): a reporting view vw_w_product_d over the gold table dim_product, replacing the database table W_PRODUCT_D in Pilot Warehouse.PILOT_DW, type none, not an alias [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D]. Its object in the old database is `W_PRODUCT_D` [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.def.DefaultMulDB]. As-is: section "Database table W_PRODUCT_D".

| Item | Column | Type | Empty allowed | Comes from | Reads from gold |
|---|---|---|---|---|---|
| T02.C01 | product_key | whole number | yes, as recorded | PRODUCT_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.PRODUCT_KEY] | product_key |
| T02.C02 | product_line | text, length: missing | yes, as recorded | PRODUCT_LINE [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.PRODUCT_LINE] | product_line |
| T02.C03 | brand_name | text, length: missing | yes, as recorded | BRAND_NAME [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.BRAND_NAME] | brand_name |
| T02.C04 | product_name | text, length: missing | yes, as recorded | PRODUCT_NAME [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.PRODUCT_NAME] | product_name |
| T02.C05 | pack_size | text, length: missing | yes, as recorded | PACK_SIZE [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.PACK_SIZE] | pack_size |

Key: W_PRODUCT_D_PK, made of PRODUCT_KEY (T02.C01) [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.key.W_PRODUCT_D_PK]. Proposal (not from OBIEE; to be signed): the view's key is product_key. Whether this key is the primary key: missing (the repository does not say).
Links: W_SALES_F_FK_PRODUCT, from the view of W_SALES_F to this view (see Relationships).
Read by: the source "W_PRODUCT_D" of the business table Dim Product (see the Dim Product design).
Missing for this table: indexes, partitioning, volumes, how and when it is loaded. Precision and external name of each column: not recorded in the export.

### T03. vw_w_region_d
Used by a tab: yes

Proposal (not from OBIEE; to be signed): a reporting view vw_w_region_d over the gold table "gold name: missing", replacing the database table W_REGION_D in Pilot Warehouse.PILOT_DW, type none, not an alias [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D]. Its object in the old database is `W_REGION_D` [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.def.DefaultMulDB]. As-is: section "Database table W_REGION_D".

| Item | Column | Type | Empty allowed | Comes from | Reads from gold |
|---|---|---|---|---|---|
| T03.C01 | region_key | whole number | yes, as recorded | REGION_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.REGION_KEY] | gold name: missing |
| T03.C02 | region_name | text, length: missing | yes, as recorded | REGION_NAME [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.REGION_NAME] | gold name: missing |
| T03.C03 | country_name | text, length: missing | yes, as recorded | COUNTRY_NAME [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.COUNTRY_NAME] | gold name: missing |

Key: W_REGION_D_PK, made of REGION_KEY (T03.C01) [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.key.W_REGION_D_PK]. Proposal (not from OBIEE; to be signed): the view's key is region_key. Whether this key is the primary key: missing (the repository does not say).
Links: W_SALES_F_FK_REGION, from the view of W_SALES_F to this view (see Relationships).
Read by: the source "W_REGION_D" of the business table Dim Region; the business table Fact Sales joins this table (see the Dim Region and Fact Sales designs).
Missing for this table: indexes, partitioning, volumes, how and when it is loaded. Precision and external name of each column: not recorded in the export. Gold names: missing for the table and all three columns (open question, "Gold names to fill in").

### T04. vw_w_sales_f
Used by a tab: yes

Proposal (not from OBIEE; to be signed): a reporting view vw_w_sales_f over the gold table fact_sales, replacing the database table W_SALES_F in Pilot Warehouse.PILOT_DW, type none, not an alias [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F]. Its object in the old database is `W_SALES_F` [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.def.DefaultMulDB]. As-is: section "Database table W_SALES_F".

| Item | Column | Type | Empty allowed | Comes from | Reads from gold |
|---|---|---|---|---|---|
| T04.C01 | date_key | whole number | yes, as recorded | DATE_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.DATE_KEY] | date_key |
| T04.C02 | product_key | whole number | yes, as recorded | PRODUCT_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.PRODUCT_KEY] | product_key |
| T04.C03 | region_key | whole number | yes, as recorded | REGION_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.REGION_KEY] | region_key |
| T04.C04 | sales_amt | number, precision: not recorded, decimal places: missing | yes, as recorded | SALES_AMT [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.SALES_AMT] | sales_amount |
| T04.C05 | units_sold | number, precision: not recorded, decimal places: missing | yes, as recorded | UNITS_SOLD [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.UNITS_SOLD] | quantity_sold |
| T04.C06 | cost_amt | number, precision: not recorded, decimal places: missing | yes, as recorded | COST_AMT [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.COST_AMT] | cost_amount |

Key: missing. The export records no key for this table (open question Q1).
Links: W_SALES_F_FK_DATE, W_SALES_F_FK_PRODUCT and W_SALES_F_FK_REGION, from this view to the views of W_DATE_D, W_PRODUCT_D and W_REGION_D (see Relationships).
Read by: the source "W_SALES_F" of the business table Fact Sales (see the Fact Sales design).
Missing for this table: indexes, partitioning, volumes, how and when it is loaded. Precision of each amount column: not recorded in the export.

## Semantic model

One semantic model for the subject area, shared by every report on it: its relationships, measures, hierarchies and security rules, each tied to what OBIEE holds and to the as-is document. Every definition is a proposal to be signed. Where OBIEE behaves in a way the model does not reproduce by itself, no definition is proposed: an open question sets out the options.

### Relationships

| Item | From | To | Cardinality | Direction | Replaces |
|---|---|---|---|---|---|
| R01 | T04.C01 (W_SALES_F.DATE_KEY) | T01.C01 (W_DATE_D.DATE_KEY) | missing (the foreign key prints none) | missing (the foreign key prints none) | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.W_SALES_F_FK_DATE] |
| R02 | T04.C02 (W_SALES_F.PRODUCT_KEY) | T02.C01 (W_PRODUCT_D.PRODUCT_KEY) | missing (the foreign key prints none) | missing (the foreign key prints none) | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.W_SALES_F_FK_PRODUCT] |
| R03 | T04.C03 (W_SALES_F.REGION_KEY) | T03.C01 (W_REGION_D.REGION_KEY) | missing (the foreign key prints none) | missing (the foreign key prints none) | [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.W_SALES_F_FK_REGION] |

Each row's From is the many side (the fact) and To the one side (the dimension view).

Proposal: none until Q5 is answered for R01 and R02, and none until Q3 is answered for R03.

The business-model joins of the subject area, with the relationships that carry them:

| # | Business-model join | Sides as printed | Join type | Carried by | Evidence |
|---|---|---|---|---|---|
| 1 | Fact Sales to Dim Date | "Fact Sales" (0..n); "Dim Date" (1..1) | Inner | R01 (between T04 and T01); depends on Q5 | [kb:pilot-estate::bmm::joins.Fact Sales - Dim Date] |
| 2 | Fact Sales to Dim Product | "Fact Sales" (0..n); "Dim Product" (1..1) | Inner | R02 (between T04 and T02); depends on Q5 | [kb:pilot-estate::bmm::joins.Fact Sales - Dim Product] |
| 3 | Fact Sales to Dim Region | "Fact Sales" (0..n); "Dim Region" (1..1) | Inner | R03 (between T04 and T03); depends on Q3 | [kb:pilot-estate::bmm::joins.Fact Sales - Dim Region] |

### Measures

Each model table is followed by its measures. Each measure is defined once, here; a tab that shows it points to it.

#### Model table Fact Sales
Reads: T04
Date table: no
Proposal (not from OBIEE; to be signed): a table of the semantic model named "Fact Sales", read from T04 (the reporting view of W_SALES_F) and holding the four measures below. Its source, the join to W_REGION_D and the content filter are decisions (Q2 and Q3). [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales] As-is: section "Business table Fact Sales".

Keys: not recorded [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales]. The relationships of the fact are in Relationships (R items).

Sources: one source, "W_SALES_F", active, priority group not recorded [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F]. Level of detail: not recorded. Its content filter (where) is as recorded, quoted:

```
Position(';Pilot Regional Viewer;' in ';' || VALUEOF(NQ_SESSION.ROLES) || ';') = 0 OR "Pilot Warehouse"."PILOT_DW"."W_REGION_D"."REGION_NAME" = VALUEOF(NQ_SESSION."PILOT_VIEWER_REGION")
```

[kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F]. Its join inside the source (W_SALES_F to W_REGION_D, inner, many to one) is as recorded [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table0.join0]. Both are decisions: Q2 (the content filter) and Q3 (the join). Until they are answered, no filter and no join is carried into the model.

Fields that are not measures: Gross Margin, a logical column whose formula is calculated from other logical columns, and which OBIEE does not treat as a measure [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Gross Margin]. It is defined below as M02, as a measure of the model. Every other logical column of Fact Sales is a measure (M01, M03 and M04).

#### M01. Cost
Used by a tab: yes
Replaces: the measure "Cost" of the business table "Fact Sales" [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Cost]; shown to report authors as "Cost" in "Sales Facts" [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Cost].
OBIEE formula, exactly as extracted [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Cost#aggr0]:
```
SUM("Pilot Sales BM"."Fact Sales"."Cost")
```
Aggregation: sum, the default rule.
Read from: T04.C06, mapped from COST_AMT [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#map2].
As-is: section "Business table Fact Sales".
Home table: Fact Sales
Format: #,0.00
Display folder: Sales Facts
Description: The cost of the sales; replaces OBIEE's measure Cost of Fact Sales.
Proposal (not from OBIEE; to be signed):

    Cost = the sum of T04.C06.

DAX (proposal, to be signed):

    Cost = SUM ( 'Fact Sales'[cost_amt] )

#### M02. Gross Margin
Used by a tab: yes
Replaces: the calculated column "Gross Margin" of the business table "Fact Sales" [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Gross Margin]; shown to report authors as "Gross Margin" in "Sales Facts" [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Gross Margin].
OBIEE formula, exactly as extracted [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Gross Margin]:
```
"Pilot Sales BM"."Fact Sales"."Revenue" - "Pilot Sales BM"."Fact Sales"."Cost"
```
Aggregation: not recorded in the export (it is a calculated column).
Read from: M03 and M01 (its formula is built on those measures).
As-is: section "Business table Fact Sales".
Home table: Fact Sales
Format: #,0.00
Display folder: Sales Facts
Description: The revenue less the cost of the sales; replaces OBIEE's Gross Margin of Fact Sales.
Proposal (not from OBIEE; to be signed):

    Gross Margin = M03 less M01.

DAX (proposal, to be signed):

    Gross Margin = [Revenue] - [Cost]

#### M03. Revenue
Used by a tab: yes
Replaces: the measure "Revenue" of the business table "Fact Sales" [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Revenue]; shown to report authors as "Revenue" in "Sales Facts" [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Revenue].
OBIEE formula, exactly as extracted [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Revenue#aggr0]:
```
SUM("Pilot Sales BM"."Fact Sales"."Revenue")
```
Aggregation: sum, the default rule.
Read from: T04.C04, mapped from SALES_AMT [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#map0].
As-is: section "Business table Fact Sales".
Home table: Fact Sales
Format: #,0.00
Display folder: Sales Facts
Description: The revenue of the sales; replaces OBIEE's measure Revenue of Fact Sales.
Proposal (not from OBIEE; to be signed):

    Revenue = the sum of T04.C04.

DAX (proposal, to be signed):

    Revenue = SUM ( 'Fact Sales'[sales_amt] )

#### M04. Units Sold
Used by a tab: yes
Replaces: the measure "Units Sold" of the business table "Fact Sales" [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Units Sold]; shown to report authors as "Units Sold" in "Sales Facts" [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Units Sold].
OBIEE formula, exactly as extracted [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Units Sold#aggr0]:
```
SUM("Pilot Sales BM"."Fact Sales"."Units Sold")
```
Aggregation: sum, the default rule.
Read from: T04.C05, mapped from UNITS_SOLD [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#map1].
As-is: section "Business table Fact Sales".
Home table: Fact Sales
Format: #,0
Display folder: Sales Facts
Description: The number of units sold; replaces OBIEE's measure Units Sold of Fact Sales.
Proposal (not from OBIEE; to be signed):

    Units Sold = the sum of T04.C05.

DAX (proposal, to be signed):

    Units Sold = SUM ( 'Fact Sales'[units_sold] )

#### Model table Dim Date
Reads: T01
Date table: yes
Proposal (not from OBIEE; to be signed): a table of the semantic model named "Dim Date", read from T01 (the reporting view of W_DATE_D), and the date table of the model. Which column marks it as the date table is a decision (Q4). [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date] As-is: section "Business table Dim Date".

Keys: Dim Date Key, made of the field Month alone, marked as primary [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.key.Dim Date Key]. The key of the database table W_DATE_D is set out in T01, the view of W_DATE_D (see there). The relationships of this table are in Relationships (R items).

Sources: one source, "W_DATE_D", active, priority group not recorded, level of detail not recorded [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.src.W_DATE_D]. It reads one physical table and makes no join [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.src.W_DATE_D#table0].

Fields that are not measures:

| # | Field | Shown to report authors as | From new column | Evidence |
|---|---|---|---|---|
| 1 | Year | Year, in "Date" | T01.C02 (cal_year) | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.Year] [kb:pilot-estate::pres::Pilot Sales.Date.Year] [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.src.W_DATE_D#map0] |
| 2 | Quarter | Quarter, in "Date" | T01.C03 (cal_quarter) | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.Quarter] [kb:pilot-estate::pres::Pilot Sales.Date.Quarter] [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.src.W_DATE_D#map1] |
| 3 | Month | Month, in "Date" | T01.C04 (cal_month) | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.Month] [kb:pilot-estate::pres::Pilot Sales.Date.Month] [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.src.W_DATE_D#map2] |

Missing for this table: a date column. The view holds the day as a whole number (DATE_KEY) and no date type, and the export does not say whether W_DATE_D holds one row per day with no gap, nor the order in which Month and Quarter sort (open question Q4).

Measures: none. Dim Date has no measure; its fields are shown in the table above.

#### Model table Dim Product
Reads: T02
Date table: no
Proposal (not from OBIEE; to be signed): a table of the semantic model named "Dim Product", read from T02 (the reporting view of W_PRODUCT_D). Its relationship to Fact Sales is in Relationships (R items). [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product] As-is: section "Business table Dim Product".

Keys: Dim Product Key, made of the field Product alone, marked as primary [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.key.Dim Product Key]. The key of the database table W_PRODUCT_D is set out in T02, the view of W_PRODUCT_D (see there). Proposal (not from OBIEE; to be signed): the relationships of this table are on product_key (T02.C01); the logical key is kept as recorded.

Sources: one source, "W_PRODUCT_D", active, priority group not recorded, level of detail not recorded [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D]. It reads one physical table and makes no join [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D#table0].

Fields that are not measures:

| # | Field | Shown to report authors as | From new column | Evidence |
|---|---|---|---|---|
| 1 | Brand | Brand, in "Product" | T02.C03 (brand_name) | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.Brand] [kb:pilot-estate::pres::Pilot Sales.Product.Brand] [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D#map1] |
| 2 | Pack Size | Pack Size, in "Product" (not used by any tab) | T02.C05 (pack_size) | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.Pack Size] [kb:pilot-estate::pres::Pilot Sales.Product.Pack Size] [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D#map3] |
| 3 | Product | Product, in "Product" | T02.C04 (product_name) | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.Product] [kb:pilot-estate::pres::Pilot Sales.Product.Product] [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D#map2] |
| 4 | Product Line | Product Line, in "Product" | T02.C02 (product_line) | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.Product Line] [kb:pilot-estate::pres::Pilot Sales.Product.Product Line] [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D#map0] |

Measures: none. Dim Product has no measure.

#### Model table Dim Region
Reads: T03
Date table: no
Proposal (not from OBIEE; to be signed): a table of the semantic model named "Dim Region", read from T03 (the reporting view of W_REGION_D). Its relationship to Fact Sales is in Relationships (R items). [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region] As-is: section "Business table Dim Region".

Keys: Dim Region Key, made of the field Region alone, marked as primary [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.key.Dim Region Key]. The key of the database table W_REGION_D is set out in T03, the view of W_REGION_D (see there). Proposal (not from OBIEE; to be signed): the relationship of this table to Fact Sales is on region_key (T03.C01); the logical key is kept as recorded. No field of this table is mapped from REGION_KEY [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.src.W_REGION_D].

Sources: one source, "W_REGION_D", active, priority group not recorded, level of detail not recorded [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.src.W_REGION_D]. It reads one physical table and makes no join [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.src.W_REGION_D#table0].

Fields that are not measures:

| # | Field | Shown to report authors as | From new column | Evidence |
|---|---|---|---|---|
| 1 | Country | Country, in "Region" | T03.C03 (country_name) | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.Country] [kb:pilot-estate::pres::Pilot Sales.Region.Country] [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.src.W_REGION_D#map1] |
| 2 | Region | Region, in "Region" | T03.C02 (region_name) | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.Region] [kb:pilot-estate::pres::Pilot Sales.Region.Region] [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.src.W_REGION_D#map0] |

Measures: none. Dim Region has no measure.

#### M05. Margin %
Used by a tab: yes
Replaces: the column 4 of the report "margin by month", heading "Margin %" [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.4]; the report sits on the tab "monthly" of the dashboard "sales overview" [kb:pilot-estate::cat::pilot sales/_portal/sales overview/monthly#item0].
OBIEE formula, exactly as extracted [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.4]:
```
("Sales Facts"."Revenue" - "Sales Facts"."Cost") / "Sales Facts"."Revenue" * 100
```
Aggregation: not recorded in the export (a report calculation over the columns of the report).
Read from: M03 and M01 (its formula is built on those measures; the division is made with DIVIDE).
As-is: section "Reports on dashboard 'sales overview'".
Home table: Fact Sales
Format: #,0.0
Display folder: Sales Facts
Description: The margin as a percentage of revenue, as the report "margin by month" shows it; replaces the report column "Margin %".
Proposal (not from OBIEE; to be signed): the revenue less the cost, divided by the revenue, multiplied by 100 as OBIEE does, so the format is a number with one decimal place and not a percentage. What OBIEE gives when the revenue is zero is missing: the export does not record it.

DAX (proposal, to be signed):

    Margin % = DIVIDE ( [Gross Margin], [Revenue] ) * 100

#### Reports that no dashboard places

The one report of this unit, "quarterly revenue draft" [kb:pilot-estate::cat::pilot sales/reports/quarterly revenue draft], is placed on no tab. It has three columns and none is a calculation, so the unit requires no measure. Its columns are the presentation columns Date Year, Date Quarter and Sales Facts Revenue. Nothing it uses is counted as used by a tab.

### Hierarchies

#### H01. Date Hierarchy
Used by a tab: yes
Kind as printed: a dimension (drill path) of the business model "Pilot Sales BM", marked as a time dimension: false; default root level: Year [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy]. Offered to report authors in the presentation table Date [kb:pilot-estate::pres::Pilot Sales.Date.Date Hierarchy].
As-is: section "Drill paths".

| # | Level | Key field | From new column | Evidence |
|---|---|---|---|---|
| 1 | Year | "Dim Date"."Year" (key Year Key, primary) | T01.C02 (cal_year) | [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Year] [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Year.key.Year Key] [kb:pilot-estate::pres::Pilot Sales.Date.Date Hierarchy.Year] |
| 2 | Quarter | "Dim Date"."Quarter" (key Quarter Key, primary) | T01.C03 (cal_quarter) | [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Quarter] [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Quarter.key.Quarter Key] [kb:pilot-estate::pres::Pilot Sales.Date.Date Hierarchy.Quarter] |
| 3 | Month | "Dim Date"."Month" (key Month Key, primary) | T01.C04 (cal_month) | [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Month] [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Month.key.Month Key] [kb:pilot-estate::pres::Pilot Sales.Date.Date Hierarchy.Month] |

Proposal: none until Q4 is answered (the date column and the sort order of Month and Quarter).

### Security

#### S01. Row filter on the source W_SALES_F of Fact Sales
Used by a tab: yes
Role: the filter names the role "Pilot Regional Viewer" [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#filter]. The export does not say which users hold it.
Filters: the condition, exactly as recorded:

```
Position(';Pilot Regional Viewer;' in ';' || VALUEOF(NQ_SESSION.ROLES) || ';') = 0 OR "Pilot Warehouse"."PILOT_DW"."W_REGION_D"."REGION_NAME" = VALUEOF(NQ_SESSION."PILOT_VIEWER_REGION")
```

[kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#filter]
Replaces: the row filter on the source W_SALES_F of Fact Sales [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#filter].
As-is: section "Security".
Proposal: none until Q2 is answered.
DAX: none until Q2 is answered.

#### S02. Read on the subject area Pilot Sales, held by Pilot Regional Viewer
Used by a tab: yes
Role: "Pilot Regional Viewer" (role name in the repository: Pilot Regional Viewer).
Filters: the permission "read" on the subject area "Pilot Sales", held through the privilege package "Pilot Viewer Package" [kb:pilot-estate::sec::obj.Pilot Viewer Read.o0].
Replaces: the permission [kb:pilot-estate::sec::obj.Pilot Viewer Read.o0].
As-is: section "Security".
The permission restricts who may read the subject area; it is not a row filter. How it is carried is a decision (Q6).
DAX row filter: none; the permission is carried as Q6 decides (its options are in the question).

#### Also in this unit
- The role "Pilot Regional Viewer" holds the query privilege "Pilot Viewer Query Limits" through the package "Pilot Viewer Package" [kb:pilot-estate::sec::pkg.Pilot Viewer Package.q0]. It is neither a row filter nor an object permission, so it has no S item; its members are not in the export (question Q6).

### Values set per user or for the whole system

#### PILOT_VIEWER_REGION
Kind as recorded: a session variable (a value per user, set at login) [kb:pilot-estate::var::PILOT_VIEWER_REGION]. Default value, exactly: `'All Regions'` [kb:pilot-estate::var::PILOT_VIEWER_REGION].
Set by the init block "Pilot Viewer Region" (session: true, enabled: true, refresh period: 0). Its query, exactly as extracted [kb:pilot-estate::var::init.Pilot Viewer Region]:

```
SELECT REGION_NAME
FROM PILOT_DW.W_REGION_ACCESS
WHERE VIEWER_KEY = VALUEOF(NQ_SESSION.USER)
```

The table PILOT_DW.W_REGION_ACCESS that this query reads is not among the database tables of this subject area (as-is document, question Q2).
Used by: S01 (the row filter on the source of Fact Sales) and the content filter of the source of Fact Sales. Both wait for Q2, which decides how the value is set per user.
As-is: section "Values set per user or for the whole system".
DAX: none until Q2 is answered.

Names used inside VALUEOF(...) that the repository does not define: ROLES and USER. They are used by name, not defined in the repository: ROLES in S01 and in the content filter of the source of Fact Sales; USER in the init block above. Whether OBIEE sets them itself or outside the repository is as-is document, question Q3.

## What this design could not see

Errors: the extraction recorded no error about an object of this subject area. Errors of the estate that are not about this subject area: 0. This line has no citation because its count is the manifest's.

Source content that no table holds, as the export's totals give it (the counts are copied, not added up): 62 rows of unread content, in 321 occurrences over the whole estate: 55 unread attributes (309 occurrences), 6 unread elements (11) and 1 unread text (1).

Left out by kind of object, as the export lists it: two whole object types have no reader and are unmodelled. The first is "QueryPrivilege", one object. The second is the report type "{com.siebel.analytics.web/report/v1.1}view", one object. Nothing of either is in the Knowledge Base.

Identifiers that were not read while the content of their elements is read: the internal identifiers and names (for example @mdsid, @name and @refId) are counted in the totals above. Each is an internal identifier of an element whose content the Knowledge Base holds, so no meaning is missing from this design.

What was not read in the presentation catalog, the dashboards and the reports, named as printed: the attributes and elements listed in the export's gaps unit (for example ColumnMapping@name, RefObject@objectTypeId, dashboardPageRef@hidden and reportView@name). They are not described here, and no part of this design depends on them.

## Proposed for Data Engineering (to be settled with the architects)

Logic that the team's rules call heavy: it would be built into gold by Data Engineering, and the view would read the result. Each is a proposal; the architects settle it.

None proposed.

## Not used by any tab today

Designed above all the same, and marked "Used by a tab: no" where an item is wholly unused: users may build their own reports on them.

Counts: presentation tables no tab uses: 0 of 4. Presentation columns no tab uses: 1 of 13. Reports that no dashboard page places: 1 (of 5 reports built on the subject area; they are not counted as used). Counts that could not be counted in: 1 calculated report column on a tab, 5 filter expressions and 1 prompt column that name a column only by its text, and 1 dashboard prompt on the tabs whose object is not read. A column named only in one of those may still be used that way.

Presentation tables no tab uses: none.

Presentation columns no tab uses, by table (by name only):
- Product: Pack Size (carried as the field Pack Size of Dim Product, and in T02.C05).

Reports that no dashboard places, not counted as used: "quarterly revenue draft" (see the reports unit).

## Not described

Rows of the subject area that this design deliberately does not carry, each with the reason.

Nothing was left out: every row of the subject area is carried above.

## Open questions

Each says how to find the answer and ends with an empty answer line. Write the answer there, or tell the agent.

### Q1. Which column or columns identify a row of W_SALES_F, the sales fact table?
Raised in: dbtable-04-w-sales-f
Why it matters: the export declares no key for W_SALES_F [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F]. The design needs a key to say what one row of the reporting view is. As recorded, nothing says whether the table has a key at all.
Assumed meanwhile: nothing. No key is proposed for vw_w_sales_f; its three links to the dimension tables are described as recorded.
How to get the answer: in the database that holds the schema PILOT_DW, look at the table W_SALES_F and bring back its primary key constraint and its unique indexes, if it has any, with their columns. If it has none, count the rows that share the same DATE_KEY, PRODUCT_KEY and REGION_KEY, and bring back whether that count is one for every combination, or whether the table holds more than one row per combination.
Answer:

### Q2. Which rows of Fact Sales should a user see, and where should the filter that picks them live?
Raised in: table-01-fact-sales
Why it matters: the source "W_SALES_F" of Fact Sales has a content filter that depends on the roles and the region of the user at login: it reads VALUEOF(NQ_SESSION.ROLES) and VALUEOF(NQ_SESSION."PILOT_VIEWER_REGION") [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F]. The export does not say what those values hold for a user (see the as-is document, questions Q2 and Q3). In Power BI generally, a semantic model holds no session values, so the filter cannot be carried by the model as it stands.
Options: where the filter lives: (a) in the reporting view vw_w_sales_f, with the region of each user held in a table; (b) in the load of the new table, by Data Engineering; (c) in the model, as a row filter on the region dimension (see the security item of Fact Sales). How the value is set per user: (1) a slicer the user sets; (2) a per-user setting held in a table and applied by a security role; (3) one fixed choice for everyone. Like for like would be (c) with (2), since the model filters rows by the user's identity.
Assumed meanwhile: nothing. The source and its filter are described as recorded; no filter is designed, and the row filter of the security item waits for this answer.
How to get the answer: bring back which option applies, and for the per-user value: the table or list in which each user's region and roles are held today, with its columns, and the values the roles and the region take (the as-is document, questions Q2 and Q3, say what to check). Then bring back which report authors may see all regions, and the roles that give that.
Answer:

### Q3. Should the join of W_SALES_F to W_REGION_D inside the source of Fact Sales stay in one view, or become a relationship between two tables?
Raised in: table-01-fact-sales
Why it matters: the source joins W_SALES_F to W_REGION_D inside itself: an inner join on REGION_KEY, read as many to one [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table0.join0]. An inner join keeps only fact rows that have a matching region. The export does not say whether every REGION_KEY of W_SALES_F has a row in W_REGION_D, so whether a relationship would show the same totals is not known.
Options: (a) a new reporting view that joins the two tables the same way, so the fact view keeps the inner join; (b) separate new tables, related in the model by the relationship on REGION_KEY (R item in Relationships), so the join is no longer an inner join inside the source. Like for like would be (a), because it keeps the inner join as it is.
Assumed meanwhile: nothing. The join is described as recorded; no relationship is proposed in place of it.
How to get the answer: bring back which option applies. To decide, run in the database that holds the schema PILOT_DW a count of the rows of W_SALES_F whose REGION_KEY has no row in W_REGION_D, and bring back that count and the total number of rows of W_SALES_F.
Answer:

### Q4. Which column marks each day in Dim Date as a date, and does W_DATE_D hold one row per day with no gap?
Raised in: table-02-dim-date
Why it matters: the model needs one date table, marked as such, with a date column and one row per day. The view of W_DATE_D (T01) holds the day only as the whole number DATE_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.DATE_KEY], and the year, quarter and month as text or whole numbers. The logical key of Dim Date is Month alone [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.key.Dim Date Key], which is not one value per day. The export does not say whether DATE_KEY is a day, nor how Month and Quarter sort.
Options: (a) a date column built in the reporting view from DATE_KEY (a conversion of every row, which is a candidate for Data Engineering under the team's rules); (b) a date column calculated in the model from DATE_KEY; (c) a date table generated in the model over the range of dates, related to the fact by the date key. The export holds no date column, so no option is like for like.
Assumed meanwhile: nothing. Dim Date is designed with the three fields as recorded; no date column and no time-intelligence measure is proposed, and the date table is not marked.
How to get the answer: in the database that holds the schema PILOT_DW, look at a sample of W_DATE_D: bring back five values of DATE_KEY with the year, quarter and month of each, and the number of rows for one month, and whether it equals the number of days in that month. Bring back which option applies, and the order in which Month and Quarter should sort (the column that holds their number, if the table has one).
Answer:

### Q5. Should the model relate Fact Sales to Dim Date and to Dim Product, when the source of Fact Sales reads only W_SALES_F and W_REGION_D?
Raised in: joins
Why it matters: the business model joins Fact Sales to Dim Date and to Dim Product, and the database holds foreign keys from W_SALES_F to W_DATE_D and to W_PRODUCT_D [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.W_SALES_F_FK_DATE] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.W_SALES_F_FK_PRODUCT]. But the source of Fact Sales reads only W_SALES_F and W_REGION_D [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table0] [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table1]. The export does not show whether OBIEE's queries join the fact to the date and product tables. This is the question the as-is document raises as its question Q1, and the answer decides whether R01 and R02 are built.
Options: (a) relate the fact to Dim Date and Dim Product as the business model and the foreign keys state (R01, R02); (b) relate the fact only to the tables its source reads, so that date and product do not filter the fact.
Assumed meanwhile: nothing. R01 and R02 are listed with no cardinality or direction proposed until this is answered.
How to get the answer: in the subject area Pilot Sales, run a report that shows Revenue by Month and by Brand with query logging switched on, and bring back the physical SQL the log records for it and the names of the database tables that SQL reads. Bring back which option applies.
Answer:

### Q6. Who may read Pilot Sales, and should the model restrict the subject area in the same way as OBIEE?
Raised in: security
Why it matters: the permission "read" on the subject area Pilot Sales is held by the role Pilot Regional Viewer, through the package Pilot Viewer Package [kb:pilot-estate::sec::obj.Pilot Viewer Read.o0]. The role also holds the query privilege Pilot Viewer Query Limits [kb:pilot-estate::sec::pkg.Pilot Viewer Package.q0]. The export does not hold who is a member of the role, and in Power BI generally a semantic model can restrict only through roles that are defined in it.
Options: (a) the same restriction as a model role, named Pilot Regional Viewer, whose members are given in the Power BI service through an Entra ID group; (b) no restriction below the report: the permission stays in OBIEE and the model is open to every user who reaches it. Like for like would be (a).
Assumed meanwhile: nothing. The permission is described as recorded; no model role is proposed, and S02 has no DAX.
How to get the answer: in the OBIEE Administration Tool, open the role Pilot Regional Viewer and bring back its members, and any other role that holds the package Pilot Viewer Package. Bring back the limits of the query privilege Pilot Viewer Query Limits as recorded there. Then bring back which option applies.
Answer:

### Q7. Gold names to fill in
Raised in: dbtable-03-w-region-d
Why it matters: artifacts/subject-areas/pilot-sales/gold-names.csv has no gold name for the database table W_REGION_D [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D]: the gold table of the table row, and the gold column of its three columns REGION_KEY, REGION_NAME and COUNTRY_NAME. The reporting view vw_w_region_d (T03) reads these gold names, so it cannot be built until they are filled in. The other 18 of the 22 rows of the file are filled in.
Assumed meanwhile: "gold name: missing" for T03 and its three columns. The model table Dim Region, which reads T03, and relationship R03 wait for it too.
How to get the answer: in artifacts/subject-areas/pilot-sales/gold-names.csv, fill in the gold_table of the row for W_REGION_D with an empty obiee_column, and the gold_column of the rows REGION_KEY, REGION_NAME and COUNTRY_NAME of that table, with the names of the gold table and columns in the gold layer. Then run the command python tools/kb.py gold-names --area "Pilot Sales", which keeps every name already filled in, and bring back the count it prints.
Answer:

### Q8. How will Power BI read the reporting views: Direct Lake, Import or DirectQuery?
Raised in: overview
Why it matters: the storage mode is stated in the opening of the design and decides how the views are read and refreshed. The team's rules say "How Power BI reads the views (Direct Lake, Import, DirectQuery): Not set yet" (custom_instructions/to-be-design.md). The build settings of custom_instructions/semantic-layer.md name Import, but those values are marked as pilot values and not the team's answer.
Options: (a) Direct Lake; (b) Import; (c) DirectQuery. Like for like is not stated: the export holds no storage mode.
Assumed meanwhile: nothing. The opening says the storage mode is missing; no refresh or incremental refresh is proposed.
How to get the answer: bring back which option the team chooses for the reporting views of the subject area, and the platform on which the views live (the gold layer's service is not yet set in the team's rules). If the choice is Import, bring back whether a large fact needs incremental refresh, and the date column it would use.
Answer:

## Answered questions
