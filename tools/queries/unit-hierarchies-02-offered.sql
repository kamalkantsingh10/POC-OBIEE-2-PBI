-- name: unit-hierarchies-02-offered
-- purpose: Hierarchies offered to report authors: under each its presentation levels, and under a level the columns it shows. A dimension above that is not named here is not offered to report authors in this subject area.
-- parameters: none
-- kind: unit hierarchies
-- order: 20
-- empty: No hierarchy is offered to report authors in this subject area.
SELECT depth, "hierarchy", "in presentation table", "of dimension", "levels", "shown by column",
       "presentation level", "name", "logical level", "shows column",
       cite, required
FROM (
  SELECT coalesce(nullif(h.dimension_id, ''), '~') AS dim, h.row_id AS hier, 0 AS n1, '' AS s2, 0 AS n3, '' AS s4, 0 AS depth,
         h.name AS "hierarchy",
         coalesce((SELECT t.name FROM presentation_tables t WHERE t.row_id = h.table_id), h.table_id) AS "in presentation table",
         coalesce((SELECT d.name FROM logical_dimensions d WHERE d.row_id = h.dimension_id),
                  '(a dimension that is not in this subject area''s database)') AS "of dimension",
         h.level_count AS "levels",
         (SELECT c.name FROM presentation_columns c WHERE c.row_id = h.display_column_id AND h.display_column_id <> '') AS "shown by column",
         NULL AS "presentation level", NULL AS "name", NULL AS "logical level", NULL AS "shows column",
         h.row_id AS cite, 'presentation_hierarchies' AS required
  FROM presentation_hierarchies h
  UNION ALL
  SELECT coalesce(nullif(h.dimension_id, ''), '~'), h.row_id,
         CASE WHEN l.position GLOB '[0-9]*' AND l.position NOT GLOB '*[^0-9]*' THEN CAST(l.position AS INTEGER) ELSE 2147483647 END, l.row_id, 0, '', 1,
         NULL, NULL, NULL, NULL, NULL,
         l.position, l.name,
         CASE WHEN l.logical_level_id <> '' THEN coalesce((SELECT o.name FROM logical_levels o WHERE o.row_id = l.logical_level_id), l.logical_level_id) END,
         NULL,
         l.row_id, NULL
  FROM presentation_levels l JOIN presentation_hierarchies h ON h.row_id = l.hierarchy_id
  UNION ALL
  SELECT coalesce(nullif(h.dimension_id, ''), '~'), h.row_id,
         CASE WHEN l.position GLOB '[0-9]*' AND l.position NOT GLOB '*[^0-9]*' THEN CAST(l.position AS INTEGER) ELSE 2147483647 END, l.row_id,
         CASE WHEN x.position GLOB '[0-9]*' AND x.position NOT GLOB '*[^0-9]*' THEN CAST(x.position AS INTEGER) ELSE 2147483647 END, x.row_id, 2,
         NULL, NULL, NULL, NULL, NULL,
         NULL, NULL, NULL,
         coalesce((SELECT c.name FROM presentation_columns c WHERE c.row_id = x.presentation_column_id), x.presentation_column_id),
         x.row_id, NULL
  FROM presentation_level_columns x
  JOIN presentation_levels l ON l.row_id = x.level_id
  JOIN presentation_hierarchies h ON h.row_id = l.hierarchy_id)
ORDER BY dim, hier, n1, s2, n3, s4
