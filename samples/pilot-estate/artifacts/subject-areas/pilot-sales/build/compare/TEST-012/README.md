# TEST-012. Each column of vw_w_sales_f holds the value of the old column it comes from

From the reviewed test plan (Status: reviewed 2026-12-12 (6 findings corrected, 0 turned into questions, 5 questions open)).

- Tests: [model:pilot-sales#T04], [model:pilot-sales#T04.C01], [model:pilot-sales#T04.C02], [model:pilot-sales#T04.C03], [model:pilot-sales#T04.C04], [model:pilot-sales#T04.C05], [model:pilot-sales#T04.C06]
- Compares: the values of DATE_KEY, PRODUCT_KEY, REGION_KEY, SALES_AMT, UNITS_SOLD and COST_AMT of W_SALES_F [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.SALES_AMT] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.UNITS_SOLD] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.COST_AMT] with the values of date_key, product_key, region_key, sales_amt, units_sold and cost_amt of vw_w_sales_f, row by row on the key once set (to-be-model.md, Q1)
- Level of detail: every row, every column
- Filters: none
- Equal when: exactly equal
- Needs: the gold names of the six columns (gold-names.csv), the key of to-be-model.md, Q1 for the row matching, and the access and counts of open question Q1

## Run it by hand

This test has no pair of queries in the plan (a row count, a key, a security role, or a test that needs a person). Follow its lines above, and record the result in the test plan.
