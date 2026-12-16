## Business table Dim Region

Dim Region is a business table of the business model "Pilot Sales BM" [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region]. It has 2 columns, none of them a measure, and one table source [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region].

### Keys

| Key | Primary key (as recorded) | Fields | Evidence |
|---|---|---|---|
| Dim Region Key | true | Region | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.key.Dim Region Key] |

### Measures

This business table has no measures.

### Fields

| Field | In sources | Evidence |
|---|---|---|
| Country | 1 of 1: W_REGION_D | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.Country] |
| Region | 1 of 1: W_REGION_D | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.Region] |

The two fields are shown to report authors in the presentation table Region under the same names [kb:pilot-estate::pres::Pilot Sales.Region.Country] [kb:pilot-estate::pres::Pilot Sales.Region.Region].

### Measures and fields report authors do not see

No column of this business table is hidden from report authors (not shown to report authors in this subject area: 0).

### Where the data comes from

#### Source "W_REGION_D"

The source is active: true [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.src.W_REGION_D]. Its priority group is not recorded (empty; it does not mean lowest), and the repository gives it no level of detail. It reads one database table, so it makes no join. It reads:

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| W_REGION_D | Pilot Warehouse.PILOT_DW | none | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.src.W_REGION_D#table0] |

See the section Database table W_REGION_D.

The mapping of the source:

| Field | Database column | Type, nullable | Evidence |
|---|---|---|---|
| Region | W_REGION_D.REGION_NAME | VARCHAR, nullable true | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.src.W_REGION_D#map0] |
| Country | W_REGION_D.COUNTRY_NAME | VARCHAR, nullable true | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.src.W_REGION_D#map1] |

### Points to note

- The key Dim Region Key is recorded as primary and is made of the field Region, the region name, alone [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.key.Dim Region Key].
- No field of this business table is mapped from the column REGION_KEY of W_REGION_D; the source maps only REGION_NAME and COUNTRY_NAME [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.src.W_REGION_D]. The source of Fact Sales joins W_REGION_D on that column (see the section Business table Fact Sales).
