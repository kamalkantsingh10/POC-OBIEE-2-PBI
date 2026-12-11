# Logical table "US_CRIME_YEAR_2K_ONWARDS"
Unit: table-02-us-crime-year-2k-onwards
Kind: logical_table
Subject area: Densification - US Crime By State (estate sampleapp)
Facts from: lineage, logical_columns, logical_keys, logical_table_sources, logical_tables, lts_column_map, lts_tables, presentation_columns
Rows of this packet a document must cover: 4. Each is on a line that ends with (REQUIRED).
To cite a fact, copy the marker in square brackets that follows it, exactly as written. "->" points at another row.

## The table

- Logical table "US_CRIME_YEAR_2K_ONWARDS" in business model "Densification - US Crime By State"; table sources the repository declares for it: 1. [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS] (REQUIRED)
- Columns of it in this slice: 1, of which measures: 0; not shown to report authors in this subject area: 0. (counted; no Row identifier)
- Table sources of it in this slice: 1: "US_CRIME_YEAR_2K_ONWARDS". Each is described below under its own heading, with the physical tables it reads and what it maps each column from. (counted; no Row identifier)
- Key "US_CRIME_YEAR_2K_ONWARDS_Key" of logical table "US_CRIME_YEAR_2K_ONWARDS": marked as primary key true; made of column(s) "Year". [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS.key.US_CRIME_YEAR_2K_ONWARDS_Key] (REQUIRED)

## Columns: what the table offers

- Logical column "Year": not a measure; writeable false; mapped in 1 of 1 table sources. [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS.Year]
    - Shown to report authors as "Year" in presentation table "US_CRIME_YEAR_2K_ONWARDS"; name set by hand: false. [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS.Year] (REQUIRED)
    - Mapped in table source(s): "US_CRIME_YEAR_2K_ONWARDS". What it is mapped from is stated with each source.

## Table sources: where the table's data comes from

- Source "US_CRIME_YEAR_2K_ONWARDS" of logical table "US_CRIME_YEAR_2K_ONWARDS": active true; priority group not recorded (empty; it does not mean lowest). [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS.src.US_CRIME_YEAR_2K_ONWARDS] (REQUIRED)
    - Level of detail (grain): not recorded. The repository gives this source no level of detail. [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS.src.US_CRIME_YEAR_2K_ONWARDS]
    - Physical tables this source is built on: 1 (one table, so the source makes no join).
        - Reads physical table "US_CRIME_YEAR_2K_ONWARDS" in `xe.SAMPLESALES`; type `select` (not a database table: it is a query kept in the repository). Unit dbtable-02-us-crime-year-2k-onwards states the table whole: what it is in the database (its SQL), every column, its keys. -> sampleapp::phys::xe.SAMPLESALES.US_CRIME_YEAR_2K_ONWARDS [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS.src.US_CRIME_YEAR_2K_ONWARDS#table0]
    - Logical column "Year" here is `"xe".""."SAMPLESALES"."US_CRIME_YEAR_2K_ONWARDS"."Year"`; physical column "US_CRIME_YEAR_2K_ONWARDS"."Year" (type INT, nullable not stated). [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS.src.US_CRIME_YEAR_2K_ONWARDS#map0]
        - Lineage: presentation column "US_CRIME_YEAR_2K_ONWARDS"."Year" <- source "US_CRIME_YEAR_2K_ONWARDS" <- physical column "US_CRIME_YEAR_2K_ONWARDS"."Year". [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS.Year#sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS.src.US_CRIME_YEAR_2K_ONWARDS]

