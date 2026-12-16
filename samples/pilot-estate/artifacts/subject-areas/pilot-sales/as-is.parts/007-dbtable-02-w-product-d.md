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
