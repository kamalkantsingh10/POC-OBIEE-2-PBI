#### Model table Dim Date
Reads: T01
Date table: yes
Proposal (not from OBIEE; to be signed): a table of the semantic model named "Dim Date", read from T01 (the reporting view of W_DATE_D), and the date table of the model. Which column marks it as the date table is a decision (Q4). [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date] As-is: section "Business table Dim Date".

Keys: Dim Date Key, made of the field Month alone, marked as primary [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.key.Dim Date Key]. The key of the database table W_DATE_D is set out in T01, the view of W_DATE_D (see there). The relationships of this table are in Relationships (R items).

Sources: one source, "W_DATE_D", active, priority group not recorded, level of detail not recorded [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.src.W_DATE_D]. It reads one physical table and makes no join [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.src.W_DATE_D#table0].

Fields that are not measures:

| # | Field | Shown to report authors as | From new column | Evidence |
|---|---|---|---|---|
| 1 | Year | Year, in "Date" | T01.C02 (cal_year) | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.Year] [kb:pilot-estate::pres::Pilot Sales.Date.Year] [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.src.W_DATE_D#map0] |
| 2 | Quarter | Quarter, in "Date" | T01.C03 (cal_quarter) | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.Quarter] [kb:pilot-estate::pres::Pilot Sales.Date.Quarter] [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.src.W_DATE_D#map1] |
| 3 | Month | Month, in "Date" | T01.C04 (cal_month) | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.Month] [kb:pilot-estate::pres::Pilot Sales.Date.Month] [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.src.W_DATE_D#map2] |

Missing for this table: a date column. The view holds the day as a whole number (DATE_KEY) and no date type, and the export does not say whether W_DATE_D holds one row per day with no gap, nor the order in which Month and Quarter sort (open question Q4).

Measures: none. Dim Date has no measure; its fields are shown in the table above.
