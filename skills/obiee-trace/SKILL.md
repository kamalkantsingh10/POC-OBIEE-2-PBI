---
name: obiee-trace
description: "Trace a functional specification (FSD) for a new report tab back to OBIEE: list every item of the FSD that needs data and propose, for each, the OBIEE column behind it with a confidence score and the reason, or say that none fits. Use when the user asks to trace an FSD, match an FSD to OBIEE columns, propose matches, or take in answers to trace questions."
---

# Trace: from an FSD to proposed OBIEE columns

## What this produces, and why it works the way it does

An FSD describes a new report tab in business words: filters, figures, charts, tables. Before anyone can build it, somebody has to say which OBIEE column stands behind each of those words. That is slow expert work. You do the first pass: you list the FSD's items and, for each, propose the column you think it means, say how sure you are and why, or say plainly that you found none.

You propose. **Only the Operator confirms.** A person reads your proposals, checks them, and writes the verdicts in a file of their own. Everything downstream uses confirmed matches only. So your job is not to be right at any price; it is to be honest about what the evidence is:

- **A matching name is not proof of the same meaning.** "Revenue" in the FSD and a column called "Revenue" may be different things (actual or target, gross or net). The name gets a candidate onto the list; the score comes from the evidence.
- **Nothing is forced.** An item with no fitting column is written `unmatched`. A wrong match that looks confident costs far more than an honest gap.
- **The reason is written down.** Every row has a basis a reviewer can check against the same lookup you ran.
- **Small steps.** You may be running with a short memory. You take a few items, look them up, write their rows, record them, and move on. The run can stop anywhere and be picked up from the files.

## Rules that hold throughout

- You learn about OBIEE only through the lookup of step 4b (`find`, with `--formula` for the text of formulas), and, where it exists, one section of the as-is document at a time (step 4c). Never open a file under `knowledge/` to read it yourself, and never write there.
- Run every command from the project folder, exactly as written here. If the name `python` is not found, use `py`, or whatever name Python 3 has on the system. Install nothing.
- You refer to the FSD only by anchor. Never edit `fsd.md`.
- You write `proposed` or `unmatched`, never `confirmed` or `rejected`, and you never create or change `decisions.csv`. It is the Operator's.
- An answer is recorded in `trace-questions.md` itself, by the command `python tools/kb.py answer` (`references/answers.md`). Never change or remove a recorded answer, and never edit `## Answered questions` by hand.
- The exact columns and values of the files you write are in `docs/skill-conventions.md`, section 10, and repeated below. A program (`check-matches`) checks them; you do not finish until it reports no failure.
- CSV files: UTF-8, a header row, every value in double quotes, a double quote inside a value doubled. Rows in FSD order.

## Inputs

One project holds one estate. Its Knowledge Base is the folder `knowledge`; what the skills write is under `artifacts`. A tab is named `<dashboard>/<tab>` (for example `sales-overview/monthly`), and **the tab's folder** is `artifacts/dashboards/<dashboard>/<tab>/`. If the user names other folders, add `--knowledge <folder>` to every `python tools/kb.py` call, and `--artifacts <folder>` to `check-matches`.

| Input | Needed |
|---|---|
| Python 3.8 or later, and `tools/kb.py` | Yes. Only what comes with Python is used |
| `fsd.md` and `fsd.manifest.csv` in the tab's folder | Yes. If missing and `fsd.docx` is there, run `java -jar build/obi2pbi.jar fsd-text artifacts/dashboards/<dashboard>/<tab>/fsd.docx` (if the jar is missing: `./build.sh` or `build.cmd`; stop). If neither is there, say that the FSD must be put in the tab's folder as `fsd.docx`, and stop |
| `knowledge/full/csv/manifest.csv` | Yes. If a tool says there is no Knowledge Base, the export has not been read: it belongs in `knowledge/input/` (`rpd/` and `catalog/`); give `java -jar build/obi2pbi.jar extract knowledge/input --estate <estate name> --out knowledge/full/csv`, and stop |
| `references/scoring.md` (beside this file) | Yes. What each confidence band means and how to word a basis |
| `trace-questions.md`, `progress.csv` in the tab's folder | If they exist: earlier questions, with the answers recorded under `## Answered questions`, and where an earlier run stopped |
| `artifacts/subject-areas/<area>/as-is.md` with its `as-is.parts/` folder | If they exist: the description of the subject area, used in step 4c. `<area>` is the subject area's `folder name`, as `python tools/kb.py areas` prints it (`sample-sales`) |

The tools make their database from the Knowledge Base themselves when it is missing or out of date, and then print a line that begins `note: the database`; carry on.

## The files you write, all in the tab's folder

| File | Holds |
|---|---|
| `fsd_items.csv` | `item_id`, `kind`, `fsd_anchor`, `fsd_text`, `existing_id`: one row per item that needs data, plus a `replaces` row |
| `matches.csv` | `item_id`, `fsd_anchor`, `fsd_text`, `row_id`, `confidence`, `basis`, `status`: one row per column an item needs |
| `trace-questions.md` | Your open questions; and the answered ones, each moved under `## Answered questions` with its date and answer by the command `answer` |
| `progress.csv` | `unit,status,last_question,note`: lines are added at the end, never changed |
| `trace-status.md` | Line 1 is the status: `Status: draft, not reviewed` until the review has passed |

`check-matches` writes `check.csv` there; the Operator writes `decisions.csv`.

## Steps

### Step 1. Read the FSD's shape and decide: new run, resume, or FSD changed

1. Read `fsd.manifest.csv`. Note `source_sha256`, `lines` and `sections`.
2. If `sections` is 0, the FSD is short: read `fsd.md` whole, once. Otherwise read `fsd.sections/index.md` only; you will read one section file at a time and never `fsd.md` whole.
3. Read `progress.csv` if it exists. Find its last line whose `unit` is `_run`; only the lines after it count. Its `note` is the `source_sha256` and the subject area the run started with, separated by ` | `.
   - No progress file: a new run. Go on to step 2.
   - The same `source_sha256`: an interrupted run. Say where you resume, and continue at the first section with no `listed` line (step 3) or the first item with no `matched` line (step 4).
   - Another `source_sha256`: the FSD has changed. Read `references/answers.md`, "When the FSD changed", and follow it.

### Step 2. Start a new run

1. From what you read in step 1, note three things about the tab: its name; the page or report it says it replaces, if any, with the anchor of that sentence; the subject area it names, if any.
2. **The subject area.** If the FSD names one, use it. If the user named one, use it. Otherwise find it: run `find` (step 4b) without `--area` for the two or three most distinctive figures of the FSD and see in which subject area the best candidates lie. If one subject area clearly holds them, use it and say so in your report; if two compete, ask the user, or, when nobody is there, take the one with more whole-name candidates and raise an open question. `python tools/kb.py areas` lists the subject areas; write the name exactly as it prints it.
3. Create the files:
   - `progress.csv`: the header `unit,status,last_question,note` and the line `_run,start,0,<source_sha256> | <subject area>`. If `trace-questions.md` exists, use the largest question number in it in place of 0, and do not write the file anew.
   - `fsd_items.csv` and `matches.csv`: the header row only.
   - `trace-questions.md`: `# Questions about the trace of <tab>`, an empty line, `## Open questions`, an empty line, `## Answered questions`.
   - `trace-status.md`: `Status: draft, not reviewed`, an empty line, and three lines: `Tab: <dashboard>/<tab>`, `Knowledge Base: <the knowledge folder>`, `Subject area: <name>`.
4. **The page the tab replaces.** If the FSD names one, append a row to `fsd_items.csv`: `item_id` `R1`, kind `replaces`, the anchor and words of that sentence, and `existing_id`. Look the page up by the name the FSD gives it:

   ```
   python tools/kb.py find "sales overview" --pages
   ```

   It prints each dashboard page, dashboard and report the words may mean, with its Row identifier as a marker in square brackets, and for a page its dashboard and the reports placed on it. You can fill `existing_id` only with a Row identifier you were given or that this lookup printed (the marker without its opening `[kb:` and its closing `]`). If it says the Knowledge Base has no dashboard and no report, or no candidate is plainly the page the FSD names, leave `existing_id` empty and raise an open question that asks for the Row identifier of that page. A `replaces` row gets no match.

### Step 3. List the items, one FSD section at a time

For each section of the FSD in order (a `fsd.sections/` file, or, for a short FSD, each `## ` heading of `fsd.md` in turn), find every item that needs data and append one row per item to `fsd_items.csv`. Then append to `progress.csv`: `section <first anchor>-<last anchor>,listed,<last question number>,<number of items>`.

**What is an item.** Anything the tab cannot show without a field from the data:

- each filter, slicer or prompt (kind `filter`);
- each figure, card or key number: `measure` when it is one number that is added up or counted, `calculation` when the FSD defines it from other figures ("as a percentage of", "divided by", "after discounts");
- for each chart: what is on each axis, each line or bar series, and what it is split or ranked by, each as its own item (`attribute` for what is shown or grouped by, `measure` or `calculation` for the numbers);
- for each table: each row heading and each column, each as its own item;
- each requirement about who may see what ("each manager sees only their own offices"): kind `filter`, because it restricts rows by a field;
- any other sentence that needs a field ("amounts are shown in the user's preferred currency").

A sentence that needs no field (purpose, audience without a restriction, layout, colours, who maintains something) is not an item.

**How to write the row.**

- `item_id`: the FSD's own number when the item has one (`F1`, `K3`). Otherwise the number of the thing it belongs to and a word: `V2-office`, `V1-month`, `S1-own-offices`, `N1-currency`. Unique; letters, digits, `-` and `_` only.
- `fsd_anchor`: the anchor where the item is named, without brackets (`t2.r2.c2`). If its definition is in another cell or paragraph, add that anchor after a space (`t2.r2.c2 t2.r2.c3`). Several items may share an anchor (the items of one sentence).
- `fsd_text`: the item's words copied from `fsd.md`: for a table row, the name and the definition joined with ": "; for an item inside a sentence, the words that name it.
- The same figure used twice (a card and a chart line) is two items. The second one gets its own rows in `matches.csv`, the same columns again; its basis may say "the same as K1".
- Any other sentence that needs a field (a note, a rule about who sees what) is an item of kind `attribute`.

### Step 4. Match the items, a few at a time

Read `fsd_items.csv` (it is your list of work). Take the items with no `matched` line in `progress.csv`, in order, three at a time, skipping `replaces` rows. For each item do a to e; after each item append its rows and its progress line before starting the next.

**a. Read the item's words again** at its anchors (from the section file, or from `fsd.md` if short). The definition matters more than the name.

**b. Look it up.** Run `find` with the subject area. Start with the item's own words; then try what a repository might call it: fewer words, the plain noun, an abbreviation, a near word ("region": area, territory). For a calculation, look up each thing it is built from. For a figure the FSD defines by a rule ("year ago", "to date"), also look inside the formulas (below) for a function or word the formula would hold. Two to four lookups are usual; note each term, because the basis records them.

```
python tools/kb.py find "net revenue" --area "Sample Sales"
```

Read only what it prints. The line `candidates:` gives how many there are and how many are shown (10 unless you add `--limit <n>`). For each candidate it gives the Row identifier as a marker in square brackets, the group (whole name, all words, some words) with the words found and not found, the subject area, table and column, the logical column, whether it is a measure and how it is summarised, a formula if it is calculated, the database columns behind it, and report columns that use it. If nothing in the subject area fits, one lookup without `--area` shows whether the term exists elsewhere in the estate; a column of another subject area is never proposed without saying so in the basis and scoring it as a name only.

**Looking inside formulas.** A plain `find` compares whole words. For a piece of text inside a formula (`AGO(`, `COUNT`), add `--formula`, alone or with a term:

```
python tools/kb.py find --formula "AGO(" --area "Sample Sales"
```

It lists only the columns one of whose formulas (its own, an aggregation rule, a mapping) holds the text; letter case is ignored. Each candidate has a line `matched in the <which formula>:` with the text. No candidate is not proof that no column is computed that way: try a shorter text.

**c. Judge the meaning.** Ask of the best candidates: is it the same kind of thing (a number where the FSD wants a number, summed where the FSD adds up, counted where it says "number of")? Does the table it sits in fit (actuals or targets)? Does a report of the replaced page use it for this figure? If the as-is document of the subject area exists, you may read the one section about the candidate's table: run `python tools/kb.py units --area "<subject area>"` and find the table's unit (its title names the table; the line starts with its position, then its identifier). The part file is `artifacts/subject-areas/<area>/as-is.parts/<nnn>-<identifier>.md`, `<nnn>` being the position as three digits. Read that one part, never the whole document. Say in the basis that you used it, and whether the document's first line says reviewed or draft.

**d. Decide and score**, by `references/scoring.md`:

- one fitting column: one `proposed` row;
- a calculation: one `proposed` row for each column it is built from, all with the item's id, and a basis that says how the item is computed from them ("net revenue = Revenue minus Discnt Value; this row is the Revenue part"). If a single OBIEE column already computes it (a calculated measure, a report formula), propose that one instead and quote its formula;
- two candidates you cannot choose between: the better one `proposed` in the 30-59 band, the runner-up named in the basis, and an open question;
- nothing fitting: one `unmatched` row, empty `row_id`, confidence 0 to 29, and a basis that lists what you searched and why the nearest candidates do not fit.

**e. Write.** Append the rows to `matches.csv`. `row_id` is the candidate's marker without its opening `[kb:` and its closing `]`, copied character for character. `fsd_anchor` is the item's main anchor; `fsd_text` as in `fsd_items.csv`. If the item raised a question, append it to `trace-questions.md` under `## Open questions` (form below). Then append to `progress.csv`: `<item_id>,matched,<last question number>,`.

### Helpers for step 4

Your context is small. If your client lets you start helper agents (sub-agents) with their own context, you may hand them the lookups of step 4. If it does not, or a helper fails or its return does not pass the check below, do those items yourself, three at a time, as step 4 says. The rows must come out the same either way.

- **What goes to a helper:** the items of one FSD section, at most six to a helper, several helpers at once. An item whose words repeat the figure of an earlier item ("net revenue" in a chart, after the card K1) is not handed out: do it yourself afterwards, as "the same as K1".
- **What never does:** a single lookup; step 1, 2, 3 or 5; anything that needs the user's answer. A helper asks the user nothing.
- **You alone** append to `matches.csv` and `trace-questions.md`, give questions their numbers, write `progress.csv`, and speak to the user.

The brief, filled in and otherwise unchanged:

```
Work in the project folder <project-folder> (go there first). Write no file. Ask the user nothing.
Read first: <path of this skill>/SKILL.md, step 4 a to d, and <path of this skill>/references/scoring.md.
The FSD is <the tab's folder>/fsd.md (for a long FSD: <the section file>); read it only at the anchors below.
Subject area: "<name>".
You may run only:
  python tools/kb.py find "<term>" --area "<name>" [--limit <n>]     (once without --area when nothing fits)
  python tools/kb.py find --formula "<text>" --area "<name>"     (to look inside formulas, as step 4b says)
  python tools/kb.py units --area "<name>"     (only to find the one as-is part of step 4c)
<the --knowledge option, if any>
Items, one per line: <item_id> | <kind> | <anchors> | <fsd_text>
For each item do step 4 a to d. A matching name is not proof of the same meaning. Force nothing: an item
with no fitting column is unmatched.
Return, and nothing else:
(1) for each item its rows, one per line: item_id | row identifier (the marker without its opening [kb: and
    its closing ], copied exactly; empty when unmatched) | confidence | proposed or unmatched | basis
(2) every lookup you ran, the command in full, each with the count on its candidates: line
(3) for an item that needs a question: the item, and the lines Why it matters, Assumed meanwhile, How to get
    the answer. Give it no number.
State nothing that a command did not print.
```

**Check what comes back before you use it.** Until then it is a claim.

1. Every row identifier a helper returned must be one a tool prints. Put them all into one query; `rows:` must equal the number of different identifiers, and each is printed back as a marker:
   ```
   python tools/kb.py sql "SELECT id FROM kb_ids WHERE id IN ('<identifier>', '<identifier>')" --limit 50
   ```
2. Run one of the helper's lookups again, exactly as it gave it. The count must be the one it reported, and the identifiers it took from that lookup must be in what is printed.
3. Each basis has the parts `scoring.md` asks for, and each score is inside its band.

If 1 or 2 fails, use nothing of that helper: do its items yourself. If only 3 fails for an item, do that item yourself. Then write each item as step 4e says, in FSD order: its rows, its question, its progress line.

### Step 5. Check, and hand over

1. Run `python tools/kb.py check-matches --tab <dashboard>/<tab>`. Exit code 0: no failure. 3: failures, listed in `check.csv` in the tab's folder (`finding`, `severity`, `file`, `row`, `item_id`, `row_id`, `detail`) and counted in what is printed. Fix every failure in `fsd_items.csv` or `matches.csv` and run it again until the exit code is 0:
   - `item_without_match`: do step 4 for that item. `unknown_item`, `unknown_anchor`: a mistyped id or anchor; copy it again.
   - `unknown_row`: the `row_id` was not copied exactly; run the lookup again and copy it. `no_physical_source`: the column reaches no database table; it cannot be proposed. Make the item `unmatched` and say why in the basis.
   - `bad_value`: the detail says which value; the commonest is a confidence outside its band (`proposed` needs 30 or more, `unmatched` less than 30).
   Warnings do not fail the check. Read them: `derived_column` means the column is computed by a formula, which the basis should say; `differs_from_existing_report` means the replaced page uses other columns for this item. Look at the columns it names and reconsider the match; if you keep it, say in the basis why.
2. Append to `progress.csv`: `_matches,checked,<last question number>,`. Write `trace-status.md` again with line 1 unchanged and, below the three lines, the counts: items, proposed rows, unmatched items, open questions.
3. Tell the Operator, plainly:
   - where the files are, how many items, how many proposed and at which confidence, how many unmatched, how many questions are open, and what `check-matches` printed;
   - that these are proposals and a draft: the review should be run first, best in a new chat, and it may lower scores;
   - that **only the Operator confirms a match**. After the review they write `decisions.csv` in the tab's folder themselves, one row per verdict, with the columns `item_id`, `decision` (`confirmed` or `rejected`), `row_id` (empty when the item has one proposed column; the column's identifier when it has several, or when they correct the proposal to another column) and `note`; then run `check-matches` again, which checks the decisions too;
   - that the open questions are in `trace-questions.md`, and that answers can be told to the agent, or typed after `Answer:` under the question; either way the agent then records them ("take in the answers").

Do not call the matches final, confirmed or ready.

## Open questions

Raise a question when the FSD's words can mean two columns, when a definition is missing or contradicts the name, when an item has no column and someone must decide what to do about it, or when you need something only a person can supply (the identifier of the replaced page). The form is the as-is skill's, with two more lines that say what the question is about:

```
### Q2. Does "Net revenue" mean Revenue minus the discount value, or is Revenue already net?
Item: K1
FSD anchor: t2.r2.c2 t2.r2.c3
Why it matters: the FSD defines net revenue as revenue after discounts. Sample Sales has a measure Revenue and a measure Discnt Value and nothing that says whether Revenue already has discounts taken off. The two readings give different numbers on every card and chart that shows net revenue.
Assumed meanwhile: Revenue minus Discnt Value; both columns are proposed for K1.
How to get the answer: for one order of the database table SAMP_REVENUE_F, compare the columns REVENUE and DISCNT_VALUE with the invoiced amount of that order, and bring back whether REVENUE is the amount before or after the discount. If the FSD means something else by "discounts", bring back the wording to put at t2.r2.c3.
Answer:
```

- A number is used once, ever. `Answer:` is the last line of a question and is left empty.
- "How to get the answer" says what to look at or decide, where, and what to bring back. It may point at the FSD by anchor, name any table or column a lookup printed, and give a query as ordinary text. It gives no menu paths or screen names, and names no person.
- Before raising one, read the open questions you already have; add `See also: <item_id>` above an earlier question's `Answer:` line rather than asking the same thing twice.

Taking in answers, and what to do when the FSD changed, are in `references/answers.md`.

## If something is missing or goes wrong

- An input is missing: name it, say how to produce it, stop.
- `find` ends with exit code 2: the message says what is wrong (usually the subject area's name; it lists the names, copy one exactly).
- `decisions.csv` already exists: leave it alone. If you change a match the Operator has decided on, say so in your report; `check-matches` will show whether the decision still names a proposed column.
