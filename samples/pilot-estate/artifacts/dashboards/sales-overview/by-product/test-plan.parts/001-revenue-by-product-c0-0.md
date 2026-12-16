### TEST-001. Product Line, revenue table of the by-product tab
Tests: revenue-by-product-c0-0
Compares: the Product Line values of the report "revenue by product" in OBIEE, the presentation column Product.Product Line [kb:pilot-estate::pres::Pilot Sales.Product.Product Line], with the Product Line field of the new tab, the same choices on both sides
Level of detail: each Product Line row of the table
Filters: the Product Line choice of P01 and the multi-select of P02 as the report holds them, on both sides
Equal when: exact: the same Product Line values in the same order
Needs: the column behind the field, [test:pilot-sales#TEST-006]; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

