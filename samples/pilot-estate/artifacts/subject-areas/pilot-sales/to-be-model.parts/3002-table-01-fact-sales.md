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
