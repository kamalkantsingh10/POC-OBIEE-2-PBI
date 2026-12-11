# Physical table "POP_CITY"
Unit: dbtable-01-pop-city
Kind: physical_table
Subject area: Population (estate sampleapp)
Facts from: physical_columns, physical_keys, physical_tables
Rows of this packet a document must cover: 5. Each is on a line that ends with (REQUIRED).
To cite a fact, copy the marker in square brackets that follows it, exactly as written. "->" points at another row.

## The table, as the repository knows it

- Physical table "POP_CITY" in `xe.SAMPLESALES` (the containers above it in the repository, outermost first; usually database and schema); type `none`. [kb:sampleapp::phys::xe.SAMPLESALES.POP_CITY] (REQUIRED)
    - It is not an alias of another physical table.
    - Description in the repository: not recorded.
    - Its object in the database: no separate name is recorded, so the repository knows it only by the name above. (physical_table_definitions; no Row identifier)
- Columns the repository lists for it: 3, of which mapped by a logical column of this slice: 2; not mapped by any: 1. Keys: 1. (counted; no Row identifier)
- Logical table sources of this slice that read it: 1.
    - Source "POP_CITY" of logical table "Region" (unit table-02-region) -> sampleapp::bmm::Population.Region.src.POP_CITY

## Keys

- Key "ID" of physical table "POP_CITY": made of column(s) "ID". [kb:sampleapp::phys::xe.SAMPLESALES.POP_CITY.key.ID] (REQUIRED)
    - Key 1 of 1 the repository declares for the table. The repository does not say whether a physical key is the primary key; this is the only key it declares for the table. Foreign keys of this slice that point at exactly these column(s): 1.

## Foreign keys and joins (each is stated in full in the joins unit)

- Foreign key "CITY_ID" of "POP_POPULATION" ("CITY_ID") TO this table ("ID"). -> sampleapp::phys::xe.SAMPLESALES.POP_POPULATION.CITY_ID

## Columns, in the order the repository lists them

- Each line below is one column: its place, name, data type, precision (length), scale (digits after the decimal point), whether it may be empty (nullable), its external name, and whether a logical column of this slice is mapped from it. "not recorded" means the repository says nothing; it does not mean no, and it does not mean 0.
- About nullable: the repository export writes the nullable attribute only as true; it never writes false. "nullable not stated" therefore means the attribute is absent: most likely the column is not nullable in the repository, but the file does not say so, and the repository is not proof of the constraint in the database.
- Column 1 "CITY": type VARCHAR; precision 100; scale not recorded; nullable not stated; external name `samplesales`; MAPPED by logical column(s) "Region"."City". [kb:sampleapp::phys::xe.SAMPLESALES.POP_CITY.CITY] (REQUIRED)
- Column 2 "ID": type DOUBLE; precision 22; scale not recorded; nullable not stated; external name `samplesales`; MAPPED by logical column(s) "Region"."State ID", "Region"."City ID". [kb:sampleapp::phys::xe.SAMPLESALES.POP_CITY.ID] (REQUIRED)
- Column 3 "STATE_ID": type DOUBLE; precision 22; scale not recorded; nullable true; external name `samplesales`; NOT MAPPED by any logical column of this slice. [kb:sampleapp::phys::xe.SAMPLESALES.POP_CITY.STATE_ID] (REQUIRED)

