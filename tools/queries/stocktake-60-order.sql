-- name: stocktake-60-order
-- purpose: The proposed order of work: the subject areas that some report uses, most depended-on first, each with the tabs it frees and the tabs free once it is done.
-- parameters: none
-- kind: stocktake
-- order: 60
-- title: Proposed order of work
-- needs: no problem
-- note: How the order is worked out: a report uses a subject area when one of its criteria blocks queries it; a tab depends on every subject area that a report placed on it uses; the subject areas that some report uses are put in order of the number of tabs that depend on them, most first, equal numbers by name; a tab is freed at the step of the last of its subject areas, that is when every subject area it depends on is done. It is a proposal: the operator fixes the order.
-- empty: No report uses a subject area of the repository, so there is nothing to put in order.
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
SELECT r.step AS "step", r.name AS "subject area", r.tabs AS "tabs that depend on it", r.reports AS "reports that depend on it",
       (SELECT count(*) FROM freed f WHERE f.step = r.step) AS "tabs it frees",
       (SELECT count(*) FROM freed f WHERE f.step <= r.step) AS "tabs free after it",
       r.row_id AS cite
FROM ranked r
ORDER BY r.step
