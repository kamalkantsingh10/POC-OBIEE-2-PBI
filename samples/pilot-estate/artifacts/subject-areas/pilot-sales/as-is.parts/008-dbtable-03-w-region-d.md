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
