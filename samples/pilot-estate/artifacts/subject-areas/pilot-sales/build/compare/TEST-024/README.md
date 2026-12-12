# TEST-024. Margin % in total: the report's column against the model

From the reviewed test plan (Status: reviewed 2026-12-12 (6 findings corrected, 0 turned into questions, 5 questions open)).

- Tests: [model:pilot-sales#M05]
- Compares: the calculation of column 4 of the report margin by month, `("Sales Facts"."Revenue" - "Sales Facts"."Cost") / "Sales Facts"."Revenue" * 100` [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.4], heading Margin %, with the measure M05 Margin % of the model; what OBIEE shows where Revenue is zero is open question Q4
- Level of detail: the total of all rows, no grouping
- Filters: none
- Equal when: exactly equal
- Needs: an account that sees every row of Fact Sales (open question Q2); the answer to open question Q4 for any total or group with zero revenue; the measures M01 and M03 built

## Run it

1. In OBIEE, run `obiee.sql` (logical SQL against the subject area, as Administration, Issue SQL runs it, or as an analysis with the same columns and filters) and export the result as CSV to this folder as `obiee.csv`, without thousands separators.
2. On the deployed model (DAX query view of Power BI Desktop, or DAX Studio), run `model.dax` and export the result as CSV to this folder as `model.csv`. Both read the same data: the same load of gold.
3. Compare, the first 0 column(s) being the level of detail (0):

       python tools/kb.py compare "artifacts/subject-areas/pilot-sales/build/compare/TEST-024/obiee.csv" "artifacts/subject-areas/pilot-sales/build/compare/TEST-024/model.csv" --keys 0

4. Exit code 0: exactly equal; write the result line of the test. Exit code 3: see `result.csv`.
