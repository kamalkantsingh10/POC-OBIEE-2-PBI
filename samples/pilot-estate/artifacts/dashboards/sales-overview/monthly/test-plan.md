Status: reviewed 2026-12-11 (0 findings corrected, 0 turned into questions, 1 questions open; reviewed in the same session as the writing)

# Test plan: sales overview / monthly

This plan says how the tab "monthly" of the dashboard "sales overview" will be proven against the report it replaces: each of its nine fields shows the same figure or values as the report on the tab in OBIEE, and each of its four filters and prompts gives the same rows for the same choice. The figures themselves are proven in the subject area's test plan (pilot-sales); the tests here cite those tests and do not repeat them. Nothing has been run: Result is empty in every test.

| | |
|---|---|
| Design | to-be-tab.md |
| Its status | Status: reviewed 2026-12-11 (2 findings corrected, 0 turned into questions, 2 questions open; reviewed in the same session as the writing) |

### TEST-001. Year, revenue table of the monthly tab
Tests: revenue-by-month-c0-0
Compares: the Year values of the report "revenue by month" in OBIEE, the presentation column Date.Year [kb:pilot-estate::pres::Pilot Sales.Date.Year], with the Year field of the new tab, the same choices on both sides
Level of detail: each Year row of the table
Filters: the Year choice of P01 and the fixed Country condition of P02, as the report holds them, on both sides
Equal when: exact: the same Year values in the same order
Needs: the column behind the field, [test:pilot-sales#TEST-003]; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

### TEST-002. Month, revenue table of the monthly tab
Tests: revenue-by-month-c0-1
Compares: the Month values of the report "revenue by month" in OBIEE, the presentation column Date.Month [kb:pilot-estate::pres::Pilot Sales.Date.Month], with the Month field of the new tab, the same choices on both sides
Level of detail: each Month row of the table
Filters: the Year choice of P01 and the fixed Country condition of P02, as the report holds them, on both sides
Equal when: exact: the same Month values in the same order
Needs: the column behind the field, [test:pilot-sales#TEST-003]; the Month key of the date table (to-be-model design question Q5); the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

### TEST-003. Revenue, revenue table of the monthly tab
Tests: revenue-by-month-c0-2
Compares: the Revenue figures of the report "revenue by month" in OBIEE, the presentation column Sales Facts.Revenue [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Revenue], with the Revenue field of the new tab, by Month, the same choices on both sides
Level of detail: each Month row, and the total
Filters: the Year choice of P01 and the fixed Country condition of P02, as the report holds them, on both sides
Equal when: the figures are the same to the tolerance the subject area's plan states (pilot-sales test plan, question Q4)
Needs: the measure behind the field, [test:pilot-sales#TEST-023]; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

### TEST-004. Units Sold, revenue table of the monthly tab
Tests: revenue-by-month-c0-3
Compares: the Units Sold figures of the report "revenue by month" in OBIEE, the presentation column Sales Facts.Units Sold [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Units Sold], with the Units Sold field of the new tab, by Month, the same choices on both sides
Level of detail: each Month row, and the total
Filters: the Year choice of P01 and the fixed Country condition of P02, as the report holds them, on both sides
Equal when: the figures are the same to the tolerance the subject area's plan states (pilot-sales test plan, question Q4)
Needs: the measure behind the field, [test:pilot-sales#TEST-025]; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

### TEST-005. Year, margin table of the monthly tab
Tests: margin-by-month-c0-0
Compares: the Year values of the report "margin by month" in OBIEE, the presentation column Date.Year [kb:pilot-estate::pres::Pilot Sales.Date.Year], with the Year field of the new tab, the same choices on both sides
Level of detail: each Year row of the table
Filters: the Year choice of P03, as the report holds it, on both sides
Equal when: exact: the same Year values in the same order
Needs: the column behind the field, [test:pilot-sales#TEST-003]; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

### TEST-006. Month, margin table of the monthly tab
Tests: margin-by-month-c0-1
Compares: the Month values of the report "margin by month" in OBIEE, the presentation column Date.Month [kb:pilot-estate::pres::Pilot Sales.Date.Month], with the Month field of the new tab, the same choices on both sides
Level of detail: each Month row of the table
Filters: the Year choice of P03, as the report holds it, on both sides
Equal when: exact: the same Month values in the same order
Needs: the column behind the field, [test:pilot-sales#TEST-003]; the Month key of the date table (to-be-model design question Q5); the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

### TEST-007. Revenue, margin table of the monthly tab
Tests: margin-by-month-c0-2
Compares: the Revenue figures of the report "margin by month" in OBIEE, the presentation column Sales Facts.Revenue [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Revenue], with the Revenue field of the new tab, by Month, the same choices on both sides
Level of detail: each Month row, and the total
Filters: the Year choice of P03, as the report holds it, on both sides
Equal when: the figures are the same to the tolerance the subject area's plan states (pilot-sales test plan, question Q4)
Needs: the measure behind the field, [test:pilot-sales#TEST-023]; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

### TEST-008. Gross Margin, margin table of the monthly tab
Tests: margin-by-month-c0-3
Compares: the Gross Margin figures of the report "margin by month" in OBIEE, the presentation column Sales Facts.Gross Margin [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Gross Margin], with the Gross Margin field of the new tab, by Month, the same choices on both sides
Level of detail: each Month row, and the total
Filters: the Year choice of P03, as the report holds it, on both sides
Equal when: the figures are the same to the tolerance the subject area's plan states (pilot-sales test plan, question Q4)
Needs: the measure behind the field, [test:pilot-sales#TEST-021]; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

### TEST-009. Margin %, margin table of the monthly tab
Tests: margin-by-month-c0-4
Compares: the Margin % figures of the report "margin by month" in OBIEE, the calculated column 4 of the report [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.4], with the Margin % field of the new tab, by Month, the same choices on both sides
Level of detail: each Month row, and the total
Filters: the Year choice of P03, as the report holds it, on both sides
Equal when: the figures are the same to the tolerance the subject area's plan states (pilot-sales test plan, question Q4)
Needs: the measure behind the field, [test:pilot-sales#TEST-027]; the Revenue and Cost measures it is made of, [test:pilot-sales#TEST-019] and [test:pilot-sales#TEST-023]; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

### TEST-010. P01, the Year prompt of the revenue report
Tests: P01
Compares: the rows of the report "revenue by month" in OBIEE when a Year is chosen at its prompt [kb:pilot-estate::cat::pilot sales/reports/revenue by month#f0.2], with the rows of the revenue table of the new tab for the same Year
Level of detail: each row of the table for the chosen Year
Filters: one Year chosen the same on both sides, and the fixed Country condition of P02 as the report holds it
Equal when: exact: the same rows, with the same figures to the tolerance of the subject area's plan (pilot-sales test plan, question Q4)
Needs: the Year choice made at the test run; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

### TEST-011. P02, the fixed Country condition of the revenue report
Tests: P02
Compares: the rows of the report "revenue by month" in OBIEE with the condition on Country as the report holds it [kb:pilot-estate::cat::pilot sales/reports/revenue by month#f0.3], with the rows of the new tab with the same condition
Level of detail: each row of the table
Filters: the Year choice of P01 on both sides, the same on both sides
Equal when: exact: the same rows
Needs: the answer to the tab's design question Q2 (whether the condition is kept); it is tested as the design holds it; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

### TEST-012. P03, the Year prompt of the margin report
Tests: P03
Compares: the rows of the report "margin by month" in OBIEE when a Year is chosen at its prompt [kb:pilot-estate::cat::pilot sales/reports/margin by month#f0.1], with the rows of the margin table of the new tab for the same Year
Level of detail: each row of the table for the chosen Year
Filters: one Year chosen the same on both sides
Equal when: exact: the same rows, with the same figures to the tolerance of the subject area's plan (pilot-sales test plan, question Q4)
Needs: the Year choice made at the test run; the same load on both sides (pilot-sales test plan, question Q2)
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

### TEST-013. P04, the dashboard prompt on the page restricts both tables
Tests: P04
Compares: the rows of both reports on the page "monthly" in OBIEE when the dashboard prompt is set [kb:pilot-estate::cat::pilot sales/_portal/sales overview/monthly#gfilter0], with the rows of both tables of the new tab for the same setting
Level of detail: each row of both tables for the setting
Filters: the same setting of the dashboard prompt on both sides
Equal when: open question Q1: the column the prompt sets and its values are not known
Needs: the answer to open question Q1
Dummy data: cannot be tried (it compares with OBIEE's report)
Result:

## Open questions

Each says how to find the answer and ends with an empty answer line. Write the answer there, or tell the agent.

### Q1. Which column does the dashboard prompt on the page "monthly" set, and which values does it offer?
Raised in: TEST-013
Why it matters: the export places this prompt on the page, and it restricts both reports on the page [kb:pilot-estate::cat::pilot sales/_portal/sales overview/monthly#item2]. The prompt object is not read by the export, so the column it sets and its values are not known, and no expected result can be stated for the rows it selects.
How to get the answer: open the prompt object that the dashboard places on the page "monthly" in the catalog of the estate. Bring back the column it sets, the values it offers, and whether it is the same Year as the prompts of the two reports. Then say which option of the tab's design question Q1 applies.
Answer:

## Answered questions
