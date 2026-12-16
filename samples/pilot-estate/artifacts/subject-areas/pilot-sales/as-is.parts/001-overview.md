## What report authors see

The subject area "Pilot Sales" is built on the business model "Pilot Sales BM" [kb:pilot-estate::pres::Pilot Sales]. The implicit fact column, the measure OBIEE uses when a query names no measure, is "none recorded" [kb:pilot-estate::pres::Pilot Sales]. The setting "auto-aggregate" is `true` [kb:pilot-estate::pres::Pilot Sales].

Report authors see four tables. Each is a presentation table whose fields come from one business table:

| Table | Fields | Business table behind it | Evidence |
|---|---|---|---|
| Date | 3 | "Dim Date" | [kb:pilot-estate::pres::Pilot Sales.Date] |
| Product | 4 | "Dim Product" | [kb:pilot-estate::pres::Pilot Sales.Product] |
| Region | 2 | "Dim Region" | [kb:pilot-estate::pres::Pilot Sales.Region] |
| Sales Facts | 4 | "Fact Sales" | [kb:pilot-estate::pres::Pilot Sales.Sales Facts] |

### Counts

These counts are counted from the tables of this subject area. They have no row identifier, so they carry no marker:

- presentation tables: 4; presentation columns: 13, of which measures: 3
- business tables described: 4; business-table columns: 13, of which measures: 3 (the measures not shown to report authors are described with their business table)
- business-table sources: 4
- database tables: 4; their columns (every column of each table, mapped or not): 18; their keys: 3
- business-model joins: 3; database joins: 3
- drill paths (dimensions): 1; hierarchies offered to report authors: 1
- variables: 1
- security rows: 3
- reports built on the subject area: 5; dashboards placing them: 1
- saved filters used: 0
- errors about objects of the subject area: 0
- kinds of source content not read: 62 (listed under "What the export did not capture")

### Estate-wide items outside this subject area's database

These counts come from the manifest and have no row identifier. No section describes them. Object permissions whose target was not recorded: 0. Role privileges of packages that no permission here goes through: 0. Init blocks that set no variable used here: 0. Variables that no expression here names: 0.

### What was examined

The estate is "pilot-estate". The halves extracted are the repository and the catalog, and the Knowledge Base was extracted at 2026-12-11T20:34:28Z, by extractor version 0.1.0 (the manifest; no row identifier). The export records 62 kinds of source content that were not read; they are listed under "What the export did not capture".
