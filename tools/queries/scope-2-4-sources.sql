-- name: scope-2-4-sources
-- purpose: For each source of the Slice: the physical tables it is built on, the joins it makes between them, and its mappings of the Slice's logical columns.
-- parameters: none
-- kind: scope
-- stage: 2
-- order: 4
SELECT 'lts_tables' AS "table", row_id FROM lts_tables WHERE source_id IN (SELECT row_id FROM scope WHERE "table" = 'logical_table_sources')
UNION ALL
SELECT 'lts_joins', row_id FROM lts_joins WHERE source_id IN (SELECT row_id FROM scope WHERE "table" = 'logical_table_sources')
UNION ALL
SELECT 'lts_column_map', row_id FROM lts_column_map
 WHERE source_id IN (SELECT row_id FROM scope WHERE "table" = 'logical_table_sources') AND logical_column_id IN (SELECT row_id FROM scope WHERE "table" = 'logical_columns')
