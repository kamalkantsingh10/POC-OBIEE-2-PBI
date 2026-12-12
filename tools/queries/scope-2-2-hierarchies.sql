-- name: scope-2-2-hierarchies
-- purpose: The hierarchies a drill path shows, and those with a level keyed on a logical table of the Slice; their levels, the keys of the levels, and the columns those are made of.
-- parameters: none
-- kind: scope
-- stage: 2
-- order: 2
SELECT 'logical_dimensions' AS "table", dimension_id AS row_id FROM presentation_hierarchies WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'presentation_hierarchies')
UNION ALL
SELECT 'logical_dimensions', v.dimension_id FROM logical_levels v JOIN logical_columns k ON k.row_id = v.drill_key_column_id
 WHERE k.table_id IN (SELECT table_id FROM logical_columns WHERE table_id <> '' AND row_id IN (SELECT row_id FROM scope WHERE "table" = 'logical_columns'))
UNION ALL
SELECT 'logical_levels', row_id FROM logical_levels WHERE dimension_id IN (SELECT row_id FROM scope WHERE "table" = 'logical_dimensions')
UNION ALL
SELECT 'logical_columns', drill_key_column_id FROM logical_levels WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'logical_levels')
UNION ALL
SELECT 'logical_level_keys', row_id FROM logical_level_keys WHERE level_id IN (SELECT row_id FROM scope WHERE "table" = 'logical_levels')
UNION ALL
SELECT 'logical_columns', c.value FROM logical_level_keys__columns c WHERE c.row_id IN (SELECT row_id FROM scope WHERE "table" = 'logical_level_keys')
