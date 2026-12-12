## What this design covers

The subject area is "Pilot Sales", built on the business model "Pilot Sales BM" [kb:pilot-estate::pres::Pilot Sales]. Its implicit fact column (the measure OBIEE uses when a query names none) is "none recorded" [kb:pilot-estate::pres::Pilot Sales]. Its auto-aggregate setting is `true` [kb:pilot-estate::pres::Pilot Sales].

The subject area has four presentation tables that report authors see. Every one of them has columns that a tab uses, so all four are "Used by a tab: yes":

| # | Table report authors see | Columns | Used by a tab | Evidence |
|---|---|---|---|---|
| 1 | Date | 3 | yes | logical table "Dim Date" [kb:pilot-estate::pres::Pilot Sales.Date] |
| 2 | Product | 4 | yes | logical table "Dim Product" [kb:pilot-estate::pres::Pilot Sales.Product] |
| 3 | Region | 2 | yes | logical table "Dim Region" [kb:pilot-estate::pres::Pilot Sales.Region] |
| 4 | Sales Facts | 4 | yes | logical table "Fact Sales" [kb:pilot-estate::pres::Pilot Sales.Sales Facts] |

Counts, as the export holds them: 4 presentation tables; 13 presentation columns, of which 3 are measures; 4 logical tables; 13 logical columns; 4 logical table sources; 4 physical tables with 18 columns and 3 keys; 3 business-model joins and 3 physical joins; 1 drill path and 1 hierarchy offered to report authors; 1 variable; 3 security rows; 5 reports built on the subject area, placed by 1 dashboard.

Not in this subject area's database, and not described here: none of the estate-wide items that the manifest counts is non-zero (object permissions with no recorded target, role privileges, init blocks and variables that no expression here names: all 0).

What the printout says was not examined: 62 kinds of source content not read.

The export was read on 2026-12-11T22:26:40Z (estate pilot-estate, extractor version 0.1.0).
