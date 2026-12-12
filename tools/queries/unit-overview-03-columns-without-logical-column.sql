-- name: unit-overview-03-columns-without-logical-column
-- purpose: Presentation columns whose logical column is not recorded or is not in this subject area's database. No logical-table unit describes them.
-- parameters: none
-- kind: unit overview
-- order: 30
SELECT '"' || t.name || '"."' || c.name || '"' AS "presentation column",
       CASE WHEN c.logical_column_id = '' THEN 'not recorded' ELSE 'not in this subject area''s database' END AS "its logical column",
       c.row_id AS cite,
       'presentation_columns' AS required
FROM presentation_columns c
JOIN presentation_tables t ON t.row_id = c.table_id
WHERE t.subject_area_id = (SELECT value FROM manifest WHERE key = 'subject_area_id')
  AND NOT EXISTS (SELECT 1 FROM logical_columns lc JOIN logical_tables lt ON lt.row_id = lc.table_id
                  WHERE lc.row_id = c.logical_column_id)
ORDER BY t.row_id, c.row_id
