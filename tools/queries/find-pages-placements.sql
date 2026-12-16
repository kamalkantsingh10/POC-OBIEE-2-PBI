-- name: find-pages-placements
-- purpose: Every place where a dashboard page holds a report: the page, the report the reference resolved to (empty when it did not), and the reference as written.
-- parameters: none
-- kind: find pages
-- order: 5
SELECT c.container_id AS page_ident,
       c.target_id AS report_ident,
       c.reference AS reference
FROM dashboard_contents c
WHERE substr(c.element, -9) = 'reportRef'
ORDER BY c.rowid
