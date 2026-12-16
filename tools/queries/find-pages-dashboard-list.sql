-- name: find-pages-dashboard-list
-- purpose: Every dashboard, with its name and its catalog path.
-- parameters: none
-- kind: find pages
-- order: 1
SELECT d.row_id AS ident, d.name AS label, d.catalog_path AS path
FROM dashboards d
ORDER BY d.rowid
