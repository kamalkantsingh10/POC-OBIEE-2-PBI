-- name: unit-physical-table-02-definitions
-- purpose: What the table is in the database: for a table that is a query its SQL, otherwise the name of its object, per database type.
-- parameters: :subject the row identifier of the physical table
-- kind: unit physical_table
-- order: 20
-- empty: Not recorded: no SQL and no separate object name. The repository knows the table only by the name above.
-- verbatim: text
SELECT CASE WHEN t.table_type = 'select' THEN 'its SQL' ELSE 'its object in the database' END AS "what",
       coalesce(nullif(d.database, ''), '(empty)') AS "for database type",
       d.text AS "text",
       d.row_id AS cite,
       'physical_table_definitions' AS required
FROM physical_table_definitions d
LEFT JOIN physical_tables t ON t.row_id = d.table_id
WHERE d.table_id = :subject
ORDER BY d.row_id
