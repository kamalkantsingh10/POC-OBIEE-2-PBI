-- name: unit-joins-01-logical
-- purpose: Business-model joins: between logical tables.
-- parameters: none
-- kind: unit joins
-- order: 10
-- empty: This subject area holds no business-model join.
-- note: The number in brackets after a table is its side's multiplicity. A table marked "outside" is not described in this subject area: only its name is known here.
SELECT CASE WHEN j.table1_id = '' THEN 'a table that was not recorded'
            ELSE '"' || coalesce((SELECT t.name FROM logical_tables t WHERE t.row_id = j.table1_id), j.table1_id) || '"'
                 || CASE WHEN EXISTS (SELECT 1 FROM logical_tables t JOIN logical_columns c ON c.table_id = t.row_id WHERE t.row_id = j.table1_id) THEN '' ELSE ' [outside]' END END
         || ' (' || coalesce(nullif(j.multiplicity1, ''), 'not recorded') || ')' AS "logical table",
       CASE WHEN j.table2_id = '' THEN 'a table that was not recorded'
            ELSE '"' || coalesce((SELECT t.name FROM logical_tables t WHERE t.row_id = j.table2_id), j.table2_id) || '"'
                 || CASE WHEN EXISTS (SELECT 1 FROM logical_tables t JOIN logical_columns c ON c.table_id = t.row_id WHERE t.row_id = j.table2_id) THEN '' ELSE ' [outside]' END END
         || ' (' || coalesce(nullif(j.multiplicity2, ''), 'not recorded') || ')' AS "joins logical table",
       coalesce(nullif(j.join_type, ''), 'not recorded') AS "join type",
       CASE WHEN j.is_aggregate1 = 'true' THEN 'yes' END AS "first side is an aggregate",
       CASE WHEN j.is_aggregate2 = 'true' THEN 'yes' END AS "second side is an aggregate",
       j.row_id AS cite,
       'bmm_joins' AS required
FROM bmm_joins j
ORDER BY j.row_id
