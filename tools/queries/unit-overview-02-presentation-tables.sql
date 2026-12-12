-- name: unit-overview-02-presentation-tables
-- purpose: Presentation tables: what report authors see, each with the logical tables behind its columns.
-- parameters: none
-- kind: unit overview
-- order: 20
-- empty: The subject area has no presentation table.
-- verbatim: name shown to users (display name), other names (aliases)
SELECT t.name AS "presentation table",
       (SELECT count(*) FROM presentation_columns c WHERE c.table_id = t.row_id) AS columns,
       coalesce((SELECT group_concat(name, ', ')
                 FROM (SELECT DISTINCT '"' || lt.name || '"' AS name
                       FROM presentation_columns c
                       JOIN logical_columns lc ON lc.row_id = c.logical_column_id
                       JOIN logical_tables lt ON lt.row_id = lc.table_id
                       WHERE c.table_id = t.row_id
                       ORDER BY lt.row_id)), 'none') AS "logical tables behind it",
       nullif(t.display_name, '') AS "name shown to users (display name)",
       nullif(t.aliases, '') AS "other names (aliases)",
       t.row_id AS cite,
       'presentation_tables' AS required
FROM presentation_tables t
WHERE t.subject_area_id = (SELECT value FROM manifest WHERE key = 'subject_area_id')
ORDER BY t.row_id
