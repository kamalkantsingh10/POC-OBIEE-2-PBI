# Notes for the summary
## overview: What report authors see
- The subject area "Population" is built on the business model "Population"; no implicit fact column is recorded [kb:sampleapp::pres::Population].
- Two presentation tables: Facts (1 field, business table Population, alias `Population#1`) [kb:sampleapp::pres::Population.Facts] and Region (2 fields) [kb:sampleapp::pres::Population.Region].
- Estate "sampleapp"; extracted at 2026-12-11T00:00:00Z (extractor 0.1.0); only the repository half is present, so reports and dashboards were not examined (no marker, from the manifest).
- Counts: 3 database tables, 8 columns, 2 keys, 1 business-model join, 2 database joins, 1 drill path, 0 variables, 0 security rows, 0 reports.
- Questions: none
- Correction: none
## table-01-population: Population
- Business table Population: 3 columns, 1 measure (Population, summed by SUM("Population"."Population"."Population")), 2 columns not shown to report authors (CITY_ID, STATE_ID), 1 source; no key recorded [kb:sampleapp::bmm::Population.Population].
- Measure Population is shown to report authors as Population in the presentation table Facts [kb:sampleapp::pres::Population.Facts.Population].
- Source POP_POPULATION: active; no priority group recorded; no level of detail recorded; reads only POP_POPULATION, so no join [kb:sampleapp::bmm::Population.Population.src.POP_POPULATION].
- Mapping: CITY_ID, Population and STATE_ID from POP_POPULATION columns (types DOUBLE, precision 22) [kb:sampleapp::bmm::Population.Population.src.POP_POPULATION#map0] [#map1] [#map2].
- Questions: Q1 what one row of POP_POPULATION holds and whether the measure Population is meant to be summed over all its rows
- Correction: none
## table-02-region: Region
- Business table Region: 4 columns, no measures, 2 columns not shown to report authors (City ID, State ID), 2 sources; key ID (primary, made of "City ID") [kb:sampleapp::bmm::Population.Region.key.ID].
- Shown to report authors: City in presentation table Region [kb:sampleapp::pres::Population.Region.City]; State in presentation table Region [kb:sampleapp::pres::Population.Region.State].
- Source POP_CITY: active; no priority group recorded; no level of detail; reads only POP_CITY, so no join [kb:sampleapp::bmm::Population.Region.src.POP_CITY]. Maps City ID and State ID both from POP_CITY.ID [#map2] [#map0]; City from POP_CITY.CITY [#map1].
- Source POP_STATE: active; no priority group recorded; no level of detail; reads only POP_STATE, so no join [kb:sampleapp::bmm::Population.Region.src.POP_STATE]. Maps State ID from POP_STATE.ID [#map0]; State from POP_STATE.STATE [#map1].
- Observation: the column POP_CITY.ID is mapped to the logical field City ID and to the logical field State ID in source POP_CITY; to set beside the key of Region and the sources of Region (see the section Database table POP_CITY when it is written).
- Questions: Q2 why both City ID and State ID in POP_CITY map from POP_CITY.ID, and what each holds
- To check in a later part: whether the database table POP_CITY records a key on ID (Database table POP_CITY unit)
- Correction: none
## dbtable-01-pop-city: Database table POP_CITY
- POP_CITY: in xe.SAMPLESALES, type none, not an alias; 3 columns (2 mapped by Population fields), 1 key ID (not stated whether primary) [kb:sampleapp::phys::xe.SAMPLESALES.POP_CITY]; key columns: ID [kb:sampleapp::phys::xe.SAMPLESALES.POP_CITY.key.ID]. Read by source POP_CITY of Region.
- Observation: column POP_CITY.STATE_ID is not mapped by any field of this subject area [kb:sampleapp::phys::xe.SAMPLESALES.POP_CITY.STATE_ID]; to set beside the Region section, where POP_CITY.ID feeds both City ID and State ID.
- Observation: POP_POPULATION.CITY_ID has a foreign key to POP_CITY.ID [kb:sampleapp::phys::xe.SAMPLESALES.POP_CITY] (a join; to set beside the joins unit).
- Questions: none
- Correction: none
## dbtable-02-pop-population: Database table POP_POPULATION
- POP_POPULATION: in xe.SAMPLESALES, type none, not an alias; 3 columns, all mapped by Population fields (CITY_ID, POPULATION, STATE_ID); no key recorded [kb:sampleapp::phys::xe.SAMPLESALES.POP_POPULATION]. Read by source POP_POPULATION of Population.
- Observation: POP_POPULATION has no key recorded, while the measure Population sums over its rows (see the section Population and open question Q1) [kb:sampleapp::phys::xe.SAMPLESALES.POP_POPULATION].
- Questions: none
- Correction: none
## dbtable-03-pop-state: Database table POP_STATE
- POP_STATE: in xe.SAMPLESALES, type none, not an alias; 2 columns (ID, STATE), both mapped by Region fields; 1 key ID (not stated whether primary) [kb:sampleapp::phys::xe.SAMPLESALES.POP_STATE]; key columns: ID [kb:sampleapp::phys::xe.SAMPLESALES.POP_STATE.key.ID]. Read by source POP_STATE of Region.
- Observation: one foreign key from POP_POPULATION.STATE_ID to POP_STATE.ID [kb:sampleapp::phys::xe.SAMPLESALES.POP_STATE] (to set beside the joins unit).
- Questions: none
- Correction: none
## joins: How the tables relate
- Business-model join: Region (0..1) to Population (n..n), join type Inner; no join columns recorded [kb:sampleapp::bmm::joins.Relationship_2004:22541384662481].
- Database joins: foreign key CITY_ID from POP_POPULATION to POP_CITY.ID, and foreign key STATE_ID from POP_POPULATION to POP_STATE.ID; cardinality not recorded [kb:sampleapp::phys::xe.SAMPLESALES.POP_POPULATION.CITY_ID] [kb:sampleapp::phys::xe.SAMPLESALES.POP_POPULATION.STATE_ID].
- Questions: Q3 which fields the business-model join between Region and Population is made on
- Correction: none
## hierarchies: Drill paths
- Drill path RegionDim (levels, not parent-child): Grand Total > State > City; default root Grand Total; 3 levels; each with member count 1 as recorded [kb:sampleapp::bmm::Population.RegionDim].
- Level State has two keys: STATE (drill-down used) and State ID (primary key of the level); level City has CITY (primary, drill-down) and City ID [kb:sampleapp::bmm::Population.RegionDim.State.key.STATE] [kb:sampleapp::bmm::Population.RegionDim.City.key.CITY].
- Report authors are offered it: hierarchy RegionDim in presentation table Region [kb:sampleapp::pres::Population.Region.RegionDim].
- Questions: none
- Correction: none
## variables: Values set per user or for the whole system
- No variable used by this subject area; no VALUEOF name in its texts (no row identifier, from the unit).
- Questions: none
- Correction: none
## security: Security
- No row filter recorded for its table sources; no permission recorded on its objects (no row identifier, from the unit).
- Questions: none
- Correction: none
## reports: Reports built on this subject area
- Reports and dashboards not examined: the estate has no Web Catalog half; calculations, filters and prompts inside reports are unknown (no row identifier).
- Questions: none
- Correction: none
## gaps: What the export did not capture
- No error about an object of this subject area (no row identifier). Unread content over the whole estate: 70 rows, 1698 occurrences; the totals are over the whole estate, not this subject area alone.
- Questions: none
- Correction: none
## review
- Correction (joins): the pairing rule of the foreign keys now carries the printed condition "when the two lists have the same length"; no longer: "The export pairs the columns of each foreign key in the order given."; supersedes no note
- Correction (hierarchies): drill path RegionDim: "Marked as a time dimension: not recorded." (the printout's words); no longer: "It is not marked as a time dimension"; supersedes no note
- Correction (variables): the subject area's database holds no variable; no VALUEOF name in its texts; no run-time value recorded; no longer: "This subject area uses no variable"; supersedes no note
- Correction (reports): count of reports built on the subject area is 0 (counted), not checked, since reports were not examined; no longer: "The export records no report built on this subject area"; supersedes no note
- Correction (gaps): identifiers not read are internal identifiers whose element content is read, so no meaning is missing (printout wording); no longer: "the export holds no missing meaning for them"; supersedes no note
- Correction (observations): the side of the POP_CITY observation now states only that the source maps State ID from POP_CITY.ID; no longer: "not from STATE_ID"; supersedes no note
