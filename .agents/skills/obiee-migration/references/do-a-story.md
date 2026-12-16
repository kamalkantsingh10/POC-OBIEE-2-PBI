# Doing a MEPIC story

Baahubali's item "Do a MEPIC story". The user names the subject area or dashboard and the story (`VY-Actual S3`, or its title). The MEPIC that holds it is `mepic.md` in the folder of what it builds (`artifacts/subject-areas/<area>/` or `artifacts/dashboards/<dashboard>/`), written by "Write a MEPIC with its stories" (the skill `obiee-mepic`, BMad's create-epics-and-stories copied). As BMad's developer does, you write the story's own file when you start it, work from it, and record in it what was done, decided and proven.

## Step 1. Check it can start, and write its story file

The stories of a MEPIC are done in their order: say so, and stop, if an earlier story has no story file in state `review` or `done`. If the story file exists, read it and go on from where it stands. Otherwise write it, `mepic/s<n>-<slug>.md` beside the MEPIC (`<slug>` the title in lower case with every run of other characters as one hyphen), and add the line `Story file: mepic/s<n>-<slug>.md` under the story's title in the MEPIC file:

```
# Story S<n>: <title, from the MEPIC>

State: in progress
MEPIC: <subject area or dashboard>

## Story
<As a / I want / So that, from the MEPIC, unchanged>

## Works from
- <the design, its items this story covers, the test plan, the team's rules that apply, with their paths>

## Tasks and acceptance
- [ ] AC1: Given ..., when ..., then ... (<from the MEPIC, unchanged; one checkbox per criterion>)

## Notes and decisions

## Open questions

## Review log

## Verification
```

## Step 2. Do the work

Build what the story covers, from the steps of `../SKILL.md` it needs (for a subject area, "Build the semantic layer" with `references/build-spec.md`, "Prepare the comparison with legacy" and "Compare the results"; for a dashboard's screen, the screen is built by the report developers by hand in Power BI, one visual at a time, and you guide them from its design and tests). Only the items this story covers: the rest belongs to other stories.

For a subject area, the model grows story by story. Add this story's items to the build spec (`to-be-model.spec.json`, keeping the entries earlier stories wrote) and run `python tools/kb.py check-spec --area "<area>" --partial`: it checks what the spec holds and lists the design's other items as still to do. Correct the spec until it exits 0, then run `python tools/kb.py build-model --area "<area>" --partial`; `build/to-do.csv` lists what later stories add. When a finding cannot be corrected in the spec (the design and a view's file disagree, a view's data is not confirmed, a view has no file), do not work around it: the spec copies, it never decides. Write it under **Open questions** in the story file, saying who must act (the architect corrects the design and has it reviewed again; the view's data test confirms it; Data Engineering gives gold names), leave the story `in progress`, and tell the user what it waits for. The MEPIC's last story runs both without `--partial`: they pass only when every item of the design is in, and then `to-do.csv` is empty.

## Step 3. Tick the acceptance criteria

Tick a criterion `- [x]` only when its check or test shows it: run the check (`check-spec`, `build-model`, `compare`) or take the result a person gives you, and add it after the criterion (`(compare: exit 0, 12 Dec 2026)`). A criterion that does not pass stays unticked and says why. Never tick from memory or because the user asks.

## Step 4. Fill in the file

- **Notes and decisions**: what was decided while doing it, by whom, with the date.
- **Open questions**: those that block a criterion, with where they are written.
- **Review log**: the findings of the review of the work, each with how it was closed.
- **Verification**: the commands run and what they showed, the comparison results.

## Step 5. Hand it over

When every criterion is ticked, set `State: review` and tell the user: a person reads the file and, if they agree, writes `State: done (<date>, <name>)`. You never write `done`. When a criterion cannot be ticked, leave it `in progress` and say what it waits for.
