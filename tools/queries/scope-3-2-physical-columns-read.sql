-- name: scope-3-2-physical-columns-read
-- purpose: The physical columns the Slice reads: the end of each path, the columns each mapping reads, and those a source's filter or a row filter names.
-- parameters: none
-- kind: scope
-- stage: 3
-- order: 2
SELECT 'physical_columns' AS "table", physical_column_id AS row_id FROM lineage WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'lineage')
UNION ALL
SELECT 'physical_columns', physical_column_id FROM lts_column_map WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'lts_column_map')
UNION ALL
SELECT 'physical_columns', l.value FROM kb_links l JOIN scope s ON s."table" = l.from_table AND s.row_id = l.from_id
 WHERE l.value_table = 'physical_columns' AND l.from_table || '.' || l.from_column IN (
        'lts_column_map.physical_expr_refs', 'logical_table_sources.fragment_refs',
        'logical_table_sources.where_refs', 'logical_table_sources.group_by_refs', 'security_rls.expr_refs')
