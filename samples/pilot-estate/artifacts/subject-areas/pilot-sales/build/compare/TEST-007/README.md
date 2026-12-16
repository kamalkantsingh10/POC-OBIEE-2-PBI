# TEST-007. Row count of vw_w_region_d against the table it replaces

From the reviewed test plan (Status: reviewed 2026-12-12 (6 findings corrected, 0 turned into questions, 5 questions open)).

- Tests: [model:pilot-sales#T03]
- Compares: the number of rows of the database table W_REGION_D [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D] with the number of rows of the reporting view vw_w_region_d (T03)
- Level of detail: the whole table, one count
- Filters: none
- Equal when: exactly equal
- Needs: the gold table and gold columns of W_REGION_D, which are still missing (to-be-model.md, Q7); read access and the counts of open question Q1

## Run it by hand

This test has no pair of queries in the plan (a row count, a key, a security role, or a test that needs a person). Follow its lines above, and record the result in the test plan.
