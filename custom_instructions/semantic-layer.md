# Rules for building the semantic layer

Read by `python tools/kb.py build-model` when it writes the view scripts, the Power BI semantic model and the deployment checklist (Epic 8), by "Design a subject area" for the modelling conventions, and by the review of a design. The design rules (scope, what goes to Data Engineering) are in `to-be-design.md`; the rules of the views, their names included, in `create-logical-layer.md`. A rule that says `Not set yet` is not applied: the general practice of `skills/obiee-to-be/references/power-bi-practices.md` holds, and the tool leaves a marked placeholder where it needs a value.

This is the semantic layer only. Look and feel (theme, colours, layout, visuals) belongs to the dashboards, which come after the model is compared with OBIEE and signed off.

Last changed: 2026-12-12

## Build settings

Read by `build-model`, one setting per line, `- <setting>: <value>`.

- SQL of the view scripts: Not set yet (T-SQL for Azure SQL, Synapse or a Fabric warehouse; until set, standard SQL with double-quoted names, which those accept)
- Schema of the reporting views: Not set yet
- Schema of gold: Not set yet (put before a gold table name that has no schema of its own)
- Storage mode: Not set yet (Import or DirectQuery; the design's opening says the same, or asks)
- Server: Not set yet (the SQL endpoint Power BI connects to; a parameter of the model, changed at deployment)
- Database: Not set yet
- Entra ID group of each role: Not set yet (one line per role below, `- Role <role name>: <group>`)

## Names in the semantic model

- **Model tables, columns and measures:** as report authors see them, OBIEE's presentation names, so that users who build their own reports find what they know. (Proposed; to be confirmed by the Power BI lead.)
- **Key columns:** hidden from report authors; their names: Not set yet. Default: the view's.
- **Display folders:** the presentation tables of OBIEE. Not set yet otherwise.
- **Roles:** Not set yet. Default: OBIEE's application role names.

## Modelling conventions

The team's own conventions for the model. Where one is set, the design and the review follow it instead of the general practice with the same number.

- Names report authors see (tables, columns, measures): Not set yet (general practice 17: OBIEE's presentation names)
- Measure formats (counts, amounts, ratios, dates): Not set yet (general practice 8: `#,0`, `#,0.00`, `0.0%`)
- Display folders: Not set yet (general practice 12: OBIEE's presentation tables)
- A table only for measures: Not set yet (general practice: each measure in its home table)
- Date table (one per model, or one shared): Not set yet (general practice 3)
- Row-level security (mapping table of users and regions, or constant filters): Not set yet (general practice 20)
- Incremental refresh of large facts: Not set yet (general practice 26)

## Deployment

- Workspaces (development, test, production) and who may publish: Not set yet
- Deployment route (Power BI Desktop, the workspace's Git integration, Tabular Editor): Not set yet
- Who gives Build permission, and to whom: Not set yet
- Endorsement (Promoted, Certified) and who certifies: Not set yet
