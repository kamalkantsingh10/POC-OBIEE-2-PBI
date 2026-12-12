-- name: scope-3-3-physical-tables-used
-- purpose: The physical tables the Slice uses even when no column is mapped from them: the end of each path, the tables a source is built on or joins, the relationship table of a parent-child source, and the physical join behind a source's join.
-- parameters: none
-- kind: scope
-- stage: 3
-- order: 3
SELECT 'physical_tables' AS "table", physical_table_id AS row_id FROM lineage WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'lineage')
UNION ALL
SELECT 'physical_tables', physical_table_id FROM lts_tables WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'lts_tables')
UNION ALL
SELECT 'physical_tables', table1_id FROM lts_joins WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'lts_joins')
UNION ALL
SELECT 'physical_tables', table2_id FROM lts_joins WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'lts_joins')
UNION ALL
SELECT 'physical_tables', closure_table_id FROM logical_table_sources WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'logical_table_sources')
UNION ALL
SELECT 'physical_joins', physical_join_id FROM lts_joins WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'lts_joins')
