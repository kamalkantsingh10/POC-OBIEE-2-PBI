-- name: used-20-tabs
-- purpose: The tabs the start came from: each dashboard page that places a report with a column linked to the subject area.
-- parameters: none
-- kind: used
-- order: 20
-- folder: dashboard, tab
-- note: The folder is where the tab's own documents are kept, under artifacts/dashboards. A page no dashboard lists has the dashboard "no dashboard".
-- empty: None: no dashboard page places a report with a column linked to this subject area.
WITH mine AS (
       SELECT DISTINCT l.analysis_id AS report, l.presentation_column_id AS col
       FROM report_lineage l
       JOIN kb_used_start s ON s."table" = 'presentation_columns' AND s.row_id = l.presentation_column_id
       WHERE l.resolution IN ('exact', 'case_normalised', 'alias')),
     placed AS (
       SELECT DISTINCT c.container_id AS tab, c.target_id AS report
       FROM dashboard_contents c JOIN dashboard_pages p ON p.row_id = c.container_id
       WHERE c.target_id IN (SELECT report FROM mine))
SELECT coalesce(d.name, 'no dashboard') AS dashboard, p.name AS tab,
       (SELECT count(*) FROM placed x WHERE x.tab = p.row_id) AS "reports on it that use the subject area",
       (SELECT count(DISTINCT m.col) FROM placed x JOIN mine m ON m.report = x.report WHERE x.tab = p.row_id) AS "presentation columns they use",
       p.row_id AS cite
FROM dashboard_pages p
LEFT JOIN dashboards d ON d.row_id = p.dashboard_id
WHERE p.row_id IN (SELECT tab FROM placed)
ORDER BY coalesce(d.name, 'no dashboard'), p.dashboard_id,
         CASE WHEN p.position GLOB '[0-9]*' AND p.position NOT GLOB '*[^0-9]*' THEN CAST(p.position AS INTEGER) ELSE 2147483647 END,
         p.name, p.row_id
