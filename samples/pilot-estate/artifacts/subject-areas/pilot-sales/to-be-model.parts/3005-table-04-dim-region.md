#### Model table Dim Region
Reads: T03
Date table: no
Proposal (not from OBIEE; to be signed): a table of the semantic model named "Dim Region", read from T03 (the reporting view of W_REGION_D). Its relationship to Fact Sales is in Relationships (R items). [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region] As-is: section "Business table Dim Region".

Keys: Dim Region Key, made of the field Region alone, marked as primary [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.key.Dim Region Key]. The key of the database table W_REGION_D is set out in T03, the view of W_REGION_D (see there). Proposal (not from OBIEE; to be signed): the relationship of this table to Fact Sales is on region_key (T03.C01); the logical key is kept as recorded. No field of this table is mapped from REGION_KEY [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.src.W_REGION_D].

Sources: one source, "W_REGION_D", active, priority group not recorded, level of detail not recorded [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.src.W_REGION_D]. It reads one physical table and makes no join [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.src.W_REGION_D#table0].

Fields that are not measures:

| # | Field | Shown to report authors as | From new column | Evidence |
|---|---|---|---|---|
| 1 | Country | Country, in "Region" | T03.C03 (country_name) | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.Country] [kb:pilot-estate::pres::Pilot Sales.Region.Country] [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.src.W_REGION_D#map1] |
| 2 | Region | Region, in "Region" | T03.C02 (region_name) | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.Region] [kb:pilot-estate::pres::Pilot Sales.Region.Region] [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.src.W_REGION_D#map0] |

Measures: none. Dim Region has no measure.
