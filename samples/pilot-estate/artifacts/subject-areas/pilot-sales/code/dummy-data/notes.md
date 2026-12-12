# Notes for the dummy data of Pilot Sales

Read from to-be-model.md (Status: reviewed 2026-12-11): section "New tables and views" (T01 to T04), "Relationships" (R01 to R03), "Measures" (the columns M01, M03, M04 add up: T04.C06, T04.C04, T04.C05), "Hierarchies" (H01: Year, Quarter, Month over T01.C02 to T01.C04), "Security" (S01, S02: no column designed; the filtered column is W_REGION_D.REGION_NAME, a plain attribute here).

Decisions:
- W_DATE_D: 365 rows (one year, as the skill rule for a date dimension). The design types DATE_KEY as a whole number, so there is no date column: the levels are made by rules over the month, not by date part. Month values 2025-01 to 2025-12, quarter determined by month (map), year determined by quarter (values=2025).
- W_PRODUCT_D: 40 rows; no hierarchy designed for product, so its columns are attributes.
- W_REGION_D: 8 rows; no hierarchy designed for region, so its columns are attributes.
- W_SALES_F: 3000 rows; no key designed (Q2 open), so no key role; references to the three dimensions; the product reference is skewed (fact table product), the others even.
- Empty: 5% on every non-key column the design says may be empty ("yes, as recorded").
