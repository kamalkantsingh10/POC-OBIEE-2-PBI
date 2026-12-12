### TEST-006. Month, margin table of the monthly tab
Tests: margin-by-month-c0-1
Compares: the Month values of the report "margin by month" in OBIEE, the presentation column Date.Month [kb:pilot-estate::pres::Pilot Sales.Date.Month], with the Month field of the new tab, the same choices on both sides
Level of detail: each Month row of the table
Filters: the Year choice of P03, as the report holds it, on both sides
Equal when: exact: the same Month values in the same order
Needs: the column behind the field, [test:pilot-sales#TEST-003]; the Month key of the date table (to-be-model design question Q5); the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

