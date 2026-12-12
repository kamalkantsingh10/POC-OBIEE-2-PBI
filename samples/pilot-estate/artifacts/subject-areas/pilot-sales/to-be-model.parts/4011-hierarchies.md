### Hierarchies

#### H01. Date Hierarchy
Used by a tab: yes
Kind as printed: a dimension (drill path) of the business model "Pilot Sales BM", marked as a time dimension: false; default root level: Year [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy]. Offered to report authors in the presentation table Date [kb:pilot-estate::pres::Pilot Sales.Date.Date Hierarchy].
As-is: section "Drill paths".

| # | Level | Key field | From new column | Evidence |
|---|---|---|---|---|
| 1 | Year | "Dim Date"."Year" (key Year Key, primary) | T01.C02 (cal_year) | [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Year] [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Year.key.Year Key] [kb:pilot-estate::pres::Pilot Sales.Date.Date Hierarchy.Year] |
| 2 | Quarter | "Dim Date"."Quarter" (key Quarter Key, primary) | T01.C03 (cal_quarter) | [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Quarter] [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Quarter.key.Quarter Key] [kb:pilot-estate::pres::Pilot Sales.Date.Date Hierarchy.Quarter] |
| 3 | Month | "Dim Date"."Month" (key Month Key, primary) | T01.C04 (cal_month) | [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Month] [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Month.key.Month Key] [kb:pilot-estate::pres::Pilot Sales.Date.Date Hierarchy.Month] |

Proposal: none until Q4 is answered (the date column and the sort order of Month and Quarter).
