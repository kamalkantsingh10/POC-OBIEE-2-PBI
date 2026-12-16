## Reports not placed on a dashboard

One report in the catalog folder `pilot sales/reports` is not placed on any dashboard of this subject area: the report "quarterly revenue draft", at the catalog path `pilot sales/reports/quarterly revenue draft` [kb:pilot-estate::cat::pilot sales/reports/quarterly revenue draft]. It has one criteria block, on the subject area `"Pilot Sales"` [kb:pilot-estate::cat::pilot sales/reports/quarterly revenue draft#criteria0]. It has three plain columns, all matched exactly to a presentation column and sourced:

| # | Id | Formula | Evidence |
|---|---|---|---|
| 0 | c0 | `"Date"."Year"` | [kb:pilot-estate::cat::pilot sales/reports/quarterly revenue draft#c0.0] |
| 1 | c1 | `"Date"."Quarter"` | [kb:pilot-estate::cat::pilot sales/reports/quarterly revenue draft#c0.1] |
| 2 | c2 | `"Sales Facts"."Revenue"` | [kb:pilot-estate::cat::pilot sales/reports/quarterly revenue draft#c0.2] |

The report has no filter and no prompt. It has a compound view and a table view bound to 3 columns [kb:pilot-estate::cat::pilot sales/reports/quarterly revenue draft#view1].
