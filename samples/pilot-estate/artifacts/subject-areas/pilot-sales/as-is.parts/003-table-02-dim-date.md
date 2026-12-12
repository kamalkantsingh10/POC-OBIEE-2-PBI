## Business table Dim Date

Dim Date is a business table of the business model "Pilot Sales BM" [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date]. It has 3 columns, none of them a measure, and one table source [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date].

### Keys

| Key | Primary key (as recorded) | Fields | Evidence |
|---|---|---|---|
| Dim Date Key | true | Month | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.key.Dim Date Key] |

### Measures

This business table has no measures.

### Fields

| Field | In sources | Evidence |
|---|---|---|
| Month | 1 of 1: W_DATE_D | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.Month] |
| Quarter | 1 of 1: W_DATE_D | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.Quarter] |
| Year | 1 of 1: W_DATE_D | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.Year] |

The three fields are shown to report authors in the presentation table Date under the same names [kb:pilot-estate::pres::Pilot Sales.Date.Month] [kb:pilot-estate::pres::Pilot Sales.Date.Quarter] [kb:pilot-estate::pres::Pilot Sales.Date.Year].

### Measures and fields report authors do not see

No column of this business table is hidden from report authors (not shown to report authors in this subject area: 0).

### Where the data comes from

#### Source "W_DATE_D"

The source is active: true [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.src.W_DATE_D]. Its priority group is not recorded (empty; it does not mean lowest), and the repository gives it no level of detail. It reads one database table, so it makes no join. It reads:

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| W_DATE_D | Pilot Warehouse.PILOT_DW | none | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.src.W_DATE_D#table0] |

See the section Database table W_DATE_D.

The mapping of the source:

| Field | Database column | Type, nullable | Evidence |
|---|---|---|---|
| Year | W_DATE_D.CAL_YEAR | INT, nullable true | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.src.W_DATE_D#map0] |
| Quarter | W_DATE_D.CAL_QUARTER | VARCHAR, nullable true | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.src.W_DATE_D#map1] |
| Month | W_DATE_D.CAL_MONTH | VARCHAR, nullable true | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.src.W_DATE_D#map2] |

### Points to note

- The key Dim Date Key is recorded as primary and is made of the field Month alone, not of Year or Quarter as well [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.key.Dim Date Key]. The physical key of the database table is on DATE_KEY (see the section Database table W_DATE_D).
