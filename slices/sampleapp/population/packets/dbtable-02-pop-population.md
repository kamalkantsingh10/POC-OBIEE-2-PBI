# Physical table "POP_POPULATION"
Unit: dbtable-02-pop-population
Kind: physical_table
Subject area: Population (estate sampleapp)
Facts from: physical_columns, physical_tables
Rows of this packet a document must cover: 4. Each is on a line that ends with (REQUIRED).
To cite a fact, copy the marker in square brackets that follows it, exactly as written. "->" points at another row.

## The table, as the repository knows it

- Physical table "POP_POPULATION" in `xe.SAMPLESALES` (the containers above it in the repository, outermost first; usually database and schema); type `none`. [kb:sampleapp::phys::xe.SAMPLESALES.POP_POPULATION] (REQUIRED)
    - It is not an alias of another physical table.
    - Description in the repository: not recorded.
    - Its object in the database: no separate name is recorded, so the repository knows it only by the name above. (physical_table_definitions; no Row identifier)
- Columns the repository lists for it: 3, of which mapped by a logical column of this slice: 3; not mapped by any: 0. Keys: 0. (counted; no Row identifier)
- Logical table sources of this slice that read it: 1.
    - Source "POP_POPULATION" of logical table "Population" (unit table-01-population) -> sampleapp::bmm::Population.Population.src.POP_POPULATION

## Keys

- Keys of physical table "POP_POPULATION": not recorded. The repository declares no key for it, so nothing in the repository says which column(s) identify a row. (physical_keys; no Row identifier)

## Foreign keys and joins (each is stated in full in the joins unit)

- Foreign key "CITY_ID" FROM this table ("CITY_ID") to "POP_CITY" ("ID"). -> sampleapp::phys::xe.SAMPLESALES.POP_POPULATION.CITY_ID
- Foreign key "STATE_ID" FROM this table ("STATE_ID") to "POP_STATE" ("ID"). -> sampleapp::phys::xe.SAMPLESALES.POP_POPULATION.STATE_ID

## Columns, in the order the repository lists them

- Each line below is one column: its place, name, data type, precision (length), scale (digits after the decimal point), whether it may be empty (nullable), its external name, and whether a logical column of this slice is mapped from it. "not recorded" means the repository says nothing; it does not mean no, and it does not mean 0.
- About nullable: the repository export writes the nullable attribute only as true; it never writes false. "nullable not stated" therefore means the attribute is absent: most likely the column is not nullable in the repository, but the file does not say so, and the repository is not proof of the constraint in the database.
- Column 1 "CITY_ID": type DOUBLE; precision 22; scale not recorded; nullable true; external name `samplesales`; MAPPED by logical column(s) "Population"."CITY_ID". [kb:sampleapp::phys::xe.SAMPLESALES.POP_POPULATION.CITY_ID] (REQUIRED)
- Column 2 "POPULATION": type DOUBLE; precision 22; scale not recorded; nullable not stated; external name `samplesales`; MAPPED by logical column(s) "Population"."Population". [kb:sampleapp::phys::xe.SAMPLESALES.POP_POPULATION.POPULATION] (REQUIRED)
- Column 3 "STATE_ID": type DOUBLE; precision 22; scale not recorded; nullable true; external name `samplesales`; MAPPED by logical column(s) "Population"."STATE_ID". [kb:sampleapp::phys::xe.SAMPLESALES.POP_POPULATION.STATE_ID] (REQUIRED)

