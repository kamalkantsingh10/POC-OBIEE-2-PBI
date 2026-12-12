-- name: unit-physical-table-06-columns
-- purpose: The columns of the table, in the order the repository lists them.
-- parameters: :subject the row identifier of the physical table
-- kind: unit physical_table
-- order: 60
-- empty: The repository lists no column for this table.
-- note: A precision (length), scale (digits after the decimal point) or external name that is not printed is not recorded; that does not mean 0 or no. Nullable "not stated": the export writes nullable only as true, never as false, so the column is most likely not nullable, but neither the file nor the repository proves the constraint in the database.
-- verbatim: external name
SELECT coalesce(nullif(c.position, ''), 'not recorded') AS "column",
       c.name AS "name",
       coalesce(nullif(c.data_type, ''), 'not recorded') AS "type",
       nullif(c.precision, '') AS "precision",
       nullif(c.scale, '') AS "scale",
       CASE WHEN c.nullable = '' THEN 'not stated' ELSE c.nullable END AS "nullable",
       nullif(c.external_name, '') AS "external name",
       CASE WHEN c.special_type NOT IN ('', 'none') THEN c.special_type END AS "special type",
       CASE WHEN c.source_column_id <> ''
            THEN coalesce((SELECT '"' || coalesce((SELECT t.name FROM physical_tables t WHERE t.row_id = o.table_id), o.table_id) || '"."' || o.name || '"'
                           FROM physical_columns o WHERE o.row_id = c.source_column_id), '(a column that is not in this subject area''s database)') END AS "stands for column of the aliased table",
       coalesce((SELECT group_concat(said, ', ')
                 FROM (SELECT DISTINCT coalesce((SELECT '"' || coalesce((SELECT t.name FROM logical_tables t WHERE t.row_id = lc.table_id), lc.table_id) || '"."' || lc.name || '"'
                                                 FROM logical_columns lc WHERE lc.row_id = u.logical_column_id), '(a column that is not in this subject area''s database)') AS said
                       FROM (SELECT m.logical_column_id, m.row_id FROM lts_column_map m WHERE m.physical_column_id = c.row_id
                             UNION
                             SELECT m.logical_column_id, m.row_id
                             FROM lts_column_map__physical_expr_refs r JOIN lts_column_map m ON m.row_id = r.row_id
                             WHERE r.value = c.row_id) u
                       WHERE u.logical_column_id <> ''
                       ORDER BY u.row_id)), 'NONE of this subject area') AS "mapped by logical column(s)",
       c.row_id AS cite,
       'physical_columns' AS required
FROM physical_columns c
WHERE c.table_id = :subject
ORDER BY CASE WHEN c.position GLOB '[0-9]*' AND c.position NOT GLOB '*[^0-9]*' THEN CAST(c.position AS INTEGER) ELSE 2147483647 END, c.row_id
