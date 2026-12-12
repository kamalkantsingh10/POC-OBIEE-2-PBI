-- name: stocktake-25-named-not-in-repository
-- purpose: What the reports query that is not a subject area of this repository (a subject area of another system, or an uploaded dataset), as the catalog wrote it, with the number of reports and of tabs that use it.
-- parameters: none
-- kind: stocktake
-- order: 25
-- title: Queried by reports, and not a subject area of this repository
-- note: A name has no row of its own, so these rows carry no citation. The double quotes are part of what the catalog wrote.
-- empty: Every report that names what it queries names a subject area of this repository.
-- cap: 200
WITH placed AS (
       -- a report is placed on a tab by a reference on the page that resolved to it
       SELECT DISTINCT c.container_id AS tab, c.target_id AS report
       FROM dashboard_contents c
       JOIN dashboard_pages p ON p.row_id = c.container_id
       JOIN analyses a ON a.row_id = c.target_id),
     outside AS (
       -- a criteria block that names something the repository of this estate does not have
       SELECT DISTINCT k.analysis_id AS report, k.subject_area AS named
       FROM analysis_criteria k
       WHERE k.subject_area <> ''
         AND NOT EXISTS (SELECT 1 FROM report_lineage l JOIN presentation_subject_areas s ON s.row_id = l.subject_area_id
                         WHERE l.criteria_id = k.row_id))
SELECT o.named AS "named by the reports (as the catalog wrote it)",
       count(DISTINCT o.report) AS "reports",
       (SELECT count(DISTINCT p.tab) FROM placed p JOIN outside x ON x.report = p.report WHERE x.named = o.named) AS "tabs"
FROM outside o
GROUP BY o.named
ORDER BY o.named
