# TEST-004. Row count of vw_w_product_d against the table it replaces

From the reviewed test plan (Status: reviewed 2026-12-12 (6 findings corrected, 0 turned into questions, 5 questions open)).

- Tests: [model:pilot-sales#T02]
- Compares: the number of rows of the database table W_PRODUCT_D [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D] with the number of rows of the reporting view vw_w_product_d (T02)
- Level of detail: the whole table, one count
- Filters: none
- Equal when: exactly equal
- Needs: read access to the schema PILOT_DW and to the gold table dim_product, and the counts run by hand (open question Q1)

## Run it by hand

This test has no pair of queries in the plan (a row count, a key, a security role, or a test that needs a person). Follow its lines above, and record the result in the test plan.
