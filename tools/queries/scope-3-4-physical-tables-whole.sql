-- name: scope-3-4-physical-tables-whole
-- purpose: Every physical table of the Slice, whole: the table of each physical column, the table an alias stands for (to the end), what the table is in the database, all its columns and keys, the joins with both ends in the Slice, and the columns those joins and keys are made on.
-- parameters: none
-- kind: scope
-- stage: 3, 7.3
-- order: 4
SELECT 'physical_tables' AS "table", table_id AS row_id FROM physical_columns WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'physical_columns')
UNION ALL
SELECT 'physical_tables', source_table_id FROM physical_tables WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'physical_tables')
UNION ALL
SELECT 'physical_table_definitions', row_id FROM physical_table_definitions WHERE table_id IN (SELECT row_id FROM scope WHERE "table" = 'physical_tables')
UNION ALL
SELECT 'physical_columns', row_id FROM physical_columns WHERE table_id IN (SELECT row_id FROM scope WHERE "table" = 'physical_tables')
UNION ALL
SELECT 'physical_keys', row_id FROM physical_keys WHERE table_id IN (SELECT row_id FROM scope WHERE "table" = 'physical_tables')
UNION ALL
SELECT 'physical_joins', row_id FROM physical_joins
 WHERE table1_id IN (SELECT row_id FROM scope WHERE "table" = 'physical_tables') AND (table2_id = '' OR table2_id IN (SELECT row_id FROM scope WHERE "table" = 'physical_tables'))
UNION ALL
SELECT 'physical_columns', l.value FROM kb_links l JOIN scope s ON s."table" = l.from_table AND s.row_id = l.from_id
 WHERE l.value_table = 'physical_columns' AND l.from_table || '.' || l.from_column IN (
        'physical_joins.columns', 'physical_joins.referenced_columns', 'physical_joins.expr_refs', 'physical_keys.columns')
