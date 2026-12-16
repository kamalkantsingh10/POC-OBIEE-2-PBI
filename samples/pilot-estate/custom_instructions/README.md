# Custom instructions

The team's own rules, written once, which the migration agent's skills follow. People write these files; the agent changes one only when a user asks it to, and only as they said.

| File | Read by | Holds |
|---|---|---|
| `to-be-design.md` | "Design a subject area" and "Design a tab" (the obiee-to-be skill), and the review of a design | Scope (reporting only, gold always there, the whole subject area), old and new names in the to-be, what goes to Data Engineering (settled with the architects), types, target platform |
| `create-logical-layer.md` | "Write the views of a subject area" (each view helper, which reads it all), the review of a view | Every rule for creating the reporting views (OBIEE's logical layer): what a view is, where it is created, the names of views and their columns, and any section the team adds |
| `semantic-layer.md` | `build-model` (the view scripts, the Power BI model, the deployment checklist), "Design a subject area" and the review for the modelling conventions | Build settings (SQL of the views, schemas, storage mode, server, database, the Entra ID group of each role), the names in the semantic model (tables, fields, measures, keys, display folders, roles), the team's modelling conventions (which override the general Power BI practices), deployment (workspaces, route, Build permission, endorsement). The semantic layer only: dashboards come later |

How a rule is written:

- Each rule is a line under its heading. A rule not decided yet says `Not set yet`, with where the answer is expected from. The skills keep their default for it: OBIEE's names and platform-neutral types.
- Keep a rule short and testable ("table names are upper case with the prefix GLD_"), not a wish ("names should be clear").
- A changed rule applies to designs written or written again after the change. A design that is already reviewed is not changed by it until it is designed again.
