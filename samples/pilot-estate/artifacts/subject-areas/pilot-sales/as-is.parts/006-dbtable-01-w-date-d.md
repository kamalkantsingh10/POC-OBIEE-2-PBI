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
