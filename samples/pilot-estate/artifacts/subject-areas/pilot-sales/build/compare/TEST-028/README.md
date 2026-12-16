# TEST-028. Read on Pilot Sales: a member of Pilot Regional Viewer may open the subject area, a user outside the role may not

From the reviewed test plan (Status: reviewed 2026-12-12 (6 findings corrected, 0 turned into questions, 5 questions open)).

- Tests: [model:pilot-sales#S02]
- Compares: what a user of the role "Pilot Regional Viewer" may do in OBIEE on the subject area Pilot Sales, the permission read [kb:pilot-estate::sec::obj.Pilot Viewer Read.o0], with what the same user may do on the semantic model, and the same for a user outside the role
- Level of detail: the subject area as a whole (not a figure)
- Filters: one user of the role, and one user outside it; the user names are open question Q5
- Equal when: exactly equal
- Needs: the members of the role (open question Q5); the way the permission is carried in the model, which waits for to-be-model.md, Q6

## Run it by hand

This test has no pair of queries in the plan (a row count, a key, a security role, or a test that needs a person). Follow its lines above, and record the result in the test plan.
