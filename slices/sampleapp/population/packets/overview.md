# Overview of subject area "Population"
Unit: overview
Kind: overview
Subject area: Population (estate sampleapp)
Facts from: presentation_subject_areas, presentation_tables
Rows of this packet a document must cover: 2. Each is on a line that ends with (REQUIRED).
To cite a fact, copy the marker in square brackets that follows it, exactly as written. "->" points at another row.

## The subject area

- Subject area "Population", built on business model "Population". [kb:sampleapp::pres::Population]
- Implicit fact column (the measure OBIEE uses when a query names no measure): none recorded. [kb:sampleapp::pres::Population]

## Presentation tables: what report authors see

- Presentation table "Facts": 1 columns; logical table(s) behind it: "Population" (unit table-01-population). [kb:sampleapp::pres::Population.Facts] (REQUIRED)
    - Other names (aliases): `Population#1` [kb:sampleapp::pres::Population.Facts]
- Presentation table "Region": 2 columns; logical table(s) behind it: "Region" (unit table-02-region). [kb:sampleapp::pres::Population.Region] (REQUIRED)

## Counts (counted from the slice's tables; a count has no Row identifier)

- Presentation tables: 2; presentation columns: 3, of which measures: 1.
- Logical tables described: 2; logical columns: 7, of which measures: 1 (measures not shown to report authors are described with their logical table).
- Logical table sources: 3; physical tables: 3; their columns: 8 (every column of each table, whether or not a logical column maps it); their keys: 2.
- Business-model joins: 1; physical joins: 2.
- Dimensions (drill paths): 1; hierarchies offered to report authors: 1.
- Variables: 0; security rows: 0.
- Reports built on the subject area: 0; dashboards placing them: 0; saved filters they use: 0.
- Errors about objects of the slice: 0; kinds of source content not read: 70 (both listed in unit gaps).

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
- Units of this slice, in writing order: overview, table-01-population, table-02-region, dbtable-01-pop-city, dbtable-02-pop-population, dbtable-03-pop-state, joins, hierarchies, variables, security, reports (one unit per dashboard or folder), saved-filters (when there are any), gaps.

