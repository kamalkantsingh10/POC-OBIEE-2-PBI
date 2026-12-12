-- name: matches-logical-column
-- purpose: One logical column: how many table sources map it from a database column, whether it exists, its formula and the rows the formula refers to (one to a line).
-- parameters: :ident the logical column's row identifier
-- kind: check matches
-- order: 4
SELECT (SELECT count(*) FROM lts_column_map m
         WHERE m.logical_column_id = :ident AND m.physical_column_id <> '') AS database_mappings,
       (SELECT count(*) FROM logical_columns c WHERE c.row_id = :ident) AS found,
       (SELECT c.derived_expr_text FROM logical_columns c WHERE c.row_id = :ident ORDER BY c.rowid DESC LIMIT 1) AS formula,
       (SELECT c.derived_expr_refs FROM logical_columns c WHERE c.row_id = :ident ORDER BY c.rowid DESC LIMIT 1) AS formula_idents
