Status: reviewed 2026-12-12 (18 findings corrected, 0 turned into questions, 8 questions open)

# Pilot Sales — shared design: new tables and the semantic model

**What this is.** A like-for-like design of the new tables and views and of one semantic model for the subject area "Pilot Sales", covering the whole subject area; each item says whether a migrated tab uses it. Every report on the subject area uses these items. Everything marked "Proposal" is a suggestion to be signed; nothing here has been agreed.

**How to read it.** A statement that ends with a marker in square brackets is a fact from the OBIEE export; the marker names its row. Text shown as code is copied from OBIEE exactly. "Missing" means the export does not hold it. Each item has an identifier (T01, T01.C03, R01, M01, H01, S01) that a tab's design cites and that never changes once reviewed. Names and types follow `custom_instructions/to-be-design.md` (last changed 2026-12-12) where its rules are set: the scope, the reporting views named vw_ plus the OBIEE table name in lower case, and the view columns in lower case are applied; the target platform and the type words are not set yet, so the platform-neutral words are used; semantic model names are OBIEE's presentation names (not set yet by the team).

| | |
|---|---|
| Subject area | Pilot Sales |
| As-is document | as-is.md, Status: reviewed 2026-12-11 (23 findings corrected, 0 turned into questions, 3 questions open; reviewed in the same session as the writing) |
| Tabs that use it | 2 (sales overview: monthly; sales overview: by product) |
| Storage mode | missing (open question Q8) |
| Gold names | 18 of 22 in gold-names.csv; 4 missing (W_REGION_D: its table and three columns; open question Q7) |
| Knowledge Base extracted | 2026-12-11T22:26:40Z |

## The design in one page

Items, by kind: 4 new tables or views (T01 to T04), 3 relationships (R01 to R03), 5 measures (M01 to M05), 1 hierarchy (H01), 2 security rules (S01, S02).

| # | New table or view | Columns | Key | Read by |
|---|---|---|---|---|
| 1 | T01 vw_w_date_d, over gold dim_calendar | 4 | date_key (primary key not stated) | Dim Date |
| 2 | T02 vw_w_product_d, over gold dim_product | 5 | product_key (primary key not stated) | Dim Product |
| 3 | T03 vw_w_region_d, over gold name missing | 3 | region_key (primary key not stated) | Dim Region; joined by Fact Sales inside its source |
| 4 | T04 vw_w_sales_f, over gold fact_sales | 6 | missing | Fact Sales |

The semantic model has four model tables: Fact Sales (measures M01 Cost, M02 Gross Margin, M03 Revenue, M04 Units Sold, M05 Margin %), Dim Date (the date table, with the hierarchy H01 Date Hierarchy), Dim Product and Dim Region. Relationships R01 to R03 have no proposal of cardinality or direction yet: R01 and R02 wait for Q5, and R03 waits for Q3. The row filter of the source of Fact Sales (S01) and the read permission on the subject area (S02) wait for Q2 and Q6.

Items used by a tab: all four tables, all five measures, the hierarchy and both security rules. The one presentation column no tab uses is Pack Size, carried by Dim Product.

The decisions open that matter most: Q2 (which rows a user sees, and where that filter lives: it depends on per-user values OBIEE sets at login), Q5 (whether the fact relates to Dim Date and Dim Product, since its source does not read those tables), and Q4 (the date column of Dim Date, which the model needs, and whether W_DATE_D holds one row per day).

What is missing most often: the key of a table (W_SALES_F has none in the export, Q1; the primary keys are not stated for the others), the date column (Q4), and the gold names (Q7).

Proposals for Data Engineering: none proposed. No candidate of the team's rules for heavy logic was found in the subject area.

Open questions: 8 (Q1 to Q8).
