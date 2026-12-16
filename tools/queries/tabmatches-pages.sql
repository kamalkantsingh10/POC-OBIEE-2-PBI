-- name: tabmatches-pages
-- purpose: Every dashboard page: its name, its position, its dashboard (the words "no dashboard" when it belongs to none) and how many different reports of the Knowledge Base it places.
-- parameters: none
-- kind: tab matches
-- order: 1
SELECT p.row_id AS ident,
       p.name AS label,
       p.position AS position,
       p.catalog_path AS path,
       p.dashboard_id AS owner_ident,
       COALESCE(d.name, 'no dashboard') AS owner_label,
       (SELECT count(DISTINCT c.target_id)
          FROM dashboard_contents c
         WHERE (c.container_id = p.row_id OR substr(c.container_id, 1, length(p.row_id) + 1) = p.row_id || '#')
           AND c.target_id IN (SELECT row_id FROM analyses)) AS reports
FROM dashboard_pages p
LEFT JOIN dashboards d ON d.row_id = p.dashboard_id
ORDER BY COALESCE(d.name, 'no dashboard'), p.dashboard_id,
         CASE WHEN p.position GLOB '[0-9]*' AND p.position NOT GLOB '*[^0-9]*' THEN CAST(p.position AS INTEGER) ELSE 2147483647 END,
         p.rowid
