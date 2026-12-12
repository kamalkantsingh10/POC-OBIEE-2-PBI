-- name: units-3-physical-tables
-- purpose: One unit for each physical table, by row identifier.
-- parameters: none
-- kind: units
-- order: 30
SELECT 'dbtable' AS unit_id,
       row_number() OVER (ORDER BY row_id) AS number,
       name,
       'physical_table' AS kind,
       'Physical table "' || replace(replace(name, char(13), ' '), char(10), ' ') || '"' AS title,
       row_id AS subject
FROM physical_tables
ORDER BY number
