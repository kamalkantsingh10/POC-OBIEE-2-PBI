-- name: stocktake-30-tabs
-- purpose: Every dashboard and every tab, in the order of the dashboard, with the number of reports placed on the tab, the number of references to a report that lead to no report of this Knowledge Base, and the subject areas those reports use.
-- parameters: none
-- kind: stocktake
-- order: 30
-- title: Dashboards and tabs
-- note: A tab is a page of a dashboard. The dashboard of a tab is the one whose reference to the page resolved; a page no dashboard refers to is listed last. A reference that did not resolve, or that resolved to something not extracted as a report, still places a report on the tab: what that report uses is not known.
-- empty: No dashboard and no tab was extracted.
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
SELECT dashboard, tab, "reports placed", "report references that lead to no report here", "subject areas", cite
FROM (
  SELECT coalesce((SELECT d.name FROM dashboards d WHERE d.row_id = p.dashboard_id), '(no dashboard lists this tab)') AS dashboard, 1 AS level, CASE WHEN p.position GLOB '[0-9]*' AND p.position NOT GLOB '*[^0-9]*' THEN CAST(p.position AS INTEGER) ELSE 2147483647 END AS place, p.name AS tab,
         (SELECT count(*) FROM placed x WHERE x.tab = p.row_id) AS "reports placed",
         (SELECT count(*) FROM dashboard_contents c WHERE c.container_id = p.row_id AND c.element LIKE '%}reportRef' AND NOT EXISTS (SELECT 1 FROM analyses a WHERE a.row_id = c.target_id)) AS "report references that lead to no report here",
         coalesce((SELECT group_concat(name, '; ') FROM (SELECT s.name FROM tab_area t JOIN presentation_subject_areas s ON s.row_id = t.area
                                                         WHERE t.tab = p.row_id ORDER BY s.name, s.row_id)), 'none') AS "subject areas",
         p.row_id AS cite, p.dashboard_id AS dash
  FROM dashboard_pages p
  UNION ALL
  SELECT d.name, 0, 0, '(the dashboard has no tab in this Knowledge Base)', NULL, NULL, NULL, d.row_id, d.row_id
  FROM dashboards d
  WHERE NOT EXISTS (SELECT 1 FROM dashboard_pages p WHERE p.dashboard_id = d.row_id))
ORDER BY dash = '', dashboard, dash, level, place, tab, cite
