-- name: unit-physical-table-05-joins
-- purpose: Foreign keys and joins from or to the table (no row identifier here: each is stated in full, with its citation, in the unit joins).
-- parameters: :subject the row identifier of the physical table
-- kind: unit physical_table
-- order: 50
-- empty: This subject area holds no foreign key and no join from or to this table.
SELECT coalesce(nullif(j.kind, ''), 'not recorded') AS "kind",
       j.name AS "name",
       CASE WHEN j.table1_id = :subject THEN 'this table'
            WHEN j.table1_id = '' THEN 'a table that was not recorded'
            ELSE '"' || coalesce((SELECT t.name FROM physical_tables t WHERE t.row_id = j.table1_id), j.table1_id) || '"' END
         || coalesce(' (' || (SELECT group_concat(said, ', ')
                              FROM (SELECT CASE WHEN l.value = '' THEN 'a column that did not resolve'
                                                ELSE coalesce((SELECT '"' || c.name || '"' FROM physical_columns c WHERE c.row_id = l.value), '(a column not in this subject area''s database)') END AS said
                                    FROM physical_joins__columns l WHERE l.row_id = j.row_id ORDER BY CAST(l.position AS INTEGER))) || ')', '') AS "from",
       CASE WHEN j.table2_id = :subject THEN 'this table'
            WHEN j.table2_id = '' AND j.kind = 'foreign_key' THEN 'a table the repository does not name'
            WHEN j.table2_id = '' THEN 'a table that was not recorded'
            ELSE '"' || coalesce((SELECT t.name FROM physical_tables t WHERE t.row_id = j.table2_id), j.table2_id) || '"' END
         || coalesce(' (' || (SELECT group_concat(said, ', ')
                              FROM (SELECT CASE WHEN l.value = '' THEN 'a column that did not resolve'
                                                ELSE coalesce((SELECT '"' || c.name || '"' FROM physical_columns c WHERE c.row_id = l.value), '(a column not in this subject area''s database)') END AS said
                                    FROM physical_joins__referenced_columns l WHERE l.row_id = j.row_id ORDER BY CAST(l.position AS INTEGER))) || ')', '') AS "to"
FROM physical_joins j
WHERE j.table1_id = :subject OR j.table2_id = :subject
ORDER BY j.row_id
