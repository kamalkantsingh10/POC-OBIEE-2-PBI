-- name: unit-logical-table-02-keys
-- purpose: The keys of the logical table.
-- parameters: :subject the row identifier of the logical table
-- kind: unit logical_table
-- order: 20
-- empty: Keys: not recorded. The repository declares no key for this logical table.
SELECT k.name AS "key",
       coalesce(nullif(k.is_primary, ''), 'not recorded') AS "marked as primary key",
       coalesce((SELECT group_concat(said, ', ')
                 FROM (SELECT CASE WHEN l.value = '' THEN '(a column that did not resolve)'
                                   WHEN c.row_id IS NULL THEN '(a column that is not in this subject area''s database)'
                                   WHEN c.table_id = :subject THEN '"' || c.name || '"'
                                   ELSE '"' || coalesce((SELECT t.name FROM logical_tables t WHERE t.row_id = c.table_id), c.table_id) || '"."' || c.name || '"' END AS said
                       FROM logical_keys__columns l LEFT JOIN logical_columns c ON c.row_id = l.value
                       WHERE l.row_id = k.row_id
                       ORDER BY CAST(l.position AS INTEGER))), 'none recorded') AS "made of column(s)",
       k.row_id AS cite,
       'logical_keys' AS required
FROM logical_keys k
WHERE k.logical_table_id = :subject
ORDER BY k.row_id
