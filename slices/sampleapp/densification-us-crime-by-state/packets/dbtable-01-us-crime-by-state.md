# Physical table "US_CRIME_BY_STATE"
Unit: dbtable-01-us-crime-by-state
Kind: physical_table
Subject area: Densification - US Crime By State (estate sampleapp)
Facts from: physical_columns, physical_keys, physical_table_definitions, physical_tables
Rows of this packet a document must cover: 9. Each is on a line that ends with (REQUIRED).
To cite a fact, copy the marker in square brackets that follows it, exactly as written. "->" points at another row.

## The table, as the repository knows it

- Physical table "US_CRIME_BY_STATE" in `xe.SAMPLESALES` (the containers above it in the repository, outermost first; usually database and schema); type `none`. [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE] (REQUIRED)
    - It is not an alias of another physical table.
    - Description in the repository: not recorded.
    - Its object in the database for database type `DefaultMulDB`: `US_CRIME_BY_STATE` [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.def.DefaultMulDB] (REQUIRED)
- Columns the repository lists for it: 6, of which mapped by a logical column of this slice: 6; not mapped by any: 0. Keys: 1. (counted; no Row identifier)
- Logical table sources of this slice that read it: 1.
    - Source "US_CRIME_BY_STATE" of logical table "US_CRIME_BY_STATE" (unit table-01-us-crime-by-state) -> sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE

## Keys

- Key "PK_US_CRIME_BY_STATE" of physical table "US_CRIME_BY_STATE": made of column(s) "CRIME", "TYPE_OF_CRIME", "YEAR_NUM", "STATE_ID". [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.key.PK_US_CRIME_BY_STATE] (REQUIRED)
    - Key 1 of 1 the repository declares for the table. The repository does not say whether a physical key is the primary key; this is the only key it declares for the table. Foreign keys of this slice that point at exactly these column(s): 0.

## Foreign keys and joins (each is stated in full in the joins unit)

- Foreign key "US_CRIME_BY_STATE_Foreign Key#1" FROM this table ("YEAR_NUM") to "US_CRIME_YEAR_2K_ONWARDS" ("Year"). -> sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.US_CRIME_BY_STATE_Foreign Key#1

## Columns, in the order the repository lists them

- Each line below is one column: its place, name, data type, precision (length), scale (digits after the decimal point), whether it may be empty (nullable), its external name, and whether a logical column of this slice is mapped from it. "not recorded" means the repository says nothing; it does not mean no, and it does not mean 0.
- About nullable: the repository export writes the nullable attribute only as true; it never writes false. "nullable not stated" therefore means the attribute is absent: most likely the column is not nullable in the repository, but the file does not say so, and the repository is not proof of the constraint in the database.
- Column 1 "CRIME": type VARCHAR; precision 50; scale not recorded; nullable true; external name `samplesales`; MAPPED by logical column(s) "US_CRIME_BY_STATE"."CRIME". [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.CRIME] (REQUIRED)
- Column 2 "CRIME_COUNT": type DOUBLE; precision 22; scale not recorded; nullable true; external name `samplesales`; MAPPED by logical column(s) "US_CRIME_BY_STATE"."CRIME_COUNT". [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.CRIME_COUNT] (REQUIRED)
- Column 3 "STATE": type VARCHAR; precision 20; scale not recorded; nullable true; external name `samplesales`; MAPPED by logical column(s) "US_CRIME_BY_STATE"."STATE". [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.STATE] (REQUIRED)
- Column 4 "TYPE_OF_CRIME": type VARCHAR; precision 50; scale not recorded; nullable true; external name `samplesales`; MAPPED by logical column(s) "US_CRIME_BY_STATE"."TYPE_OF_CRIME". [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.TYPE_OF_CRIME] (REQUIRED)
- Column 5 "YEAR_NUM": type DOUBLE; precision 22; scale not recorded; nullable true; external name `samplesales`; MAPPED by logical column(s) "US_CRIME_BY_STATE"."YEAR_NUM". [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.YEAR_NUM] (REQUIRED)
- Column 6 "STATE_ID": type INT; precision not recorded; scale not recorded; nullable not stated; external name not recorded; MAPPED by logical column(s) "US_CRIME_BY_STATE"."STATE_ID". [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.STATE_ID] (REQUIRED)

