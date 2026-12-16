-- name: find-pages-reports
-- purpose: Every report, with its name and its catalog path.
-- parameters: none
-- kind: find pages
-- order: 3
SELECT r.row_id AS ident, r.name AS label, r.catalog_path AS path
FROM analyses r
ORDER BY r.rowid
