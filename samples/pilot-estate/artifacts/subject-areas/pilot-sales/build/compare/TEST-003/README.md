# TEST-003. Each column of vw_w_date_d holds the value of the old column it comes from

From the reviewed test plan (Status: reviewed 2026-12-12 (6 findings corrected, 0 turned into questions, 5 questions open)).

- Tests: [model:pilot-sales#T01], [model:pilot-sales#T01.C01], [model:pilot-sales#T01.C02], [model:pilot-sales#T01.C03], [model:pilot-sales#T01.C04]
- Compares: the values of DATE_KEY, CAL_YEAR, CAL_QUARTER and CAL_MONTH of W_DATE_D [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.DATE_KEY] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.CAL_YEAR] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.CAL_QUARTER] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.CAL_MONTH] with the values of date_key, cal_year, cal_quarter and cal_month of vw_w_date_d, row by row on date_key
- Level of detail: every row, every column
- Filters: none
- Equal when: exactly equal
- Needs: the gold names of the four columns filled in (gold-names.csv), and the access and counts of open question Q1

## Run it by hand

This test has no pair of queries in the plan (a row count, a key, a security role, or a test that needs a person). Follow its lines above, and record the result in the test plan.
