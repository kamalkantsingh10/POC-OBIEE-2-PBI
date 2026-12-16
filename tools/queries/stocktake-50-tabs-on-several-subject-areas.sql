-- name: stocktake-50-tabs-on-several-subject-areas
-- purpose: The tabs that draw on more than one subject area: such a tab can be migrated only when all of them are done.
-- parameters: none
-- kind: stocktake
-- order: 50
-- title: Tabs that draw on more than one subject area
-- needs: no problem
-- empty: No tab draws on more than one subject area.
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
SELECT coalesce((SELECT d.name FROM dashboards d WHERE d.row_id = p.dashboard_id), '(no dashboard lists this tab)') AS dashboard, p.name AS tab,
       (SELECT count(*) FROM tab_area t WHERE t.tab = p.row_id) AS "subject areas",
       (SELECT group_concat(name, '; ') FROM (SELECT s.name FROM tab_area t JOIN presentation_subject_areas s ON s.row_id = t.area
                                              WHERE t.tab = p.row_id ORDER BY s.name, s.row_id)) AS "which",
       p.row_id AS cite
FROM dashboard_pages p
WHERE (SELECT count(*) FROM tab_area t WHERE t.tab = p.row_id) > 1
ORDER BY p.dashboard_id = '', dashboard, p.dashboard_id, CASE WHEN p.position GLOB '[0-9]*' AND p.position NOT GLOB '*[^0-9]*' THEN CAST(p.position AS INTEGER) ELSE 2147483647 END, p.name, p.row_id
