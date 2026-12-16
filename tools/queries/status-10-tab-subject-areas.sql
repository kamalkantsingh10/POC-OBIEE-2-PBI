-- name: status-10-tab-subject-areas
-- purpose: Every pair of a tab and a subject area it depends on: a tab depends on every subject area that a report placed on it uses, as the stocktake works it out.
-- parameters: none
-- kind: status
-- order: 10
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
       JOIN presentation_subject_areas s ON s.row_id = l.subject_area_id)
SELECT DISTINCT p.tab AS tab, u.area AS area
FROM placed p
JOIN uses u ON u.report = p.report
ORDER BY p.tab, u.area
