### TEST-004. Units Sold, revenue table of the monthly tab
Tests: revenue-by-month-c0-3
Compares: the Units Sold figures of the report "revenue by month" in OBIEE, the presentation column Sales Facts.Units Sold [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Units Sold], with the Units Sold field of the new tab, by Month, the same choices on both sides
Level of detail: each Month row, and the total
Filters: the Year choice of P01 and the fixed Country condition of P02, as the report holds them, on both sides
Equal when: the figures are the same to the tolerance the subject area's plan states (pilot-sales test plan, question Q4)
Needs: the measure behind the field, [test:pilot-sales#TEST-025]; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

