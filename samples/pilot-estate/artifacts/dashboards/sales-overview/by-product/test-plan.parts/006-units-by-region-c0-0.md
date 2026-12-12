### TEST-006. Region, units table of the by-product tab
Tests: units-by-region-c0-0
Compares: the Region values of the report "units by region" in OBIEE, the presentation column Region.Region [kb:pilot-estate::pres::Pilot Sales.Region.Region], with the Region field of the new tab, the same choices on both sides
Level of detail: each Region row of the table
Filters: none on both sides; the report holds no filter and no prompt
Equal when: exact: the same Region values in the same order
Needs: the column behind the field, [test:pilot-sales#TEST-009]; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

