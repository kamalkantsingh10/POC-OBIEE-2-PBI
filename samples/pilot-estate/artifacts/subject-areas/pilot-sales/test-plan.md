Status: reviewed 2026-12-12 (6 findings corrected, 0 turned into questions, 5 questions open)

# Test plan: Pilot Sales

**What this is.** The plan for proving the shared design of the subject area Pilot Sales against OBIEE before anything is built on it: the four new tables and views, the three relationships, the five measures, the hierarchy and the two security rules. Each item of the design is named by at least one test. A test of a figure compares a figure of OBIEE with the same figure of the model and carries the two queries that produce them; a test of a key, a row count, a relationship, a role or the model alone says how it is run and has no queries.

**How to read it.** Each test is numbered and says what is compared on both sides, at which level of detail, with which choices, and what counts as equal (exactly equal; there is no tolerance). The OBIEE side of a measure is the formula copied from the design, with its citation. Where an expected result or a rule cannot be stated from the design and the Knowledge Base, the test says what it waits for, and an open question says how to get the answer.

| Design | to-be-model.md |
|---|---|
| Its status | Status: reviewed 2026-12-12 (18 findings corrected, 0 turned into questions, 8 questions open) |

**The count.** 28 tests (TEST-001 to TEST-028): 12 for the four tables (a row count, a key and the columns of each), 3 for the relationships, 10 figure tests (the measures Cost, Gross Margin, Revenue and Units Sold, each in total and by Year; Margin %, in total and by Year and Month, the grain of the report), 1 for the hierarchy and 2 for the security rules. Ten figure tests carry the query pairs. Ten tests can be tried on dummy data: the four keys, the three relationships, the hierarchy and the two security rules. The other eighteen are run by hand. Five open questions (Q1 to Q5) are asked of the people who hold the answers, and each test that waits for one names it. No row count, figure, tolerance or role member is guessed.

### TEST-001. Row count of vw_w_date_d against the table it replaces
Tests: [model:pilot-sales#T01]
Compares: the number of rows of the database table W_DATE_D [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D] with the number of rows of the reporting view vw_w_date_d (T01)
Level of detail: the whole table, one count
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: read access to the schema PILOT_DW and to the gold table dim_calendar, and the counts run by hand (open question Q1)
Dummy data: cannot be tried (it compares the old table with the view)
Result:

### TEST-002. Key of vw_w_date_d is unique and never empty
Tests: [model:pilot-sales#T01], [model:pilot-sales#T01.C01]
Compares: the values of date_key (T01.C01), the key of the view, which is the key W_DATE_D_PK made of DATE_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.key.W_DATE_D_PK]: no value repeated and no value empty (no OBIEE side)
Level of detail: every row of vw_w_date_d
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: the view vw_w_date_d built over the gold table dim_calendar
Dummy data: can be tried
Result:

### TEST-003. Each column of vw_w_date_d holds the value of the old column it comes from
Tests: [model:pilot-sales#T01], [model:pilot-sales#T01.C01], [model:pilot-sales#T01.C02], [model:pilot-sales#T01.C03], [model:pilot-sales#T01.C04]
Compares: the values of DATE_KEY, CAL_YEAR, CAL_QUARTER and CAL_MONTH of W_DATE_D [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.DATE_KEY] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.CAL_YEAR] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.CAL_QUARTER] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.CAL_MONTH] with the values of date_key, cal_year, cal_quarter and cal_month of vw_w_date_d, row by row on date_key
Level of detail: every row, every column
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: the gold names of the four columns filled in (gold-names.csv), and the access and counts of open question Q1
Dummy data: cannot be tried (it compares the old table with the view over the gold layer)
Result:

### TEST-004. Row count of vw_w_product_d against the table it replaces
Tests: [model:pilot-sales#T02]
Compares: the number of rows of the database table W_PRODUCT_D [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D] with the number of rows of the reporting view vw_w_product_d (T02)
Level of detail: the whole table, one count
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: read access to the schema PILOT_DW and to the gold table dim_product, and the counts run by hand (open question Q1)
Dummy data: cannot be tried (it compares the old table with the view)
Result:

### TEST-005. Key of vw_w_product_d is unique and never empty
Tests: [model:pilot-sales#T02], [model:pilot-sales#T02.C01]
Compares: the values of product_key (T02.C01), the key of the view, which is the key W_PRODUCT_D_PK made of PRODUCT_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.key.W_PRODUCT_D_PK]: no value repeated and no value empty (no OBIEE side)
Level of detail: every row of vw_w_product_d
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: the view vw_w_product_d built over the gold table dim_product
Dummy data: can be tried
Result:

### TEST-006. Each column of vw_w_product_d holds the value of the old column it comes from
Tests: [model:pilot-sales#T02], [model:pilot-sales#T02.C01], [model:pilot-sales#T02.C02], [model:pilot-sales#T02.C03], [model:pilot-sales#T02.C04], [model:pilot-sales#T02.C05]
Compares: the values of PRODUCT_KEY, PRODUCT_LINE, BRAND_NAME, PRODUCT_NAME and PACK_SIZE of W_PRODUCT_D [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.PRODUCT_KEY] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.PRODUCT_LINE] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.BRAND_NAME] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.PRODUCT_NAME] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.PACK_SIZE] with the values of product_key, product_line, brand_name, product_name and pack_size of vw_w_product_d, row by row on product_key
Level of detail: every row, every column
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: the gold names of the five columns filled in (gold-names.csv), and the access and counts of open question Q1
Dummy data: cannot be tried (it compares the old table with the view over the gold layer)
Result:

### TEST-007. Row count of vw_w_region_d against the table it replaces
Tests: [model:pilot-sales#T03]
Compares: the number of rows of the database table W_REGION_D [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D] with the number of rows of the reporting view vw_w_region_d (T03)
Level of detail: the whole table, one count
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: the gold table and gold columns of W_REGION_D, which are still missing (to-be-model.md, Q7); read access and the counts of open question Q1
Dummy data: cannot be tried (it compares the old table with the view)
Result:

### TEST-008. Key of vw_w_region_d is unique and never empty
Tests: [model:pilot-sales#T03], [model:pilot-sales#T03.C01]
Compares: the values of region_key (T03.C01), the key of the view, which is the key W_REGION_D_PK made of REGION_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.key.W_REGION_D_PK]: no value repeated and no value empty (no OBIEE side)
Level of detail: every row of vw_w_region_d
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: the view vw_w_region_d built, which waits for the gold names (to-be-model.md, Q7)
Dummy data: can be tried
Result:

### TEST-009. Each column of vw_w_region_d holds the value of the old column it comes from
Tests: [model:pilot-sales#T03], [model:pilot-sales#T03.C01], [model:pilot-sales#T03.C02], [model:pilot-sales#T03.C03]
Compares: the values of REGION_KEY, REGION_NAME and COUNTRY_NAME of W_REGION_D [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.REGION_KEY] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.REGION_NAME] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.COUNTRY_NAME] with the values of region_key, region_name and country_name of vw_w_region_d, row by row on region_key
Level of detail: every row, every column
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: the gold names of the table and its three columns (to-be-model.md, Q7), and the access and counts of open question Q1
Dummy data: cannot be tried (it compares the old table with the view over the gold layer)
Result:

### TEST-010. Row count of vw_w_sales_f against the table it replaces
Tests: [model:pilot-sales#T04]
Compares: the number of rows of the database table W_SALES_F [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F] with the number of rows of the reporting view vw_w_sales_f (T04)
Level of detail: the whole table, one count
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: read access to the schema PILOT_DW and to the gold table fact_sales, and the counts run by hand (open question Q1)
Dummy data: cannot be tried (it compares the old table with the view)
Result:

### TEST-011. Key of vw_w_sales_f is unique and never empty
Tests: [model:pilot-sales#T04]
Compares: the key of vw_w_sales_f, once the design has set it: the export records no key for W_SALES_F [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F], so the test waits for to-be-model.md, Q1; no value repeated and no value empty (no OBIEE side)
Level of detail: every row of vw_w_sales_f
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: the key of W_SALES_F that to-be-model.md, Q1 sets; the view vw_w_sales_f built over the gold table fact_sales
Dummy data: can be tried
Result:

### TEST-012. Each column of vw_w_sales_f holds the value of the old column it comes from
Tests: [model:pilot-sales#T04], [model:pilot-sales#T04.C01], [model:pilot-sales#T04.C02], [model:pilot-sales#T04.C03], [model:pilot-sales#T04.C04], [model:pilot-sales#T04.C05], [model:pilot-sales#T04.C06]
Compares: the values of DATE_KEY, PRODUCT_KEY, REGION_KEY, SALES_AMT, UNITS_SOLD and COST_AMT of W_SALES_F [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.SALES_AMT] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.UNITS_SOLD] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.COST_AMT] with the values of date_key, product_key, region_key, sales_amt, units_sold and cost_amt of vw_w_sales_f, row by row on the key once set (to-be-model.md, Q1)
Level of detail: every row, every column
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: the gold names of the six columns (gold-names.csv), the key of to-be-model.md, Q1 for the row matching, and the access and counts of open question Q1
Dummy data: cannot be tried (it compares the old table with the view over the gold layer)
Result:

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

### TEST-016. Cost in total: OBIEE against the model
Tests: [model:pilot-sales#M01]
Compares: the OBIEE measure Cost of the business table Fact Sales, `SUM("Pilot Sales BM"."Fact Sales"."Cost")` [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Cost#aggr0], shown as Cost in Sales Facts [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Cost], with the measure M01 Cost of the model, the sum of T04.C06
Level of detail: the total of all rows, no grouping
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: an account that sees every row of Fact Sales (open question Q2); the view vw_w_sales_f built (T04) and the measure M01 built in the model
Dummy data: cannot be tried (it compares with OBIEE's figures)
OBIEE query:

    SELECT "Sales Facts"."Cost" s_1 FROM "Pilot Sales"

DAX query:

    EVALUATE
    SUMMARIZECOLUMNS ( "Cost", [Cost] )

Keys: 0
Result:

### TEST-017. Cost by Year: OBIEE against the model
Tests: [model:pilot-sales#M01]
Compares: the OBIEE measure Cost of the business table Fact Sales, `SUM("Pilot Sales BM"."Fact Sales"."Cost")` [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Cost#aggr0], shown as Cost in Sales Facts [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Cost], grouped by Year, with the measure M01 Cost of the model, grouped by Year of Dim Date
Level of detail: by Year, the first level of the drill path Date Hierarchy (H01): the presentation column Date.Year and the model column Year of Dim Date
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: an account that sees every row of Fact Sales (open question Q2); the relationship R01 between Fact Sales and Dim Date, without which the model cannot group by Year (to-be-model.md, Q5)
Dummy data: cannot be tried (it compares with OBIEE's figures)
OBIEE query:

    SELECT "Date"."Year" s_1, "Sales Facts"."Cost" s_2 FROM "Pilot Sales" ORDER BY 1

DAX query:

    EVALUATE
    SUMMARIZECOLUMNS ( 'Dim Date'[Year], "Cost", [Cost] )

Keys: 1 (Year)
Result:

### TEST-018. Gross Margin in total: OBIEE against the model
Tests: [model:pilot-sales#M02]
Compares: the OBIEE column Gross Margin of the business table Fact Sales, a calculated column with the formula `"Pilot Sales BM"."Fact Sales"."Revenue" - "Pilot Sales BM"."Fact Sales"."Cost"` [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Gross Margin], shown as Gross Margin in Sales Facts [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Gross Margin], with the measure M02 Gross Margin of the model, Revenue less Cost; how OBIEE adds the column up is open question Q3
Level of detail: the total of all rows, no grouping
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: an account that sees every row of Fact Sales (open question Q2); the answer to open question Q3 on how OBIEE adds up the column; the measures M01 and M03 built
Dummy data: cannot be tried (it compares with OBIEE's figures)
OBIEE query:

    SELECT "Sales Facts"."Gross Margin" s_1 FROM "Pilot Sales"

DAX query:

    EVALUATE
    SUMMARIZECOLUMNS ( "Gross Margin", [Gross Margin] )

Keys: 0
Result:

### TEST-019. Gross Margin by Year: OBIEE against the model
Tests: [model:pilot-sales#M02]
Compares: the OBIEE column Gross Margin of the business table Fact Sales, the formula `"Pilot Sales BM"."Fact Sales"."Revenue" - "Pilot Sales BM"."Fact Sales"."Cost"` [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Gross Margin], shown as Gross Margin in Sales Facts [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Gross Margin], grouped by Year, with the measure M02 Gross Margin of the model, grouped by Year of Dim Date
Level of detail: by Year, the first level of the drill path Date Hierarchy (H01): the presentation column Date.Year and the model column Year of Dim Date
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: an account that sees every row of Fact Sales (open question Q2); the answer to open question Q3; the relationship R01 (to-be-model.md, Q5)
Dummy data: cannot be tried (it compares with OBIEE's figures)
OBIEE query:

    SELECT "Date"."Year" s_1, "Sales Facts"."Gross Margin" s_2 FROM "Pilot Sales" ORDER BY 1

DAX query:

    EVALUATE
    SUMMARIZECOLUMNS ( 'Dim Date'[Year], "Gross Margin", [Gross Margin] )

Keys: 1 (Year)
Result:

### TEST-020. Revenue in total: OBIEE against the model
Tests: [model:pilot-sales#M03]
Compares: the OBIEE measure Revenue of the business table Fact Sales, `SUM("Pilot Sales BM"."Fact Sales"."Revenue")` [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Revenue#aggr0], shown as Revenue in Sales Facts [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Revenue], with the measure M03 Revenue of the model, the sum of T04.C04
Level of detail: the total of all rows, no grouping
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: an account that sees every row of Fact Sales (open question Q2); the view vw_w_sales_f built (T04) and the measure M03 built in the model
Dummy data: cannot be tried (it compares with OBIEE's figures)
OBIEE query:

    SELECT "Sales Facts"."Revenue" s_1 FROM "Pilot Sales"

DAX query:

    EVALUATE
    SUMMARIZECOLUMNS ( "Revenue", [Revenue] )

Keys: 0
Result:

### TEST-021. Revenue by Year: OBIEE against the model
Tests: [model:pilot-sales#M03]
Compares: the OBIEE measure Revenue of the business table Fact Sales, `SUM("Pilot Sales BM"."Fact Sales"."Revenue")` [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Revenue#aggr0], shown as Revenue in Sales Facts [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Revenue], grouped by Year, with the measure M03 Revenue of the model, grouped by Year of Dim Date
Level of detail: by Year, the first level of the drill path Date Hierarchy (H01): the presentation column Date.Year and the model column Year of Dim Date
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: an account that sees every row of Fact Sales (open question Q2); the relationship R01 (to-be-model.md, Q5)
Dummy data: cannot be tried (it compares with OBIEE's figures)
OBIEE query:

    SELECT "Date"."Year" s_1, "Sales Facts"."Revenue" s_2 FROM "Pilot Sales" ORDER BY 1

DAX query:

    EVALUATE
    SUMMARIZECOLUMNS ( 'Dim Date'[Year], "Revenue", [Revenue] )

Keys: 1 (Year)
Result:

### TEST-022. Units Sold in total: OBIEE against the model
Tests: [model:pilot-sales#M04]
Compares: the OBIEE measure Units Sold of the business table Fact Sales, `SUM("Pilot Sales BM"."Fact Sales"."Units Sold")` [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Units Sold#aggr0], shown as Units Sold in Sales Facts [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Units Sold], with the measure M04 Units Sold of the model, the sum of T04.C05
Level of detail: the total of all rows, no grouping
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: an account that sees every row of Fact Sales (open question Q2); the view vw_w_sales_f built (T04) and the measure M04 built in the model
Dummy data: cannot be tried (it compares with OBIEE's figures)
OBIEE query:

    SELECT "Sales Facts"."Units Sold" s_1 FROM "Pilot Sales"

DAX query:

    EVALUATE
    SUMMARIZECOLUMNS ( "Units Sold", [Units Sold] )

Keys: 0
Result:

### TEST-023. Units Sold by Year: OBIEE against the model
Tests: [model:pilot-sales#M04]
Compares: the OBIEE measure Units Sold of the business table Fact Sales, `SUM("Pilot Sales BM"."Fact Sales"."Units Sold")` [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Units Sold#aggr0], shown as Units Sold in Sales Facts [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Units Sold], grouped by Year, with the measure M04 Units Sold of the model, grouped by Year of Dim Date
Level of detail: by Year, the first level of the drill path Date Hierarchy (H01): the presentation column Date.Year and the model column Year of Dim Date
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: an account that sees every row of Fact Sales (open question Q2); the relationship R01 (to-be-model.md, Q5)
Dummy data: cannot be tried (it compares with OBIEE's figures)
OBIEE query:

    SELECT "Date"."Year" s_1, "Sales Facts"."Units Sold" s_2 FROM "Pilot Sales" ORDER BY 1

DAX query:

    EVALUATE
    SUMMARIZECOLUMNS ( 'Dim Date'[Year], "Units Sold", [Units Sold] )

Keys: 1 (Year)
Result:

### TEST-024. Margin % in total: the report's column against the model
Tests: [model:pilot-sales#M05]
Compares: the calculation of column 4 of the report margin by month, `("Sales Facts"."Revenue" - "Sales Facts"."Cost") / "Sales Facts"."Revenue" * 100` [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.4], heading Margin %, with the measure M05 Margin % of the model; what OBIEE shows where Revenue is zero is open question Q4
Level of detail: the total of all rows, no grouping
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: an account that sees every row of Fact Sales (open question Q2); the answer to open question Q4 for any total or group with zero revenue; the measures M01 and M03 built
Dummy data: cannot be tried (it compares with OBIEE's figures)
OBIEE query:

    SELECT ("Sales Facts"."Revenue" - "Sales Facts"."Cost") / "Sales Facts"."Revenue" * 100 s_1 FROM "Pilot Sales"

DAX query:

    EVALUATE
    SUMMARIZECOLUMNS ( "Margin %", [Margin %] )

Keys: 0
Result:

### TEST-025. Margin % by Year and Month: the report's column against the model
Tests: [model:pilot-sales#M05]
Compares: the calculation of column 4 of the report margin by month, `("Sales Facts"."Revenue" - "Sales Facts"."Cost") / "Sales Facts"."Revenue" * 100` [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.4], heading Margin %, with the measure M05 Margin % of the model, both grouped by Year and by Month
Level of detail: by Year and by Month, the grain of the report margin by month (the presentation columns Date.Year and Date.Month, and the model columns Year and Month of Dim Date)
Filters: none; both queries leave out the report's prompt on Year, so every year is compared
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: an account that sees every row of Fact Sales (open question Q2); the answer to open question Q4 for any month with zero revenue; the relationship R01 (to-be-model.md, Q5); the model's Month column of Dim Date
Dummy data: cannot be tried (it compares with OBIEE's figures)
OBIEE query:

    SELECT "Date"."Year" s_1, "Date"."Month" s_2, ("Sales Facts"."Revenue" - "Sales Facts"."Cost") / "Sales Facts"."Revenue" * 100 s_3 FROM "Pilot Sales" ORDER BY 1, 2

DAX query:

    EVALUATE
    SUMMARIZECOLUMNS ( 'Dim Date'[Year], 'Dim Date'[Month], "Margin %", [Margin %] )

Keys: 2 (Year, Month)
Result:

### TEST-026. Date Hierarchy rolls up: every month has one quarter and one year, and the totals agree
Tests: [model:pilot-sales#H01]
Compares: the members of Date Hierarchy in the model (Year, Quarter and Month of Dim Date, from T01.C02 to T01.C04), each Month against its Quarter and each Quarter against its Year, and the Revenue (M03) at each level against the Revenue at the total (no OBIEE side)
Level of detail: each level of the hierarchy: Year, Quarter and Month
Filters: none
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: the Date table of the model and its columns (to-be-model.md, Q4 for the date column); the relationship R01 (to-be-model.md, Q5) for the Revenue at each level
Dummy data: can be tried
Result:

### TEST-027. Row filter of Fact Sales: a member of Pilot Regional Viewer sees one region, a user outside the role sees every region
Tests: [model:pilot-sales#S01]
Compares: what a user of the role "Pilot Regional Viewer" sees in OBIEE in Fact Sales, the rows of the source W_SALES_F that its row filter and content filter let through [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#filter], with what the same user sees in the model's Fact Sales, for one region value of the session variable PILOT_VIEWER_REGION, and the same for a user outside the role; the rows are counted and grouped by region
Level of detail: the rows of Fact Sales, counted by Region (the model's Region of Dim Region)
Filters: one user of the role with one region value, and one user outside the role; the user names and the region value are open question Q5
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: the row filter in DAX, which waits for to-be-model.md, Q2; the relationship R03 (to-be-model.md, Q3) for the grouping by region; the members of the role and the region values (open question Q5)
Dummy data: can be tried
Result:

### TEST-028. Read on Pilot Sales: a member of Pilot Regional Viewer may open the subject area, a user outside the role may not
Tests: [model:pilot-sales#S02]
Compares: what a user of the role "Pilot Regional Viewer" may do in OBIEE on the subject area Pilot Sales, the permission read [kb:pilot-estate::sec::obj.Pilot Viewer Read.o0], with what the same user may do on the semantic model, and the same for a user outside the role
Level of detail: the subject area as a whole (not a figure)
Filters: one user of the role, and one user outside it; the user names are open question Q5
Equal when: exactly equal (no tolerance: owner's rule, 2026-12-12)
Needs: the members of the role (open question Q5); the way the permission is carried in the model, which waits for to-be-model.md, Q6
Dummy data: can be tried
Result:

## Open questions

Each says how to find the answer and ends with an empty answer line. Write the answer there, or tell the agent.

### Q1. How are the row counts, the keys and the column values of the warehouse tables read?
Raised in: T01, T02, T03, T04 (TEST-001 to TEST-012)
Why it matters: the table tests compare the row counts and the values of the four database tables of PILOT_DW (W_DATE_D, W_PRODUCT_D, W_REGION_D and W_SALES_F) with the reporting views over the gold layer. The export holds no row count and no value of any table, so no expected count is written, and the tests cannot be run until someone reads the tables.
Assumed meanwhile: nothing. No count, no key value and no value of a column is assumed.
How to get the answer: the database administrator gives read access to the schema PILOT_DW and to the gold tables named in gold-names.csv, and says which connection to use. Bring back, for each of the four tables, the number of rows, and for each key the number of rows that repeat a key value or have an empty key. These are run by hand in that database and written into the test's result when the tests are run.
Answer:

### Q2. Which OBIEE account runs the figure queries, and does it see every row of Fact Sales?
Raised in: M01 (TEST-016 and TEST-017), and every figure test that follows
Why it matters: the figures of OBIEE depend on the user who runs the query. The source W_SALES_F of Fact Sales has a content filter and a row filter that read the roles and the region of the user at login (to-be-model.md, Q2). A figure compared with the model is correct only if the OBIEE account sees the same rows the model holds, so the account must see every row of Fact Sales.
Assumed meanwhile: an OBIEE account that sees every row of Fact Sales. The figure queries are written without a filter.
How to get the answer: the OBIEE administrator names an account that holds the roles and the region value that give every row of Fact Sales, and brings back its name, its roles and its region value (the session variable PILOT_VIEWER_REGION). Then say whether that account may run the logical queries of the figure tests in the OBIEE client (Issue SQL, or an analysis with the same columns).
Answer:

### Q3. How does OBIEE add up Gross Margin in a report?
Raised in: M02 (TEST-018 and TEST-019)
Why it matters: Gross Margin is a calculated logical column of Fact Sales, not a measure, and the export records no aggregation rule for it. The model defines it as Revenue less Cost (M02). The two figures are equal only if OBIEE gives the total of Revenue less the total of Cost. Another rule, such as an average of the row values or the value of the first row, would give a different figure and the test would not be equal for a reason of OBIEE, not of the model.
Assumed meanwhile: nothing. The test compares the figure as OBIEE gives it; no rule is assumed.
How to get the answer: in the OBIEE client with query logging switched on, run the logical query of TEST-018, then bring back the physical SQL that the log records for the Gross Margin column, and whether the total it gives equals the total Revenue less the total Cost, with the two totals.
Answer:

### Q4. What does OBIEE show for Margin % where revenue is zero, and what should the model show?
Raised in: M05 (TEST-024 and TEST-025)
Why it matters: The formula of the report's column 4 divides by Revenue, and the export records what it shows when Revenue is zero: nothing (to-be-model.md, M05). In Power BI generally, DIVIDE gives a blank for a zero division by default. The two sides are exactly equal only where OBIEE and the model show the same thing for a zero revenue.
Options: (a) the model shows what OBIEE shows, whatever it is, and the test compares that; (b) the team chooses one display for both sides, and OBIEE's report is changed to show it before the test runs.
Assumed meanwhile: nothing. No zero revenue is expected in the test; the figure tests compare the rows as they are.
How to get the answer: find a year and month of the report margin by month where the revenue is zero (in the database, the months of W_SALES_F with no SALES_AMT, or in OBIEE the report with a filter on that month), run the report for that month in OBIEE, and bring back what its cell shows (blank, zero, or an error). Bring back which option applies.
Answer:

### Q5. Who holds the role Pilot Regional Viewer, and which region values do they hold?
Raised in: S01 (TEST-027) and S02 (TEST-028)
Why it matters: the row filter and the read permission are tested by comparing what a member of the role sees with what a user outside the role sees. The export holds no member of the role (to-be-model.md, Q6). The region each user holds comes from the table PILOT_DW.W_REGION_ACCESS, which is not among the database tables of the subject area (to-be-model.md, PILOT_VIEWER_REGION). Without a user and a region value, the tests have no subject.
Assumed meanwhile: nothing. No user name and no region value are assumed.
How to get the answer: in the OBIEE Administration Tool, open the role Pilot Regional Viewer and bring back its members, and bring back one user who is not a member. In the database, bring back the number of rows of W_REGION_ACCESS, its columns, and five of its rows, so that one region value held by a member is known.
Answer:

## Answered questions

Questions that have been answered. Statements that rest on an answer carry the question's number in their marker.
