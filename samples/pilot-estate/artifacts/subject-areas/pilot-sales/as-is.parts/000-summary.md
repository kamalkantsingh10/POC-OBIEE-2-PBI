Status: reviewed 2026-12-11 (23 findings corrected, 0 turned into questions, 3 questions open; reviewed in the same session as the writing)

# Pilot Sales — the semantic model as it exists today

**What this is.** A plain-language description of the Pilot Sales subject area in OBIEE: what report authors see, what each number is, how the tables relate, where the data comes from and what the database tables hold. It describes the existing system only.

**How to read it.** Statements of fact end with a marker in square brackets. The marker names the row of the Knowledge Base the statement came from, so any statement can be checked. A marker that starts with "answer" means the statement rests on an answer a person gave, not on OBIEE. Text shown as code is copied from OBIEE exactly. Where the export does not settle something, the text points to a numbered open question near the end; each says how to find the answer and has an empty answer line for you. The section Findings, before the questions, lists what the export shows and that possibly needs a decision before migrating; each says how to check and has an empty closing line for you.

| | |
|---|---|
| Subject area | Pilot Sales |
| Estate | pilot-estate (the estate named in the overview; no row identifier) |
| Knowledge Base extracted | 2026-12-11T20:34:28Z (the manifest; no row identifier) |
| Reports and dashboards | the repository and the catalog were extracted; the reports and the dashboard of this subject area are described in their own sections; 62 kinds of source content were not read (see "What the export did not capture") |

## The model in one page

The subject area is built on the business model "Pilot Sales BM" [kb:pilot-estate::pres::Pilot Sales]. Report authors see four tables: Date, Product, Region and Sales Facts, with 13 fields in all, of which 3 are measures [kb:pilot-estate::pres::Pilot Sales.Sales Facts]. The three measures are Cost, Revenue and Units Sold, each summed; Gross Margin is a field calculated from Revenue and Cost [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales]. The business tables are Fact Sales, Dim Date, Dim Product and Dim Region. Fact Sales joins to each of the three dimension tables [kb:pilot-estate::bmm::joins.Fact Sales - Dim Date] [kb:pilot-estate::bmm::joins.Fact Sales - Dim Product] [kb:pilot-estate::bmm::joins.Fact Sales - Dim Region].

Database tables, all in Pilot Warehouse.PILOT_DW:

| Database table | Columns | Key (as recorded) | Read by |
|---|---|---|---|
| W_DATE_D | 4 | W_DATE_D_PK, on DATE_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.key.W_DATE_D_PK] | Dim Date [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.src.W_DATE_D] |
| W_PRODUCT_D | 5 | W_PRODUCT_D_PK, on PRODUCT_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.key.W_PRODUCT_D_PK] | Dim Product [kb:pilot-estate::bmm::Pilot Sales BM.Dim Product.src.W_PRODUCT_D] |
| W_REGION_D | 3 | W_REGION_D_PK, on REGION_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.key.W_REGION_D_PK] | Dim Region [kb:pilot-estate::bmm::Pilot Sales BM.Dim Region.src.W_REGION_D] |
| W_SALES_F | 6 | none recorded [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F] | Fact Sales [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F] |

Things a reader must know before relying on a number:

- The source of Fact Sales reads only W_SALES_F and W_REGION_D. The business model joins Fact Sales to Dim Date and Dim Product as well, and the foreign keys exist, but the export does not say how that join is made: open question Q1 [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table1].
- A row filter is set on the source of Fact Sales; its text names ROLES and PILOT_VIEWER_REGION inside VALUEOF(...). The variable is set by an init block whose query reads PILOT_DW.W_REGION_ACCESS, a table outside the four tables of this subject area [kb:pilot-estate::var::init.Pilot Viewer Region]. Open questions Q2 and Q3.
- The report "margin by month" has a calculated column "Margin %" for which the export records no link to a presentation column [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.4].
- Finding F1: the logical keys of the three dimension tables are made of the fields Month, Product and Region, and the physical keys are made of DATE_KEY, PRODUCT_KEY and REGION_KEY [kb:pilot-estate::bmm::Pilot Sales BM.Dim Date.key.Dim Date Key] [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.key.W_DATE_D_PK].

**Not examined.** 62 kinds of source content were not read, 321 occurrences over the whole estate; they are listed under "What the export did not capture" (the export's list of gaps; no row identifier). No error was recorded about an object of this subject area.

**Open.** 1 finding (F1), no closed finding; 3 open questions (Q1 to Q3).
