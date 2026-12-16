#### Model table Dim Product
Reads: T02
Date table: no
Proposal (not from OBIEE; to be signed): a table of the semantic model named "Dim Product", read from T02 (the reporting view of W_PRODUCT_D). Its relationship to Fact Sales is in Relationships (R items). [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product] As-is: section "Business table Dim Product".

Keys: Dim Product Key, made of the field Product alone, marked as primary [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.key.Dim Product Key]. The key of the database table W_PRODUCT_D is set out in T02, the view of W_PRODUCT_D (see there). Proposal (not from OBIEE; to be signed): the relationships of this table are on product_key (T02.C01); the logical key is kept as recorded.

Sources: one source, "W_PRODUCT_D", active, priority group not recorded, level of detail not recorded [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D]. It reads one physical table and makes no join [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D#table0].

Fields that are not measures:

| # | Field | Shown to report authors as | From new column | Evidence |
|---|---|---|---|---|
| 1 | Brand | Brand, in "Product" | T02.C03 (brand_name) | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.Brand] [kb:pilot-estate::pres::Pilot Sales.Product.Brand] [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D#map1] |
| 2 | Pack Size | Pack Size, in "Product" (not used by any tab) | T02.C05 (pack_size) | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.Pack Size] [kb:pilot-estate::pres::Pilot Sales.Product.Pack Size] [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D#map3] |
| 3 | Product | Product, in "Product" | T02.C04 (product_name) | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.Product] [kb:pilot-estate::pres::Pilot Sales.Product.Product] [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D#map2] |
| 4 | Product Line | Product Line, in "Product" | T02.C02 (product_line) | [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.Product Line] [kb:pilot-estate::pres::Pilot Sales.Product.Product Line] [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D#map0] |

Measures: none. Dim Product has no measure.
