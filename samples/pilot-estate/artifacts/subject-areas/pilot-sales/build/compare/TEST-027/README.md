# TEST-027. Row filter of Fact Sales: a member of Pilot Regional Viewer sees one region, a user outside the role sees every region

From the reviewed test plan (Status: reviewed 2026-12-12 (6 findings corrected, 0 turned into questions, 5 questions open)).

- Tests: [model:pilot-sales#S01]
- Compares: what a user of the role "Pilot Regional Viewer" sees in OBIEE in Fact Sales, the rows of the source W_SALES_F that its row filter and content filter let through [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#filter], with what the same user sees in the model's Fact Sales, for one region value of the session variable PILOT_VIEWER_REGION, and the same for a user outside the role; the rows are counted and grouped by region
- Level of detail: the rows of Fact Sales, counted by Region (the model's Region of Dim Region)
- Filters: one user of the role with one region value, and one user outside the role; the user names and the region value are open question Q5
- Equal when: exactly equal
- Needs: the row filter in DAX, which waits for to-be-model.md, Q2; the relationship R03 (to-be-model.md, Q3) for the grouping by region; the members of the role and the region values (open question Q5)

## Run it by hand

This test has no pair of queries in the plan (a row count, a key, a security role, or a test that needs a person). Follow its lines above, and record the result in the test plan.
