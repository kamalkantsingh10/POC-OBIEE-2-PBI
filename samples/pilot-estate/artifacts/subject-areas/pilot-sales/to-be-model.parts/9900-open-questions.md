## Open questions

Each says how to find the answer and ends with an empty answer line. Write the answer there, or tell the agent.

### Q1. Which column or columns identify a row of W_SALES_F, the sales fact table?
Raised in: dbtable-04-w-sales-f
Why it matters: the export declares no key for W_SALES_F [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F]. The design needs a key to say what one row of the reporting view is. As recorded, nothing says whether the table has a key at all.
Assumed meanwhile: nothing. No key is proposed for vw_w_sales_f; its three links to the dimension tables are described as recorded.
How to get the answer: in the database that holds the schema PILOT_DW, look at the table W_SALES_F and bring back its primary key constraint and its unique indexes, if it has any, with their columns. If it has none, count the rows that share the same DATE_KEY, PRODUCT_KEY and REGION_KEY, and bring back whether that count is one for every combination, or whether the table holds more than one row per combination.
Answer:

### Q2. Which rows of Fact Sales should a user see, and where should the filter that picks them live?
Raised in: table-01-fact-sales
Why it matters: the source "W_SALES_F" of Fact Sales has a content filter that depends on the roles and the region of the user at login: it reads VALUEOF(NQ_SESSION.ROLES) and VALUEOF(NQ_SESSION."PILOT_VIEWER_REGION") [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F]. The export does not say what those values hold for a user (see the as-is document, questions Q2 and Q3). In Power BI generally, a semantic model holds no session values, so the filter cannot be carried by the model as it stands.
Options: where the filter lives: (a) in the reporting view vw_w_sales_f, with the region of each user held in a table; (b) in the load of the new table, by Data Engineering; (c) in the model, as a row filter on the region dimension (see the security item of Fact Sales). How the value is set per user: (1) a slicer the user sets; (2) a per-user setting held in a table and applied by a security role; (3) one fixed choice for everyone. Like for like would be (c) with (2), since the model filters rows by the user's identity.
Assumed meanwhile: nothing. The source and its filter are described as recorded; no filter is designed, and the row filter of the security item waits for this answer.
How to get the answer: bring back which option applies, and for the per-user value: the table or list in which each user's region and roles are held today, with its columns, and the values the roles and the region take (the as-is document, questions Q2 and Q3, say what to check). Then bring back which report authors may see all regions, and the roles that give that.
Answer:

### Q3. Should the join of W_SALES_F to W_REGION_D inside the source of Fact Sales stay in one view, or become a relationship between two tables?
Raised in: table-01-fact-sales
Why it matters: the source joins W_SALES_F to W_REGION_D inside itself: an inner join on REGION_KEY, read as many to one [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table0.join0]. An inner join keeps only fact rows that have a matching region. The export does not say whether every REGION_KEY of W_SALES_F has a row in W_REGION_D, so whether a relationship would show the same totals is not known.
Options: (a) a new reporting view that joins the two tables the same way, so the fact view keeps the inner join; (b) separate new tables, related in the model by the relationship on REGION_KEY (R item in Relationships), so the join is no longer an inner join inside the source. Like for like would be (a), because it keeps the inner join as it is.
Assumed meanwhile: nothing. The join is described as recorded; no relationship is proposed in place of it.
How to get the answer: bring back which option applies. To decide, run in the database that holds the schema PILOT_DW a count of the rows of W_SALES_F whose REGION_KEY has no row in W_REGION_D, and bring back that count and the total number of rows of W_SALES_F.
Answer:

### Q4. Which column marks each day in Dim Date as a date, and does W_DATE_D hold one row per day with no gap?
Raised in: table-02-dim-date
Why it matters: the model needs one date table, marked as such, with a date column and one row per day. The view of W_DATE_D (T01) holds the day only as the whole number DATE_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.DATE_KEY], and the year, quarter and month as text or whole numbers. The logical key of Dim Date is Month alone [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.key.Dim Date Key], which is not one value per day. The export does not say whether DATE_KEY is a day, nor how Month and Quarter sort.
Options: (a) a date column built in the reporting view from DATE_KEY (a conversion of every row, which is a candidate for Data Engineering under the team's rules); (b) a date column calculated in the model from DATE_KEY; (c) a date table generated in the model over the range of dates, related to the fact by the date key. The export holds no date column, so no option is like for like.
Assumed meanwhile: nothing. Dim Date is designed with the three fields as recorded; no date column and no time-intelligence measure is proposed, and the date table is not marked.
How to get the answer: in the database that holds the schema PILOT_DW, look at a sample of W_DATE_D: bring back five values of DATE_KEY with the year, quarter and month of each, and the number of rows for one month, and whether it equals the number of days in that month. Bring back which option applies, and the order in which Month and Quarter should sort (the column that holds their number, if the table has one).
Answer:

### Q5. Should the model relate Fact Sales to Dim Date and to Dim Product, when the source of Fact Sales reads only W_SALES_F and W_REGION_D?
Raised in: joins
Why it matters: the business model joins Fact Sales to Dim Date and to Dim Product, and the database holds foreign keys from W_SALES_F to W_DATE_D and to W_PRODUCT_D [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.W_SALES_F_FK_DATE] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.W_SALES_F_FK_PRODUCT]. But the source of Fact Sales reads only W_SALES_F and W_REGION_D [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table0] [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table1]. The export does not show whether OBIEE's queries join the fact to the date and product tables. This is the question the as-is document raises as its question Q1, and the answer decides whether R01 and R02 are built.
Options: (a) relate the fact to Dim Date and Dim Product as the business model and the foreign keys state (R01, R02); (b) relate the fact only to the tables its source reads, so that date and product do not filter the fact.
Assumed meanwhile: nothing. R01 and R02 are listed with no cardinality or direction proposed until this is answered.
How to get the answer: in the subject area Pilot Sales, run a report that shows Revenue by Month and by Brand with query logging switched on, and bring back the physical SQL the log records for it and the names of the database tables that SQL reads. Bring back which option applies.
Answer:

### Q6. Who may read Pilot Sales, and should the model restrict the subject area in the same way as OBIEE?
Raised in: security
Why it matters: the permission "read" on the subject area Pilot Sales is held by the role Pilot Regional Viewer, through the package Pilot Viewer Package [kb:pilot-estate::sec::obj.Pilot Viewer Read.o0]. The role also holds the query privilege Pilot Viewer Query Limits [kb:pilot-estate::sec::pkg.Pilot Viewer Package.q0]. The export does not hold who is a member of the role, and in Power BI generally a semantic model can restrict only through roles that are defined in it.
Options: (a) the same restriction as a model role, named Pilot Regional Viewer, whose members are given in the Power BI service through an Entra ID group; (b) no restriction below the report: the permission stays in OBIEE and the model is open to every user who reaches it. Like for like would be (a).
Assumed meanwhile: nothing. The permission is described as recorded; no model role is proposed, and S02 has no DAX.
How to get the answer: in the OBIEE Administration Tool, open the role Pilot Regional Viewer and bring back its members, and any other role that holds the package Pilot Viewer Package. Bring back the limits of the query privilege Pilot Viewer Query Limits as recorded there. Then bring back which option applies.
Answer:

### Q7. Gold names to fill in
Raised in: dbtable-03-w-region-d
Why it matters: artifacts/subject-areas/pilot-sales/gold-names.csv has no gold name for the database table W_REGION_D [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D]: the gold table of the table row, and the gold column of its three columns REGION_KEY, REGION_NAME and COUNTRY_NAME. The reporting view vw_w_region_d (T03) reads these gold names, so it cannot be built until they are filled in. The other 18 of the 22 rows of the file are filled in.
Assumed meanwhile: "gold name: missing" for T03 and its three columns. The model table Dim Region, which reads T03, and relationship R03 wait for it too.
How to get the answer: in artifacts/subject-areas/pilot-sales/gold-names.csv, fill in the gold_table of the row for W_REGION_D with an empty obiee_column, and the gold_column of the rows REGION_KEY, REGION_NAME and COUNTRY_NAME of that table, with the names of the gold table and columns in the gold layer. Then run the command python tools/kb.py gold-names --area "Pilot Sales", which keeps every name already filled in, and bring back the count it prints.
Answer:

### Q8. How will Power BI read the reporting views: Direct Lake, Import or DirectQuery?
Raised in: overview
Why it matters: the storage mode is stated in the opening of the design and decides how the views are read and refreshed. The team's rules say "How Power BI reads the views (Direct Lake, Import, DirectQuery): Not set yet" (custom_instructions/to-be-design.md). The build settings of custom_instructions/semantic-layer.md name Import, but those values are marked as pilot values and not the team's answer.
Options: (a) Direct Lake; (b) Import; (c) DirectQuery. Like for like is not stated: the export holds no storage mode.
Assumed meanwhile: nothing. The opening says the storage mode is missing; no refresh or incremental refresh is proposed.
How to get the answer: bring back which option the team chooses for the reporting views of the subject area, and the platform on which the views live (the gold layer's service is not yet set in the team's rules). If the choice is Import, bring back whether a large fact needs incremental refresh, and the date column it would use.
Answer:
