# MEPICs: the waves of the migration

Each MEPIC is one wave of the OBIEE to Power BI migration: one subject area and the tabs that need only subject areas already done.

## MEPIC-1: Pilot Sales and its tabs
Subject area: Pilot Sales
Tab: sales overview/monthly
Tab: sales overview/by product

The pilot wave delivers the Pilot Sales subject area (its tables and views, its semantic model) and both tabs of the Sales Overview dashboard, Monthly and By product, as the stocktake proposes. Its design and test plans are written and reviewed; building waits for nothing outside Pilot Sales.

### Story M1.1: Describe the subject area
Works from: artifacts/subject-areas/pilot-sales/as-is.md
Done by: analyst, menu item "Describe a subject area"
Closed when: check-doc passes and the status line says reviewed
State: done (2026-12-11)

### Story M1.2: Design the shared model
Works from: artifacts/subject-areas/pilot-sales/as-is.md
Done by: architect, menu item "Design a subject area"
Closed when: check-doc passes and the status line says reviewed
State: done (2026-12-11)

### Story M1.3: Write the subject area's test plan
Works from: artifacts/subject-areas/pilot-sales/to-be-model.md
Done by: architect, menu item "Write a test plan"
Closed when: check-doc passes and the status line says reviewed
State: done (2026-12-11)

### Story M1.4: Build the tables and views
Works from: artifacts/subject-areas/pilot-sales/to-be-model.md (the new tables)
Done by: the team
Closed when: the tests of artifacts/subject-areas/pilot-sales/test-plan.md that name the new tables pass
State: ready

### Story M1.5: Build the semantic model
Works from: artifacts/subject-areas/pilot-sales/to-be-model.md (the semantic model, measures and hierarchies)
Done by: the team
Closed when: the tests of artifacts/subject-areas/pilot-sales/test-plan.md that name the semantic model pass
State: waiting for M1.4

### Story M1.6: Test the model
Works from: artifacts/subject-areas/pilot-sales/test-plan.md
Done by: the team
Closed when: TEST-001 to TEST-034 of artifacts/subject-areas/pilot-sales/test-plan.md pass
State: waiting for M1.5

### Story M1.7: Trace and confirm sales overview/monthly
Works from: artifacts/dashboards/sales-overview/monthly/source.md
Done by: product manager, menu items "Trace a tab" and "Record decisions on a tab's matches"
Closed when: check-matches passes and every item has a verdict
State: done (2026-12-11)

### Story M1.8: Design sales overview/monthly
Works from: artifacts/dashboards/sales-overview/monthly/matches.csv and artifacts/subject-areas/pilot-sales/to-be-model.md
Done by: product manager, menu item "Design a tab"
Closed when: check-doc passes and the status line says reviewed
State: done (2026-12-11)

### Story M1.9: Write the test plan of sales overview/monthly
Works from: artifacts/dashboards/sales-overview/monthly/to-be-tab.md
Done by: architect, menu item "Write a test plan"
Closed when: check-doc passes and the status line says reviewed
State: done (2026-12-11)

### Story M1.10: Build the report sales overview/monthly
Works from: artifacts/dashboards/sales-overview/monthly/to-be-tab.md
Done by: the team
Closed when: the report is built on the semantic model of Pilot Sales
State: waiting for M1.5

### Story M1.11: Test sales overview/monthly
Works from: artifacts/dashboards/sales-overview/monthly/test-plan.md
Done by: the team
Closed when: TEST-001 to TEST-013 of artifacts/dashboards/sales-overview/monthly/test-plan.md pass
State: waiting for M1.10

### Story M1.12: Sign off sales overview/monthly
Works from: artifacts/dashboards/sales-overview/monthly/test-plan.md
Done by: product manager
Closed when: the Operator signs the tab off after M1.11 passes
State: waiting for M1.11

### Story M1.13: Trace and confirm sales overview/by product
Works from: artifacts/dashboards/sales-overview/by-product/source.md
Done by: product manager, menu items "Trace a tab" and "Record decisions on a tab's matches"
Closed when: check-matches passes and every item has a verdict
State: done (2026-12-11)

### Story M1.14: Design sales overview/by product
Works from: artifacts/dashboards/sales-overview/by-product/matches.csv and artifacts/subject-areas/pilot-sales/to-be-model.md
Done by: product manager, menu item "Design a tab"
Closed when: check-doc passes and the status line says reviewed
State: done (2026-12-11)

### Story M1.15: Write the test plan of sales overview/by product
Works from: artifacts/dashboards/sales-overview/by-product/to-be-tab.md
Done by: architect, menu item "Write a test plan"
Closed when: check-doc passes and the status line says reviewed
State: done (2026-12-11)

### Story M1.16: Build the report sales overview/by product
Works from: artifacts/dashboards/sales-overview/by-product/to-be-tab.md
Done by: the team
Closed when: the report is built on the semantic model of Pilot Sales
State: waiting for M1.5

### Story M1.17: Test sales overview/by product
Works from: artifacts/dashboards/sales-overview/by-product/test-plan.md
Done by: the team
Closed when: TEST-001 to TEST-010 of artifacts/dashboards/sales-overview/by-product/test-plan.md pass
State: waiting for M1.16

### Story M1.18: Sign off sales overview/by product
Works from: artifacts/dashboards/sales-overview/by-product/test-plan.md
Done by: product manager
Closed when: the Operator signs the tab off after M1.17 passes
State: waiting for M1.17
