### TEST-008. Units Sold, units table of the by-product tab
Tests: units-by-region-c0-2
Compares: the Units Sold figures of the report "units by region" in OBIEE, the presentation column Sales Facts.Units Sold [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Units Sold], with the Units Sold field of the new tab, by Region and Product Line, the same choices on both sides
Level of detail: each Region and Product Line row, and the total
Filters: none on both sides; the report holds no filter and no prompt
Equal when: the figures are the same to the tolerance the subject area's plan states (pilot-sales test plan, question Q4)
Needs: the measure behind the field, [test:pilot-sales#TEST-025]; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

