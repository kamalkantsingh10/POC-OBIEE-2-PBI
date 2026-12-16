-- name: find-columns
-- purpose: Every column users see, with its table, its subject area, and the logical column behind it with that column's table and formulas.
-- parameters: :area a subject area's exact name, or the empty text for every subject area
-- kind: find columns
-- order: 2
SELECT c.row_id AS ident,
       c.name AS label,
       COALESCE(t.name, '') AS container,
       COALESCE(a.name, '') AS area,
       c.logical_column_id AS logical_ident,
       CASE WHEN l.row_id IS NULL THEN 0 ELSE 1 END AS logical_known,
       COALESCE(l.name, '') AS logical_label,
       COALESCE(lt.name, '') AS logical_container,
       COALESCE(l.is_measure, '') AS measure,
       COALESCE(l.derived_expr_text_desc, '') AS formula,
       COALESCE(l.derived_expr_refs, '') AS formula_names,
       COALESCE(l.derived_expr_text, '') AS formula_template,
       COALESCE(l.mapping_expr_text_desc, '') AS kept_definition
FROM presentation_columns c
LEFT JOIN presentation_tables t ON t.row_id = c.table_id
LEFT JOIN presentation_subject_areas a ON a.row_id = t.subject_area_id
LEFT JOIN logical_columns l ON l.row_id = c.logical_column_id
LEFT JOIN logical_tables lt ON lt.row_id = l.table_id
WHERE :area = '' OR COALESCE(a.name, '') = :area
ORDER BY c.rowid
