# TEST-011. Key of vw_w_sales_f is unique and never empty

From the reviewed test plan (Status: reviewed 2026-12-12 (6 findings corrected, 0 turned into questions, 5 questions open)).

- Tests: [model:pilot-sales#T04]
- Compares: the key of vw_w_sales_f, once the design has set it: the export records no key for W_SALES_F [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F], so the test waits for to-be-model.md, Q1; no value repeated and no value empty (no OBIEE side)
- Level of detail: every row of vw_w_sales_f
- Filters: none
- Equal when: exactly equal
- Needs: the key of W_SALES_F that to-be-model.md, Q1 sets; the view vw_w_sales_f built over the gold table fact_sales

## Run it by hand

This test has no pair of queries in the plan (a row count, a key, a security role, or a test that needs a person). Follow its lines above, and record the result in the test plan.
