-- name: scope-5-1-reports-whole
-- purpose: Each report with a block on the subject area, whole: all its blocks, columns, views, prompts and filters.
-- parameters: none
-- kind: scope
-- stage: 5
-- order: 1
SELECT 'analyses' AS "table", row_id FROM analyses WHERE row_id IN (SELECT analysis_id FROM analysis_criteria WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'analysis_criteria'))
UNION ALL
SELECT 'analysis_criteria', row_id FROM analysis_criteria WHERE analysis_id IN (SELECT analysis_id FROM analysis_criteria WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'analysis_criteria'))
UNION ALL
SELECT 'analysis_columns', row_id FROM analysis_columns WHERE analysis_id IN (SELECT analysis_id FROM analysis_criteria WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'analysis_criteria'))
UNION ALL
SELECT 'analysis_views', row_id FROM analysis_views WHERE analysis_id IN (SELECT analysis_id FROM analysis_criteria WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'analysis_criteria'))
UNION ALL
SELECT 'analysis_prompts', row_id FROM analysis_prompts WHERE analysis_id IN (SELECT analysis_id FROM analysis_criteria WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'analysis_criteria'))
UNION ALL
SELECT 'analysis_filters', row_id FROM analysis_filters WHERE scope = 'analysis' AND owner_id IN (SELECT analysis_id FROM analysis_criteria WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'analysis_criteria'))
