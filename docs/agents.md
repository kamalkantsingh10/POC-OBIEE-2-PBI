# The agents

The migration's work after the Knowledge Base is done with four AI agents, each with a role and a menu of the migration's steps. They are inspired by the agents of BMad, an open method for building with AI, and keep their menus for ordinary project work (planning, research, documents) besides the migration's steps.

Read this beside [How to execute the workflow](how-to-execute-the-workflow.md), which gives the steps in order.

## How to start one

In Claude Code type the agent's name as a command, for example `/sivagami`. In GitHub Copilot choose the agent by name. The agent greets you and shows its menu; choose an item by its code (for example `OI`) or by its words.

## Who does what

| Agent | Role | Works on |
|---|---|---|
| **Kattappa** | Business analyst | OBIEE as it is today: the Knowledge Base, the stocktake, the as-is description of a subject area, questions about the estate |
| **Sivagami** | Architect | The new design: the reporting views, the design of a subject area (semantic model), its test plan, dummy data |
| **Bhallaladeva** | Product manager | The dashboards and the plan: tracing a tab's specification to OBIEE, the design of a tab, MEPICs (development epics) with their stories, where everything stands |
| **Baahubali** | Developer | Building and proving: the semantic layer's build, the comparison with OBIEE, the deployment checklist, doing a MEPIC story |

## Their migration menus

### Kattappa, the analyst

| Code | Menu item | What it does |
|---|---|---|
| OK | Create the Knowledge Base | Runs the jar and `load` on the export (guide, step 2) |
| OP | Prepare the subject areas | Runs `slice`, `areas`, `table-lineage` and `gold-names` (guide, steps 3 to 4) |
| OS | Take stock of the estate | Runs `stocktake`: counts of everything, what is used, what is out of scope, a proposed order of work |
| OD | Describe a subject area | Writes the as-is document: every table, field, measure, source, join, drill path, variable and security rule, each cited, with findings and open questions |
| OQ | Ask a question about the estate | Researches a question in the Knowledge Base (where a column is used, what a figure is calculated from) and writes a report, every fact cited |
| OR | Review a document | Reviews a document in a fresh context |
| OA | Take in answers to open questions, and closings of findings | Takes in what people answered and closed, and marks the changed sections for review again |

### Sivagami, the architect

| Code | Menu item | What it does |
|---|---|---|
| OI | Write the views of a subject area | One reporting view per OBIEE logical table, each by a subagent of its own (up to three at once), then each reviewed by another (guide, step 5) |
| OM | Design a subject area | The shared design: the semantic model over the views, with relationships, measures in DAX, hierarchies and security |
| OT | Write a test plan for a subject area or a tab | How the semantic model (or a tab) is proven against OBIEE, test by test |
| OY | Create dummy data for a subject area | Invented data for the new model, to try it before real data is loaded |
| OR | Review a document | Reviews a document in a fresh context |

### Bhallaladeva, the product manager

| Code | Menu item | What it does |
|---|---|---|
| OF | Trace a tab | Matches each item of a tab's specification (FSD) to the OBIEE column behind it, or lists a migrated tab's columns |
| OG | Take in answers to trace questions | Takes in what people answered about a trace |
| OH | Record decisions on a tab's matches | Records the verdicts people give on the matches (only people confirm or reject) |
| OB | Design a tab | The design of one dashboard tab over the signed-off semantic model |
| OE | Write a MEPIC with its stories | The development epic of one subject area or one dashboard, broken into stories |
| OW | Show where everything stands | Runs `status`: what is done, what is next, and which agent does it |
| OR | Review a document | Reviews a document in a fresh context |

### Baahubali, the developer

| Code | Menu item | What it does |
|---|---|---|
| OB | Build the semantic layer | Writes the build spec from the reviewed design, has it checked, then builds the Power BI project |
| OC | Prepare the comparison with legacy (semantic layer) | Collects each test's OBIEE query and DAX query, ready to run |
| OV | Compare the results (semantic layer) | Compares the two exported results: exactly equal, or every difference |
| OL | Show the deployment checklist (semantic layer) | Walks through deploying the semantic layer, pointing out what still waits |
| OS | Do a MEPIC story | Does one story of a MEPIC and sets it to review |

## Rules every agent keeps

- **What an agent writes is a draft** until it is reviewed, in a fresh context, by an agent that did not write it. A draft is never called ready.
- **Every fact is cited** from the Knowledge Base, and checked by a program (`check-doc`).
- **Questions go to people.** What the export cannot tell is an open question, answered by a person; nothing is guessed.
- **Only people decide:** matches, findings, what goes to Data Engineering, sign-off.
- **The programs do the counting.** The Knowledge Base, slices, sheets and lists are written by the tools, never by an agent by hand.
- **The team's rules** in `custom_instructions/` come first; a rule that says `Not set yet` leaves the default in place.
