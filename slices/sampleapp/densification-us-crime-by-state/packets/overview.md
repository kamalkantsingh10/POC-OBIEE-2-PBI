# Overview of subject area "Densification - US Crime By State"
Unit: overview
Kind: overview
Subject area: Densification - US Crime By State (estate sampleapp)
Facts from: presentation_subject_areas, presentation_tables
Rows of this packet a document must cover: 2. Each is on a line that ends with (REQUIRED).
To cite a fact, copy the marker in square brackets that follows it, exactly as written. "->" points at another row.

## The subject area

- Subject area "Densification - US Crime By State", built on business model "Densification - US Crime By State". [kb:sampleapp::pres::Densification - US Crime By State]
- Implicit fact column (the measure OBIEE uses when a query names no measure): none recorded. [kb:sampleapp::pres::Densification - US Crime By State]

## Presentation tables: what report authors see

- Presentation table "US_CRIME_BY_STATE": 6 columns; logical table(s) behind it: "US_CRIME_BY_STATE" (unit table-01-us-crime-by-state). [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE] (REQUIRED)
- Presentation table "US_CRIME_YEAR_2K_ONWARDS": 1 columns; logical table(s) behind it: "US_CRIME_YEAR_2K_ONWARDS" (unit table-02-us-crime-year-2k-onwards). [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS] (REQUIRED)

## Counts (counted from the slice's tables; a count has no Row identifier)

- Presentation tables: 2; presentation columns: 7, of which measures: 1.
- Logical tables described: 2; logical columns: 7, of which measures: 1 (measures not shown to report authors are described with their logical table).
- Logical table sources: 2; physical tables: 2; their columns: 7 (every column of each table, whether or not a logical column maps it); their keys: 2.
- Business-model joins: 1; physical joins: 1.
- Dimensions (drill paths): 0; hierarchies offered to report authors: 0.
- Variables: 0; security rows: 0.
- Reports built on the subject area: 0; dashboards placing them: 0; saved filters they use: 0.
- Errors about objects of the slice: 0; kinds of source content not read: 53 (both listed in unit gaps).

## Estate-wide items not in this slice (counts from the manifest; no Row identifier)

- These exist in the full Knowledge Base and belong to no subject area, or not to this one. They are not described in any unit and need not be covered; tell the reader they exist.
- Object permissions whose target was not recorded: 2. Find them in security_rls: kind = object_privilege and subject_id empty.
- Role privileges of packages that no permission of this slice goes through: 1. Find them in security_rls: kind = query_privilege, row_id not in this slice's security_rls.
- Init blocks that set no variable of this slice: 2. Find them in init_blocks: row_id not in this slice's init_blocks.
- Variables that no expression of this slice names: 2. Find them in variables: row_id not in this slice's variables.

## Where this came from (manifest; no Row identifier)

- Estate: sampleapp; halves of the estate that were extracted: rpd.
- The estate has no Web Catalog half, so reports and dashboards were not examined.
- Knowledge Base extracted at 2026-11-24T02:56:24Z by extractor version 0.1.0.
- Units of this slice, in writing order: overview, table-01-us-crime-by-state, table-02-us-crime-year-2k-onwards, dbtable-01-us-crime-by-state, dbtable-02-us-crime-year-2k-onwards, joins, hierarchies, variables, security, reports (one unit per dashboard or folder), saved-filters (when there are any), gaps.

