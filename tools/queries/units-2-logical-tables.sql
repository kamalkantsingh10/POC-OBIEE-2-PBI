-- name: units-2-logical-tables
-- purpose: One unit for each logical table that has a column here: the tables with a measure first, then the others, each group by row identifier.
-- parameters: none
-- kind: units
-- order: 20
SELECT 'table' AS unit_id,
       row_number() OVER (ORDER BY has_measure DESC, row_id) AS number,
       name,
       'logical_table' AS kind,
       'Logical table "' || replace(replace(name, char(13), ' '), char(10), ' ') || '"' AS title,
       row_id AS subject
FROM (SELECT t.row_id, t.name,
             EXISTS (SELECT 1 FROM logical_columns c WHERE c.table_id = t.row_id AND c.is_measure = 'true') AS has_measure
      FROM logical_tables t
      WHERE EXISTS (SELECT 1 FROM logical_columns c WHERE c.table_id = t.row_id))
ORDER BY number
