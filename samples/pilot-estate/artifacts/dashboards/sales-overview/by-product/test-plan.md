Status: reviewed 2026-12-11 (1 findings corrected, 0 turned into questions, 1 questions open; reviewed in the same session as the writing)

# Test plan: sales overview / by product

This plan says how the tab "by product" of the dashboard "sales overview" will be proven against the two reports it replaces: each of its eight fields shows the same figure or values as the report on the tab in OBIEE, and each of its two prompts gives the same rows for the same choice. The figures themselves are proven in the subject area's test plan (pilot-sales); the tests here cite those tests and do not repeat them. Nothing has been run: Result is empty in every test.

| | |
|---|---|
| Design | to-be-tab.md |
| Its status | Status: reviewed 2026-12-11 (2 findings corrected, 0 turned into questions, 1 questions open; reviewed in the same session as the writing) |

### TEST-001. Product Line, revenue table of the by-product tab
Tests: revenue-by-product-c0-0
Compares: the Product Line values of the report "revenue by product" in OBIEE, the presentation column Product.Product Line [kb:pilot-estate::pres::Pilot Sales.Product.Product Line], with the Product Line field of the new tab, the same choices on both sides
Level of detail: each Product Line row of the table
Filters: the Product Line choice of P01 and the multi-select of P02 as the report holds them, on both sides
Equal when: exact: the same Product Line values in the same order
Needs: the column behind the field, [test:pilot-sales#TEST-006]; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

### TEST-002. Brand, revenue table of the by-product tab
Tests: revenue-by-product-c0-1
Compares: the Brand values of the report "revenue by product" in OBIEE, the presentation column Product.Brand [kb:pilot-estate::pres::Pilot Sales.Product.Brand], with the Brand field of the new tab, the same choices on both sides
Level of detail: each Brand row of the table
Filters: the Product Line choice of P01 and the multi-select of P02 as the report holds them, on both sides
Equal when: exact: the same Brand values in the same order
Needs: the column behind the field, [test:pilot-sales#TEST-006]; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

### TEST-003. Product, revenue table of the by-product tab
Tests: revenue-by-product-c0-2
Compares: the Product values of the report "revenue by product" in OBIEE, the presentation column Product.Product [kb:pilot-estate::pres::Pilot Sales.Product.Product], with the Product field of the new tab, the same choices on both sides
Level of detail: each Product row of the table
Filters: the Product Line choice of P01 and the multi-select of P02 as the report holds them, on both sides
Equal when: exact: the same Product values in the same order
Needs: the column behind the field, [test:pilot-sales#TEST-006]; the key of the product table (to-be-model design question Q6); the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

### TEST-004. Revenue, revenue table of the by-product tab
Tests: revenue-by-product-c0-3
Compares: the Revenue figures of the report "revenue by product" in OBIEE, the presentation column Sales Facts.Revenue [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Revenue], with the Revenue field of the new tab, by Product, the same choices on both sides
Level of detail: each Product row, and the total
Filters: the Product Line choice of P01 and the multi-select of P02 as the report holds them, on both sides
Equal when: the figures are the same to the tolerance the subject area's plan states (pilot-sales test plan, question Q4)
Needs: the measure behind the field, [test:pilot-sales#TEST-023]; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

### TEST-005. Units Sold, revenue table of the by-product tab
Tests: revenue-by-product-c0-4
Compares: the Units Sold figures of the report "revenue by product" in OBIEE, the presentation column Sales Facts.Units Sold [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Units Sold], with the Units Sold field of the new tab, by Product, the same choices on both sides
Level of detail: each Product row, and the total
Filters: the Product Line choice of P01 and the multi-select of P02 as the report holds them, on both sides
Equal when: the figures are the same to the tolerance the subject area's plan states (pilot-sales test plan, question Q4)
Needs: the measure behind the field, [test:pilot-sales#TEST-025]; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

### TEST-006. Region, units table of the by-product tab
Tests: units-by-region-c0-0
Compares: the Region values of the report "units by region" in OBIEE, the presentation column Region.Region [kb:pilot-estate::pres::Pilot Sales.Region.Region], with the Region field of the new tab, the same choices on both sides
Level of detail: each Region row of the table
Filters: none on both sides; the report holds no filter and no prompt
Equal when: exact: the same Region values in the same order
Needs: the column behind the field, [test:pilot-sales#TEST-009]; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

### TEST-007. Product Line, units table of the by-product tab
Tests: units-by-region-c0-1
Compares: the Product Line values of the report "units by region" in OBIEE, the presentation column Product.Product Line [kb:pilot-estate::pres::Pilot Sales.Product.Product Line], with the Product Line field of the new tab, the same choices on both sides
Level of detail: each Product Line row of the table
Filters: none on both sides; the report holds no filter and no prompt
Equal when: exact: the same Product Line values in the same order
Needs: the column behind the field, [test:pilot-sales#TEST-006]; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

### TEST-008. Units Sold, units table of the by-product tab
Tests: units-by-region-c0-2
Compares: the Units Sold figures of the report "units by region" in OBIEE, the presentation column Sales Facts.Units Sold [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Units Sold], with the Units Sold field of the new tab, by Region and Product Line, the same choices on both sides
Level of detail: each Region and Product Line row, and the total
Filters: none on both sides; the report holds no filter and no prompt
Equal when: the figures are the same to the tolerance the subject area's plan states (pilot-sales test plan, question Q4)
Needs: the measure behind the field, [test:pilot-sales#TEST-025]; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

### TEST-009. P01, the Product Line prompt of the revenue report, and what it restricts
Tests: P01
Compares: the rows of the report "revenue by product" in OBIEE when a Product Line is chosen at its prompt [kb:pilot-estate::cat::pilot sales/reports/revenue by product#f0.1], and the figures of the report "units by region" on the same page under the same choice, with the same two tables of the new tab
Level of detail: each row of the revenue table, and each row of the region table
Filters: one Product Line chosen the same on both sides
Equal when: open question Q1: whether the choice is meant to restrict the region table as well is not known; the rows of the revenue table must be equal exactly in any case
Needs: the answer to open question Q1; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

### TEST-010. P02, the multi-select Product Line prompt of the revenue report
Tests: P02
Compares: the rows of the report "revenue by product" in OBIEE when several Product Line values are chosen at its prompt [kb:pilot-estate::cat::pilot sales/reports/revenue by product#p0], with the rows of the revenue table of the new tab for the same values
Level of detail: each row of the table for the chosen values
Filters: the same several Product Line values chosen on both sides
Equal when: exact: the same rows, with the same figures to the tolerance of the subject area's plan (pilot-sales test plan, question Q4)
Needs: the values chosen at the test run; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

## Open questions

Each says how to find the answer and ends with an empty answer line. Write the answer there, or tell the agent.

### Q1. Should the Product Line choice of "revenue by product" also restrict "units by region" on the tab, or only the report it belongs to?
Raised in: TEST-009
Why it matters: in the export, the prompt on "revenue by product" restricts that report only. The page "by product" holds no dashboard prompt [kb:pilot-estate::cat::pilot sales/_portal/sales overview/by product], so "units by region" is not restricted by it. The expected rows of the table "units by region" under a Product Line choice cannot be stated until this is answered.
How to get the answer: open the page "by product" of the dashboard, and the two reports it places. Bring back whether a Product Line choice is meant to change the figures of "units by region" as well, and which option of the tab's design question Q1 applies.
Answer:

## Answered questions
