-- name: stocktake-20-subject-areas
-- purpose: Every subject area of the repository, with the number of tabs and of reports that depend on it, how many of those reports no tab places, and how many report columns are linked to its presentation columns.
-- parameters: none
-- kind: stocktake
-- order: 20
-- title: Subject areas, and what depends on each
-- note: A report depends on a subject area when one of its criteria blocks queries it, whether or not its columns could be linked. A tab depends on every subject area that a report placed on it uses.
-- empty: The repository of this Knowledge Base has no subject area.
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
     tab_area AS (
       SELECT DISTINCT p.tab, u.area FROM placed p JOIN uses u ON u.report = p.report)
SELECT s.name AS "subject area",
       (SELECT count(*) FROM tab_area t WHERE t.area = s.row_id) AS "tabs",
       (SELECT count(*) FROM uses u WHERE u.area = s.row_id) AS "reports",
       (SELECT count(*) FROM uses u WHERE u.area = s.row_id AND NOT EXISTS (SELECT 1 FROM placed p WHERE p.report = u.report)) AS "reports on no tab",
       (SELECT count(*) FROM report_lineage l WHERE l.subject_area_id = s.row_id AND l.resolution IN ('exact', 'case_normalised', 'alias')) AS "linked report columns",
       s.row_id AS cite
FROM presentation_subject_areas s
ORDER BY s.name, s.row_id
