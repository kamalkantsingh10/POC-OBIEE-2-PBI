### TEST-003. Product, revenue table of the by-product tab
Tests: revenue-by-product-c0-2
Compares: the Product values of the report "revenue by product" in OBIEE, the presentation column Product.Product [kb:pilot-estate::pres::Pilot Sales.Product.Product], with the Product field of the new tab, the same choices on both sides
Level of detail: each Product row of the table
Filters: the Product Line choice of P01 and the multi-select of P02 as the report holds them, on both sides
Equal when: exact: the same Product values in the same order
Needs: the column behind the field, [test:pilot-sales#TEST-006]; the key of the product table (to-be-model design question Q6); the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

