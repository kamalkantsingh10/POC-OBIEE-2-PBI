# TEST-005. Key of vw_w_product_d is unique and never empty

From the reviewed test plan (Status: reviewed 2026-12-12 (6 findings corrected, 0 turned into questions, 5 questions open)).

- Tests: [model:pilot-sales#T02], [model:pilot-sales#T02.C01]
- Compares: the values of product_key (T02.C01), the key of the view, which is the key W_PRODUCT_D_PK made of PRODUCT_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.key.W_PRODUCT_D_PK]: no value repeated and no value empty (no OBIEE side)
- Level of detail: every row of vw_w_product_d
- Filters: none
- Equal when: exactly equal
- Needs: the view vw_w_product_d built over the gold table dim_product

## Run it by hand

This test has no pair of queries in the plan (a row count, a key, a security role, or a test that needs a person). Follow its lines above, and record the result in the test plan.
