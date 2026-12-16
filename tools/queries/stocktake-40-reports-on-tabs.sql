-- name: stocktake-40-reports-on-tabs
-- purpose: Every report placed on a tab, tab by tab, with the subject areas the report uses and whatever else it queries that this repository does not have.
-- parameters: none
-- kind: stocktake
-- order: 40
-- title: Reports placed on each tab
-- note: A report placed twice on a tab is listed once. A tab with no report placed on it has no row here; the section before lists it with 0.
-- empty: No report is placed on a tab.
WITH placed AS (
       -- a report is placed on a tab by a reference on the page that resolved to it
       SELECT DISTINCT c.container_id AS tab, c.target_id AS report
       FROM dashboard_contents c
       JOIN dashboard_pages p ON p.row_id = c.container_id
       JOIN analyses a ON a.row_id = c.target_id),
     uses AS (
       -- a report uses a subject area when one of its criteria blocks queries it
       SELECT DISTINCT l.analysis_id AS report, l.subject_area_id AS area
       FROM report_lineage l
       JOIN presentation_subject_areas s ON s.row_id = l.subject_area_id),
     outside AS (
       -- a criteria block that names something the repository of this estate does not have
       SELECT DISTINCT k.analysis_id AS report, k.subject_area AS named
       FROM analysis_criteria k
       WHERE k.subject_area <> ''
         AND NOT EXISTS (SELECT 1 FROM report_lineage l JOIN presentation_subject_areas s ON s.row_id = l.subject_area_id
                         WHERE l.criteria_id = k.row_id))
SELECT coalesce((SELECT d.name FROM dashboards d WHERE d.row_id = p.dashboard_id), '(no dashboard lists this tab)') AS dashboard, p.name AS tab, a.name AS report,
       coalesce((SELECT group_concat(name, '; ') FROM (SELECT s.name FROM uses u JOIN presentation_subject_areas s ON s.row_id = u.area
                                                       WHERE u.report = a.row_id ORDER BY s.name, s.row_id)), 'none') AS "subject areas",
       (SELECT group_concat(named, '; ') FROM (SELECT o.named FROM outside o WHERE o.report = a.row_id ORDER BY o.named)) AS "also queries (not in this repository)",
       a.row_id AS cite
FROM placed x
JOIN dashboard_pages p ON p.row_id = x.tab
JOIN analyses a ON a.row_id = x.report
ORDER BY p.dashboard_id = '', dashboard, p.dashboard_id, CASE WHEN p.position GLOB '[0-9]*' AND p.position NOT GLOB '*[^0-9]*' THEN CAST(p.position AS INTEGER) ELSE 2147483647 END, p.name, p.row_id, a.name, a.row_id
