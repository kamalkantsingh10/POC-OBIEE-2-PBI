# TEST-006. Each column of vw_w_product_d holds the value of the old column it comes from

From the reviewed test plan (Status: reviewed 2026-12-12 (6 findings corrected, 0 turned into questions, 5 questions open)).

- Tests: [model:pilot-sales#T02], [model:pilot-sales#T02.C01], [model:pilot-sales#T02.C02], [model:pilot-sales#T02.C03], [model:pilot-sales#T02.C04], [model:pilot-sales#T02.C05]
- Compares: the values of PRODUCT_KEY, PRODUCT_LINE, BRAND_NAME, PRODUCT_NAME and PACK_SIZE of W_PRODUCT_D [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.PRODUCT_KEY] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.PRODUCT_LINE] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.BRAND_NAME] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.PRODUCT_NAME] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.PACK_SIZE] with the values of product_key, product_line, brand_name, product_name and pack_size of vw_w_product_d, row by row on product_key
- Level of detail: every row, every column
- Filters: none
- Equal when: exactly equal
- Needs: the gold names of the five columns filled in (gold-names.csv), and the access and counts of open question Q1

## Run it by hand

This test has no pair of queries in the plan (a row count, a key, a security role, or a test that needs a person). Follow its lines above, and record the result in the test plan.
