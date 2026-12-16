# TEST-013. Every date_key of the fact view is found in the date view (R01)

From the reviewed test plan (Status: reviewed 2026-12-12 (6 findings corrected, 0 turned into questions, 5 questions open)).

- Tests: [model:pilot-sales#R01]
- Compares: every value of date_key (T04.C01) of vw_w_sales_f, the many side, with the values of date_key (T01.C01) of vw_w_date_d, the one side, and the count of rows without a match on both sides (no OBIEE side)
- Level of detail: every row of vw_w_sales_f against every row of vw_w_date_d
- Filters: none
- Equal when: exactly equal
- Needs: the relationship R01 built in the model, whose cardinality and direction wait for to-be-model.md, Q5

## Run it by hand

This test has no pair of queries in the plan (a row count, a key, a security role, or a test that needs a person). Follow its lines above, and record the result in the test plan.
