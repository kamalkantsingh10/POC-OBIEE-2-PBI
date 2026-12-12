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
