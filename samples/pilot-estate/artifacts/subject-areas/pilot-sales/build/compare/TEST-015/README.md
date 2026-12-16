# TEST-015. Every region_key of the fact view is found in the region view (R03)

From the reviewed test plan (Status: reviewed 2026-12-12 (6 findings corrected, 0 turned into questions, 5 questions open)).

- Tests: [model:pilot-sales#R03]
- Compares: every value of region_key (T04.C03) of vw_w_sales_f, the many side, with the values of region_key (T03.C01) of vw_w_region_d, the one side, and the count of rows without a match on both sides (no OBIEE side)
- Level of detail: every row of vw_w_sales_f against every row of vw_w_region_d
- Filters: none
- Equal when: exactly equal
- Needs: the relationship R03 built in the model, which waits for to-be-model.md, Q3 (the join inside the source) and the gold names of the region view (to-be-model.md, Q7)

## Run it by hand

This test has no pair of queries in the plan (a row count, a key, a security role, or a test that needs a person). Follow its lines above, and record the result in the test plan.
