-- name: scope-5-3-saved-filters
-- purpose: The saved filters a filter of the Slice refers to, their own filter lines, and the saved filters those refer to.
-- parameters: none
-- kind: scope
-- stage: 5
-- order: 3
SELECT 'saved_filters' AS "table", target_id AS row_id FROM analysis_filters WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'analysis_filters')
UNION ALL
SELECT 'analysis_filters', row_id FROM analysis_filters WHERE scope = 'saved_filter' AND owner_id IN (SELECT row_id FROM scope WHERE "table" = 'saved_filters')
