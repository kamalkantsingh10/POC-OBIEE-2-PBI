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
