-- name: scope-2-3-logical-tables-whole
-- purpose: Every logical table that has a column in the Slice, whole: all its columns (also those this subject area does not show), its keys, the aggregation rules of its columns, and its sources.
-- parameters: none
-- kind: scope
-- stage: 2
-- order: 3
SELECT 'logical_tables' AS "table", row_id FROM logical_tables WHERE row_id IN (SELECT table_id FROM logical_columns WHERE table_id <> '' AND row_id IN (SELECT row_id FROM scope WHERE "table" = 'logical_columns'))
UNION ALL
SELECT 'logical_columns', row_id FROM logical_columns WHERE table_id IN (SELECT table_id FROM logical_columns WHERE table_id <> '' AND row_id IN (SELECT row_id FROM scope WHERE "table" = 'logical_columns'))
UNION ALL
SELECT 'logical_keys', row_id FROM logical_keys WHERE logical_table_id IN (SELECT table_id FROM logical_columns WHERE table_id <> '' AND row_id IN (SELECT row_id FROM scope WHERE "table" = 'logical_columns'))
UNION ALL
SELECT 'logical_columns', c.value FROM logical_keys__columns c WHERE c.row_id IN (SELECT row_id FROM scope WHERE "table" = 'logical_keys')
UNION ALL
SELECT 'aggregation_rules', row_id FROM aggregation_rules WHERE logical_column_id IN (SELECT row_id FROM scope WHERE "table" = 'logical_columns')
UNION ALL
SELECT 'logical_table_sources', row_id FROM logical_table_sources WHERE logical_table_id IN (SELECT table_id FROM logical_columns WHERE table_id <> '' AND row_id IN (SELECT row_id FROM scope WHERE "table" = 'logical_columns'))
