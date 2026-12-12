-- name: unit-joins-02-physical
-- purpose: Physical joins: foreign keys and joins between the database tables of this subject area.
-- parameters: none
-- kind: unit joins
-- order: 20
-- empty: This subject area holds no physical join.
-- note: A foreign key pairs its columns with the columns of the key it points at, in the order given, when the two lists have the same length. The type of each column is in the unit of its physical table.
-- verbatim: join condition
SELECT coalesce(nullif(j.kind, ''), 'not recorded') AS "kind",
       j.name AS "name",
       CASE WHEN j.table1_id = '' THEN 'a table that was not recorded'
            ELSE '"' || coalesce((SELECT t.name FROM physical_tables t WHERE t.row_id = j.table1_id), j.table1_id) || '"' END
         || coalesce(' (' || (SELECT group_concat(said, ', ')
                              FROM (SELECT CASE WHEN l.value = '' THEN 'a column that did not resolve'
                                                ELSE coalesce((SELECT '"' || c.name || '"' FROM physical_columns c WHERE c.row_id = l.value), '(a column not in this subject area''s database)') END AS said
                                    FROM physical_joins__columns l WHERE l.row_id = j.row_id ORDER BY CAST(l.position AS INTEGER))) || ')', '') AS "from",
       CASE WHEN j.table2_id = '' AND j.kind = 'foreign_key' THEN 'a table the repository does not name (the foreign key has no link to a key, or the link did not resolve)'
            WHEN j.table2_id = '' THEN 'a table that was not recorded'
            ELSE '"' || coalesce((SELECT t.name FROM physical_tables t WHERE t.row_id = j.table2_id), j.table2_id) || '"' END
         || coalesce(' (' || (SELECT group_concat(said, ', ')
                              FROM (SELECT CASE WHEN l.value = '' THEN 'a column that did not resolve'
                                                ELSE coalesce((SELECT '"' || c.name || '"' FROM physical_columns c WHERE c.row_id = l.value), '(a column not in this subject area''s database)') END AS said
                                    FROM physical_joins__referenced_columns l WHERE l.row_id = j.row_id ORDER BY CAST(l.position AS INTEGER))) || ')', '') AS "to",
       nullif(j.cardinality, '') AS "cardinality",
       CASE WHEN j.kind = 'foreign_key' AND j.columns <> ''
                 AND (SELECT count(*) FROM physical_joins__columns l WHERE l.row_id = j.row_id)
                     <> (SELECT count(*) FROM physical_joins__referenced_columns l WHERE l.row_id = j.row_id)
            THEN CASE WHEN j.referenced_columns = '' THEN 'not known: the key it points at lists no column'
                      ELSE 'cannot be stated: the two lists differ in length' END END AS "column pairs",
       CASE WHEN j.kind <> 'foreign_key'
            THEN nullif(CASE WHEN j.expr_text_desc <> '' THEN j.expr_text_desc ELSE j.expr_text END, '') END AS "join condition",
       nullif(CASE WHEN j.expr_text_desc = '' AND j.expr_text <> '' THEN coalesce('' || (SELECT group_concat(said, '; ') FROM (SELECT '%' || l.position || ' = ' || CASE WHEN l.value = '' THEN '(did not resolve)' ELSE l.value END AS said FROM physical_joins__expr_refs l WHERE l.row_id = j.row_id ORDER BY CAST(l.position AS INTEGER))) || '. ', '') ELSE '' END, '') AS "placeholders (the text is printed as a template: each stands for the row named)",
       j.row_id AS cite,
       'physical_joins' AS required
FROM physical_joins j
ORDER BY j.row_id
