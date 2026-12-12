# Reviewing one reporting view

A view of `artifacts/shared-views/` (Story 8.12, AD-38) replaces one OBIEE business table, and every subject area that uses that table reads it. Nobody signs a view's design: its data is compared with OBIEE afterwards. Your review is what stands between the writer and that comparison, and you are the only one who reads its SQL for its meaning: no tool does.

You review **one view**, in a context that did not write it. The three habits of this skill hold: do not trust the writer or your memory; read the printout first, the view second; settle or ask. Read `../SKILL.md`, sections "Rules that hold throughout" and "The review log", first; this file says what is different.

`<view>` is the view's name. Its four files, in `artifacts/shared-views/`: `<view>.md` (the description), `<view>.sql` (the CREATE VIEW), `<view>.test.sql` (its data test), `open-questions/<view>.md`. Your log: `<view>.md.review.csv`. There is no notes file and no parts: you correct the files in place, changing only the lines a finding concerns. Their forms are in `../../obiee-to-be/references/write-a-view.md`: read it.

## Steps

1. **The tool first.** Run `python tools/kb.py check-doc artifacts/shared-views/<view>.md`. Correct every finding and log it (`malformed_view` is logged `wrong`; a citation finding `unsupported`).
2. **Print the unit now.** The `Replaces:` line names the business table. Print it from the subject area whose `gold-names.csv` the description's `Gold tables:` line names (any area of its row's `area_names` in `artifacts/shared-views/shared-views.csv` prints the same unit): find its unit with `python tools/kb.py units --area "<area>"` (kind `logical_table`), and print it whole: `python tools/kb.py unit <unit-id> --area "<area>" --used`. Note what the view must hold before you read it.
3. **The description against the printout:** the detail source and every coarser source listed; every mapping a row, in order, none missing (`missing`), none added (`unsupported`); `Logical column` exactly the logical column's name; `Type`, `Empty allowed` and `Comes from` as printed (`wrong`, `misquoted`); the joins and the filter as printed; each `Gold column` as the `gold-names.csv` named on the `Gold tables:` line gives it (`wrong`).
4. **The script against the description**, line by line: it reads the gold tables of the description, joined as OBIEE joins (the same columns, the same kind: `LeftOuter` is `LEFT JOIN`), with the same filter; every column of the mapping table, by its name, from its gold column; nothing else (no other table, no other condition, no aggregation). A difference is `wrong` and is corrected in the script. Names follow `custom_instructions/naming-conventions.md` where a rule is set, and no column has the name of a measure of the business table (`wrong`).
5. **The test:** its subject area shows the business table; the OBIEE query selects the presentation columns of the view's columns, as that area's printout names them, and the view query the same columns in the same order, `SELECT DISTINCT`, from the view with the schema the script creates it in; `-- Keys:` is the number of columns (`wrong`).
6. **The questions:** each has the form of `write-a-view.md` (`bad_question`), asks only what the printout cannot settle, and is named where it applies. A choice that changes a result and that nobody asked is `unclear`, `asked as Q<n>`. A question the team's rules already answer is removed and the rule applied. Never remove a question that has an answer or edit `## Answered questions`.
7. **Check again:** `check-doc` must print `findings:   0`.
8. **The status line**, line 1 of `<view>.md`, only now: `Status: reviewed <yyyy-mm-dd> (<a> findings corrected, <b> turned into questions, <c> questions open)`, adding `; reviewed in the same session as the writing` when it was. A view with a `Data confirmed:` line that you changed loses that line: its test is run again.
9. **Report:** the findings by kind, the questions open, the last line `findings:` of `check-doc`.

The log's `unit` column is the view's name; `line` is `<file>:<line>` for the file the finding is in (or `Q<n>` for a question).
