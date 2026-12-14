# Write the views of a subject area

Stage 3 of the migration, after Data Engineering has filled in the gold names and before any subject area is designed (Story 8.12, AD-38): one reporting view per OBIEE business table, each written by a helper of its own, two or three at once, then each reviewed by another. A subject area's design afterwards only points to its views.

You are the coordinator. You write no view yourself unless a helper fails; you start helpers, check what they report against the files on disk, and record progress.

## Before you start

1. The Knowledge Base exists (menu step 1). Run `python tools/kb.py shared-views`: it writes `artifacts/shared-views/shared-views.csv`, one row per business table: `view` (the suggested name), `subject` (the business table's marker), `areas`, `area_names`, `view_file` (empty while not written), `view_status`. Each view has a folder of its own, `artifacts/shared-views/<view>/`: its four files, its review log and its check file. Views written in the older flat layout (files at the top of `artifacts/shared-views/`, questions in `open-questions/`) are moved into their folders by this command, which prints one line per view moved and changes no content.
2. Ask the user which subject areas are in scope, if they have not said: the views to write are the rows whose `area_names` holds one of them (default: every row). Say how many that is.
3. **Gold names.** A view is written only when Data Engineering has filled in the gold names of every table and column it reads. Run `python tools/kb.py gold-names --area "<area>"` for each subject area in scope, unless the user says Data Engineering's files must not be touched (it only adds rows and copies a name given in another subject area's file; what is filled in is kept). Say how many gold names are still missing; views that need them will be blocked.
4. Check that `custom_instructions/create-logical-layer.md` exists. If its rules all say `Not set yet`, tell the user once that the defaults apply and go on.
5. Read `artifacts/shared-views/views.progress.csv` if it exists: columns `view,status,note`. A view is done for writing when its last line is `written`, for review when `reviewed`; `blocked` is tried again. Never write a view again that has its description.

## Writing: one helper per view

Take the views in the order of `shared-views.csv` (most shared first). Keep **at most three helpers running at once**; when one ends, start the next. Each helper gets, as its whole task:

```
Read skills/obiee-to-be/references/write-a-view.md in the project folder <project-folder> and follow it for one view.
View: <view>. Business table: <subject>. Subject area to print it from, and whose gold-names.csv to read: <an area of its area_names that is in scope>.
Write only the four files it names, and report as it says.
```

When a helper reports:

- **`blocked`:** append `<view>,blocked,<the missing gold names>` to `views.progress.csv`. No file of the view may exist; delete its folder `artifacts/shared-views/<view>/` if there is one.
- **`written`:** check on disk, never on its word: `<view>.md`, `<view>.sql`, `<view>.test.sql` and `open-questions.md` exist in `artifacts/shared-views/<view>/`, line 1 of `<view>.md` is `Status: draft, not reviewed`, and `python tools/kb.py check-doc artifacts/shared-views/<view>/<view>.md` prints `findings:   0`. Then append `<view>,written,<columns> columns; <n> questions`.
- **A failure** (the check does not pass, or no report within 15 minutes): delete the view's folder and run a helper once more; if it fails again, write it yourself by `write-a-view.md`, or record `<view>,failed,<reason>` and go on. A late result of a helper given up is ignored.

## Review: one helper per view, in a fresh context

When every view in scope is written or blocked, review the written ones the same way, at most three at once, each by a helper that did not write it:

```
Read skills/obiee-review/SKILL.md, then skills/obiee-review/references/view.md, in the project folder <project-folder>, and review one view: artifacts/shared-views/<view>/<view>.md.
```

Check on disk: line 1 of `<view>.md` starts `Status: reviewed`, `<view>.md.review.csv` exists, `check-doc` prints `findings:   0`. Then append `<view>,reviewed,<findings> findings; <questions> questions open`.

## Afterwards

1. Run `python tools/kb.py shared-views` again: it shows every view written and reviewed.
2. Tell the user:
   - how many views were written, reviewed, blocked (and the gold names Data Engineering must fill in for them, table by table) and failed;
   - the open questions, counted, each view's in `artifacts/shared-views/<view>/open-questions.md`, answered there under `Answer:`; questions that recur across views are best answered once as a rule of `custom_instructions/create-logical-layer.md`, so the next views do not ask them;
   - **the next step, the data test of each reviewed view:** deploy `<view>.sql` on the reporting views; run the two queries of `<view>.test.sql`, the OBIEE one in OBIEE and the view one on the views, after the same load of gold; export both as CSV and compare them with `python tools/kb.py compare <obiee.csv> <view.csv> --keys <n>` (`n` from the `-- Keys:` line). When they are exactly equal, add `Data confirmed: <date> (equal, load of <date>)` under the status line of `<view>.md`. Nobody signs a view's design: its data is the gate, and a subject area's model is built only on confirmed views.

## Taking in answers, and blocked views

- **An answer** is typed under the question's `Answer:` in `<view>/open-questions.md`. For each: correct the view's files if the answer changes them, move the question to `## Answered questions` with `Answered: <date>`, and set line 1 of `<view>.md` to `Status: changed since review <date> (answer to Q<n>)`; then review that view again (one helper). A view whose data was confirmed and that changes loses its `Data confirmed:` line: its test is run again.
- **A blocked view** is tried again, like any view not written, when the gold names are filled in: run `gold-names --area` again first.
