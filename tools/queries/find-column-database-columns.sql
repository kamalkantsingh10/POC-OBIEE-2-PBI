-- name: find-column-database-columns
-- purpose: The paths from one column users see down to the database: one row a path, with the database column it ends at (empty when it ends at none).
-- parameters: :column the row identifier of the column users see
-- kind: find columns
-- order: 5
SELECT p.physical_column_id AS database_ident
FROM lineage p
WHERE p.presentation_column_id = :column
ORDER BY p.rowid
