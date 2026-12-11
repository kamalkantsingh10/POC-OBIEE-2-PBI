# Joins: how the tables relate
Unit: joins
Kind: joins
Subject area: Population (estate sampleapp)
Facts from: bmm_joins, physical_joins
Rows of this packet a document must cover: 3. Each is on a line that ends with (REQUIRED).
To cite a fact, copy the marker in square brackets that follows it, exactly as written. "->" points at another row.

## Business-model joins (between logical tables)

- "Region" (0..1) joins "Population" (n..n); join type Inner. [kb:sampleapp::bmm::joins.Relationship_2004:22541384662481] (REQUIRED)

## Physical joins (between database tables of the slice)

- foreign_key "CITY_ID": from "POP_POPULATION" ("CITY_ID") to "POP_CITY" ("ID"). [kb:sampleapp::phys::xe.SAMPLESALES.POP_POPULATION.CITY_ID] (REQUIRED)
    - Column pair 1 of 1: "POP_POPULATION"."CITY_ID" (type DOUBLE, precision 22, nullable true) = "POP_CITY"."ID" (type DOUBLE, precision 22, nullable not stated). [kb:sampleapp::phys::xe.SAMPLESALES.POP_POPULATION.CITY_ID]

- foreign_key "STATE_ID": from "POP_POPULATION" ("STATE_ID") to "POP_STATE" ("ID"). [kb:sampleapp::phys::xe.SAMPLESALES.POP_POPULATION.STATE_ID] (REQUIRED)
    - Column pair 1 of 1: "POP_POPULATION"."STATE_ID" (type DOUBLE, precision 22, nullable true) = "POP_STATE"."ID" (type DOUBLE, precision 22, nullable not stated). [kb:sampleapp::phys::xe.SAMPLESALES.POP_POPULATION.STATE_ID]

