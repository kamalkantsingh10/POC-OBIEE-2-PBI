-- name: matches-pages-of-dashboard
-- purpose: The pages of one dashboard.
-- parameters: :ident the dashboard's row identifier
-- kind: check matches
-- order: 8
SELECT p.row_id AS page_ident
FROM dashboard_pages p
WHERE p.dashboard_id = :ident
ORDER BY p.rowid
