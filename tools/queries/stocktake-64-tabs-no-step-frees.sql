-- name: stocktake-64-tabs-no-step-frees
-- purpose: The tabs that depend on no subject area of the repository, so that no step of the order frees them, each with the reason.
-- parameters: none
-- kind: stocktake
-- order: 64
-- title: Tabs no step frees
-- needs: no problem
-- empty: Every tab depends on at least one subject area of the repository.
-- cap: 200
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
       CASE WHEN NOT EXISTS (SELECT 1 FROM placed x WHERE x.tab = p.row_id)
                 AND EXISTS (SELECT 1 FROM dashboard_contents c WHERE c.container_id = p.row_id AND c.element LIKE '%}reportRef' AND NOT EXISTS (SELECT 1 FROM analyses a WHERE a.row_id = c.target_id))
            THEN 'its references to reports lead to no report of this Knowledge Base, so what it uses is not known'
            WHEN NOT EXISTS (SELECT 1 FROM placed x WHERE x.tab = p.row_id) THEN 'no report is placed on it'
            ELSE 'its reports use no subject area of this repository' END AS "why",
       (SELECT count(*) FROM placed x WHERE x.tab = p.row_id) AS "reports placed",
       p.row_id AS cite
FROM dashboard_pages p
WHERE NOT EXISTS (SELECT 1 FROM tab_area t WHERE t.tab = p.row_id)
ORDER BY p.dashboard_id = '', dashboard, p.dashboard_id, CASE WHEN p.position GLOB '[0-9]*' AND p.position NOT GLOB '*[^0-9]*' THEN CAST(p.position AS INTEGER) ELSE 2147483647 END, p.name, p.row_id
