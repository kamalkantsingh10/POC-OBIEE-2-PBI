Status: reviewed 2026-12-12 (6 findings corrected, 0 turned into questions, 5 questions open)

# Test plan: Pilot Sales

**What this is.** The plan for proving the shared design of the subject area Pilot Sales against OBIEE before anything is built on it: the four new tables and views, the three relationships, the five measures, the hierarchy and the two security rules. Each item of the design is named by at least one test. A test of a figure compares a figure of OBIEE with the same figure of the model and carries the two queries that produce them; a test of a key, a row count, a relationship, a role or the model alone says how it is run and has no queries.

**How to read it.** Each test is numbered and says what is compared on both sides, at which level of detail, with which choices, and what counts as equal (exactly equal; there is no tolerance). The OBIEE side of a measure is the formula copied from the design, with its citation. Where an expected result or a rule cannot be stated from the design and the Knowledge Base, the test says what it waits for, and an open question says how to get the answer.

| Design | to-be-model.md |
|---|---|
| Its status | Status: reviewed 2026-12-12 (18 findings corrected, 0 turned into questions, 8 questions open) |

**The count.** 28 tests (TEST-001 to TEST-028): 12 for the four tables (a row count, a key and the columns of each), 3 for the relationships, 10 figure tests (the measures Cost, Gross Margin, Revenue and Units Sold, each in total and by Year; Margin %, in total and by Year and Month, the grain of the report), 1 for the hierarchy and 2 for the security rules. Ten figure tests carry the query pairs. Ten tests can be tried on dummy data: the four keys, the three relationships, the hierarchy and the two security rules. The other eighteen are run by hand. Five open questions (Q1 to Q5) are asked of the people who hold the answers, and each test that waits for one names it. No row count, figure, tolerance or role member is guessed.
