-- name: unit-physical-table-01-table
-- purpose: The physical table, as the repository knows it.
-- parameters: :subject the row identifier of the physical table
-- kind: unit physical_table
-- order: 10
-- verbatim: description in the repository
SELECT t.name AS "physical table",
       t.container AS "in (its containers in the repository, outermost first; usually database and schema)",
       t.table_type || CASE WHEN t.table_type = 'select' THEN ' (not a database table: it is a query kept in the repository)' ELSE '' END AS "type",
       CASE WHEN t.source_table_id = '' THEN 'no'
            ELSE '"' || coalesce((SELECT a.name FROM physical_tables a WHERE a.row_id = t.source_table_id), t.source_table_id)
                 || '" (another name for it in the repository; an alias is not a table of its own in the database)' END AS "an alias of physical table",
       nullif(t.description, '') AS "description in the repository",
       CASE WHEN t.member_key_column_id <> '' OR t.parent_key_column_id <> '' OR t.distance_column_id <> '' OR t.leaf_column_id <> ''
            THEN 'one row per member and ancestor. Member column: '
                 || CASE WHEN t.member_key_column_id = '' THEN 'not recorded' ELSE coalesce((SELECT '"' || c.name || '"' FROM physical_columns c WHERE c.row_id = t.member_key_column_id), '(not in this subject area''s database)') END
                 || '; parent (ancestor) column: '
                 || CASE WHEN t.parent_key_column_id = '' THEN 'not recorded' ELSE coalesce((SELECT '"' || c.name || '"' FROM physical_columns c WHERE c.row_id = t.parent_key_column_id), '(not in this subject area''s database)') END
                 || '; distance column (steps between the two): '
                 || CASE WHEN t.distance_column_id = '' THEN 'not recorded' ELSE coalesce((SELECT '"' || c.name || '"' FROM physical_columns c WHERE c.row_id = t.distance_column_id), '(not in this subject area''s database)') END
                 || '; leaf-flag column: '
                 || CASE WHEN t.leaf_column_id = '' THEN 'not recorded' ELSE coalesce((SELECT '"' || c.name || '"' FROM physical_columns c WHERE c.row_id = t.leaf_column_id), '(not in this subject area''s database)') END
       END AS "it is the relationship table of a parent-child hierarchy",
       (SELECT count(*) FROM physical_columns c WHERE c.table_id = t.row_id) AS "columns the repository lists for it (counted)",
       (SELECT count(*) FROM physical_columns c WHERE c.table_id = t.row_id
          AND (EXISTS (SELECT 1 FROM lts_column_map m WHERE m.physical_column_id = c.row_id AND m.logical_column_id <> '')
               OR EXISTS (SELECT 1 FROM lts_column_map__physical_expr_refs r JOIN lts_column_map m ON m.row_id = r.row_id
                          WHERE r.value = c.row_id AND m.logical_column_id <> ''))) AS "of which mapped by a logical column of this subject area",
       (SELECT count(*) FROM physical_keys k WHERE k.table_id = t.row_id) AS "keys",
       t.row_id AS cite,
       'physical_tables' AS required
FROM physical_tables t
WHERE t.row_id = :subject
