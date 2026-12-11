# Overview of subject area "Sample Sales"
Unit: overview
Kind: overview
Subject area: Sample Sales (estate sampleapp)
Facts from: presentation_subject_areas, presentation_tables
Rows of this packet a document must cover: 6. Each is on a line that ends with (REQUIRED).
To cite a fact, copy the marker in square brackets that follows it, exactly as written. "->" points at another row.

## The subject area

- Subject area "Sample Sales", built on business model "SAMPLESALES". [kb:sampleapp::pres::Sample Sales]
- Implicit fact column (the measure OBIEE uses when a query names no measure): "Fact Target"."Revenue" -> sampleapp::bmm::SAMPLESALES.Fact Target.Revenue [kb:sampleapp::pres::Sample Sales]
- Other names (aliases) of the subject area: `SAMPLESALES` [kb:sampleapp::pres::Sample Sales]

## Presentation tables: what report authors see

- Presentation table "Dim Offices": 9 columns; logical table(s) behind it: "Dim Offices" (unit table-03-dim-offices). [kb:sampleapp::pres::Sample Sales.Dim Offices] (REQUIRED)
- Presentation table "Dim Products": 9 columns; logical table(s) behind it: "Dim Products" (unit table-04-dim-products). [kb:sampleapp::pres::Sample Sales.Dim Products] (REQUIRED)
- Presentation table "Dim Sales Rep": 5 columns; logical table(s) behind it: "Dim Sales Rep" (unit table-06-dim-sales-rep). [kb:sampleapp::pres::Sample Sales.Dim Sales Rep] (REQUIRED)
- Presentation table "Dim Time": 6 columns; logical table(s) behind it: "Dim Time" (unit table-07-dim-time). [kb:sampleapp::pres::Sample Sales.Dim Time] (REQUIRED)
    - Name shown to users (display name), as written: `VALUEOF(NQ_SESSION.CN_Sample_Sales_Dim_Time)` [kb:sampleapp::pres::Sample Sales.Dim Time]
        - Names variable `CN_Sample_Sales_Dim_Time` inside VALUEOF(...): unit variables lists every such name and says whether the repository defines it.
- Presentation table "Fact Revenue": 15 columns; logical table(s) behind it: "Fact Revenue" (unit table-01-fact-revenue). [kb:sampleapp::pres::Sample Sales.Fact Revenue] (REQUIRED)
- Presentation table "Fact Target": 5 columns; logical table(s) behind it: "Fact Target" (unit table-02-fact-target). [kb:sampleapp::pres::Sample Sales.Fact Target] (REQUIRED)

## Counts (counted from the slice's tables; a count has no Row identifier)

- Presentation tables: 6; presentation columns: 49, of which measures: 8.
- Logical tables described: 7; logical columns: 63, of which measures: 11 (measures not shown to report authors are described with their logical table).
- Logical table sources: 12; physical tables: 13; their columns: 113 (every column of each table, whether or not a logical column maps it); their keys: 8.
- Business-model joins: 7; physical joins: 17.
- Dimensions (drill paths): 4; hierarchies offered to report authors: 4.
- Variables: 1; security rows: 7.
- Reports built on the subject area: 0; dashboards placing them: 0; saved filters they use: 0.
- Errors about objects of the slice: 0; kinds of source content not read: 95 (both listed in unit gaps).

## Estate-wide items not in this slice (counts from the manifest; no Row identifier)

- These exist in the full Knowledge Base and belong to no subject area, or not to this one. They are not described in any unit and need not be covered; tell the reader they exist.
- Object permissions whose target was not recorded: 2. Find them in security_rls: kind = object_privilege and subject_id empty.
- Role privileges of packages that no permission of this slice goes through: 0. Find them in security_rls: kind = query_privilege, row_id not in this slice's security_rls.
- Init blocks that set no variable of this slice: 1. Find them in init_blocks: row_id not in this slice's init_blocks.
- Variables that no expression of this slice names: 1. Find them in variables: row_id not in this slice's variables.

## Where this came from (manifest; no Row identifier)

- Estate: sampleapp; halves of the estate that were extracted: rpd.
- The estate has no Web Catalog half, so reports and dashboards were not examined.
- Knowledge Base extracted at 2026-11-24T02:56:24Z by extractor version 0.1.0.
- Units of this slice, in writing order: overview, table-01-fact-revenue, table-02-fact-target, table-03-dim-offices, table-04-dim-products, table-05-dim-products-translated, table-06-dim-sales-rep, table-07-dim-time, dbtable-01-employee, dbtable-02-emp-parent-child, dbtable-03-factcrossjoin, dbtable-04-samp-offices-d, dbtable-05-samp-products-d, dbtable-06-samp-products-d-translation, dbtable-07-samp-revenue-a, dbtable-08-samp-revenue-a-mth, dbtable-09-samp-revenue-a-yr, dbtable-10-samp-revenue-f, dbtable-11-samp-targets-f, dbtable-12-samp-time-day-d, dbtable-13-samp-time-mth-d, joins, hierarchies, variables, security, reports (one unit per dashboard or folder), saved-filters (when there are any), gaps.

