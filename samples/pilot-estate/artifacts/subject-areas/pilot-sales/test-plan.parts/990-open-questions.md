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
