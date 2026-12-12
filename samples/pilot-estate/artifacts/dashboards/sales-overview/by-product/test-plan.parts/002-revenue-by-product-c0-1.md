### TEST-002. Brand, revenue table of the by-product tab
Tests: revenue-by-product-c0-1
Compares: the Brand values of the report "revenue by product" in OBIEE, the presentation column Product.Brand [kb:pilot-estate::pres::Pilot Sales.Product.Brand], with the Brand field of the new tab, the same choices on both sides
Level of detail: each Brand row of the table
Filters: the Product Line choice of P01 and the multi-select of P02 as the report holds them, on both sides
Equal when: exact: the same Brand values in the same order
Needs: the column behind the field, [test:pilot-sales#TEST-006]; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

