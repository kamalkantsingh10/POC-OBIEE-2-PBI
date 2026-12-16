## Open questions

These are the points the export could not settle. Each says how to find the answer and ends with an empty answer line. Write the answer on that line, or tell the agent; the document will then be updated.
### Q1. Are the foreign keys from W_SALES_F to W_DATE_D and to W_PRODUCT_D used by the Fact Sales source, which reads only W_SALES_F and W_REGION_D?
Raised in: joins
Why it matters: the business model joins Fact Sales to Dim Date and to Dim Product (section How the tables relate). The database holds foreign keys from W_SALES_F to W_DATE_D and to W_PRODUCT_D [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.W_SALES_F_FK_DATE] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.W_SALES_F_FK_PRODUCT]. But the source "W_SALES_F" of Fact Sales lists only the database tables W_SALES_F and W_REGION_D [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table0] [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table1]. As recorded, no source reads W_DATE_D or W_PRODUCT_D with Fact Sales, so the export cannot show how a figure of Fact Sales is joined to a date or a product.
Assumed meanwhile: nothing. The joins and sources are described exactly as recorded, and no join is inferred.
How to get the answer: in the OBIEE Administration Tool, open the business table Fact Sales and its source W_SALES_F, and bring back the list of database tables the source uses, and whether W_DATE_D and W_PRODUCT_D appear in it. Then, in the subject area Pilot Sales, run a report that shows Revenue by Month and by Brand with query logging switched on, and bring back the physical SQL that the log records for it, and the names of the database tables that SQL reads.
Answer:

### Q2. What value does PILOT_VIEWER_REGION hold for a user at run time, and does the table PILOT_DW.W_REGION_ACCESS hold the rows that give it?
Raised in: variables
Why it matters: the variable PILOT_VIEWER_REGION is used in the content filter of the source "W_SALES_F" of Fact Sales [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F]. The default is `'All Regions'` [kb:pilot-estate::var::PILOT_VIEWER_REGION]. The init block that sets it reads the table PILOT_DW.W_REGION_ACCESS, which is not among the database tables of this subject area [kb:pilot-estate::var::init.Pilot Viewer Region]. As recorded, it cannot be said which region a given user receives, or whether the table exists in the database the export describes.
Assumed meanwhile: nothing. The default and the query are described exactly as recorded, and no run-time value is stated.
How to get the answer: in the database that holds PILOT_DW, check whether the table W_REGION_ACCESS exists and bring back its columns and rows. Then in the OBIEE Administration Tool, bring back the init block "Pilot Viewer Region" and its query. Log in to the subject area Pilot Sales as two different report authors and, where OBIEE lets you issue logical SQL, run select VALUEOF(NQ_SESSION.PILOT_VIEWER_REGION) from "Pilot Sales" for each, and bring back both values.
Answer:

### Q3. Are the names ROLES and USER set by OBIEE itself, or by something outside the repository?
Raised in: variables
Why it matters: the security rule on W_SALES_F and the source W_SALES_F use VALUEOF(NQ_SESSION.ROLES) [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F]; the init block "Pilot Viewer Region" uses VALUEOF(NQ_SESSION.USER) [kb:pilot-estate::var::init.Pilot Viewer Region]. The repository defines neither name. As recorded, the export cannot show where these values come from, and so whether the row filter and the variable work as described.
Assumed meanwhile: nothing. The names are reported as used by name and not defined in the repository, as in the section Values set per user or for the whole system.
How to get the answer: in the OBIEE Administration Tool, search the repository for any session variable or initialization block that defines ROLES or USER under another spelling, and bring back what is found, or say that nothing is found. Then log in as a report author and, where OBIEE lets you issue logical SQL, run select VALUEOF(NQ_SESSION.ROLES), VALUEOF(NQ_SESSION.USER) from "Pilot Sales", and bring back the values.
Answer:

