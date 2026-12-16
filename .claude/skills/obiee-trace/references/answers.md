# Trace: taking in answers, and what to do when the FSD changed

An answer is the user's. Once recorded it is never changed or removed, and it is applied again on every later run. A match that rests on an answer says so in its basis (`answer Q<n>`), so that nobody reads it as something found in OBIEE.

All files are in the tab's folder, `artifacts/dashboards/<dashboard>/<tab>/`.

## Where answers are kept

In `trace-questions.md` itself, under `## Answered questions`. There is no answers file. A command moves an answered question there, under its number, with the date and the user's words:

```
python tools/kb.py answer artifacts/dashboards/<dashboard>/<tab>/trace-questions.md Q2 "Revenue is before discounts; net revenue is Revenue minus Discnt Value."
```

```
### Q2. Does "Net revenue" mean Revenue minus the discount value, or is Revenue already net?
Item: K1
FSD anchor: t2.r2.c2 t2.r2.c3
Why it matters: ...
Assumed meanwhile: ...
How to get the answer: ...
Answered: 2026-11-24
Answer: Revenue is before discounts; net revenue is Revenue minus Discnt Value.
```

- The answer text is the user's words, unchanged. Add `--date <yyyy-mm-dd>` when the answer was given on another day than today.
- Never edit `## Answered questions` by hand, and never move a question there yourself: only the command does.
- A recorded answer is never changed or removed; the command refuses. If one turns out wrong, raise a new question that says so, and record the new answer under the new number.
- The command also refuses a number that is not under `## Open questions`, and an empty answer. Exit code 0: recorded. 2: refused, nothing changed; read the line it prints.
- If the tab's folder still holds a `trace.answers.md` from before, run `python tools/kb.py fold-answers artifacts/dashboards/<dashboard>/<tab>/trace-questions.md` once: it puts those answers under `## Answered questions` and deletes that file.

## Taking in answers

**1. Collect.** Read `trace-questions.md`. Under `## Open questions`, every question whose `Answer:` line has text has been answered there. Answers may also be given in the chat: match each to its question number, and ask if you cannot tell. "I don't know" is not an answer: leave the question open.

**2. Record every answer first,** before you change anything else, so that nothing is lost if the run stops. For an answer given in the chat, run the command above with the user's words. For an answer typed into the file after `Answer:`, run it with the question number and no answer text: `python tools/kb.py answer <the file> Q<n>`; it records what was typed.

**3. For each answer:**

a. Do step 4 of the skill again for the question's item, with the answer as evidence: run the lookups, and decide. An answer that names the column, or settles which of two candidates is meant, earns the 90-100 band for that column; an answer that says no column exists makes the item `unmatched`; an answer that changes how a calculation is built changes its rows.

b. Replace the item's rows in `matches.csv` (read the file, write it back with only that item's rows changed, in the same place). Each changed basis says `answer Q<n>` and what the answer said. If the answer contradicts what the lookup shows (it names a column that `find` does not find), do not invent a `row_id`: keep the item as it was, and ask a new question saying what was looked for.

c. Append to `progress.csv`: `<item_id>,matched,<last question number>,answer Q<n>`. That line also tells the review to look at the item again.

**4.** If line 1 of `trace-status.md` says reviewed, set it back to `Status: draft, not reviewed`: the matches have changed since the review.

**5.** Run `check-matches` until it reports no failure (step 5 of the skill), and report: the answers recorded, the items changed, the questions still open. You still write no decision: the Operator confirms.

## When the FSD changed

`fsd.manifest.csv` shows another `source_sha256` than the `_run` line of `progress.csv`. Anchors may have moved, and items may have been added, changed or dropped.

1. Take in any answers typed into `trace-questions.md` (steps 1 and 2 above).
2. Append to `progress.csv`: `_run,start,<last question number>,<new source_sha256> | <subject area>`. Write `fsd_items.csv` and `matches.csv` anew with their header rows, and set line 1 of `trace-status.md` to `Status: draft, not reviewed`. Leave `trace-questions.md` and `decisions.csv` as they are.
3. Do steps 2.4, 3 and 4 of the skill for the whole FSD. Use the same `item_id` for an item that is still there.
4. For each question under `## Answered questions`, find its item by `Item:`. If the item is still in the FSD and its words at the new anchors say the same, apply the answer as in step 3a above; the answered question stays as it is, old anchor included, and the basis gives the new anchor. If the item is gone or its definition has changed, do not apply the answer: ask again under a new number, with a line saying `Earlier answer (Q<n>, <date>): <the answer> — the FSD has changed here`.
5. An open question whose item is gone is moved under a third heading at the end of `trace-questions.md`, `## No longer asked`, with one more line: `Dropped: the FSD no longer has this item.` It is not answered.
6. Finish with step 5 of the skill. In the report, say which items are new, which are gone, and that decisions the Operator recorded for changed items need another look.
