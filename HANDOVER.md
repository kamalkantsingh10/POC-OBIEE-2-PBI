# Handover copy (11 December 2026)

A trimmed copy of the POC-OBIEE-2-PBI repository (branch `handover`, cut from commit `0a7df9d` of `phase-1-build`), ready to use as it is downloaded or unzipped: the three jars are built, the migration agent and its skills are where the agent clients load them, and one worked example is included. The tests and the development tooling are left out; they stay on the branch `phase-1-build`.

## To start

1. Unzip, and open the top folder itself (the one holding this file) in Claude Code, VS Code with GitHub Copilot, or another agent client. The agent and skills are found only when this folder is the one opened.
2. Ask for the OBIEE migration agent, or say "describe the subject area Sample Sales of sampleapp".

**The one thing the machine must have is Java 11 or later** (on Windows: open a Command Prompt and run `java -version`). The jars use nothing but the JDK: there are no other libraries to install. Java itself is not in this copy.

## What is here

| Folder | What it is |
|---|---|
| `src/main/java` | The Java source of the three jars |
| `build/` | The three jars, already built: `obi2pbi.jar` (every command, the one the skills call), `kb-extract.jar` and `table-lineage.jar` |
| `build.sh`, `build.cmd` | Rebuild the jars after a change to the source. Shortened for this copy: they compile and package only, with no test step |
| `skills/` | The migration agent and its four skills (the source) |
| `.claude/skills/`, `.agents/skills/`, `.github/agents/` | The same agent and skills where Claude Code and other agent clients load them |
| `README.md`, `docs/` | The project description, the file formats, the port guide and the skill conventions |
| `documents/planning-artifacts/` | The brief, the PRD, the architecture, the epics and the migration plan |
| `kb/sampleapp/`, `slices/sampleapp/` | Example: the Knowledge Base of the public `sampleapp` repository and the subject areas cut from it |
| `as-is/` | Example output: as-is documents for `sampleapp` and `bi-analytics-2013` |
| `work/sample-sales-monthly/` | Example output: an FSD and its trace |
| `work/test-tab/` | Example output: the only to-be design. Its decisions are test decisions, not real ones (see `README-TEST.md`) |

## What was removed

- `src/test/` (the test runner, the tests, `KbCompare`, `KbCompareReport` and the hand-made fixtures).
- The BMAD development tooling: `_bmad/`, the `bmad-*` skills and the `bmad-*` agents.
- `documents/implementation-artifacts/` (the story files, the build report, the skill runs and the comparison report).
- The test runs `as-is/answers-test/`, `work/trace-planted/` and `work/quiz/`.
- `estates/`, and the Knowledge Bases and slices of the other two estates.

## To rebuild

Only needed after changing the source, and it needs a JDK (not only a Java runtime), 11 or later. `./build.sh` (Linux, macOS) or `build.cmd` (Windows) writes the three jars to `build/`.

## What in the documentation no longer applies here

`README.md`, `docs/` and the planning documents are unchanged, so they still describe things this copy does not have: `./build.sh test`, `compare` and `compare-all`, `src/test/`, `reference/`, `documents/implementation-artifacts/` and `work/quiz/sample-sales`. The `quiz` and `quiz-score` commands are still in the jar.
