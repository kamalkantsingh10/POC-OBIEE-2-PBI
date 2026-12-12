## Business table Dim Product

Dim Product is a business table of the business model "Pilot Sales BM" [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product]. It has 4 columns, none of them a measure, and one table source [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product].

### Keys

| Key | Primary key (as recorded) | Fields | Evidence |
|---|---|---|---|
| Dim Product Key | true | Product | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.key.Dim Product Key] |

### Measures

This business table has no measures.

### Fields

| Field | In sources | Evidence |
|---|---|---|
| Brand | 1 of 1: W_PRODUCT_D | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.Brand] |
| Pack Size | 1 of 1: W_PRODUCT_D | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.Pack Size] |
| Product | 1 of 1: W_PRODUCT_D | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.Product] |
| Product Line | 1 of 1: W_PRODUCT_D | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.Product Line] |

The four fields are shown to report authors in the presentation table Product under the same names [kb:pilot-estate::pres::Pilot Sales.Product.Brand] [kb:pilot-estate::pres::Pilot Sales.Product.Pack Size] [kb:pilot-estate::pres::Pilot Sales.Product.Product] [kb:pilot-estate::pres::Pilot Sales.Product.Product Line].

### Measures and fields report authors do not see

No column of this business table is hidden from report authors (not shown to report authors in this subject area: 0).

### Where the data comes from

#### Source "W_PRODUCT_D"

The source is active: true [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D]. Its priority group is not recorded (empty; it does not mean lowest), and the repository gives it no level of detail. It reads one database table, so it makes no join. It reads:

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| W_PRODUCT_D | Pilot Warehouse.PILOT_DW | none | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D#table0] |

See the section Database table W_PRODUCT_D.

The mapping of the source:

| Field | Database column | Type, nullable | Evidence |
|---|---|---|---|
| Product Line | W_PRODUCT_D.PRODUCT_LINE | VARCHAR, nullable true | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D#map0] |
| Brand | W_PRODUCT_D.BRAND_NAME | VARCHAR, nullable true | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D#map1] |
| Product | W_PRODUCT_D.PRODUCT_NAME | VARCHAR, nullable true | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D#map2] |
| Pack Size | W_PRODUCT_D.PACK_SIZE | VARCHAR, nullable true | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D#map3] |

### Points to note

- The key Dim Product Key is recorded as primary and is made of the field Product, the product name, alone [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.key.Dim Product Key]. The physical key of the database table is on PRODUCT_KEY (see the section Database table W_PRODUCT_D).
