-- name: scope-1-3-drill-paths
-- purpose: The drill paths offered on those tables: hierarchies, their levels, and the columns shown at each level.
-- parameters: none
-- kind: scope
-- stage: 1
-- order: 3
SELECT 'presentation_hierarchies' AS "table", row_id FROM presentation_hierarchies WHERE table_id IN (SELECT row_id FROM scope WHERE "table" = 'presentation_tables')
UNION ALL
SELECT 'presentation_levels', row_id FROM presentation_levels WHERE hierarchy_id IN (SELECT row_id FROM scope WHERE "table" = 'presentation_hierarchies')
UNION ALL
SELECT 'presentation_level_columns', row_id FROM presentation_level_columns WHERE level_id IN (SELECT row_id FROM scope WHERE "table" = 'presentation_levels')
