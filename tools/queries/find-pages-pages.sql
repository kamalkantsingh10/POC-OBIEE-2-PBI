-- name: find-pages-pages
-- purpose: Every dashboard page, with its name, its catalog path, its position, and its dashboard.
-- parameters: none
-- kind: find pages
-- order: 2
SELECT p.row_id AS ident,
       p.name AS label,
       p.catalog_path AS path,
       p.dashboard_id AS owner_ident,
       COALESCE(d.name, '') AS owner_label,
       p.position AS position
FROM dashboard_pages p
LEFT JOIN dashboards d ON d.row_id = p.dashboard_id
ORDER BY p.rowid
