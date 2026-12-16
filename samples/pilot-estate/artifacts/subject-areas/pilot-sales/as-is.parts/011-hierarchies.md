## Drill paths

### Date Hierarchy

The drill path "Date Hierarchy" of the business model "Pilot Sales BM" has levels, not a parent-child structure. Its path, from the top down, is Year, Quarter, Month [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy]. It is not marked as a time dimension (false). Its default root level is Year [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy]. Report authors are offered it: the presentation table Date holds the hierarchy "Date Hierarchy" with the same three levels [kb:pilot-estate::pres::Pilot Sales.Date.Date Hierarchy].

| Level | Level above | Level(s) below | Key column | Keys (name; fields; primary and drill-down as recorded) | Member count as recorded | Shown to report authors as | Evidence |
|---|---|---|---|---|---|---|---|
| Year | none recorded (a top level) | Quarter | "Dim Date"."Year" | Year Key; Year; primary true; drill-down true; chronological key not recorded | 5 | level Year, showing column Year | [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Year] [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Year.key.Year Key] [kb:pilot-estate::pres::Pilot Sales.Date.Date Hierarchy.Year] |
| Quarter | Year | Month | "Dim Date"."Quarter" | Quarter Key; Quarter; primary true; drill-down true; chronological key not recorded | 20 | level Quarter, showing column Quarter | [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Quarter] [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Quarter.key.Quarter Key] [kb:pilot-estate::pres::Pilot Sales.Date.Date Hierarchy.Quarter] |
| Month | Quarter | none recorded (a lowest level) | "Dim Date"."Month" | Month Key; Month; primary true; drill-down true; chronological key not recorded | 60 | level Month, showing column Month | [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Month] [kb:pilot-estate::bmm::Pilot Sales BM.Date Hierarchy.Month.key.Month Key] [kb:pilot-estate::pres::Pilot Sales.Date.Date Hierarchy.Month] |

The subject area has one drill path (dimensions: 1) and one hierarchy offered to report authors (hierarchies offered: 1), both Date Hierarchy (counted in the section What report authors see).
