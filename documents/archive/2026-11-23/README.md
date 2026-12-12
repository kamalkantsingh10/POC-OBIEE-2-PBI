# Archive: the planning documents of 2026-11-23

These are the planning documents phase 1 was first built from, kept for reference. They are **not current**.

On 2026-12-11 the design changed and the documents were rewritten. The current ones are in `documents/planning-artifacts/`:
`migration-plan.md`, the PRD, the Architecture Spine and `epics.md`.

| Here | What it is |
| --- | --- |
| `prd.md`, `ARCHITECTURE-SPINE.md`, `epics.md`, `migration-plan.md` | The versions of 2026-11-23, as committed |
| `stories/` | The story files of Epics 1 to 4, with their completion notes. All are built; story 1.11 still waits for the owner's confirmation of the comparison report |
| `*.memlog.md` | Working notes written while the brief, the PRD and the architecture were drafted |

What changed, in one line each:

- The jar now only builds the Knowledge Base; everything after is Python and SQL over one SQLite database.
- A Slice is a small database per subject area, built by predefined queries, not a folder of files written by the jar.
- The work is a migration of a whole estate: the existing report is the specification of a tab, and an FSD is needed only where a tab is to change.
- What is shared is designed once per subject area; a tab's design only lists its fields.
- Answers to open questions are given in the chat and recorded in the document, not in a file beside it.
- The files live under `knowledge/` and `artifacts/`.
