Status: reviewed 2026-12-12 (0 findings corrected, 0 turned into questions, 1 questions open)

# Shop Sales — shared design: new tables and the semantic model

| | |
|---|---|
| Subject area | Shop Sales |
| As-is document | as-is.md, Status: reviewed 2026-12-12 |
| Tabs that use it | 1 |
| Storage mode | Import |

## New tables and views

### T01. vw_w_date_d
Used by a tab: yes

Proposal (not from OBIEE; to be signed): a reporting view vw_w_date_d over the gold table dim_date, replacing the database table W_DATE_D [kb:shop::phys::DW.SHOP.W_DATE_D].

| Item | Column | Type | Empty allowed | Comes from | Reads from gold |
|---|---|---|---|---|---|
| T01.C01 | date_key | whole number | missing | W_DATE_D.DATE_KEY [kb:shop::phys::DW.SHOP.W_DATE_D.DATE_KEY] | dim_date.date_key |
| T01.C02 | cal_date | date | missing | W_DATE_D.CAL_DATE [kb:shop::phys::DW.SHOP.W_DATE_D.CAL_DATE] | dim_date.calendar_date |
| T01.C03 | cal_year | whole number | missing | W_DATE_D.CAL_YEAR [kb:shop::phys::DW.SHOP.W_DATE_D.CAL_YEAR] | dim_date.year_no |

### T02. vw_w_sales_f
Used by a tab: yes

Proposal (not from OBIEE; to be signed): a reporting view vw_w_sales_f over the gold table fact_sales, replacing W_SALES_F [kb:shop::phys::DW.SHOP.W_SALES_F].

View filter (proposal, to be signed):

    status_code <> 'X'

| Item | Column | Type | Empty allowed | Comes from | Reads from gold |
|---|---|---|---|---|---|
| T02.C01 | date_key | whole number | missing | W_SALES_F.DATE_KEY [kb:shop::phys::DW.SHOP.W_SALES_F.DATE_KEY] | fact_sales.date_key |
| T02.C02 | sales_amt | number, precision 18, scale 2 | missing | W_SALES_F.SALES_AMT [kb:shop::phys::DW.SHOP.W_SALES_F.SALES_AMT] | fact_sales.sales_amount |
| T02.C03 | cost_amt | number, precision 18, scale 2 | missing | W_SALES_F.COST_AMT [kb:shop::phys::DW.SHOP.W_SALES_F.COST_AMT] | gold name: missing |
| T02.C04 | region_name | text, length 30 | missing | W_SALES_F.REGION_NAME [kb:shop::phys::DW.SHOP.W_SALES_F.REGION_NAME] | fact_sales.region |

## Semantic model

### Relationships

| Item | From | To | Cardinality | Direction | Replaces |
|---|---|---|---|---|---|
| R01 | T02.C01 (W_SALES_F.DATE_KEY) | T01.C01 (W_DATE_D.DATE_KEY) | many to one | single | the join [kb:shop::phys::DW.SHOP.W_SALES_F.FK_DATE] |

### Measures

#### Model table Dim Date
Reads: T01
Date table: yes, key T01.C02

| # | Field | Shown to report authors as | From new column | Name in the model | Hidden | Sort by | Display folder | Summarise | Evidence |
|---|---|---|---|---|---|---|---|---|---|
| 1 | - | not shown | T01.C01 (date_key) | date_key | yes | - | - | none | the key of R01 |
| 2 | Date | "Date" in "Time" [kb:shop::pres::Shop Sales.Time.Date] | T01.C02 (cal_date) | Date | no | - | Time | - | [kb:shop::bmm::BM.Dim Date.Date] |
| 3 | Year | "Year" in "Time" [kb:shop::pres::Shop Sales.Time.Year] | T01.C03 (cal_year) | Year | no | - | Time | none | [kb:shop::bmm::BM.Dim Date.Year] |

#### Model table Fact Sales
Reads: T02
Date table: no

| # | Field | Shown to report authors as | From new column | Name in the model | Hidden | Sort by | Display folder | Summarise | Evidence |
|---|---|---|---|---|---|---|---|---|---|
| 1 | - | not shown | T02.C01 (date_key) | date_key | yes | - | - | none | the many side of R01 |
| 2 | - | not shown | T02.C02 (sales_amt) | sales_amt | yes | - | - | none | read by M01 |
| 3 | - | not shown | T02.C03 (cost_amt) | cost_amt | yes | - | - | none | read by M02 |
| 4 | Region | "Region" in "Sales" [kb:shop::pres::Shop Sales.Sales.Region] | T02.C04 (region_name) | Region | no | - | Sales | - | [kb:shop::bmm::BM.Fact Sales.Region] |

#### M01. Revenue
Used by a tab: yes
Home table: Fact Sales
Format: #,0.00
Display folder: Sales
Description: The sales amount; replaces OBIEE's Revenue.
```
SUM("BM"."Fact Sales"."Revenue")
```
Proposal (not from OBIEE; to be signed):

    Revenue = the sum of T02.C02.

DAX (proposal, to be signed):

    Revenue = SUM ( 'Fact Sales'[sales_amt] )

#### M02. Margin %
Used by a tab: no
Home table: Fact Sales
Format: 0.0%
Display folder: Sales
Description: Margin over revenue.
DAX (proposal, to be signed):

    Margin % =
    VAR r = [Revenue]
    RETURN DIVIDE ( r - SUM ( 'Fact Sales'[cost_amt] ), r )

#### M03. Target
Used by a tab: no
Home table: Fact Sales
Format: #,0
Description: Typed in by users in OBIEE.
DAX: none until Q1 is answered.

### Hierarchies

#### H01. Calendar
Used by a tab: yes

| # | Level | Key field | From new column | Evidence |
|---|---|---|---|---|
| 1 | Year | "Dim Date"."Year" | T01.C03 (cal_year) | [kb:shop::bmm::BM.Cal.Year] |
| 2 | Date | "Dim Date"."Date" | T01.C02 (cal_date) | [kb:shop::bmm::BM.Cal.Date] |

### Security

#### S01. East Viewer
Used by a tab: yes
Role: "East Viewer" [kb:shop::sec::East Viewer]
DAX row filter (proposal, to be signed):

    'Fact Sales'[Region] = "EAST"

#### S02. Everyone
Used by a tab: no
Role: every user
DAX: none until Q1 is answered.

## Open questions

### Q1. Should targets stay typed in?
Answer:
