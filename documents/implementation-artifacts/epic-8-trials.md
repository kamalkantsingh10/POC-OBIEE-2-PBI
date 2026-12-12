# Epic 8 — the pilot end to end (Story 8.8) and the build spec (Story 8.9)

Date: 2026-12-12. Agent model in every trial: Haiku, with nobody there to answer. Estate: `samples/pilot-estate`, subject area Pilot Sales. The pilot's build settings (`custom_instructions/semantic-layer.md` in the pilot folder) are invented for the trial; the gold names of three of four tables were filled in by hand and `W_REGION_D` left empty on purpose.

| Trial | Task | Result |
|---|---|---|
| P10 | Design Pilot Sales in the new form (whole area, views, DAX, fixed lines) | 33 items, 74 of 74 rows covered, 8 questions open; `check-doc` 0 findings. Two gaps in the skill found and fixed (part 7900 missing from step 3; notes before the notes file exists) |
| P11 | Review it, new chat | 18 findings corrected (6 wrong, 8 unsupported, 2 unclear, 2 misquoted); status reviewed. Six unclear lines in the skills found; resolved in `document-structure.md`, `to-be.md`, `to-be-design.md` |
| P12 | Write the test plan | 28 tests, 15 of 15 items tested; 10 figure tests with an OBIEE query, a DAX query and `Keys:`; `check-doc` 0 findings. A wrong section reference in the skill fixed |
| P13 | Write the build spec, check it, build | `check-spec` 0 findings at the first run; build: 4 views, 4 model tables, 18 columns, 3 relationships, 5 measures, 1 hierarchy. Haiku built H01, which the design says waits for Q4: `check-spec` did not see it then; it does now (`decided`), and the spec was corrected |
| P14 | The same from a copy of the design damaged by hand (rows reordered, fixed lines rewritten as prose, a line's form broken) | `check-spec` 0 findings at the first run. After the generator was made to order everything by item identifier, the two builds are byte for byte the same |
| P15 | Review the test plan, new chat | 6 findings corrected; all 10 query pairs checked clean (names, grain, keys); status reviewed |
| — | `build-compare` and `compare` | Kit for 10 tests with queries, 18 by hand. Hand-made exports: equal ones (rows in another order, `32.50` against `32.5`) give exactly equal, exit 0; a value 30.1 against 30.11 and a month only in the model give NOT equal, exit 3 |
| P16 | Review, new chat, a copy of the reviewed design with 10 errors planted that `check-doc` cannot see (wrong DAX column, `+` for `-`, wrong denominator, relationship reversed, used mark flipped, gold name wrong, type wrong, percent format on a count, an unsupported sentence, a description contradicting the formula) | **10 of 10 found and corrected exactly**: the corrected parts are byte for byte the reviewed design. 4 more findings on text P11 had passed (3 unsupported, 1 wrong assumption in Q4) |

## Decisions taken during the trials

- AD-35 (owner, 2026-12-12): the generator no longer reads the design's markdown. The agent writes `to-be-model.spec.json`; `check-spec` checks it against the design; `build-model` builds only from a spec that passes.
- A relationship whose cardinality the design leaves missing is built many to one and listed as a placeholder.
- A storage mode the design leaves open is taken from the build settings and listed as a placeholder; a hierarchy that waits for an answer is left out and listed.

## Left for the owner (by hand)

- Open `build/model/Pilot Sales.pbip` in Power BI Desktop: it opens, the model loads, the Report shell and the `definition.pbism` version are accepted. Not verified without Desktop.
- Run a view script on a SQL endpoint, and publish the model to a workspace.
- The pilot's open questions (Q1 to Q8 of the design, Q1 to Q5 of the test plan) are left open: they are the team's.

## What the trials do not show

- How well Haiku finds errors of other kinds than the ten planted, or in a larger subject area.
- Real exports from OBIEE and Power BI: the comparison was tried on hand-made CSV files.

## Larger subject areas (same day)

Working copies in the scratchpad, trial gold names filled in by hand with one table per area left empty. Sample Sales (Oracle SampleApp: 49 presentation columns, 8 measures, a fact with five sources) and Iryna_Bradzetskaya_MT_Row-level_Security (bi-analytics-2013: 129 columns, row-level security).

| Trial | Task | Result |
|---|---|---|
| L1 | Review the large area's draft as-is | 28 units, 382 of 382 rows; 25 findings corrected; reviewed |
| S1 | Design Sample Sales | 274 of 274 rows, 164 items. **No measure had DAX**: every one held back on a question about the fact's five sources. Rule tightened (DAX waits only when the formula itself needs the answer). Two empty units left without a progress line: the review's gate refused to start; `check-doc` now reports `unit_without_progress` |
| S1b | Finish it | 7 of 13 measures with DAX; 6 wait for reasons the rule allows (currency factors per source, a session variable, a language lookup, a query table). Haiku found a measure/column name clash: the model check now reports `name-clash`, the practices give the rule |
| L2 | Design the large area | 382 of 382 rows, 172 items; all 3 measures held back (a naming question, an unexplained `* 20`): rule tightened again |
| S2 | Review Sample Sales | 38 findings, the names rule applied. Missed: hierarchies and security rules written as table rows with no level columns. `check-doc` now reports `item_not_a_heading` and `hierarchy_without_levels`; the review checks the layout (7a) |
| L3 | Review the large design | 22 findings, among them the held-back DAX written (sums, `[AMOUNT_PAYMENT] * 20`); reviewed |
| L4 | Spec and build of the large area | `check-spec` 0 findings at the first run (Haiku generated the spec with a small script). Built 11 views, 10 of 11 model tables, 129 of 133 columns, 16 of 17 relationships, 3 measures, 6 hierarchies. A model table reading two views (`Reads: T06, T07`) passed the design and its review and was caught by the build: `check-doc` now reports `reads_more_than_one` |
| S3 | Review a copy of the reviewed Sample Sales with 10 planted errors (wrong column, AVERAGE for SUM, a currency DAX dropping its factor, a measure on the wrong table, a relationship reversed, a type, a gold name, a percent format, an unsupported sentence, two hierarchy levels swapped) | **10 of 10 corrected**; 9 logged as findings, the swapped levels corrected while the hierarchies were rebuilt into their layout, without a log line. Also found: Revenue and Units are measures in two tables (names must be unique in the model), and the storage mode had no question |

## Open risk found on the larger areas

- "All Months Revenue" and "All Products Revenue" are probably measures fixed at a level (total of time, total of products). The Knowledge Base shows only a plain SUM and the extractor reads no level of a measure. If the SampleApp repository sets one, the extractor drops it silently and the DAX `[Revenue]` that two writers and two reviewers accepted is wrong. To check against the repository in `reference/` on the development machine.

## What the larger areas showed

Coverage stayed complete; reviews kept finding real errors (10 of 10 planted, again). What got worse with size was following the layout and judgement: DAX held back too readily, a shortcut layout, a two-view model table, a probable level-based measure accepted. Each slip found was turned into a mechanical check or a sharper rule. Two agents filtered printouts against the rules and one reviewer did not re-check its questions at the end: signs of attention thinning on a long unit list. For large areas, run the review in batches of units, each in a fresh chat.

## The review in batches (same day)

The large area's design (28 units) reviewed again from a draft copy, under the batch rule: B1 and B2 one chat each (8 units, stopped, resumed from the progress file), B3 one orchestrating agent following the migration agent's "Batch helpers", which ran the last 12 units and the closing steps through 2 sub-agents.

| | One chat (L3) | Batches (B1–B3) |
|---|---|---|
| Findings logged | 22 | 29 |
| Found only by the batches | — | a wrong precision (T07.C01); "Reads: T06, T07" corrected (in L3 it passed; the check was added after); "no content filter" stated where the printout says only that none is recorded (7 units); a proposal presuming Q11; the not-used count put back to the tool's figure (L3 had changed it wrongly) |
| Final | reviewed, `check-doc` 0 | reviewed, `check-doc` 0 |

The batches stop, resume and close as written. Two lines of "Helpers" were unclear to the orchestrator (unit helpers or batch helpers; who does the last steps) and were made explicit. A stale `last_question` in the progress file nearly gave a question number twice; the next number now also counts the questions part.

## Shared views: VY and VY-Actual (Story 8.10, same day)

Two subject areas of bi-analytics-2013 on one business model (Vera_Yakimovich_VY); every business table of VY-Actual (4) is also in VY (6). Haiku, helpers allowed.

| Step | Result | Tokens, time |
|---|---|---|
| As-is VY (20 units, 214 rows) | reviewed, 18 findings corrected, 22 questions, check-doc 0 | ~160k reported (helpers not counted), 26 min |
| As-is VY-Actual (16 units, 134 rows) | reviewed, 13 findings corrected, 19 questions, check-doc 0 | ~352k, 21 min |
| Design VY | 6 view files written in artifacts/shared-views/ (51 columns; vw_customer joins DIM_CUSTOMERS to DIM_GEO_CUSTOMERS, left outer, as OBIEE does); design reviewed, 30 findings corrected; each view reviewed on its own, 5 findings; all check-doc 0 | ~314k, 29 min (stopped early once, resumed) |
| Design VY-Actual | **no view file written**: compared the 4 views with its printouts, found them equal, wrote pointers; pointed to the views' questions instead of asking them again; reviewed, 3 findings; check-doc 0 | ~260k, 7 min last run (stopped early once, resumed) |
| Spec and build VY-Actual | check-spec: 20 findings at first, all one cause (field rows wrote the view's `C01`, the checker wanted `T02.C01`): the checker now accepts a shared view's own column number, the layout asks for the full form. Then 0 findings with Haiku's spec unchanged. build-model: 4 view scripts written once to artifacts/shared-views/build/, none in the area's build; model 4 tables, 23 columns, 3 relationships, 3 of 5 measures; model-check found a name clash (measure Quantity = view column quantity) that both reviews missed | ~125k, 2 min |

Fixed on the way: rows covered through a view were counted as "only listed as not described" (check-doc). Found, to do: the query of a business table defined by SQL sits only in the gold table section, not in the view; the to-be skill does not apply the names rule to columns of a shared view. Agents twice handed back early while their helpers ran: the overnight runner must judge completion from the status line on disk and restart. gold-names was not run in the trial (the sandbox's permission check refused it to the agent), so every gold name is a placeholder.

## Views first: VY-Actual's four views from scratch (Story 8.12, same day)

Haiku as coordinator ("Write the views", scope VY-Actual), the earlier view files set aside. 7 helpers (4 writers, 3 reviewers), none stalled; ~106k tokens reported for the coordinator, 5 minutes.

| View | Columns | Reads | Questions | Review | check-doc |
|---|---|---|---|---|---|
| vw_customer | 6 | DIM_CUSTOMERS left outer join DIM_GEO | 1 (outer join) | 0 findings | 0 |
| vw_location | 5 | DIM_GEO | 0 | 0 findings | 0 |
| vw_products | 5 | DIM_PRODUCTS | 1 (a filter not shown) | 1 wrong corrected, 1 asked | 0 |
| vw_daily_actual_income_facts | 7 | a source defined by a query | 3 | not reviewed: the checker refused it | 3, then 0 after the fix |

build-views built the three reviewed views: commented SQL, a data test each, gold profiles of 3 tables, 42 placeholders (no gold names in the trial). gold-names --views: 4 tables, 21 columns.

Fixed after the trial: the checker read any indented line holding ' = ' as a join, so a query or filter copied from OBIEE could never pass (now only the block under 'View joins' is read; the draft then passed unchanged). Clarified in write-a-view.md: 'Empty allowed' when the printout is silent (`not stated`), the number type's words, an alias's name in 'Comes from', no 'View joins' line for a one-table view; the coordinator prints a view from a subject area in scope. Owner's decision: no separate mapping CSV, the view file's column table is the mapping (view-mapping removed). Open: two business tables named Products (VY and SH) both suggest vw_products; naming-conventions.md's default gives the second vw_<business model>_products.

## Views first, final form: VY-Actual again (Story 8.12, same day)

The owner's final form: the helper writes four files (description, CREATE VIEW over gold with the real gold names, test, questions); no gold name, no view. Test gold names filled in (lower-case copies of OBIEE's), one left empty on purpose (DIM_PRODUCTS.PRODUCT_DESC). Haiku as coordinator, 6 helpers, none stalled.

| View | Result |
|---|---|
| vw_customer | written; reviewed, 8 findings corrected (the script's schemas, a note, a question's join column); 2 questions; check-doc 0 |
| vw_location | written; reviewed, 0 findings; 1 question; check-doc 0 |
| vw_products | blocked, as intended: gold name of PRODUCT_DESC missing; nothing written |
| vw_daily_actual_income_facts | blocked: its source is an SQL query whose tables (FCT_INCOME_PRODUCTS_DAILY, DIM_TIMES) have no gold names |

The script vw_customer.sql came out clean: header, a comment per column and join, gold names, LEFT JOIN as OBIEE's LeftOuter. Clarified after it: the test's view query names the view with its schema; no schema while it is not set; the description names the gold-names.csv it used (the reviewer checks against it); an SQL-defined source needs gold names for the tables its query reads. Open for the owner: vw_products is suggested for two business tables (VY and SH).
