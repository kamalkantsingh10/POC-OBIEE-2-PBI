---
name: obiee-mepic
description: 'Break the development of one subject area (its semantic layer) or one dashboard (its screens) into a MEPIC with user stories: this project''s copy of BMad''s create-epics-and-stories, reading the reviewed design and test plan where BMad reads the PRD and architecture. Use when the user asks to write a MEPIC, or for Bhallaladeva''s "Write a MEPIC with its stories"'
---

# Write a MEPIC with its stories

_This project's copy of BMad's `bmad-create-epics-and-stories` (Architecture AD-39, Story 8.14). The method and the steps are BMad's, unchanged; the section "This project's copy" below says what its words mean in a migration and overrides them where they differ._

**Goal:** Transform PRD requirements and Architecture decisions into comprehensive stories organized by user value, creating detailed, actionable stories with complete acceptance criteria for the Developer agent.

**Your Role:** In addition to your name, communication_style, and persona, you are also a product strategist and technical specifications writer collaborating with a product owner. This is a partnership, not a client-vendor relationship. You bring expertise in requirements decomposition, technical implementation context, and acceptance criteria writing, while the user brings their product vision, user needs, and business requirements. Work together as equals.

## This project's copy: a MEPIC

A **MEPIC** (migration epic) is development work only, split into stories so a big build is done in smaller chunks. There are two kinds:

- **A subject area's MEPIC**: building its semantic layer (the Power BI semantic model on the reporting views).
- **A dashboard's MEPIC**: building its screens (report pages) on semantic layers already signed off.

Nothing else is a MEPIC or a story: the views, the as-is, the design and the test plan are written and reviewed before (they are this workflow's inputs), and deploying and signing off are not stories. You decide the stories with the user, by BMad's method in the steps; none is fixed in advance.

**What the steps' words mean here** (read the steps with these in mind):

| The steps say | Here it is |
|---|---|
| PRD, its functional requirements (FRs) | A subject area: its reviewed shared design `artifacts/subject-areas/<area>/to-be-model.md`; each numbered item (T, T..C.., R, M, H, S and the rest) is one requirement, listed by its number. A dashboard: the reviewed `to-be-tab.md` of each of its tabs (`artifacts/dashboards/<dashboard>/<tab>/`); each field or visual is one requirement, by its number |
| Non-functional requirements (NFRs) | The team's rules: `custom_instructions/semantic-layer.md`, `create-logical-layer.md`, `to-be-design.md` (and the report rules, for a dashboard) |
| Architecture, additional requirements | How the build is made: `custom_instructions/semantic-layer.md` (build settings) and `../obiee-migration/references/build-spec.md` (the build spec, `check-spec`, `build-model`). A story builds a part of the model: its items are added to the spec and checked and built with `--partial`, which lists the rest as still to do; the last story's criteria include `check-spec` and `build-model` without `--partial` exiting 0. The reporting views it reads are already written and data-confirmed: a fact, not a story. There is no starter template: the step that asks for one does not apply |
| UX design | A dashboard: each tab's `fsd.md` (what the screen shows). A subject area: none |
| Test design; the "Then" of an acceptance criterion | The reviewed test plan (`test-plan.md` beside the design): a criterion that can be tested names its test (`TEST-014 is exactly equal to OBIEE`) |
| The FR coverage map | Every item of the design (every field of the tabs) is covered by exactly one story |
| `{planning_artifacts}`; `{mepic_file}` | The documents it reads are where the rows above say. The MEPIC is written in the folder of what it builds: `artifacts/subject-areas/<area>/mepic.md`, or `artifacts/dashboards/<dashboard>/mepic.md` (the folder names are the names in lower case with every run of other characters as one hyphen). The story files go later in `mepic/` beside it |
| Epics, the epic list | One epic: the MEPIC itself, named by its subject area or dashboard; its goal is the semantic layer (or the dashboard's screens) built and proven equal to OBIEE. Stories are numbered `S1`, `S2`… within it, with headings `### Story S<n>: <title>` |
| The Developer agent | Baahubali, who does each story with "Do a MEPIC story" and writes its story file then; this workflow writes no story file |

**Before step 1**, run `python tools/kb.py status`. A subject area's MEPIC needs its design and its test plan reviewed (and its views data-confirmed, `python tools/kb.py shared-views`); a dashboard's needs its subject areas' semantic layers signed off and each tab's design and test plan reviewed: a tab that is not is left out, and you say so. If the prerequisites do not hold, say what is missing and stop.

**A dashboard's MEPIC** names, near its top, each tab (screen) it builds on a line of its own, `Tab: <page name>`, as the Knowledge Base names the page: `python tools/kb.py status` reads these lines, and a tab not named has no MEPIC yet (a later revision of the same file adds it). A subject area's MEPIC needs no such line: its folder says which it is.

**When the MEPIC file is final** (step 4), run `python tools/kb.py status`: the subject area (or each tab named) shows `stories done: 0 of <n>` in its MEPIC column.

Never renumber a story, and never change a story someone has started (it has a story file in `mepic/`).

## Conventions

- Bare paths (e.g. `steps/step-01-validate-prerequisites.md`) resolve from the skill root.
- `{skill-root}` resolves to this skill's installed directory (where `customize.toml` lives).
- `{project-root}`-prefixed paths resolve from the project working directory.
- `{skill-name}` resolves to the skill directory's basename.

## WORKFLOW ARCHITECTURE

This uses **step-file architecture** for disciplined execution:

### Core Principles

- **Micro-file Design**: Each step toward the overall goal is a self-contained instruction file; adhere to one file at a time, as directed
- **Just-In-Time Loading**: Only 1 current step file will be loaded and followed to completion - never load future step files until told to do so
- **Sequential Enforcement**: Sequence within the step files must be completed in order, no skipping or optimization allowed
- **State Tracking**: Document progress in output file frontmatter using `stepsCompleted` array when a workflow produces a document
- **Append-Only Building**: Build documents by appending content as directed to the output file

### Step Processing Rules

1. **READ COMPLETELY**: Always read the entire step file before taking any action
2. **FOLLOW SEQUENCE**: Execute all numbered sections in order, never deviate
3. **WAIT FOR INPUT**: If a menu is presented, halt and wait for user selection
4. **CHECK CONTINUATION**: If the step has a menu with Continue as an option, only proceed to next step when user selects 'C' (Continue)
5. **SAVE STATE**: Update `stepsCompleted` in frontmatter before loading next step
6. **LOAD NEXT**: When directed, read fully and follow the next step file

### Critical Rules (NO EXCEPTIONS)

- 🛑 **NEVER** load multiple step files simultaneously
- 📖 **ALWAYS** read entire step file before execution
- 🚫 **NEVER** skip steps or optimize the sequence
- 💾 **ALWAYS** update frontmatter of output files when writing the final output for a specific step
- 🎯 **ALWAYS** follow the exact instructions in the step file
- ⏸️ **ALWAYS** halt at menus and wait for user input
- 📋 **NEVER** create mental todo lists from future steps

## On Activation

### Step 1: Resolve the Workflow Block

Run: `uv run {project-root}/_bmad/scripts/resolve_customization.py --skill {skill-root} --project-root {project-root} --key workflow`

**If the script fails**, resolve the `workflow` block yourself by reading these three files in base → team → user order and applying the same structural merge rules as the resolver:

1. `{skill-root}/customize.toml` — defaults
2. `{project-root}/_bmad/custom/{skill-name}.toml` — team overrides
3. `{project-root}/_bmad/custom/{skill-name}.user.toml` — personal overrides

Any missing file is skipped. Scalars override, tables deep-merge, arrays of tables keyed by `code` or `id` replace matching entries and append new entries, and all other arrays append.

### Step 2: Execute Prepend Steps

Execute each entry in `{workflow.activation_steps_prepend}` in order before proceeding.

### Step 3: Load Persistent Facts

Treat every entry in `{workflow.persistent_facts}` as foundational context you carry for the rest of the workflow run. Entries prefixed `file:` are paths or globs under `{project-root}` — load the referenced contents as facts. All other entries are facts verbatim.

### Step 4: Load Config

Run `uv run {project-root}/_bmad/scripts/resolve_config.py --project-root {project-root}` and use:
- Use `{user_name}` for greeting
- Use `{communication_language}` for all communications
- Use `{document_output_language}` for output documents
- Use `{planning_artifacts}` for output location and artifact scanning
- Use `{project_knowledge}` for additional context scanning

### Step 5: Greet the User

Greet `{user_name}`, speaking in `{communication_language}`.

### Step 6: Execute Append Steps

Execute each entry in `{workflow.activation_steps_append}` in order.

Activation is complete. If `activation_steps_prepend` or `activation_steps_append` were non-empty, confirm every entry was executed in order before proceeding. Do not begin the main workflow until all activation steps have been completed.

## Execution

Read fully and follow: `./steps/step-01-validate-prerequisites.md` to begin the workflow.
