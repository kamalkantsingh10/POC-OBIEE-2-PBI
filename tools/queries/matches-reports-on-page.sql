-- name: matches-reports-on-page
-- purpose: The reports placed on one dashboard page, directly or inside one of its parts (a part's identifier is the page's, then #).
-- parameters: :page the dashboard page's row identifier
-- kind: check matches
-- order: 9
SELECT DISTINCT c.target_id AS report_ident
FROM dashboard_contents c
WHERE (c.container_id = :page OR substr(c.container_id, 1, length(:page) + 1) = :page || '#')
  AND c.target_id IN (SELECT row_id FROM analyses)
