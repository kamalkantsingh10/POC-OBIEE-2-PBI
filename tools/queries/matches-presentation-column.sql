-- name: matches-presentation-column
-- purpose: One presentation column: its logical column (empty when it has none) and how many of its lineage paths end at a database column.
-- parameters: :ident the presentation column's row identifier
-- kind: check matches
-- order: 3
SELECT p.logical_column_id AS logical_ident,
       (SELECT count(*) FROM lineage l
         WHERE l.presentation_column_id = p.row_id AND l.physical_column_id <> '') AS database_paths
FROM presentation_columns p
WHERE p.row_id = :ident
ORDER BY p.rowid DESC
LIMIT 1
