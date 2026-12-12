# TEST-008. Key of vw_w_region_d is unique and never empty

From the reviewed test plan (Status: reviewed 2026-12-12 (6 findings corrected, 0 turned into questions, 5 questions open)).

- Tests: [model:pilot-sales#T03], [model:pilot-sales#T03.C01]
- Compares: the values of region_key (T03.C01), the key of the view, which is the key W_REGION_D_PK made of REGION_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.key.W_REGION_D_PK]: no value repeated and no value empty (no OBIEE side)
- Level of detail: every row of vw_w_region_d
- Filters: none
- Equal when: exactly equal
- Needs: the view vw_w_region_d built, which waits for the gold names (to-be-model.md, Q7)

## Run it by hand

This test has no pair of queries in the plan (a row count, a key, a security role, or a test that needs a person). Follow its lines above, and record the result in the test plan.
