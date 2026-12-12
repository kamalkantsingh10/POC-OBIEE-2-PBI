# Epic 7: what was built, the decisions taken, and what to check

Draft, written while the epic is built (11 December 2026). Stories 7.1 to 7.10. Story 7.11 (cutting the jar back) is not started: it removes Java parts and needs the owner's yes, and a decision on whether the developer quiz is rebuilt in Python or dropped.

Nothing is committed.

## 1. Stories and where they stand

| Story | Built | Where |
|---|---|---|
| 7.1 Take stock of the estate | `python tools/kb.py stocktake` writes `artifacts/stocktake.md` | `tools/kb_stocktake.py`, 16 `tools/queries/stocktake-*.sql`, `tools/test_kb_stocktake.py` (31 tests); agent menu item 1 |
| 7.2 A tab's matches from its reports | `tab-matches` (no FSD), `check-matches` no-FSD mode, `decide` (records the Operator's verdicts) | `tools/kb_tabmatches.py` (28 tests), `tools/kb_matches.py`, `tools/kb_decide.py` (14 tests); agent items 5 and 7 |
| 7.3 / 7.4 The shared design and the tab's design | the used-rows walk (`used`, `units --used`); the form of both documents (conventions section 14); the to-be skill rewritten as two workflows; `check-doc` for both | see sections 3 and 4 |
| 7.5 Test plans | the test-plan skill; `check-doc` for `test-plan.md` | `skills/obiee-test-plan/` |
| 7.6 Dummy data | the generator `dummy-data` (68 tests) and the dummy-data skill that writes `spec.csv` | `tools/kb_dummy.py`, `docs/dummy-data-spec.md`, `skills/obiee-dummy-data/` |
| 7.7 Where everything stands | `python tools/kb.py status` writes `artifacts/status.csv` | `tools/kb_status.py` |
| 7.8 BMad menus | three files in `_bmad/custom/`; the agent's menu in work order with a BMad column; a parity test | `tools/test_skill_menus.py` |
| 7.9 MEPICs | `documents/planning-artifacts/mepics.md`; the agent's `references/mepic.md` | |
| 7.10 The pilot | a hand-made estate with dashboards, `samples/pilot-estate`, taken through every step by Haiku (trials P1 to P9, section 5) | `samples/pilot-estate/artifacts/`, `samples/pilot-estate/documents/planning-artifacts/mepics.md` |
| 7.11 The jar cut back | `obi2pbi.jar` has two commands, `extract` and `fsd-text`; the other commands, their 26 classes and their tests deleted (about 12,000 lines); the quiz dropped | `src/main/java/obi2pbi/cli/Main.java`; the trimmed Python tests |
| 7.12 Start a project from the menu | menu items 1 "Create the Knowledge Base" and 2 "Prepare the subject areas"; `extract --rpd/--catalog` | `skills/obiee-migration-agent/references/create-the-knowledge-base.md`, `EstateLayout.fromHalves`, `ExtractCommandTest` (2 tests) |

## 2. Decisions

1. **The agent records the Operator's verdicts (7.2).** The story asks that decisions given in the chat be recorded. Up to now the rule was "only the Operator writes `decisions.csv`". The story wins, with a guard: the agent records only what the Operator said, never a verdict of its own, and only through the command `decide`, so that no model writes CSV by hand. AD-11, the AD-2 table and conventions 10.8 now say so. `decide` refuses what `check-matches` would fail: an unknown item; an item with several proposals and no column named; a rejection of an item that has no proposal; a rejection of a column that was not proposed. A verdict on the same item and column replaces the earlier one and says so. "All" or "the rest" is first listed back to the user for a yes.
2. **The exact form of the three new documents is fixed before the skills (conventions section 14).** Item identifiers `T01`, `T01.C03`, `R01`, `M01`, `H01`, `S01`, defined by a heading or by the first cell of a table row. A tab's fields are `### <item_id>. <caption>` with `Match:` and `From:` lines. Filters and prompts are `P` items. Unresolved fields are `- <item_id>: <reason>`. A test is a heading and eight fixed lines. A tab's plan cites a model's test as `[test:<area>#TEST-nnn]`. The check findings are listed in 14.5. Both the skills and `check-doc` were built against this one text.
3. **The BMad menus hand over to this project's agent (7.8).** Each entry in `_bmad/custom/bmad-agent-{analyst,architect,pm}.toml` is a `prompt` that names `obiee-migration-agent` and the exact name of its menu item. The agent holds every step's instructions, including its prerequisites (running `fsd-text` first; choosing between trace and `tab-matches`). So the BMad menus cannot drift from it, and the skills still run without BMad. The codes are `O` plus a letter and collide with none of BMad's own. "Review a document" is on all three menus.
4. **The agent's menu is renumbered into the order of the work**, with a BMad column. The three "not available" to-be items became "Design a subject area", "Design a tab", "Write a test plan". The review items for documents and for matches became one item, "Review a document", because the review skill already routes by what it is given. The parity test checks names in both directions, that the codes are new, and that every skill the agent names exists.
5. **"Trace a tab" covers both cases.** If the tab's folder has `fsd.docx`, it is traced from the FSD (with `fsd-text` first). If not, its matches come from its reports (`tab-matches`). The agent says which case it is.
6. **The dummy-data skill decides roles from the design.** The "one" side of a relationship is the key; the "many" side is a reference; a hierarchy's levels use `determined by`; a column a security rule filters on gets at least two values. A column whose role the design does not make clear becomes an attribute, and the skill says so. Nothing in `spec.csv` cites the Knowledge Base, because nothing in it comes from there.
7. **The test plan's rule for equality.** Counts, keys and text must be equal exactly. A figure must be equal to the decimal places the design records. Where those are missing, an open question asks for the tolerance, never a guess.
8. **Departure from story 7.9: the MEPIC's stories are written by this project's agent, not by BMad's epics-and-stories skill.** Story 7.8 requires every skill to run without BMad, and `status` must read the MEPIC lines exactly. The form, in the agent's `references/mepic.md`, is: `## MEPIC-<n>: <title>`, one `Subject area:` line, `Tab: <dashboard>/<page>` lines, then stories `### Story M<n>.<m>` with the fixed lines `Works from:`, `Done by:`, `Closed when:`, `State:`, in the order the story gives. A story is marked done only when `status` shows it. The user can still use BMad's skill to edit the file afterwards.
9. **The table of presentation-column uses inside texts (`report_column_uses`, the 49th table).** It reads report formulas, report and saved-filter filters, and report prompts. See the extractor report in section 5.

10. **What a shared design covers (AD-30).** It covers what the tabs use, found by walking out from the presentation columns that reports placed on dashboard pages are linked to, through `report_lineage` and, since the 49th table, through `report_column_uses`. Below the presentation layer the walk is as wide as the Slice: a logical or physical table with one column in use is used whole. A report placed on no page does not count. A column reached through a hierarchy level does count: on the pilot, Quarter is used through the Date hierarchy although only the off-page report shows it.
11. **The shared design's parts carry a block digit** (`<b><nnn>-<unit-id>.md`), so that its sections come in the order of 14.2. Database tables are written before business tables, so measures can name their columns. A design's decisions are open questions with an `Options:` line, with no section of their own. A second tab that adds an item is named inside the brackets of the "changed since review" status. All of this is written back into conventions section 14.
12. **The document check for the new documents** (`tools/kb_designs.py`, 32 tests).
    - Identifiers past 99 keep growing (`M100`).
    - "The same measure twice" means the same fenced formula and the same cited rows, because OBIEE's templates such as `"%1" - "%2"` repeat.
    - A field with no `From:`, or an unresolved line with no reason, counts as not covered.
    - A test of `T01.C03` is not a test of `T01`.
    - Text after `Result:` is malformed in phase 1.
    - All written back into section 14.
13. **The status table** (`tools/kb_status.py`, 19 tests).
    - Its next step names the BMad agent and the exact menu item.
    - A shared design marked "changed since review" makes its tabs wait.
    - These give exit 3 and are still written: an unreadable status line, a folder that matches nothing, and a MEPIC name that matches nothing.
14. **The skill test now lets every skill run the tool.** The exemption for the to-be skill was a leftover. `python -m` and `python3 -m` are now banned for all skills.

15. **Story 7.11: the jar cut back** (owner's yes, 2026-12-11). Before anything was removed, the 22 Python tests that compared the tools with the jar's commands were run one last time: all passed. Then:
    - The jar's registry lists `extract` and `fsd-text` only. The classes no jar reaches any more were found by compiling the three entry points alone (`Main`, `KbExtractMain`, `TableLineageMain`) and listing what was not compiled: 26 classes (the 8 commands, `Slice`, `SliceSchema`, `Packets`, `PacketUnit`, `DocCheck`, `DocCheckResult`, `Citation`, `DocAssembly`, `ColumnSearch`, `PageSearch`, `MatchCheck`, `MatchSchema`, `TabDecisions`, `Quiz`, `QuizScore`, `IdentifierAttributes`, `SliceWriter`, `PacketWriter`), deleted with their 11 test classes. Java tests 316 → 219, Python 406 → 385; the build passes.
    - **The quiz is dropped** (owner: "over engineering"). `quiz` and `quiz-score` are deleted, not rebuilt; section 11 of the conventions and the as-is template say so.
    - **Departure: the reader `in.kb` stays.** The story listed it for deletion, but `table-lineage.jar`, which the story keeps, reads the Knowledge Base with it, and so do the Java tests of the extractor.
    - **Departure: the yardstick is digests, not Slices.** The Slices the Java slicer wrote stay as `tools/fixtures/slice-rows.csv` (row count and SHA-256 of every table of every Slice of the samples), which the tools' `slice` must still give; the Slices themselves are not put in the public repository.
    - **The planted matches test is kept.** It needed a Knowledge Base the deleted Java test built; the Python test now builds it itself with the jar's `extract` (linked-estate plus a dashboard page) and still gets exactly `expected-check.csv`.
    - **`extract` without `--out` now writes to `knowledge/full/csv`**, the project's one place for the Knowledge Base, instead of `kb/<estate>`, so that no `kb/` folder comes back. `TableLineageTest` reads the samples' Knowledge Bases (`samples/<estate>/knowledge/full/csv`) instead of `kb/`.
    - **The old top-level folders are gone** (owner allowed it, 2026-12-11): `kb/`, `slices/` and the empty `work/` and `as-is/` were deleted, and `.gitignore` no longer lists `/kb/` and `/slices/`. `estates/` stays: it holds the links to the raw sample exports that `extract`, two Java tests and `compare-all` read; it is git-ignored.

16. **Story 7.12: a project starts from the menu** (owner's request, 2026-12-11). Two items at the top of the agent's menu, in the order of the work, and on the BMad analyst's menu (codes `OK`, `OP`):
    - **"Create the Knowledge Base"** asks, in one message, where the repository export and the Web Catalog are and the estate's name, then builds and loads. So that nothing has to be copied (the copy command differs between Windows and Linux, and an export is large), `extract` gained `--rpd <folder>` and `--catalog <folder>`: the halves are read where they are. They are still read in one run, so AD-7 (pairing only by extracting together) holds; `--estate` is then required, since there is no folder to name the estate. The repository may be named by the folder holding `oracle/bi/server/base/` or by `base` itself. Refused before anything is written: a binary `.rpd` file (it must first be saved as MDS XML), a path that is not a folder, a repository folder without `oracle/bi/server/base/`, an empty catalog, an estate folder and `--rpd` together. On `sampleapp`, `--rpd` on the `base` folder gives all 48 tables byte for byte as the estate folder does. An existing Knowledge Base is replaced only after the user says yes.
    - **The estate's name is not asked** (owner: "use something generic"). A project holds one estate, so the name only has to stay the same across builds: the agent keeps the name of the Knowledge Base already there, or uses `estate` on a first build. The jar still requires `--estate` with `--rpd`/`--catalog`; the agent supplies it.
    - **"Prepare the subject areas"** runs `slice --all` (one database per subject area) and `areas`, and gives the user each subject area's exact name and folder name, which every later step needs.
    - **"Load the Knowledge Base"** (the old item 15) is folded into the first item; the other items moved down by two, and every number the agent's file refers to was renumbered.
    - **Two Haiku trials.** A: given a binary `.rpd` file, the agent ran nothing, said it must first be saved as MDS XML, and left the Knowledge Base untouched (same fingerprint). It also warned, unasked, that a rebuild without the catalog drops the dashboards; that warning is now a rule of the reference. B: given the pilot's two folders, it ran `extract --rpd … --catalog …`, `load`, `slice --all` and `areas`, all exit 0; the 48 tables are byte for byte those of an extraction from the estate folder, and the pilot's design still passes `check-doc` with 0 findings.

## 3. Open points for the owner

- The stocktake lists "every" row of each list without a cap. On a large estate the document is long; a cap with a count would be shorter.
- A tab that also needs a dataset (a subject area outside the semantic layer, `XSA(...)`) is still listed as freed by its subject areas.
- An unmatched item cannot be "rejected": there is nothing to reject. It stays without a verdict and is listed as unresolved in the tab's design.
- Folder names: two tabs whose names give the same folder name collide (42 of 1,036 pages on the v607 sample share a folder name with another). Proposal: the later one gets `-2`. Not built.
- The `date part` rule of the dummy-data generator goes beyond AD-28's list; AD-28 should name it.
- `tab-matches` writes `source.md`, and its item ids look like `<report-folder>-c<block>-<pos>`.
- The jar does not read a dashboard prompt's column, nor the role of a row-level filter whose role is named only inside the filter's text (seen on the pilot estate). The documents state both as gaps.
- The column-selector idiom (column references inside a string literal as a presentation variable's value, 11 columns on v607) is not read as a use.

## 4. Tests

The full build (`./build.sh`, 2026-12-11, after the last change of the pilot) exits 0: Java 316 passed, 0 failed, 1 skipped; Python 406 tests OK. The skill copies are rebuilt and their test passes.

Tests added in this epic, by module:

| Module | Tests | What they pin |
|---|---|---|
| `test_kb_stocktake` | 31 | the order of work, freed tabs, ties, an estate without dashboards |
| `test_kb_tabmatches` | 28 | matches from reports, including the columns a calculation's formula names (at 90, only where the extractor linked them) |
| `test_kb_decide` | 14 | every refusal (unknown item, `replaces`, several proposals without `--row`, rejecting what was not proposed), append and replace, the safe write |
| `test_kb_used` | 25 | the used walk, its reasons, a Knowledge Base without `report_column_uses` |
| `test_kb_designs` | 32 | `check-doc` for the shared design, the tab design and the test plan: ids, citations, coverage, the `Match:`/`From:` lines |
| `test_kb_dummy` | 68 | the generator: roles, rules, the refusals, the same bytes on every run |
| `test_kb_status` | 19 | every state of a subject area and a tab, the MEPIC column, the next steps (the build step last) |
| `test_skill_menus` | 4 | the BMad menus and the agent's menu stay in step, codes do not clash, every skill named exists |
| Java `ReportColumnUsesTest` | 23 | the new table: every kind of owner, the five resolutions, the watch-out W16 |

Edge cases met in the trials and now under test or written into a skill: a rejection of a column that was never proposed (decide refuses it); a calculation of the existing report (its columns are proposed, the calculation is designed); building as the next step (status names the team, not "none"); a table without a key and a date key that is not a date (dummy data); the security column never empty.

## 5. Trials: the pilot (Story 7.10), Haiku as the migration agent

The pilot runs in `samples/pilot-estate`, which is a project folder of its own. Its Knowledge Base is git-ignored, and so are the links to `tools/`, `skills/`, `build/` and `docs/`. Its `artifacts/` is tracked: what the trials write there is the worked example. (The first pilot project was in the scratch folder, which was cleared while the session was paused. That run's document was lost and written again here. Lesson: trials that are kept run inside the repo.)

The estate is hand-made (`src/test/fixtures/pilot-estate`, extracted by the jar with 0 errors):
- Two subject areas: Pilot Sales and Pilot HR. Nothing uses Pilot HR.
- One dashboard, "Sales Overview", with two pages, "Monthly" and "By Product", holding two reports each. One more report is on no page.
- A calculated report column ("Margin %"), report filters, a report prompt and a dashboard prompt.
- A three-level date hierarchy and a row-level filter on a session variable.
- One column used only inside a calculation (Cost), one only inside a filter (Country), and one used by nothing (Pack Size).

As the Operator, I gave every decision on the matches; each is noted as such.

| Trial | Request | Result |
|---|---|---|
| P1 | "Take stock of the estate; describe Pilot Sales and review it" | The stocktake proposes Pilot Sales as step 1, freeing both tabs. The as-is document was written after a resume: the first attempt had stopped after creating the fixed parts. It covers 74 of 74 rows, with 222 citations and 0 check findings. Its line 1 reads `reviewed … reviewed in the same session as the writing`, with 23 corrections. It has 3 open questions. F1 is a real point: the dimensions' logical keys (Month, Product, Region) differ from the database keys (DATE_KEY …), which nothing maps. A first run of P1 (lost) had found the same point |
| P2 | "Trace both tabs; I confirm every proposed match; I have seen the lists" | `tab-matches` on both tabs (no FSD), and 16 `decide` calls; `check-matches` passes on both. "Margin %" was unmatched (a calculation) |
| P3 | Take Monthly again after the tool change; confirm Revenue and Cost for Margin % | Margin % went from unmatched to two proposed rows at 90, each quoting the formula. Two `decide` calls with `--row` were recorded, and the earlier 8 verdicts kept their bytes. `check-matches` passes with 10 decisions |
| P4 | "Design Pilot Sales, then review the design" | Covers 73 of 73 used rows, with 142 citations and 0 check findings. It has 33 items: 4 tables with 18 columns, 3 relationships, 5 measures (Margin % among them, from the report's calculation), 1 hierarchy and 2 security rules. Left out is Pack Size, plus the report on no tab. Reviewed in the same session, with 19 corrections; 10 open questions, among them the three key choices that follow from the as-is finding F1, and how the row filter becomes Power BI roles. No helpers were used |

| P5 | "Design Monthly, then By Product, and review both" | Both designs pass `check-doc` with 0 findings. Monthly: 9 fields, all under Fields, with 10 confirmed columns all cited on `Match:` lines; Margin % comes from M05 (the shared design's measure for it) and the items of Revenue and Cost; 4 filters and prompts (P01 to P04, the dashboard prompt among them with its column unknown); 2 open questions. By Product: 8 fields, 2 prompts, 1 open question. Nothing was added to the shared design. Each was reviewed in the same session, with 2 corrections |

| P7 | "Create dummy data for Pilot Sales" | `spec.csv` from the reviewed design: 4 tables with 3,413 rows. The generator's checks pass (keys unique, references resolve, the date hierarchy rolls up). One correction was needed: two cells the tool requires empty. A second run gives the same bytes. The fact table has no key, because the design says it is missing; none was invented |

| P6 | "Write the test plans for Pilot Sales and both tabs, and review all three" | All three pass `check-doc` with 0 findings. The subject area's plan has 34 tests covering 15 of 15 design items, 15 of them can be tried on dummy data. Monthly has 13 tests covering 13 of 13 fields and filters, and cites 6 of the subject area's tests instead of repeating them; By Product has 10, citing 4. Margin %: TEST-027 compares the report's formula, quoted exactly, with M05, and its tolerance is an open question (Q4: the design records no decimal places); TEST-028 checks that M05 calculates on dummy rows. 7 open questions in all. Each plan was reviewed in the same session |

| P8 | "Write the first MEPIC (Pilot Sales and both tabs; I confirm the wave), then show where everything stands" | `mepics.md` holds MEPIC-1 with 18 stories in the order Story 7.9 requires. The 9 stories whose documents are reviewed are done; build, test and sign-off are ready or waiting. `status` shows the subject area and both tabs under MEPIC-1, with every document reviewed and every decision made |

| P9 | "Review the shared design of Pilot Sales again, in a new chat" | The independent review found 6 faults the same-session review had missed: a proposal written as a fact, a wrong "Assumed meanwhile" (M02 is a difference, not a sum), two statements the printout does not support, the estate-wide items not stated, and a false "nothing was left out". All are corrected; the design still covers 73 of 73 rows; the status line now reads `reviewed 2026-12-11 (25 findings corrected, 0 turned into questions, 10 questions open)` |

What the trials changed:
- **The independent review is worth its cost** (P9). It found 6 faults in a design that passed every check. This is the strongest lesson of the pilot: a review in a new chat should come before a document goes to users. The review instructions now have this path (every unit again, the same log, the "same session" words dropped at the end); the overview's table header is now `Columns`, as the designs write it; and a general statement about Power BI may stand without a marker, like one about OBIEE.
- **The status summary said "none" when everything was ready to build** (P8). Building is the team's work, not a menu item, so the step had no agent and the summary left it out. The done steps now read "build … and run the test plan", done by "the team, by the stories of MEPIC-n", and they are listed after the assistant's own steps.
- **The MEPIC instructions** (P8) now say which tests close the build stories (those naming `T` items for the tables, `R`/`M`/`H`/`S` items for the model) and what closes a tab's sign-off (the Operator's signature after its tests pass).
- **The test-plan skill** (P6) now says that part numbers count from `001`, and that a test of the new model alone ends its `Compares:` line with `(no OBIEE side)`.
- **Three gaps in the dummy-data skill** (P7): a table with no key; a date dimension whose key is a number, so `date part` cannot be used; and the column a security rule filters on, which the trial had left empty in 5% of rows. The skill now covers all three; the security column is never empty.
- **Two rules of the tab design were unclear** (P5). One was what a calculation of the existing report cites: the shared design's M item for it first, then the items of its columns. The other was what a question about a filter names on `Raised in:`: its `P` item. Both are now in `design-a-tab.md`.
- **The design review filtered printouts too** (P4), although the review skill already forbade it: the rule was in its main file, and Haiku followed the design-review page. The rule now stands in that page, in the test-plan review page and in the design skill, with "a printout you read while writing does not count: print it again now".
- **A stale sentence came from the tool, not from the model.** The design's Left out section said that names inside filters and calculations "are not linked". That was the wording of the `used` facts, written before the 49th table. The facts now say that such a name counts where the extractor linked it, and that a Knowledge Base without that table does not count them.
- **The review must read printouts whole.** The first P1 review passed printouts through `grep` and `cut`, so it never saw some lines in full. The review skill now forbids any filter.
- **A tool's own output has no status line.** The agent's rule now says so for `stocktake.md` and `status.csv`.
- **The "all" rule.** A request that already says the user has seen the list counts as the yes. An item with several proposals needs `--row` for each.
- **A calculation in a tab without an FSD.** P2 left "Margin %" unmatched, which would have made a real field of the report "unresolved" in the tab's design. `tab-matches` now proposes the columns the formula names (from the 49th table), with confidence 90 and a basis that quotes the formula. `check-matches` counts the columns a report's formulas name as used by the report, so its warning "not among the report columns" no longer fires for them. The check's wording is unchanged, to keep its byte parity with the jar. Contract 10.11 has been updated.
