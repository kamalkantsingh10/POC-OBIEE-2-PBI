### TEST-007. Revenue, margin table of the monthly tab
Tests: margin-by-month-c0-2
Compares: the Revenue figures of the report "margin by month" in OBIEE, the presentation column Sales Facts.Revenue [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Revenue], with the Revenue field of the new tab, by Month, the same choices on both sides
Level of detail: each Month row, and the total
Filters: the Year choice of P03, as the report holds it, on both sides
Equal when: the figures are the same to the tolerance the subject area's plan states (pilot-sales test plan, question Q4)
Needs: the measure behind the field, [test:pilot-sales#TEST-023]; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

