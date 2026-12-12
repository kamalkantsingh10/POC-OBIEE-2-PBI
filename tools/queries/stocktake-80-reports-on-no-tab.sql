-- name: stocktake-80-reports-on-no-tab
-- purpose: The reports no dashboard places: no reference on any tab resolved to them.
-- parameters: none
-- kind: stocktake
-- order: 80
-- title: Reports no dashboard places
-- note: A report can be opened from its folder without being on a dashboard, and a reference that did not resolve may be to one of these: the first section counts such references.
-- empty: Every report is placed on at least one tab.
-- cap: 200
SELECT a.name AS report, a.catalog_path AS "catalog path",
       coalesce((SELECT group_concat(name, '; ') FROM (SELECT DISTINCT s.name FROM report_lineage l JOIN presentation_subject_areas s ON s.row_id = l.subject_area_id
                                                       WHERE l.analysis_id = a.row_id ORDER BY s.name)), 'none') AS "subject areas",
       a.row_id AS cite
FROM analyses a
WHERE NOT EXISTS (SELECT 1 FROM dashboard_contents c JOIN dashboard_pages p ON p.row_id = c.container_id WHERE c.target_id = a.row_id)
ORDER BY a.catalog_path, a.row_id
