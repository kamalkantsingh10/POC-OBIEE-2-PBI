# Questions about the trace of sales-overview/monthly

## Open questions

### Q1. Which Row identifier is the OBIEE page "Sample Sales / Overview" that this tab replaces?
Item: R1
FSD anchor: p4
Why it matters: the FSD says the tab replaces that page. This Knowledge Base has no dashboard and no report (it was built without a catalog), so the page cannot be named, and no existing report can confirm any match.
Assumed meanwhile: existing_id is empty; the scores come from the column lookups only, with no evidence from the page.
How to get the answer: bring back the Row identifier of that dashboard page from an extract that includes the catalog, or say that the page does not exist in the estate.
Answer:

### Q2. Does "Calendar year of the order" (F1) mean the order date or the bill date, and does the month axis (V1) follow the same date?
Item: F1
FSD anchor: t1.r2.c3 p10
Why it matters: the lookup finds the year and the month in the time table Dim Time, but it does not show which date column that table joins to. Fact Revenue holds both an order date and a bill date, and they can fall in different months or years. The year filter and the month axis of the monthly trend would both change.
Assumed meanwhile: Dim Time.Per Name Year for F1 and Dim Time.Per Name Month for V1-month, both proposed at 55.
How to get the answer: in the joins section of the as-is document of Sample Sales, find which date column joins Dim Time to Fact Revenue, and bring back whether the FSD's order means that column or the other one. If the FSD means something else, bring back the wording to put at t1.r2.c3.
Answer:

### Q3. Which column holds the sales region of an office (F4)?
Item: F4
FSD anchor: t1.r5.c3
Why it matters: the FSD filters by "sales region the office belongs to". Sample Sales has no column named region. The nearest is Dim Offices.Area Name, but nothing shows that an area is the sales region. The filter cannot be built if no column holds it.
Assumed meanwhile: F4 is unmatched, confidence 15.
How to get the answer: bring back the database table and column that gives the sales region of each office, or say that the region is not held in OBIEE and where it comes from.
Answer:

### Q4. Is Revenue already net of discount, or must Discnt Value be taken off it (K1, and every figure built on net revenue)?
Item: K1
FSD anchor: t2.r2.c3
Why it matters: the FSD defines net revenue as revenue after discounts. Sample Sales has a measure Revenue and a measure Discnt Value, and nothing says whether Revenue already has the discount taken off. The two readings give different numbers on net revenue, revenue vs target, average selling price, the monthly trend, the table and the sales representative chart.
Assumed meanwhile: net revenue = Revenue minus Discnt Value; both columns are proposed for K1 and for every item built on it.
How to get the answer: for one order in the database table SAMP_REVENUE_F, compare the columns REVENUE and DISCNT_VALUE with the invoiced amount of that order, and bring back whether REVENUE is the amount before or after the discount. If the FSD means something else by discounts, bring back the wording to put at t2.r2.c3.
Answer:

### Q5. Which field identifies a customer, so that active customers (K5) can be counted?
Item: K5
FSD anchor: t2.r6.c3
Why it matters: the figure is the number of distinct customers who placed an order in the period. No column of Sample Sales names a customer, and no formula counts distinct values. Without a customer field the card cannot be built.
Assumed meanwhile: K5 is unmatched, confidence 0.
How to get the answer: bring back the database table and column that holds the customer of an order, or say that the estate holds no customer and the figure must come from another source.
Answer:

### Q6. How does the system know which offices a manager may see (S1), given that OBIEE records no row filter?
Item: S1-own-offices
FSD anchor: p6
Why it matters: the audience sentence restricts each manager to their own offices. The as-is document of Sample Sales records no row filter, and Dim Sales Rep.Manager ID is the manager of a sales representative, not the person who is signed in. Nothing in OBIEE ties a signed-in manager to offices.
Assumed meanwhile: S1-own-offices is unmatched, confidence 15; the restriction is not a column match.
How to get the answer: bring back where the manager-to-office rule is kept (a table, a session variable, or a rule outside OBIEE), or say that the rule is not yet defined.
Answer:

### Q7. Which currency does a user get, and who sets it (N1)?
Item: N1-currency
FSD anchor: p14
Why it matters: the currency switch is the calculated column Preferred Currency, which reads the session variable PREFERRED_CURRENCY and picks Revenue, Revenue (EUR) or Revenue (GBP). The as-is document records that the value a user has at run time is not recorded, so it is not known whether the switch is used.
Assumed meanwhile: Fact Revenue.Preferred Currency is proposed at 40 for N1-currency.
How to get the answer: bring back the values the variable PREFERRED_CURRENCY can take for each user (the codes gc1, gc2, gc3 and what each means) and where it is set, or say that the Power BI tab does not need a currency switch.
Answer:
