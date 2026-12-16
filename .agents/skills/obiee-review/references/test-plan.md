# Reviewing a test plan

## Why, and what to look for

A test plan (`test-plan.md` beside a shared design or a tab's design) says how the design will be proven before anyone builds it. It goes wrong in its own ways: a test that names the wrong item; an OBIEE formula on the `Compares:` line that is not the one the design quotes; a tolerance, a row count or an expected figure that nobody gave; a test marked "can be tried" on dummy data that compares with OBIEE; a tab's test that repeats the subject area's instead of citing it; an item no test covers.

The three habits of this skill hold: do not trust the writer or your memory; read the design first, the test second; settle or ask. **Read every printout whole**, as the command prints it: never through `grep`, `cut`, `head` or any other filter. A line cut short or left out is a line you have not checked; a unit too long to read at once is printed part by part with `--part <n>`. You do not judge whether a test is the best one. You check that it tests what it names, that it states nothing that was not given, and that every item is covered.

The mechanics are those of the as-is review in this skill's `SKILL.md`: corrections in the parts only, the same log (`<plan>.md.review.csv`, the same columns and kinds), the same status line at the end. Read that file's sections "Rules that hold throughout" and "The review log" first. The form of a test plan is section 14.4 of `docs/skill-conventions.md`; the rules the writer followed are in `../obiee-test-plan/SKILL.md`, relative to this skill's folder. **Never renumber a test**: other plans cite them.

`<plan>` is the plan without `.md`. Its progress file has one line per item of the design.

## Step 1. The design must be reviewed

Read line 1 of the design the plan names (`to-be-model.md` or `to-be-tab.md`). If it is not `Status: reviewed …`, say so: the plan can be checked but not marked reviewed until the design is. If the design's status line is not the one the plan's `_run` progress line recorded, the design changed after the plan was written: say so and stop; the plan is written again first (`../obiee-test-plan/SKILL.md`, step 1).

## Step 2. The tool first

Run `python tools/kb.py assemble-doc <plan>.md` and `python tools/kb.py check-doc <plan>.md`. Deal with each finding: `item_not_tested` is `missing` (write the test in that item's part, with the next free number); `malformed_test` is `wrong` (correct the lines to the form of 14.4); `unknown_model_item` and `unknown_test` are `wrong` (correct the citation, from the design or the subject area's plan). Log each.

## Step 3. Review the tests, one item at a time

At most 20 items in one chat (an item's tests are shorter than a unit), then the end of a batch, as `../SKILL.md` says (step 1.6 and "End of a batch"), with 20 in place of 8; the next chat resumes from the progress file. The steps after this one run in the chat of the last batch.

For each line of the progress file with the status `written`, in order: read that item in the design (its heading or row, nothing more), then read its part `<plan>.parts/<nnn>-<item>.md`, every line. Check:

1. **It tests what it names.** `Tests:` names this item, and `Compares:` is about it. A test of a measure quotes on `Compares:` the OBIEE formula exactly as the design's fenced block holds it, with its citation (`misquoted`). A test of a table compares with the source table the design cites.
2. **What a subject area's items need** (the table in `../obiee-test-plan/SKILL.md`, step 3): a table has its row count, key, empty values and column tests; each relationship, hierarchy and security rule has its test; a security test names the role and both sides. A missing one is `missing`.
3. **Nothing invented.** A tolerance, an expected figure, a row count or a user of a role that neither the design nor an answer gives is `unsupported`: replace it by a pointer to an open question (and add the question, `question rewritten`).
4. **`Equal when:`** Exactly equal, for figures as for counts, keys and text: no tolerance (owner's rule, 2026-12-12). A tolerance, or an open question about one, is `wrong`.
5. **The queries of a figure test** (`../obiee-test-plan/SKILL.md`, "The queries of a figure test"). A test that compares a figure with OBIEE and has no `OBIEE query:`, `DAX query:` and `Keys:` is `missing`. The two queries give the same level of detail, the same filters and the same figure, in the same column order, `Keys:` columns first (`wrong` if not). The OBIEE query names only presentation tables and columns of the subject area as a printout shows them; the DAX query only model tables, columns and measures of the shared design (`wrong` if one is not there).
5a. **The views.** A view T item has one test that points to the view's own data test (`[view:vw_<name>]`, `Data confirmed:` needed) and no queries: a view is proven before the design (AD-38). A plan that still writes a view test of its own: `wrong`, replaced by that pointer. The test of a fact's view says in `Compares:` that its data test counts the rows of every combination, which catches rows lost or repeated (`missing` otherwise; Story 10.9); check in `<view>.test.sql` that both queries count rows with `COUNT(*)` and neither has `DISTINCT` (`wrong` otherwise: say so in your report, as the view's file is not yours to correct).
6. **`Dummy data:`** `can be tried` only for keys, relationships, hierarchies, security and that a measure calculates; every comparison with OBIEE's figures `cannot be tried`. A wrong one is `wrong`.
7. **A tab's plan.** Every field, filter, prompt and drill path has a test; a test the subject area's plan already has is cited as `[test:<area-folder>#TEST-<nnn>]`, not repeated (`wrong`: replace the repeat by the citation, keeping the number used). Unresolved fields have no test, and the plan says so.
8. **`Result:`** is empty.

Correct, log, then append `<item>,reviewed,<last test>,<highest question number>,<n> findings` to the progress file.

## Step 4. Questions, opening, and the status

Read `990-open-questions.md` once: each question says how to get the value it asks for (`bad_question` otherwise). Read `000-summary.md`: the opening table names the design and its status line as it is now; the count of tests and of tests that can be tried on dummy data is right. Then run `assemble-doc` and `check-doc` until the exit code is 0, and only if every item is reviewed and the design is reviewed, set line 1 of `000-summary.md` as in the as-is review, step 7. Run both commands once more and append `_document,reviewed,,,<date>`. Report: the status line, the findings by kind, the open questions, and that reviewed means the tests are sound, not that they have passed.
