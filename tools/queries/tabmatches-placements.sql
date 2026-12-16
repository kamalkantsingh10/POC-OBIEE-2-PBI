-- name: tabmatches-placements
-- purpose: What one dashboard page places, directly or inside one of its parts (a part's identifier is the page's, then #), in the page's order: a report of the Knowledge Base, a reference to a report that is not in it, a dashboard prompt, or something else.
-- parameters: :page the dashboard page's row identifier
-- kind: tab matches
-- order: 2
SELECT c.row_id AS ident,
       CASE WHEN a.row_id IS NOT NULL THEN 'report'
            WHEN substr(c.element, -9) = 'reportRef' THEN 'report not found'
            WHEN substr(c.element, -16) = 'globalFilterView' THEN 'dashboard prompt'
            ELSE 'other' END AS what,
       c.reference AS reference,
       c.resolution AS outcome,
       COALESCE(a.row_id, '') AS report_ident,
       COALESCE(a.name, '') AS report_label,
       COALESCE(a.catalog_path, '') AS report_path
FROM dashboard_contents c
LEFT JOIN analyses a ON a.row_id = c.target_id AND c.target_id <> ''
WHERE c.container_id = :page OR substr(c.container_id, 1, length(:page) + 1) = :page || '#'
ORDER BY c.container_id,
         CASE WHEN c.position GLOB '[0-9]*' AND c.position NOT GLOB '*[^0-9]*' THEN CAST(c.position AS INTEGER) ELSE 2147483647 END,
         c.rowid
