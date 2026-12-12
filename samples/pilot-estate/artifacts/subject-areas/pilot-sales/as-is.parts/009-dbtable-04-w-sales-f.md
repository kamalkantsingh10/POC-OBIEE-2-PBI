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
