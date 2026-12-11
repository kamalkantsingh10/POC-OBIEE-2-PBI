# Logical table "Population"
Unit: table-01-population
Kind: logical_table
Subject area: Population (estate sampleapp)
Facts from: aggregation_rules, lineage, logical_columns, logical_table_sources, logical_tables, lts_column_map, lts_tables, presentation_columns
Rows of this packet a document must cover: 4. Each is on a line that ends with (REQUIRED).
To cite a fact, copy the marker in square brackets that follows it, exactly as written. "->" points at another row.

## The table

- Logical table "Population" in business model "Population"; table sources the repository declares for it: 1. [kb:sampleapp::bmm::Population.Population] (REQUIRED)
- Columns of it in this slice: 3, of which measures: 1; not shown to report authors in this subject area: 2. (counted; no Row identifier)
- Table sources of it in this slice: 1: "POP_POPULATION". Each is described below under its own heading, with the physical tables it reads and what it maps each column from. (counted; no Row identifier)
- Keys of logical table "Population": not recorded. The repository declares no key for it. (logical_keys; no Row identifier)

## Columns: what the table offers

- Logical column "CITY_ID": not a measure; writeable false; mapped in 1 of 1 table sources. [kb:sampleapp::bmm::Population.Population.CITY_ID]
    - NOT SHOWN IN THIS SUBJECT AREA: it has no presentation column here. It is described because its logical table is part of the model behind the subject area.
    - Mapped in table source(s): "POP_POPULATION". What it is mapped from is stated with each source.

- Logical column "Population": MEASURE; writeable false; mapped in 1 of 1 table sources. [kb:sampleapp::bmm::Population.Population.Population] (REQUIRED)
    - Shown to report authors as "Population" in presentation table "Facts"; name set by hand: false. [kb:sampleapp::pres::Population.Facts.Population] (REQUIRED)
    - Aggregation rule (default): ` SUM("Population"."Population"."Population")` [kb:sampleapp::bmm::Population.Population.Population#aggr0]
    - Mapped in table source(s): "POP_POPULATION". What it is mapped from is stated with each source.

- Logical column "STATE_ID": not a measure; writeable false; mapped in 1 of 1 table sources. [kb:sampleapp::bmm::Population.Population.STATE_ID]
    - NOT SHOWN IN THIS SUBJECT AREA: it has no presentation column here. It is described because its logical table is part of the model behind the subject area.
    - Mapped in table source(s): "POP_POPULATION". What it is mapped from is stated with each source.

## Table sources: where the table's data comes from

- Source "POP_POPULATION" of logical table "Population": active true; priority group not recorded (empty; it does not mean lowest). [kb:sampleapp::bmm::Population.Population.src.POP_POPULATION] (REQUIRED)
    - Level of detail (grain): not recorded. The repository gives this source no level of detail. [kb:sampleapp::bmm::Population.Population.src.POP_POPULATION]
    - Physical tables this source is built on: 1 (one table, so the source makes no join).
        - Reads physical table "POP_POPULATION" in `xe.SAMPLESALES`; type `none`. Unit dbtable-02-pop-population states the table whole: what it is in the database, every column, its keys. -> sampleapp::phys::xe.SAMPLESALES.POP_POPULATION [kb:sampleapp::bmm::Population.Population.src.POP_POPULATION#table0]
    - Logical column "CITY_ID" here is `"xe".""."SAMPLESALES"."POP_POPULATION"."CITY_ID"`; physical column "POP_POPULATION"."CITY_ID" (type DOUBLE, precision 22, nullable true). [kb:sampleapp::bmm::Population.Population.src.POP_POPULATION#map0]
    - Logical column "Population" here is `"xe".""."SAMPLESALES"."POP_POPULATION"."POPULATION"`; physical column "POP_POPULATION"."POPULATION" (type DOUBLE, precision 22, nullable not stated). [kb:sampleapp::bmm::Population.Population.src.POP_POPULATION#map1]
        - Lineage: presentation column "Facts"."Population" <- source "POP_POPULATION" <- physical column "POP_POPULATION"."POPULATION". [kb:sampleapp::pres::Population.Facts.Population#sampleapp::bmm::Population.Population.src.POP_POPULATION]
    - Logical column "STATE_ID" here is `"xe".""."SAMPLESALES"."POP_POPULATION"."STATE_ID"`; physical column "POP_POPULATION"."STATE_ID" (type DOUBLE, precision 22, nullable true). [kb:sampleapp::bmm::Population.Population.src.POP_POPULATION#map2]

