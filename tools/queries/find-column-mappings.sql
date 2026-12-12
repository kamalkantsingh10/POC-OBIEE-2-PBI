-- name: find-column-mappings
-- purpose: Every mapping of a logical column from the database: the logical column and the two expressions of the mapping.
-- parameters: none
-- kind: find columns
-- order: 4
SELECT m.logical_column_id AS logical_ident,
       m.row_id AS ident,
       m.logical_expr_text_desc AS logical_formula,
       m.physical_expr_text_desc AS database_formula
FROM lts_column_map m
ORDER BY m.rowid
