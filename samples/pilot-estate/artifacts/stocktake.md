# Stocktake of the estate

- Estate: pilot-estate
- Knowledge Base extracted at: 2026-12-11T20:34:28Z
- Extractor version: 0.1.0
- Halves extracted for pilot-estate: repository and catalog

Written by `python tools/kb.py stocktake` from the predefined queries `stocktake-*` in `tools/queries`: each section names the query it is the result of. A marker in square brackets is the citation of the row named on its line.

## Counts

How much there is: subject areas, dashboards, tabs (a tab is a page of a dashboard), reports, report columns, and how many report columns are linked to a presentation column of the repository and how many are not, each reason counted.

A report column that is not linked can still use a presentation column: a calculation names columns inside its formula, and no link says so. Read the counts of reasons before trusting any statement below that something is not used.

Query: `stocktake-10-counts`.

Rows: 11.

| what | count |
| --- | --- |
| subject areas | 2 |
| dashboards | 1 |
| tabs | 2 |
| reports | 5 |
| reports placed on at least one tab | 4 |
| references to a report on a tab that lead to no report of this Knowledge Base: not resolved, or resolved to something that was not extracted as a report (a report is on the tab all the same, and is not in the lists below) | 0 |
| report columns | 20 |
| report columns linked to the repository | 19 |
| linked: the names match as written (exact) | 19 |
| report columns not linked to the repository | 1 |
| not linked: the formula is a calculation, so the columns named inside it were not looked for (not_a_column_reference) | 1 |

## Subject areas, and what depends on each

Every subject area of the repository, with the number of tabs and of reports that depend on it, how many of those reports no tab places, and how many report columns are linked to its presentation columns.

A report depends on a subject area when one of its criteria blocks queries it, whether or not its columns could be linked. A tab depends on every subject area that a report placed on it uses.

Query: `stocktake-20-subject-areas`.

Rows: 2.

| subject area | tabs | reports | reports on no tab | linked report columns | row |
| --- | --- | --- | --- | --- | --- |
| Pilot HR | 0 | 0 | 0 | 0 | [kb:pilot-estate::pres::Pilot HR] |
| Pilot Sales | 2 | 5 | 1 | 19 | [kb:pilot-estate::pres::Pilot Sales] |

## Queried by reports, and not a subject area of this repository

What the reports query that is not a subject area of this repository (a subject area of another system, or an uploaded dataset), as the catalog wrote it, with the number of reports and of tabs that use it.

A name has no row of its own, so these rows carry no citation. The double quotes are part of what the catalog wrote.

Query: `stocktake-25-named-not-in-repository`.

Every report that names what it queries names a subject area of this repository.

## Dashboards and tabs

Every dashboard and every tab, in the order of the dashboard, with the number of reports placed on the tab, the number of references to a report that lead to no report of this Knowledge Base, and the subject areas those reports use.

A tab is a page of a dashboard. The dashboard of a tab is the one whose reference to the page resolved; a page no dashboard refers to is listed last. A reference that did not resolve, or that resolved to something not extracted as a report, still places a report on the tab: what that report uses is not known.

Query: `stocktake-30-tabs`.

Rows: 2.

| dashboard | tab | reports placed | report references that lead to no report here | subject areas | row |
| --- | --- | --- | --- | --- | --- |
| sales overview | monthly | 2 | 0 | Pilot Sales | [kb:pilot-estate::cat::pilot sales/_portal/sales overview/monthly] |
| sales overview | by product | 2 | 0 | Pilot Sales | [kb:pilot-estate::cat::pilot sales/_portal/sales overview/by product] |

## Reports placed on each tab

Every report placed on a tab, tab by tab, with the subject areas the report uses and whatever else it queries that this repository does not have.

A report placed twice on a tab is listed once. A tab with no report placed on it has no row here; the section before lists it with 0.

Query: `stocktake-40-reports-on-tabs`.

Rows: 4.

| dashboard | tab | report | subject areas | also queries (not in this repository) | row |
| --- | --- | --- | --- | --- | --- |
| sales overview | monthly | margin by month | Pilot Sales |  | [kb:pilot-estate::cat::pilot sales/reports/margin by month] |
| sales overview | monthly | revenue by month | Pilot Sales |  | [kb:pilot-estate::cat::pilot sales/reports/revenue by month] |
| sales overview | by product | revenue by product | Pilot Sales |  | [kb:pilot-estate::cat::pilot sales/reports/revenue by product] |
| sales overview | by product | units by region | Pilot Sales |  | [kb:pilot-estate::cat::pilot sales/reports/units by region] |

## Tabs that draw on more than one subject area

The tabs that draw on more than one subject area: such a tab can be migrated only when all of them are done.

Query: `stocktake-50-tabs-on-several-subject-areas`.

No tab draws on more than one subject area.

## Proposed order of work

The proposed order of work: the subject areas that some report uses, most depended-on first, each with the tabs it frees and the tabs free once it is done.

How the order is worked out: a report uses a subject area when one of its criteria blocks queries it; a tab depends on every subject area that a report placed on it uses; the subject areas that some report uses are put in order of the number of tabs that depend on them, most first, equal numbers by name; a tab is freed at the step of the last of its subject areas, that is when every subject area it depends on is done. It is a proposal: the operator fixes the order.

Query: `stocktake-60-order`.

Rows: 1.

| step | subject area | tabs that depend on it | reports that depend on it | tabs it frees | tabs free after it | row |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Pilot Sales | 2 | 5 | 2 | 2 | [kb:pilot-estate::pres::Pilot Sales] |

## Tabs each step frees

The tabs each step of the proposed order frees, with whatever else the tab's reports query that this repository does not have.

A tab is freed at the step of the last subject area it depends on. A tab that also needs something this repository does not have is listed at its step all the same; the last column says what.

Query: `stocktake-62-tabs-freed`.

Rows: 2.

| step | freed by subject area | dashboard | tab | also needs (not in this repository) | row |
| --- | --- | --- | --- | --- | --- |
| 1 | Pilot Sales | sales overview | monthly |  | [kb:pilot-estate::cat::pilot sales/_portal/sales overview/monthly] |
| 1 | Pilot Sales | sales overview | by product |  | [kb:pilot-estate::cat::pilot sales/_portal/sales overview/by product] |

## Tabs no step frees

The tabs that depend on no subject area of the repository, so that no step of the order frees them, each with the reason.

Query: `stocktake-64-tabs-no-step-frees`.

Every tab depends on at least one subject area of the repository.

## Subject areas no report uses

The subject areas no report uses: no criteria block of any report queries them.

Only the reports of the extracted catalog are looked at. What a person queries directly, and what the extractor did not read, is not seen here.

Query: `stocktake-70-subject-areas-not-used`.

Rows: 1.

| subject area | presentation tables | presentation columns | row |
| --- | --- | --- | --- |
| Pilot HR | 1 | 3 | [kb:pilot-estate::pres::Pilot HR] |

## Presentation tables no report uses

The presentation tables no report uses, in the subject areas that some report does use: no report column is linked to any column of the table.

The tables of a subject area that no report uses are not repeated here: the section before counts them. A column named only inside a calculation, a filter or a prompt is not linked, so a table listed here can still be used that way: see the count of calculations in the first section.

Query: `stocktake-72-presentation-tables-not-used`.

Every presentation table of a subject area in use has a column that a report column is linked to.

## Presentation columns no report uses

The presentation columns no report uses, in the presentation tables that some report does use: no report column is linked to the column.

The columns of a table that no report uses are not repeated here: the section before counts them. A column named only inside a calculation, a filter or a prompt is not linked, so a column listed here can still be used that way.

Query: `stocktake-74-presentation-columns-not-used`.

Rows: 3.

| subject area | presentation table | presentation column | row |
| --- | --- | --- | --- |
| Pilot Sales | Product | Pack Size | [kb:pilot-estate::pres::Pilot Sales.Product.Pack Size] |
| Pilot Sales | Region | Country | [kb:pilot-estate::pres::Pilot Sales.Region.Country] |
| Pilot Sales | Sales Facts | Cost | [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Cost] |

## Reports no dashboard places

The reports no dashboard places: no reference on any tab resolved to them.

A report can be opened from its folder without being on a dashboard, and a reference that did not resolve may be to one of these: the first section counts such references.

Query: `stocktake-80-reports-on-no-tab`.

Rows: 1.

| report | catalog path | subject areas | row |
| --- | --- | --- | --- |
| quarterly revenue draft | pilot sales/reports/quarterly revenue draft | Pilot Sales | [kb:pilot-estate::cat::pilot sales/reports/quarterly revenue draft] |
