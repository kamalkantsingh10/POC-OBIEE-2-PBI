# Deploying the semantic layer of Pilot Sales

Written by `python tools/kb.py build-model` from the reviewed design (Status: reviewed 2026-12-12 (18 findings corrected, 0 turned into questions, 8 questions open)). This is the semantic layer only: the dashboard work comes after it is compared with OBIEE and signed off. Tick each step when done.

Open points (the placeholders): 13. They are listed in `placeholders.csv`; each must be settled before the step that needs it.

## 1. The reporting views

- [ ] Data Engineering has filled in `gold-names.csv`, and `build-model` was run again (no `gold name missing` left).
- [ ] Each script in `views/` is run on the SQL endpoint (not set yet), schema reporting, by someone allowed to create views there (4 views): vw_w_date_d, vw_w_product_d, vw_w_region_d, vw_w_sales_f.
- [ ] Each view returns rows: `SELECT COUNT(*)` on each.

## 2. The semantic model

- [ ] Open `model/Pilot Sales.pbip` in Power BI Desktop. If Desktop does not open it, deploy the folder `model/Pilot Sales.SemanticModel` through the workspace's Git integration or with Tabular Editor instead.
- [ ] Set the parameters Server and Database to the SQL endpoint (Transform data, Edit parameters).
- [ ] Refresh. Every table loads without error.
- [ ] Publish to the workspace of the test stage (or commit the folder to the workspace's Git repository).

## 3. Connection and refresh

- [ ] In the Power BI service, set the credentials of the data source (the SQL endpoint).
- [ ] Storage mode import: schedule a refresh after gold is loaded each day.

## 4. Security

- [ ] S01 Pilot Regional Viewer: not built yet (no DAX row filter in the design). Settle it before the model is used.
- [ ] S02 Pilot Regional Viewer: not built yet (no DAX row filter in the design). Settle it before the model is used.
- [ ] Test each role with a user of that role (View as role), as the test plan says.

## 5. Use

- [ ] Give Build permission to the users who build their own reports.
- [ ] Endorse the model (Promoted; Certified once signed off).

## 6. Compare with OBIEE, then sign off

- [ ] Run `python tools/kb.py build-compare --area "Pilot Sales"` and follow `compare/README.md`.
- [ ] Every comparison is exactly equal. Then the model is signed off and its dashboard work can start.
