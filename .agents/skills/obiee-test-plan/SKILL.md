---
name: obiee-test-plan
description: "Write the test plan for one subject area's shared design or one tab's design: numbered tests that say how the new tables, the Power BI semantic model and the tab will be proven against OBIEE (what is compared, at which level of detail, with which filters, what counts as equal, what is needed), each citing the design item it tests, and open questions where an expected result cannot be stated. Use when the user asks to write or regenerate a test plan, or to take in answers to its open questions."
---

# Test plan: how a design will be proven

## What this produces, and why it works the way it does

You write `test-plan.md` beside a design: `artifacts/subject-areas/<area-folder>/test-plan.md` for a subject area's shared design (`to-be-model.md`), or `artifacts/dashboards/<dashboard>/<tab>/test-plan.md` for a tab's design (`to-be-tab.md`). It settles, before anyone builds, how each part of the design will be shown to give what OBIEE gives.

- **Complete.** Every item of the design is named by at least one test. A program (`check-doc`) verifies it; you do not finish until it passes.
- **Exact.** Each test says what is compared on both sides, at which level of detail, with which choices, and what counts as equal. The OBIEE side of a measure is the formula copied exactly from the design, with its citation.
- **Honest.** Where the expected result or a rule of equality cannot be stated from the design and the Knowledge Base, you write an open question that says how to find it. You never guess a tolerance, a row count or a figure.
- **Small steps.** One item, one part file, written and recorded before the next. The run can stop anywhere and be picked up from the files.

The exact form of the document and of a test is `docs/skill-conventions.md`, section 14 (14.1 items, 14.4 the test plan, 14.5 what the check reports). Read sections 1 to 6 and 14 of it before step 2.

## Rules that hold throughout

- Your sources are the design beside the plan (read one item at a time, by its heading or row), and, for the OBIEE side, the citations the design already carries. A single lookup is allowed where a test needs one, inside the subject area: `python tools/kb.py unit <unit-id> --area "<area>"` or `python tools/kb.py sql "<one SELECT>" --area "<area>"`. Never open a file under `knowledge/`.
- Backticks and fenced blocks hold only text copied character for character from the design or a printout (a formula, a filter). Everything else is ordinary text.
- Never read `test-plan.md` whole and never edit it: `assemble-doc` builds it from the parts. An answer is recorded with `answer` only (`references/answers.md`).
- Never change the design. A test that cannot be written because the design is wrong or unclear becomes an open question, and you say so in your report.

## Inputs

`<plan>` stands for the plan without `.md`, in the folder of the design. Run every command from the project folder.

| Input | Needed |
|---|---|
| The design: `to-be-model.md` or `to-be-tab.md` | Yes. Its first line must say `reviewed` or `changed since review`. If it says `draft`, stop: say the design must be reviewed first (the agent's "Review a document"). If it is missing, say which design to write first ("Design a subject area" or "Design a tab") and stop |
| For a tab: `test-plan.md` of each subject area the tab's design cites | No. If one exists, the tab's tests refer to its tests by number. If none exists, the tab's tests stand alone, and your report says that the subject area's plan is still to be written |
| `<plan>.md`, `<plan>.progress.csv` | If they exist: an earlier run. Its answered questions are kept |

## Steps

### 1. List the work

From the design, list the items to test, in the design's order, into `<plan>.progress.csv` (columns `item,status,last_test,last_question,note`; first line after the header `_run,start,0,0,<the design's status line>`):

- **A subject area:** one line per `T` item (a table and all its columns), then one line `relationships` for all `R` items, one line per `M` item, one per `H` item, one per `S` item.
- **A tab:** one line per field under `## Fields` (its item id), one line per `P` item, one line per drill path the fields use (the `H` items the fields' `From:` lines cite), then one line `unresolved` if the design lists unresolved fields.

If the progress file exists and its `_run` note equals the design's status line, resume at the first item without a `written` line; the next test number is one more than the `last_test` of the last line. If the note differs, the design changed: tell the user, and write the plan again from step 2 (answered questions are kept in `<plan>.md`).

### 2. Start the parts

Write `<plan>.parts/000-summary.md`: the status line `Status: draft, not reviewed`, a title `# Test plan: <subject area or dashboard / tab>`, an opening paragraph, and the opening table of section 14.4 (`| Design | ... |`, `| Its status | ... |`). Write `<plan>.parts/990-open-questions.md` and `<plan>.parts/991-answered-questions.md` with their headings, as sections 5 and 6 of the conventions give them.

### 3. Write the tests of one item

At most 20 items in one chat (an item's tests are short; in trials, the last units of long runs were done less carefully). When more remain, stop after 20: say how many items are done and how many remain. With helpers, the agent gives the next 20 to a batch helper (the migration agent's "Helpers"); without, the writing goes on in a new chat with the same request, which resumes from the progress file. Steps 4 and 5 run in the chat or helper that writes the last items.

For each line of the progress file in order: read that item in the design, write its tests to `<plan>.parts/<nnn>-<item>.md` (`<nnn>` the line's position in the progress file counted from `001`, three digits), append any new question to `990-open-questions.md`, then append `<item>,written,<last test number>,<last question number>,` to the progress file. Number tests `TEST-001` onwards across the whole plan, in writing order; a number is never reused.

Each test is the heading and the eight lines of section 14.4, in order, and nothing else, except the queries below. `Result:` stays empty. A test of the new model alone (a relationship, a hierarchy's roll-up, that a measure calculates) ends its `Compares:` line with `(no OBIEE side)`.

**A subject area: what each item needs.**

| Item | Tests |
|---|---|
| A view `T<nn>` (`View: [view:vw_<name>]`, its file in `artifacts/shared-views/vw_<name>/`) | No view test here: a view is proven by its own data test before any design (`<view>.test.sql`, AD-38), and the build reads only views whose file says `Data confirmed:`. One test only, which names this T item on `Tests:`, says in `Compares:` that the view is tested once, by its own data test, and in `Needs:` that the view file says `Data confirmed:` (`[view:vw_<name>]`); no queries. For a fact (the view holding the base columns of the measures), `Compares:` also says that its data test counts the rows of every combination of its columns on both sides, so that a row lost or repeated shows (Story 10.9): this is the fact's row-count test, also when its source has no key, and the plan writes no other |
| A table `T<nn>` of an older design, with its own column rows | Its row count against the OBIEE source it is made from (`Compares:` names the source table the design cites); its key is unique and never empty; each column that may not be empty has no empty value; each column against the old column it comes from (one test may cover all columns of the table when the comparison is the same, listing them on `Tests:`) |
| `relationships` | One test per `R` item: every value of the "many" side is found on the "one" side, and the count of rows without a match on both sides |
| A measure `M<nn>` | The OBIEE figure against the new measure: `Compares:` quotes the OBIEE formula exactly with its citation and names the new measure; `Level of detail:` the grain at which it is compared (the measure's dimensions as the design states them; at least the total and one level below); `Filters:` the same choices on both sides |
| A hierarchy `H<nn>` | Every member rolls up to one parent at each level; the totals at each level equal the total |
| A security rule `S<nn>` | `Compares:` names the role, and what a user of that role sees in OBIEE against what they see in the new model, for one value of what the rule filters on and for a user outside the role |

**A tab: what each item needs.** For each field: the existing report and the new one, opened with the same choices, show the same figure for that field (`Compares:` names the report and the field on both sides). For each filter and prompt: the same choice on both sides gives the same rows. For each drill path: drilling from the top to the lowest level gives the same figures. Where the subject area's plan already has the test of the measure or column behind a field, cite it on `Tests:` or in `Needs:` as `[test:<area-folder>#TEST-<nnn>]` and do not repeat it. A field listed under `Unresolved fields` gets no test; the `unresolved` line of the progress file writes one sentence that names them and says they are tested once resolved.

**`Equal when:`** Everything is equal exactly: counts, keys, text and figures alike, with no tolerance (owner's rule, 2026-12-12). Write `Equal when: exactly equal`, adding the level at which it is compared when the test compares several (`exactly equal, at each level`). Never write a tolerance.

**The queries of a figure test (a subject area's plan).** A test that compares a figure of OBIEE with the same figure of the model (a measure, a measure by a hierarchy level, a measure under a filter) carries, between `Dummy data:` and `Result:`, the two queries that produce the two sides and the number of key columns, so that `python tools/kb.py build-compare` can collect them into the comparison kit:

```
OBIEE query:

    SELECT "Time"."Year" s_1, "Sales Facts"."Revenue" s_2 FROM "Pilot Sales" ORDER BY 1

DAX query:

    EVALUATE
    SUMMARIZECOLUMNS ( 'Dim Date'[Year], "Revenue", [Revenue] )

Keys: 1 (Year)
```

- The OBIEE query is logical SQL on the subject area: presentation tables and columns by the names report authors see, as the printouts give them, in double quotes; the subject area after FROM; a filter as WHERE. Never physical tables.
- The DAX query is `EVALUATE SUMMARIZECOLUMNS ( <the level-of-detail columns>, <filters as TREATAS or FILTER>, "<name>", [<measure>] … )` on the model as the shared design names it: model tables, column names in the model, measure names.
- Both give the same columns in the same order: first the level of detail (as many columns as `Keys:` says), then the figures. Both are indented blocks, never between backticks: they are proposals to be reviewed, not copied from OBIEE.
- A test that is not a figure (a row count, a key, a role, a test of the model alone) has no queries: it is run by hand.

**`Dummy data:`** `can be tried` for a test of a key, a relationship, a hierarchy, a security rule, or that a measure calculates at all; `cannot be tried (it compares with OBIEE's figures)` for every comparison with OBIEE. Say which tests can be tried also in one sentence of the summary.

**An expected result the Knowledge Base cannot give** (how many rows a source holds, which users hold a role, the figure for a period): the test says what is compared and states the rule, and `Needs:` points to an open question that says how to get the value (a query against the source database, the OBIEE administrator).

### 4. Assemble and check

Run `python tools/kb.py assemble-doc <plan>.md`, then `python tools/kb.py check-doc <plan>.md`. For each finding: `item_not_tested`, write the missing test in that item's part; `malformed_test`, correct the test to its eight lines; `unknown_model_item` or `unknown_test`, correct the citation. Assemble and check again until the check passes. Then append `_document,assembled,,,` to the progress file.

### 5. Report

Tell the user: the number of tests, how many can be tried on dummy data, the open questions with their numbers, and any item of the design you could not test and why. Say that the plan is a draft until it is reviewed (the agent's "Review a document").

## What you never do

- Guess an expected figure, a row count, a tolerance or who holds a role.
- Write a test for something the design does not hold, or change the design.
- Repeat in a tab's plan a test the subject area's plan already has.
- Fill in `Result:`.
