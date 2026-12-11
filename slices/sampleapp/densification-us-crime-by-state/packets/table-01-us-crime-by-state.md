# Logical table "US_CRIME_BY_STATE"
Unit: table-01-us-crime-by-state
Kind: logical_table
Subject area: Densification - US Crime By State (estate sampleapp)
Facts from: aggregation_rules, lineage, logical_columns, logical_keys, logical_table_sources, logical_tables, lts_column_map, lts_tables, presentation_columns
Rows of this packet a document must cover: 10. Each is on a line that ends with (REQUIRED).
To cite a fact, copy the marker in square brackets that follows it, exactly as written. "->" points at another row.

## The table

- Logical table "US_CRIME_BY_STATE" in business model "Densification - US Crime By State"; table sources the repository declares for it: 1. [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE] (REQUIRED)
- Columns of it in this slice: 6, of which measures: 1; not shown to report authors in this subject area: 0. (counted; no Row identifier)
- Table sources of it in this slice: 1: "US_CRIME_BY_STATE". Each is described below under its own heading, with the physical tables it reads and what it maps each column from. (counted; no Row identifier)
- Key "PK_US_CRIME_BY_STATE" of logical table "US_CRIME_BY_STATE": marked as primary key true; made of column(s) "CRIME", "TYPE_OF_CRIME", "YEAR_NUM", "STATE_ID". [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.key.PK_US_CRIME_BY_STATE] (REQUIRED)

## Columns: what the table offers

- Logical column "CRIME": not a measure; writeable false; mapped in 1 of 1 table sources. [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.CRIME]
    - Shown to report authors as "CRIME" in presentation table "US_CRIME_BY_STATE"; name set by hand: false. [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.CRIME] (REQUIRED)
    - Mapped in table source(s): "US_CRIME_BY_STATE". What it is mapped from is stated with each source.

- Logical column "CRIME_COUNT": MEASURE; writeable false; mapped in 1 of 1 table sources. [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.CRIME_COUNT] (REQUIRED)
    - Shown to report authors as "CRIME_COUNT" in presentation table "US_CRIME_BY_STATE"; name set by hand: false. [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.CRIME_COUNT] (REQUIRED)
    - Aggregation rule (default): ` SUM("Densification - US Crime By State"."US_CRIME_BY_STATE"."CRIME_COUNT")` [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.CRIME_COUNT#aggr0]
    - Mapped in table source(s): "US_CRIME_BY_STATE". What it is mapped from is stated with each source.

- Logical column "STATE": not a measure; writeable false; mapped in 1 of 1 table sources. [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.STATE]
    - Shown to report authors as "STATE" in presentation table "US_CRIME_BY_STATE"; name set by hand: false. [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.STATE] (REQUIRED)
    - Mapped in table source(s): "US_CRIME_BY_STATE". What it is mapped from is stated with each source.

- Logical column "STATE_ID": not a measure; writeable false; mapped in 1 of 1 table sources. [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.STATE_ID]
    - Shown to report authors as "STATE_ID" in presentation table "US_CRIME_BY_STATE"; name set by hand: false. [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.STATE_ID] (REQUIRED)
    - Mapped in table source(s): "US_CRIME_BY_STATE". What it is mapped from is stated with each source.

- Logical column "TYPE_OF_CRIME": not a measure; writeable false; mapped in 1 of 1 table sources. [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.TYPE_OF_CRIME]
    - Shown to report authors as "TYPE_OF_CRIME" in presentation table "US_CRIME_BY_STATE"; name set by hand: false. [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.TYPE_OF_CRIME] (REQUIRED)
    - Mapped in table source(s): "US_CRIME_BY_STATE". What it is mapped from is stated with each source.

- Logical column "YEAR_NUM": not a measure; writeable false; mapped in 1 of 1 table sources. [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.YEAR_NUM]
    - Shown to report authors as "YEAR_NUM" in presentation table "US_CRIME_BY_STATE"; name set by hand: false. [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.YEAR_NUM] (REQUIRED)
    - Mapped in table source(s): "US_CRIME_BY_STATE". What it is mapped from is stated with each source.

## Table sources: where the table's data comes from

- Source "US_CRIME_BY_STATE" of logical table "US_CRIME_BY_STATE": active true; priority group not recorded (empty; it does not mean lowest). [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE] (REQUIRED)
    - Level of detail (grain): not recorded. The repository gives this source no level of detail. [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE]
    - Physical tables this source is built on: 1 (one table, so the source makes no join).
        - Reads physical table "US_CRIME_BY_STATE" in `xe.SAMPLESALES`; type `none`. Unit dbtable-01-us-crime-by-state states the table whole: what it is in the database, every column, its keys. -> sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE#table0]
    - Logical column "TYPE_OF_CRIME" here is `"xe".""."SAMPLESALES"."US_CRIME_BY_STATE"."TYPE_OF_CRIME"`; physical column "US_CRIME_BY_STATE"."TYPE_OF_CRIME" (type VARCHAR, precision 50, nullable true). [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE#map0]
        - Lineage: presentation column "US_CRIME_BY_STATE"."TYPE_OF_CRIME" <- source "US_CRIME_BY_STATE" <- physical column "US_CRIME_BY_STATE"."TYPE_OF_CRIME". [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.TYPE_OF_CRIME#sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE]
    - Logical column "YEAR_NUM" here is `"xe".""."SAMPLESALES"."US_CRIME_BY_STATE"."YEAR_NUM"`; physical column "US_CRIME_BY_STATE"."YEAR_NUM" (type DOUBLE, precision 22, nullable true). [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE#map1]
        - Lineage: presentation column "US_CRIME_BY_STATE"."YEAR_NUM" <- source "US_CRIME_BY_STATE" <- physical column "US_CRIME_BY_STATE"."YEAR_NUM". [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.YEAR_NUM#sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE]
    - Logical column "CRIME" here is `"xe".""."SAMPLESALES"."US_CRIME_BY_STATE"."CRIME"`; physical column "US_CRIME_BY_STATE"."CRIME" (type VARCHAR, precision 50, nullable true). [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE#map2]
        - Lineage: presentation column "US_CRIME_BY_STATE"."CRIME" <- source "US_CRIME_BY_STATE" <- physical column "US_CRIME_BY_STATE"."CRIME". [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.CRIME#sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE]
    - Logical column "CRIME_COUNT" here is `"xe".""."SAMPLESALES"."US_CRIME_BY_STATE"."CRIME_COUNT"`; physical column "US_CRIME_BY_STATE"."CRIME_COUNT" (type DOUBLE, precision 22, nullable true). [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE#map3]
        - Lineage: presentation column "US_CRIME_BY_STATE"."CRIME_COUNT" <- source "US_CRIME_BY_STATE" <- physical column "US_CRIME_BY_STATE"."CRIME_COUNT". [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.CRIME_COUNT#sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE]
    - Logical column "STATE" here is `"xe".""."SAMPLESALES"."US_CRIME_BY_STATE"."STATE"`; physical column "US_CRIME_BY_STATE"."STATE" (type VARCHAR, precision 20, nullable true). [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE#map4]
        - Lineage: presentation column "US_CRIME_BY_STATE"."STATE" <- source "US_CRIME_BY_STATE" <- physical column "US_CRIME_BY_STATE"."STATE". [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.STATE#sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE]
    - Logical column "STATE_ID" here is `"xe".""."SAMPLESALES"."US_CRIME_BY_STATE"."STATE_ID"`; physical column "US_CRIME_BY_STATE"."STATE_ID" (type INT, nullable not stated). [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE#map5]
        - Lineage: presentation column "US_CRIME_BY_STATE"."STATE_ID" <- source "US_CRIME_BY_STATE" <- physical column "US_CRIME_BY_STATE"."STATE_ID". [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.STATE_ID#sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE]

