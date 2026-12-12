### TEST-009. Margin %, margin table of the monthly tab
Tests: margin-by-month-c0-4
Compares: the Margin % figures of the report "margin by month" in OBIEE, the calculated column 4 of the report [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.4], with the Margin % field of the new tab, by Month, the same choices on both sides
Level of detail: each Month row, and the total
Filters: the Year choice of P03, as the report holds it, on both sides
Equal when: the figures are the same to the tolerance the subject area's plan states (pilot-sales test plan, question Q4)
Needs: the measure behind the field, [test:pilot-sales#TEST-027]; the Revenue and Cost measures it is made of, [test:pilot-sales#TEST-019] and [test:pilot-sales#TEST-023]; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

