# Epic 5, "Ask the estate a question": what was built, how it was tested, what to check

Built on 11 December 2026 on the branch `phase-1-build`. Nothing is committed. Stories 5.1 to 5.5 are ready for review; story 5.6 is half done, because two of its checks need the Windows machine and GitHub Copilot.

## 1. What was built

| Story | What | Where |
|---|---|---|
| 5.1 | `schema.csv` has a column `holds_list` (18 columns marked). New table `schema_watch_outs.csv` with 14 watch-outs (W01 to W14) | `src/main/java/obi2pbi/core/KbSchema.java` (`WATCH_OUTS`), `KbColumn.java`; tests in `SchemaTest.java` |
| 5.2 | `python tools/kb.py load` and `sql`. One SQLite database, loaded again by itself when the CSV files change | `tools/kb.py`, `tools/kb_store.py`, `tools/kb_sql.py`; tests in `tools/test_kb.py` |
| 5.3 | `python tools/kb.py check-citations`. The jar's `lookup` is gone | `tools/kb_citations.py`; the Java prototype is in `archive/2026-12-11-prototype/` |
| 5.4 | The ask skill, rewritten: schema first, a plan of declared links, counts before rows | `skills/obiee-ask/SKILL.md` and `references/sql.md`, `references/report.md` |
| 5.5 | Confirm twice: second derivation, watch-out pass, citation check, status line | `skills/obiee-ask/references/confirm.md` |
| 5.6 | Five questions tried with a small model; README and conventions rewritten | `documents/implementation-artifacts/epic-5-trials/`, `README.md`, `docs/skill-conventions.md` section 12 |

Also done: the agent's menu has item 10 (ask) on the new tool and a new item 11 (load the database); `build.sh` and `build.cmd` run the Python tests and fail when Python is missing; `.gitattributes` gives `build.cmd` Windows line ends (it had Unix line ends, which can make a batch file lose its labels).

## 2. Tests

| Test | Result |
|---|---|
| `./build.sh`: Java tests | 290 passed, 0 failed, 1 skipped (the skip needs `reference/`, which is not on this machine; it was skipped before too) |
| `./build.sh`: Python tests | 28 passed |
| The sample question "presentation columns that depend on SAMP_REVENUE_F" as SQL over the list tables | 14, the known answer. Without the list tables: 13 (a test keeps both numbers) |
| Statements `sql` must refuse (INSERT, DROP, DELETE, UPDATE, ATTACH, PRAGMA, CREATE, VACUUM, EXPLAIN, two statements, `WITH ... INSERT`, `load_extension`, a write hidden behind a comment) | All refused with exit code 2; the database file is byte-for-byte unchanged |
| A load that fails half way | The old database is still there and whole; no command then answers from it |
| A runaway query | Stopped after 60 seconds, exit code 2 (measured: 60.05 s) |
| Loading the three samples | sampleapp 47 tables; sampleapp-v607 about 53,000 rows; all well under a second |

Not run, because it cannot be run here: `./build.sh compare-all` (needs `reference/`), `build.cmd` on Windows, anything in GitHub Copilot.

## 3. The trial with a small model (Claude Haiku, fresh context each time)

Each run was given only: "act as the agent in `skills/obiee-migration-agent/SKILL.md`", the knowledge folder, and the question. I worked out each answer by hand in SQL beforehand.

| Question | Sample | True answer | The run's answer | Tool calls | Status it reached |
|---|---|---|---|---|---|
| Where is the database table SAMP_REVENUE_F used? | sampleapp | 12 columns, 17 mappings, 18 logical columns, 14 presentation columns | The same four numbers | 58 | confirmed; W04 named as not handled |
| What is affected if DIM_GEN_PERIODS changes? | bi-analytics-2013 | 8 presentation columns, all through the alias `Periods` (0 without the alias) | 8, through the alias | 80 | confirmed |
| What is Profitability calculated from, down to the database? | bi-analytics-2013 | 100 x Income / Total Cost; Income = Amount Sold - Total Cost; columns AMOUNT_SOLD and TOTAL_COST | The same, and it also found that the table is defined by an SQL statement (checked: true) | 36 | confirmed |
| What does 'git test dashboard' use? | sampleapp-v607 (catalog only) | Two dashboards of that name, one page each, the same two reports; tables not known (no repository) | The same, with "not known" and the counts that show it | 42 | confirmed |
| How many columns does Sample Sales show, how many calculated? | sampleapp | 49 and 2 | 49 and 2 | 30 | confirmed |

All five were right. All five reports pass `check-citations` (26 to 65 citations each, 0 not found).

**The planted error (story 5.5).** I wrote a draft report that left the alias out and so said "no presentation column depends on DIM_GEN_PERIODS" (0). A fresh run was asked only to carry out "confirm twice" on it. It found the alias, corrected the answer to 8, and wrote what the difference was. Result: `epic-5-trials/planted-error-after-confirmation.md`.

**What the runs got wrong or found hard, and what I changed.**

| Seen | Change |
|---|---|
| An example in the skill counted empty list entries after a join that had already dropped them (always 0). One run copied it, noticed, and corrected itself | Example fixed in `references/sql.md` |
| A citation pasted into a `WHERE` with its brackets gives 0 rows and no error; it nearly hid the alias in one run | `sql` now says so when a query with a citation in it gives 0 rows; the skill says it in bold |
| `check-citations` in the skill did not show `--knowledge`; one run's first try failed | Said in the skill |
| The report folder did not exist and the skill did not say to create it | Said in the skill |
| No wording for a watch-out that cannot be handled, or for "the Knowledge Base cannot say" | Both added to `references/confirm.md` |
| Two runs put several queries in one fenced block, against the rule | Rule relaxed: fenced blocks, one command to a line |
| A table defined by SQL names the tables it reads only as text | New watch-out W14 |
| One run left a shell waiting for input (its own `cat`), which it took for a slow query | Not a fault of the tool (the 60-second stop works); I stopped that process |

**What the trial does not show.**

- **No run started a helper.** Each judged its question too small, which was reasonable. So the helper brief is untested.
- Haiku is not the model you will use. Its context is also larger than a short-context model's: the runs used 119,000 to 237,000 tokens in all, over 27 to 61 steps. A model with a small window may not finish the longer ones without helpers. This is the main thing to watch in Copilot.
- The runs did not always read a table's schema before first using it (three said so themselves). They recovered through the tool's error messages.
- A report is still one model's reading. `confirmed` means the three checks passed, not that a person compared each statement with its row. I checked the numbers of all five and one extra claim by hand; I did not read every sentence of every report.

## 4. The record of calls

`documents/implementation-artifacts/epic-5-trials/` holds, for each of the five questions, the report the run wrote and `<question>-calls.txt`: every command it ran, in order, with the first lines of what each printed, and the files it read.

For your own runs: set `KB_CALL_LOG=<file>` in the environment and every `tools/kb.py` call appends one line (exit code and arguments) to that file.

## 5. What I would like you to check

1. **The watch-outs** (`knowledge/schema.md` after a load, or `KbSchema.WATCH_OUTS`). They are my reading of the Knowledge Base. Are any wrong, and which traps do you know that are missing?
2. **One report, read against its rows.** `epic-5-trials/what-is-affected-if-dim-gen-periods-changes.md` is the best one to read: it has the alias, joins and a side branch.
3. **On the Windows machine** (story 5.6, PRD open question 5):
   - `python -c "import sqlite3; print(sqlite3.sqlite_version)"`
   - `build.cmd`
   - `java -jar build\obi2pbi.jar extract estates\<estate> --out knowledge\full\csv`, then `python tools\kb.py load`
   - `python tools\kb.py sql "SELECT [table], rows FROM kb_tables WHERE kind = 'table' AND rows > 0" --limit 50`
   - Epic 6 should not start before these are known to work.
4. **In GitHub Copilot** (PRD open question 6): start the agent, ask one question, and note whether helpers could be started, whether the report was finished, and at which step it stopped if not.
5. **On the real export:** `python tools\kb.py sql "SELECT resolution, count(*) FROM report_lineage GROUP BY resolution"`. If nothing is `exact` or `case_normalised`, no question about which report uses which column can be answered (watch-out W04).

## 6. Where I departed from the plan

- **Lists whose entries belong to different tables.** The story said every list column names its table. Eleven of the eighteen (the reference lists of formulas) can hold rows of several tables, so they have no single table. The list table therefore has a fourth column, `value_table`. Story 5.1 and AD-8, AD-20 are updated.
- **Two helper tables in the database**, `kb_tables` (row counts) and `kb_ids` (every row identifier and its table). The plan did not name them; the skill's first query and the citation check need them.
- **`KB_CALL_LOG`**, the call record above. Not in the plan; added because you asked for a record of calls.
- **A 60-second stop on a query.** Not in the plan.
- **The comparison with the reference Knowledge Base** now treats `schema_watch_outs` as part of deliberate difference 16. I could not run it here.
- **Interim state:** menu items 1 to 9 still read `kb/<estate>`; items 10 and 11 read `knowledge/`. An export is therefore extracted once into each until Epic 6 moves the rest.
