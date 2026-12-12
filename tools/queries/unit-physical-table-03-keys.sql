-- name: unit-physical-table-03-keys
-- purpose: The keys the repository declares for the table. The repository does not say whether a physical key is the primary key.
-- parameters: :subject the row identifier of the physical table
-- kind: unit physical_table
-- order: 30
-- empty: Keys: not recorded. The repository declares no key for this table, so nothing in the repository says which column(s) identify a row.
SELECT k.name AS "key",
       coalesce((SELECT group_concat(said, ', ')
                 FROM (SELECT CASE WHEN l.value = '' THEN 'a column that did not resolve'
                                   ELSE coalesce((SELECT '"' || c.name || '"' FROM physical_columns c WHERE c.row_id = l.value), '(a column that is not in this subject area''s database)') END AS said
                       FROM physical_keys__columns l WHERE l.row_id = k.row_id
                       ORDER BY CAST(l.position AS INTEGER))), 'none recorded') AS "made of column(s)",
       (SELECT count(*) FROM physical_joins j
        WHERE j.table2_id = k.table_id AND j.kind = 'foreign_key' AND k.columns <> '' AND j.referenced_columns = k.columns) AS "foreign keys of this subject area that point at exactly these column(s)",
       k.row_id AS cite,
       'physical_keys' AS required
FROM physical_keys k
WHERE k.table_id = :subject
ORDER BY k.row_id
