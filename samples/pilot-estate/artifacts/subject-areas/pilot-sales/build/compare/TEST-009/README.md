# TEST-009. Each column of vw_w_region_d holds the value of the old column it comes from

From the reviewed test plan (Status: reviewed 2026-12-12 (6 findings corrected, 0 turned into questions, 5 questions open)).

- Tests: [model:pilot-sales#T03], [model:pilot-sales#T03.C01], [model:pilot-sales#T03.C02], [model:pilot-sales#T03.C03]
- Compares: the values of REGION_KEY, REGION_NAME and COUNTRY_NAME of W_REGION_D [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.REGION_KEY] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.REGION_NAME] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.COUNTRY_NAME] with the values of region_key, region_name and country_name of vw_w_region_d, row by row on region_key
- Level of detail: every row, every column
- Filters: none
- Equal when: exactly equal
- Needs: the gold names of the table and its three columns (to-be-model.md, Q7), and the access and counts of open question Q1

## Run it by hand

This test has no pair of queries in the plan (a row count, a key, a security role, or a test that needs a person). Follow its lines above, and record the result in the test plan.
