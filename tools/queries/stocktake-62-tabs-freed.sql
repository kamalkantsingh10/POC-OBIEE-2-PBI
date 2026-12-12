-- name: stocktake-62-tabs-freed
-- purpose: The tabs each step of the proposed order frees, with whatever else the tab's reports query that this repository does not have.
-- parameters: none
-- kind: stocktake
-- order: 62
-- title: Tabs each step frees
-- needs: no problem
-- note: A tab is freed at the step of the last subject area it depends on. A tab that also needs something this repository does not have is listed at its step all the same; the last column says what.
-- empty: No step frees a tab: no tab depends on a subject area of the repository.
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
       SELECT DISTINCT p.tab, u.area FROM placed p JOIN uses u ON u.report = p.report),
     outside AS (
       -- a criteria block that names something the repository of this estate does not have
       SELECT DISTINCT k.analysis_id AS report, k.subject_area AS named
       FROM analysis_criteria k
       WHERE k.subject_area <> ''
         AND NOT EXISTS (SELECT 1 FROM report_lineage l JOIN presentation_subject_areas s ON s.row_id = l.subject_area_id
                         WHERE l.criteria_id = k.row_id)),
     counted AS (
       SELECT s.row_id, s.name,
              (SELECT count(*) FROM tab_area t WHERE t.area = s.row_id) AS tabs,
              (SELECT count(*) FROM uses u WHERE u.area = s.row_id) AS reports
       FROM presentation_subject_areas s
       WHERE EXISTS (SELECT 1 FROM uses u WHERE u.area = s.row_id)),
     ranked AS (
       SELECT c.*, row_number() OVER (ORDER BY c.tabs DESC, c.name, c.row_id) AS step FROM counted c),
     freed AS (
       -- a tab is free at the step of the last of its subject areas
       SELECT t.tab, max(r.step) AS step FROM tab_area t JOIN ranked r ON r.row_id = t.area GROUP BY t.tab)
SELECT r.step AS "step", r.name AS "freed by subject area", coalesce((SELECT d.name FROM dashboards d WHERE d.row_id = p.dashboard_id), '(no dashboard lists this tab)') AS dashboard, p.name AS tab,
       (SELECT group_concat(named, '; ') FROM (SELECT DISTINCT o.named FROM placed x JOIN outside o ON o.report = x.report
                                               WHERE x.tab = p.row_id ORDER BY o.named)) AS "also needs (not in this repository)",
       p.row_id AS cite
FROM freed f
JOIN ranked r ON r.step = f.step
JOIN dashboard_pages p ON p.row_id = f.tab
ORDER BY r.step, p.dashboard_id = '', dashboard, p.dashboard_id, CASE WHEN p.position GLOB '[0-9]*' AND p.position NOT GLOB '*[^0-9]*' THEN CAST(p.position AS INTEGER) ELSE 2147483647 END, p.name, p.row_id
