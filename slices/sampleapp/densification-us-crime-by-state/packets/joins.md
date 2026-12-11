# Joins: how the tables relate
Unit: joins
Kind: joins
Subject area: Densification - US Crime By State (estate sampleapp)
Facts from: bmm_joins, physical_joins
Rows of this packet a document must cover: 2. Each is on a line that ends with (REQUIRED).
To cite a fact, copy the marker in square brackets that follows it, exactly as written. "->" points at another row.

## Business-model joins (between logical tables)

- "US_CRIME_BY_STATE" (0..n) joins "US_CRIME_YEAR_2K_ONWARDS" (0..1); join type RightOuter. [kb:sampleapp::bmm::joins.Relationship_2004:28311395573922] (REQUIRED)

## Physical joins (between database tables of the slice)

- foreign_key "US_CRIME_BY_STATE_Foreign Key#1": from "US_CRIME_BY_STATE" ("YEAR_NUM") to "US_CRIME_YEAR_2K_ONWARDS" ("Year"). [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.US_CRIME_BY_STATE_Foreign Key#1] (REQUIRED)
    - Column pair 1 of 1: "US_CRIME_BY_STATE"."YEAR_NUM" (type DOUBLE, precision 22, nullable true) = "US_CRIME_YEAR_2K_ONWARDS"."Year" (type INT, nullable not stated). [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.US_CRIME_BY_STATE_Foreign Key#1]

