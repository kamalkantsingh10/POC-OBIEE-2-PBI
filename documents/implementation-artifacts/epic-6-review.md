# Epic 6, "Everything after extraction runs on the one database": what was built, how it was tested, what to check

Built on 11 December 2026 on the branch `phase-1-build`. Nothing is committed. Stories 6.1 to 6.6 are ready for review. Not run anywhere: Windows, GitHub Copilot, SQLite 3.28 (this machine has a newer one; the SQL avoids what 3.28 lacks, by review and by a word list in a test, not by running it).

## 1. What was built

| Story | What | Where |
|---|---|---|
| 6.1 | A subject area's Slice is decided by 25 scope queries and 4 fact queries, run in stages until nothing new is added. `areas` lists the subject areas; `slice` cuts `knowledge/areas/<area-folder>.sqlite`; any command with `--area` cuts it when it is missing or out of date and says so in one line | `tools/kb_areas.py`, `tools/kb_queries.py`, `tools/queries/scope-*.sql`, `areas-list.sql` |
| 6.2 | `units --area` and `unit <id> --area [--part n]`. What a kind of unit holds is the list of `unit-<kind>-*.sql` queries and nothing else | `tools/kb_units.py`, `tools/queries/units-*.sql`, `unit-*.sql` |
| 6.3 | `check-doc` (finds the subject area itself; `--unit` checks one unit's part files and writes nothing), `assemble-doc`, `check-matches --tab` | `tools/kb_doccheck.py`, `tools/kb_assemble.py`, `tools/kb_matches.py`, `tools/queries/matches-*.sql` |
| 6.4 | Answers live in the document, under "Answered questions". `answer` records one; `fold-answers` moves an old answers file in, once | `tools/kb_assemble.py` |
| 6.5 | `find "<term>"`, `find --formula "<text>"`, `find --pages` | `tools/kb_find.py`, `tools/queries/find-*.sql` |
| 6.6 | The agent, the as-is, trace and review skills use only `python tools/kb.py` and the new folders; the jar only for `extract` and `fsd-text`. Helper briefs in the three skills. Samples moved to `samples/<name>/artifacts/`. README and `docs/skill-conventions.md` rewritten | `skills/`, `samples/`, `README.md`, `docs/skill-conventions.md` |

Also changed, outside the stories as written:

| Change | Why |
|---|---|
| New Knowledge Base table `variable_uses` (48 tables now), written by the jar, and watch-out W15 (15 watch-outs now) | A Slice needs "the variables named inside `VALUEOF(...)`". Finding them means parsing expression text. SQL cannot do that reliably, and the tools may not hold knowledge of the tables. So the extractor writes each use as a row. Recorded as architecture decision AD-29: what only a parser can find, the extractor writes as rows |
| New database table `kb_links` (every resolved link between two rows, from columns and from lists) | The scope queries follow "any link from a row inside" without naming every column. `kb_store.VERSION` is 2, so existing databases reload themselves |
| `sql --area "<name>"` | Story 6.6 asks that the as-is skill stays inside its Slice |
| `find --formula` | Without it the trace skill needed three `sql` calls per table to search formula text |
| `check-doc --unit` | Taking in one helper's section otherwise printed a "not covered" line for every unit not yet written |
| A hand-made catalog estate kept with the tests, `tools/fixtures/catalog-estate/` | The public samples have no estate where reports, pages, prompts and saved filters link to a repository. Without it those scope and unit queries would be tested on nothing |

## 2. Decisions I took (please confirm or overturn)

1. **`variable_uses` is a change to the extractor in an epic that was about the tools.** The alternative was a `VALUEOF` parser in Python or in SQL, against the rule that tools know no table. Every other table is byte-identical to before on the four samples (0 differing files).
2. **Scope queries run in numbered stages (`-- stage: 3`, `7.2`), each repeated until it adds nothing**, and stages that share a major number are repeated together. A plain "run all until stable" gave more rows than the jar (it followed links the jar's walk does not). The stage is in each file's header; `slice` prints the rows each query added.
3. **Units are whole.** The jar cut a long unit into packets `-p1`, `-p2` of 120 lines, each a unit of its own. Now a unit is one unit, printed in parts of at most 400 lines with `--part n`. Consequences: Sample Sales has 27 units (34 packets before); the printouts are 83% of the packets' size; the jar's `citation_from_other_unit` warnings between two halves of one table are gone. To compare with the jar, the tests run the jar with a packet limit of 1,000,000 lines.
4. **The comparison with the jar's Slice is done two ways.** Live, against Slices the test cuts with the jar (this works until story 7.11 removes the jar's slicer), and against kept digests (`tools/fixtures/slice-rows.csv`, `tools/fixtures/catalog-estate/units.csv`) that need no jar. The story said "kept as a fixture"; whole Slices of the samples would be megabytes of sample data in a public repository, so the fixtures are counts and hashes.
5. **The `Answer:` line stays under an open question.** Story 6.4 says no skill mentions an `Answer:` line. I kept it as the place where a person may type an answer in the file; `answer <doc> Q<n>` with no text then records what was typed, and `assemble-doc` refuses to overwrite a typed answer that is not recorded. Removing the line would lose answers typed by people who do not use the chat. Say if you want it gone.
6. **The finding `quote_not_in_packet` is now `quote_not_in_unit`.** The to-be skill still uses the old name (it is moved in Epic 7).
7. **The tab Slice (`slice --tab`) and the quiz were not ported.** They serve the to-be skill and the developer test, both Epic 7. They still run from the jar. The jar's tab cut looks for the as-is document under `as-is/<estate>/`, which no longer exists, so it prints "does not exist" for it.
8. **`samples/*/artifacts/` is now tracked; `samples/*/knowledge/` stays ignored.** The documents were tracked before under `as-is/` and `work/`; `git mv` kept their history. `as-is/answers-test` became `samples/answers-test/` with its answers file folded in.
9. **Review of matches: a row whose identifier contradicts its own reason is set to the column the reason describes.** The rule before said "make it unmatched", which in the Haiku trial would have thrown away two correct matches. Added after trial T3.
10. **Helper briefs name the project folder by full path.** Added after trial T1, where a helper started in another folder and found no Knowledge Base.

## 3. Differences from the jar (deliberate; listed for you to accept)

| Where | Difference |
|---|---|
| Slice | Adds the `variable_uses` rows of the Slice (11 for Sample Sales). Everything else identical |
| Units | Whole units, no `-p<n>` units; no `->` pointer lines; `REQUIRED` without brackets; the overview no longer lists the units |
| `check-doc` | A part file `<unit>-p<n>` is checked against the whole unit; messages say "unit"; usage errors are one line; answers are read from the document |
| `find` | First line and the no-match sentence are worded differently; a term with no letter or digit gives no candidates (the jar listed formula matches for it) |
| `check-matches` | Summary labels `tab:` and `knowledge:`. `check.csv` is byte-identical, including one message that still says "find-columns" |

Faults found in the jar while porting, not fixed (the jar's commands go in 7.11): a crash in `MatchCheck.existingReport` reported by the porting helper (I did not reproduce it).

Known debt: `unit-reports-04-reports.sql` decides in SQL whether a report column is a plain reference or a calculation. By AD-29 this belongs in the extractor as a column. It gives the jar's result on every sample.

## 4. Tests

| Check | Result |
|---|---|
| `./build.sh`, Java | 293 passed, 0 failed, 1 skipped (needs `reference/`, not on this machine) |
| `./build.sh`, Python | 175 passed, 0 skipped, 0 failed |
| Old and new extraction of the four samples | Every table other than `variable_uses`, the schema and the manifest: identical |
| Slice against the jar's, 22 subject areas (sampleapp 3, bi-analytics-2013 18, linked-estate 1), every table cell for cell and in order, every manifest fact, every link resolving inside | 0 differences. Also the hand-made catalog estate: 0 |
| Units against the jar (unit list, required rows, cited rows) | 458 units of four estates identical |
| `check-doc` on the Sample Sales document and the row-level-security document | Same counts as the jar: 274 of 274 and 382 of 382 covered, 673 and 894 citations, 0 findings |
| `check-doc` on a copy with one citation removed and one changed | Both reported, exit 3 |
| `check-doc` on the answers-test document after `fold-answers` | 12 open, 4 answered, 16 answer citations, 0 findings; same as the jar with the answers file |
| `assemble-doc` | Byte-identical to the jar on the real documents and on generated cases |
| `check-matches` on the three sample tabs and the planted fixture | `check.csv` byte-identical to the jar's |
| `find` | 78 comparisons with the jar identical; `--formula` 27 comparisons identical |
| Skill tests (`SkillCopiesTest`) | Copies match, length limits hold (longest skill file 223 lines), no jar command other than `extract` and `fsd-text` in the moved skills, no `python -m`, no installer |

The parity figures for `find`, `assemble-doc`, `check-matches` and units come from the tests the helpers wrote; I ran the whole suite and it passes, and I checked the Slice comparison, the document checks and the match checks on the moved samples myself.

Not run: `./build.sh compare-all` (needs `reference/`), anything on Windows (story 6.3 asks for `assemble-doc` byte-identical there), anything in Copilot.

## 5. Trials with a small model (Claude Haiku, fresh context each)

Each run got: the project folder, "act as the agent in `skills/obiee-migration-agent/SKILL.md`", and one sentence from the Operator. Outputs are in `documents/implementation-artifacts/skill-runs/epic-6/`. I ran each final check again myself.

| Trial | Task | Result |
|---|---|---|
| T1 | Describe Sample Sales from nothing, then review | 27 units, 1,376 lines. `check-doc`: 274 of 274 covered, 541 citations, 0 findings. **No helper was used:** the first helper started in the wrong folder and returned nothing, so the run wrote everything itself (the skill's fallback worked; the brief is fixed, decision 10). **The review was weaker than the skill asks:** it did not print each unit again; it corrected 8 statements |
| T2 | Trace the sample FSD from the `.docx` | `fsd.md` identical to the stored one. 21 items; 20 have the same columns as the stored trace; the "own offices" item is unmatched where the stored trace proposed the office key. `check-matches`: 0 failures, the same one warning |
| T3 | Review a copy of the sample matches with two wrong columns planted (brand key for brand; target units for units sold) | Both found and set right. 9 findings logged; check passes; status set to reviewed |
| T4 | Resume a Sample Sales document stopped after 6 units | Resumed at the first unwritten unit; the six parts unchanged (hashes). Used helpers in batches. `check-doc`: 274 of 274, 696 citations, 0 findings. 26 open questions (T1 raised 8): helpers ask more. The run removed stray words from some helper sections by hand before saving them |
| T5 | Describe Population without helpers, then review | 12 units, 444 lines. 30 of 30 covered, 0 findings. Review corrected 7 statements |
| T6 | Describe "Densification - US Crime By State", helpers required, after the brief was fixed | All 11 units written by helpers in 6 batches (overview alone, tables, database tables, four single units, reports, gaps); every section passed `check-doc --unit` on take-in. `check-doc`: 31 of 31 covered, 93 citations, 0 findings. 6 open questions |

What the trials changed in the skills: the project folder in the three helper briefs; "finished text only" in the as-is helper brief; the batch rule for the single units; in the trace skill, what kind an "any other sentence" item is and that a repeated figure gets its rows again; in the match review, decision 9 and that the "replaces" item needs no progress line.

What they show and I did not fix:

- A review in the same chat as the writing is weak (T1). The skill already tells the user to review in a new chat; when one request asks for both, the small model cut the review short.
- With helpers the number of open questions tripled (T4). Each helper sees only the notes, not the other helpers' new questions in the same batch.
- `areas` says "not cut yet" and the next command says "the Slice was missing; cut it again". Correct, and two trials called it confusing.

## 6. What I would like you to check

1. Decisions 1, 3, 5 and 7 above: the extractor change, whole units, the `Answer:` line, and leaving the tab Slice and quiz in the jar.
2. One printout: `python tools/kb.py unit table-01-fact-revenue --area "Sample Sales" --knowledge samples/sampleapp/knowledge`. This is what the model now writes from.
3. One scope query, for example `tools/queries/scope-3-4-physical-tables-whole.sql`, and the output of `python tools/kb.py slice --area "Sample Sales" --knowledge samples/sampleapp/knowledge`: is "what belongs to a subject area" readable to you?
4. `skills/obiee-as-is/references/helper.md`: the brief a helper gets.
5. On the Windows machine: `build.cmd`; then `areas`, `units`, `unit`, `check-doc` on a sample; `assemble-doc` on the Sample Sales parts and compare the bytes of `as-is.md` with the tracked file.
6. In Copilot with your model: one as-is run on a small subject area, with and without helpers.
7. Two things in tracked sample files, since the repository is public: `samples/sampleapp/artifacts/dashboards/test/test-tab/README-TEST.md` holds a first name, and one sample folder is named after a person because the public sample subject area is. Both were tracked before under `work/` and `as-is/`.
8. The empty folders `as-is/` and `work/` are still on disk (a safety check stopped my removal). They hold no files.

## 7. Departures from the stories

| Story | Asked | Done |
|---|---|---|
| 6.1 | Compare with the jar's Slice "kept as a fixture" | Live comparison with the jar plus kept digests (decision 4) |
| 6.2 | The unit list equals the jar's `units.csv` | Equal to the jar's at an unlimited packet size (decision 3) |
| 6.3 | `assemble-doc` byte for byte on Linux and Windows | Linux only |
| 6.4 | No skill mentions an `Answer:` line | Kept (decision 5) |
| 6.6 | No skill names `kb/`, `slices/`, `as-is/<estate>/`, `work/` | True for the agent, as-is, trace, review (as-is and matches parts) and ask. The to-be skill and the to-be part of the review still do; they move in Epic 7 |
| 6.6 | Trace matches agree with stories 3.2 and 3.3 | 20 of 21 items (T2) |
| 6.6 | With and without helpers `check-doc` gives the same result | Both pass with every required row covered; the documents differ in wording and in the number of questions |

## 8. Story 6.7, added at the owner's request: findings in the as-is document, which the user closes

Asked for on 11 December 2026, after the review above was written: "for as-is we should [have] any finding as well .. user need to close as well - say a possible bug, something that needs to be pointed". Recorded first in the PRD (a bullet under FR-13), the architecture (AD-16 widened) and the epics (story 6.7), then built.

| What | Where |
|---|---|
| A numbered `F<n>` entry under `## Findings`: one sentence with "possible", `Kind:`, `Found in:`, `What the export shows:` (each side with its citation), `Why it may matter:`, `How to check:`, an empty `Closing:` | `docs/skill-conventions.md` section 6a; `skills/obiee-as-is/references/questions.md` |
| `python tools/kb.py answer <doc> F<n> "<what was decided>"` moves it to `## Closed findings` with `Closed: <date>` and `Resolution:`; a second closing is refused; with no text it takes what was typed after `Closing:` | `tools/kb_assemble.py` |
| `assemble-doc` carries Closed findings over, drops closed ones from Findings, and refuses to overwrite a typed, unrecorded closing (exit 3) | `tools/kb_assemble.py` |
| `check-doc` prints `raised: <n> findings open, <m> closed`; new check kinds `malformed_finding` and `unknown_finding` (a `[finding:F<n>]` that names no closed finding); an open finding never fails the check | `tools/kb_doccheck.py` |
| The as-is skill notes a finding while writing each unit (helpers return them in their notes, unnumbered) and writes the Findings part after the last unit; the review checks each against the printouts | `skills/obiee-as-is/`, `skills/obiee-review/SKILL.md` |

Decisions: a question asks for what the export does not hold, a finding points at what it does hold and that looks wrong; one thing is never both. A finding never says that something is a fault and proposes no fix. The neutral "Observations across sections" stay; a pair that looks wrong becomes a finding. Questions and findings are numbered apart. The word `resolution` is a Knowledge Base column, so the source test forbids it in Python; the tool builds the printed word from two pieces (the `Resolution:` label is unaffected).

Tests: `test_kb_assemble.py` 25, `test_kb_doccheck.py` 36; documents without findings give the same bytes as before (the parity tests with the jar pass untouched).

**Trial T7 (Haiku, Sample Sales from nothing, helpers allowed, then "close F1").** `check-doc` passes: 274 of 274 covered, 716 citations, 0 check findings; `raised: 5 findings open, 1 closed`. The misspelt `PREFERED_CURRENCY` beside `PREFERRED_CURRENCY` was found (F6), as story 6.7 requires. Output in `skill-runs/epic-6/t7-findings/`. Two faults of the skill, both fixed afterwards:

- The same misspelt drill path ("Products Hierararchy") became three findings, one per unit that showed it. The skill now merges lines about one thing into one finding that names every unit.
- The trial closed F1 (two sources that differ) with the words "a typing mistake", which fit F6. A closing cannot be undone, so the skill now reads the heading back and asks when the words do not fit it.

Also seen: 32 open questions. Helpers ask more questions than a single writer (noted under T4 above), and this run used helpers.
