-- name: unit-saved-filters-01-filters
-- purpose: Saved filters the reports use: under each its conditions. The conditions are a tree: a deeper line is inside the line above it.
-- parameters: none
-- kind: unit saved_filters
-- order: 10
-- verbatim: catalog path, refers to, text
SELECT depth, "saved filter", "catalog path", "calls a database function directly (EVALUATE)", "conditions",
       "condition: operator", "expression type", "refers to", "reference", "refers to object", "text",
       cite
FROM (
  SELECT s.row_id AS saved, 0 AS section, 0 AS n1, '' AS s1, 0 AS depth,
         s.name AS "saved filter", s.catalog_path AS "catalog path",
         CASE WHEN s.uses_eval = 'true' THEN 'yes' END AS "calls a database function directly (EVALUATE)",
         CASE WHEN NOT EXISTS (SELECT 1 FROM analysis_filters f WHERE f.owner_id = s.row_id) THEN 'it holds no condition' END AS "conditions",
         NULL AS "condition: operator", NULL AS "expression type", NULL AS "refers to", NULL AS "reference", NULL AS "refers to object", NULL AS "text",
         s.row_id AS cite
  FROM saved_filters s
  UNION ALL
  SELECT f.owner_id, 1,
         CASE WHEN f.position GLOB '[0-9]*' AND f.position NOT GLOB '*[^0-9]*' THEN CAST(f.position AS INTEGER) ELSE 2147483647 END, f.row_id,
         1 + CASE WHEN CAST(f.depth AS INTEGER) > 12 THEN 12 WHEN f.depth GLOB '[0-9]*' THEN CAST(f.depth AS INTEGER) ELSE 12 END,
         NULL, NULL, CASE WHEN f.uses_eval = 'true' THEN 'yes' END, NULL,
         coalesce(nullif(f.op, ''), '(none)'),
         nullif(f.expr_type, ''),
         nullif(f.reference, ''),
         CASE WHEN f.reference <> '' THEN coalesce(nullif(f.resolution, ''), 'not recorded') END,
         CASE WHEN f.target_id <> ''
              THEN coalesce((SELECT 'saved filter "' || s.name || '"' FROM saved_filters s WHERE s.row_id = f.target_id),
                            (SELECT 'presentation column "' || coalesce((SELECT t.name FROM presentation_tables t WHERE t.row_id = p.table_id), p.table_id) || '"."' || p.name || '"'
                             FROM presentation_columns p WHERE p.row_id = f.target_id),
                            f.target_id) END,
         CASE WHEN trim(f.expr_text, char(9, 10, 11, 12, 13, 28, 29, 30, 31, 32, 133, 160)) <> '' THEN f.expr_text END,
         f.row_id
  FROM analysis_filters f
  WHERE f.owner_id IN (SELECT row_id FROM saved_filters))
ORDER BY saved, section, n1, s1
