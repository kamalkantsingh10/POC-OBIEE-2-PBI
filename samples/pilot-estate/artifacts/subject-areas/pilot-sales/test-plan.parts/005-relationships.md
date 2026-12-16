### TEST-013. Every date_key of the fact view is found in the date view (R01)
Tests: [model:pilot-sales#R01]
Compares: every value of date_key (T04.C01) of vw_w_sales_f, the many side, with the values of date_key (T01.C01) of vw_w_date_d, the one side, and the count of rows without a match on both sides (no OBIEE side)
Level of detail: every row of vw_w_sales_f against every row of vw_w_date_d
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: the relationship R01 built in the model, whose cardinality and direction wait for to-be-model.md, Q5
Dummy data: can be tried
Result:

### TEST-014. Every product_key of the fact view is found in the product view (R02)
Tests: [model:pilot-sales#R02]
Compares: every value of product_key (T04.C02) of vw_w_sales_f, the many side, with the values of product_key (T02.C01) of vw_w_product_d, the one side, and the count of rows without a match on both sides (no OBIEE side)
Level of detail: every row of vw_w_sales_f against every row of vw_w_product_d
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: the relationship R02 built in the model, whose cardinality and direction wait for to-be-model.md, Q5
Dummy data: can be tried
Result:

### TEST-015. Every region_key of the fact view is found in the region view (R03)
Tests: [model:pilot-sales#R03]
Compares: every value of region_key (T04.C03) of vw_w_sales_f, the many side, with the values of region_key (T03.C01) of vw_w_region_d, the one side, and the count of rows without a match on both sides (no OBIEE side)
Level of detail: every row of vw_w_sales_f against every row of vw_w_region_d
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: the relationship R03 built in the model, which waits for to-be-model.md, Q3 (the join inside the source) and the gold names of the region view (to-be-model.md, Q7)
Dummy data: can be tried
Result:
