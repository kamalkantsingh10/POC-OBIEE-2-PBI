# TEST-019. Gross Margin by Year: OBIEE against the model

From the reviewed test plan (Status: reviewed 2026-12-12 (6 findings corrected, 0 turned into questions, 5 questions open)).

- Tests: [model:pilot-sales#M02]
- Compares: the OBIEE column Gross Margin of the business table Fact Sales, the formula `"Pilot Sales BM"."Fact Sales"."Revenue" - "Pilot Sales BM"."Fact Sales"."Cost"` [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Gross Margin], shown as Gross Margin in Sales Facts [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Gross Margin], grouped by Year, with the measure M02 Gross Margin of the model, grouped by Year of Dim Date
- Level of detail: by Year, the first level of the drill path Date Hierarchy (H01): the presentation column Date.Year and the model column Year of Dim Date
- Filters: none
- Equal when: exactly equal
- Needs: an account that sees every row of Fact Sales (open question Q2); the answer to open question Q3; the relationship R01 (to-be-model.md, Q5)

## Run it

1. In OBIEE, run `obiee.sql` (logical SQL against the subject area, as Administration, Issue SQL runs it, or as an analysis with the same columns and filters) and export the result as CSV to this folder as `obiee.csv`, without thousands separators.
2. On the deployed model (DAX query view of Power BI Desktop, or DAX Studio), run `model.dax` and export the result as CSV to this folder as `model.csv`. Both read the same data: the same load of gold.
3. Compare, the first 1 column(s) being the level of detail (1 (Year)):

       python tools/kb.py compare "artifacts/subject-areas/pilot-sales/build/compare/TEST-019/obiee.csv" "artifacts/subject-areas/pilot-sales/build/compare/TEST-019/model.csv" --keys 1

4. Exit code 0: exactly equal; write the result line of the test. Exit code 3: see `result.csv`.
