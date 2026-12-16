# TEST-026. Date Hierarchy rolls up: every month has one quarter and one year, and the totals agree

From the reviewed test plan (Status: reviewed 2026-12-12 (6 findings corrected, 0 turned into questions, 5 questions open)).

- Tests: [model:pilot-sales#H01]
- Compares: the members of Date Hierarchy in the model (Year, Quarter and Month of Dim Date, from T01.C02 to T01.C04), each Month against its Quarter and each Quarter against its Year, and the Revenue (M03) at each level against the Revenue at the total (no OBIEE side)
- Level of detail: each level of the hierarchy: Year, Quarter and Month
- Filters: none
- Equal when: exactly equal
- Needs: the Date table of the model and its columns (to-be-model.md, Q4 for the date column); the relationship R01 (to-be-model.md, Q5) for the Revenue at each level

## Run it by hand

This test has no pair of queries in the plan (a row count, a key, a security role, or a test that needs a person). Follow its lines above, and record the result in the test plan.
