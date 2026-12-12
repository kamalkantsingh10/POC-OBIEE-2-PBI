### TEST-007. Product Line, units table of the by-product tab
Tests: units-by-region-c0-1
Compares: the Product Line values of the report "units by region" in OBIEE, the presentation column Product.Product Line [kb:pilot-estate::pres::Pilot Sales.Product.Product Line], with the Product Line field of the new tab, the same choices on both sides
Level of detail: each Product Line row of the table
Filters: none on both sides; the report holds no filter and no prompt
Equal when: exact: the same Product Line values in the same order
Needs: the column behind the field, [test:pilot-sales#TEST-006]; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

