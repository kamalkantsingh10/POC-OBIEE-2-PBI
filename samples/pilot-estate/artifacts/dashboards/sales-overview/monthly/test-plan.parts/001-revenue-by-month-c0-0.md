### TEST-001. Year, revenue table of the monthly tab
Tests: revenue-by-month-c0-0
Compares: the Year values of the report "revenue by month" in OBIEE, the presentation column Date.Year [kb:pilot-estate::pres::Pilot Sales.Date.Year], with the Year field of the new tab, the same choices on both sides
Level of detail: each Year row of the table
Filters: the Year choice of P01 and the fixed Country condition of P02, as the report holds them, on both sides
Equal when: exact: the same Year values in the same order
Needs: the column behind the field, [test:pilot-sales#TEST-003]; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

