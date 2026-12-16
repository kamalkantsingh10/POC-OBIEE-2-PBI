# Answers to a test plan's open questions

An answer is the user's. It is kept in the plan itself: the question moves, under its number, from Open questions to Answered questions, with the date and the answer as given, and it is never changed or removed. A test that rests on an answer says so with `[answer:Q<n>]`.

`<plan>` is the plan without `.md` (`artifacts/subject-areas/<area-folder>/test-plan` or `artifacts/dashboards/<dashboard>/<tab>/test-plan`).

## Recording

```
python tools/kb.py answer <plan>.md Q<n> "<the answer in the user's words>"
```

- With no answer text it records what the user typed after `Answer:` in the plan. `--date yyyy-mm-dd` for another day.
- It refuses, with exit code 2, a number that is not an open question, one already answered, and an empty answer.
- Never edit the sections Open questions and Answered questions by hand.

## Taking in answers

1. **Collect.** Run `python tools/kb.py assemble-doc <plan>.md`: with exit code 3 it lists every typed answer it found and writes nothing. Answers said in the chat: match each to its question number; if you cannot tell which, ask.
2. **Record** each with the command above, one at a time.
3. **Apply.** For each answered question, find the tests whose lines point to it (`open question Q<n>`), and rewrite those tests in their part file with the answer, ending the changed line with `[answer:Q<n>]` (for example `Equal when: the same to two decimal places [answer:Q3]`). Do not renumber any test.
4. **Assemble and check**: `assemble-doc`, then `check-doc`, until the check passes.
5. **Status.** If the plan was reviewed, the changed tests need review again: say so, and offer the agent's "Review a document". Never change the status line yourself.
