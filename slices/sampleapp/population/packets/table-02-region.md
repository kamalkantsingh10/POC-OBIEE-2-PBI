# Logical table "Region"
Unit: table-02-region
Kind: logical_table
Subject area: Population (estate sampleapp)
Facts from: lineage, logical_columns, logical_keys, logical_table_sources, logical_tables, lts_column_map, lts_tables, presentation_columns
Rows of this packet a document must cover: 6. Each is on a line that ends with (REQUIRED).
To cite a fact, copy the marker in square brackets that follows it, exactly as written. "->" points at another row.

## The table

- Logical table "Region" in business model "Population"; table sources the repository declares for it: 2. [kb:sampleapp::bmm::Population.Region] (REQUIRED)
- Columns of it in this slice: 4, of which measures: 0; not shown to report authors in this subject area: 2. (counted; no Row identifier)
- Table sources of it in this slice: 2: "POP_CITY", "POP_STATE". Each is described below under its own heading, with the physical tables it reads and what it maps each column from. (counted; no Row identifier)
- Key "ID" of logical table "Region": marked as primary key true; made of column(s) "City ID". [kb:sampleapp::bmm::Population.Region.key.ID] (REQUIRED)

## Columns: what the table offers

- Logical column "City": not a measure; writeable false; mapped in 1 of 2 table sources. [kb:sampleapp::bmm::Population.Region.City]
    - Shown to report authors as "City" in presentation table "Region"; name set by hand: false. [kb:sampleapp::pres::Population.Region.City] (REQUIRED)
    - Mapped in table source(s): "POP_CITY". What it is mapped from is stated with each source.

- Logical column "City ID": not a measure; writeable false; mapped in 1 of 2 table sources. [kb:sampleapp::bmm::Population.Region.City ID]
    - NOT SHOWN IN THIS SUBJECT AREA: it has no presentation column here. It is described because its logical table is part of the model behind the subject area.
    - Mapped in table source(s): "POP_CITY". What it is mapped from is stated with each source.

- Logical column "State": not a measure; writeable false; mapped in 1 of 2 table sources. [kb:sampleapp::bmm::Population.Region.State]
    - Shown to report authors as "State" in presentation table "Region"; name set by hand: false. [kb:sampleapp::pres::Population.Region.State] (REQUIRED)
    - Mapped in table source(s): "POP_STATE". What it is mapped from is stated with each source.

- Logical column "State ID": not a measure; writeable false; mapped in 2 of 2 table sources. [kb:sampleapp::bmm::Population.Region.State ID]
    - NOT SHOWN IN THIS SUBJECT AREA: it has no presentation column here. It is described because its logical table is part of the model behind the subject area.
    - Mapped in table source(s): "POP_CITY", "POP_STATE". What it is mapped from is stated with each source.

## Table sources: where the table's data comes from

- Source "POP_CITY" of logical table "Region": active true; priority group not recorded (empty; it does not mean lowest). [kb:sampleapp::bmm::Population.Region.src.POP_CITY] (REQUIRED)
    - Level of detail (grain): not recorded. The repository gives this source no level of detail. [kb:sampleapp::bmm::Population.Region.src.POP_CITY]
    - Physical tables this source is built on: 1 (one table, so the source makes no join).
        - Reads physical table "POP_CITY" in `xe.SAMPLESALES`; type `none`. Unit dbtable-01-pop-city states the table whole: what it is in the database, every column, its keys. -> sampleapp::phys::xe.SAMPLESALES.POP_CITY [kb:sampleapp::bmm::Population.Region.src.POP_CITY#table0]
    - Logical column "State ID" here is `"xe".""."SAMPLESALES"."POP_CITY"."ID"`; physical column "POP_CITY"."ID" (type DOUBLE, precision 22, nullable not stated). [kb:sampleapp::bmm::Population.Region.src.POP_CITY#map0]
    - Logical column "City" here is `"xe".""."SAMPLESALES"."POP_CITY"."CITY"`; physical column "POP_CITY"."CITY" (type VARCHAR, precision 100, nullable not stated). [kb:sampleapp::bmm::Population.Region.src.POP_CITY#map1]
        - Lineage: presentation column "Region"."City" <- source "POP_CITY" <- physical column "POP_CITY"."CITY". [kb:sampleapp::pres::Population.Region.City#sampleapp::bmm::Population.Region.src.POP_CITY]
    - Logical column "City ID" here is `"xe".""."SAMPLESALES"."POP_CITY"."ID"`; physical column "POP_CITY"."ID" (type DOUBLE, precision 22, nullable not stated). [kb:sampleapp::bmm::Population.Region.src.POP_CITY#map2]

- Source "POP_STATE" of logical table "Region": active true; priority group not recorded (empty; it does not mean lowest). [kb:sampleapp::bmm::Population.Region.src.POP_STATE] (REQUIRED)
    - Level of detail (grain): not recorded. The repository gives this source no level of detail. [kb:sampleapp::bmm::Population.Region.src.POP_STATE]
    - Physical tables this source is built on: 1 (one table, so the source makes no join).
        - Reads physical table "POP_STATE" in `xe.SAMPLESALES`; type `none`. Unit dbtable-03-pop-state states the table whole: what it is in the database, every column, its keys. -> sampleapp::phys::xe.SAMPLESALES.POP_STATE [kb:sampleapp::bmm::Population.Region.src.POP_STATE#table0]
    - Logical column "State ID" here is `"xe".""."SAMPLESALES"."POP_STATE"."ID"`; physical column "POP_STATE"."ID" (type DOUBLE, precision 22, nullable not stated). [kb:sampleapp::bmm::Population.Region.src.POP_STATE#map0]
    - Logical column "State" here is `"xe".""."SAMPLESALES"."POP_STATE"."STATE"`; physical column "POP_STATE"."STATE" (type VARCHAR, precision 100, nullable not stated). [kb:sampleapp::bmm::Population.Region.src.POP_STATE#map1]
        - Lineage: presentation column "Region"."State" <- source "POP_STATE" <- physical column "POP_STATE"."STATE". [kb:sampleapp::pres::Population.Region.State#sampleapp::bmm::Population.Region.src.POP_STATE]

