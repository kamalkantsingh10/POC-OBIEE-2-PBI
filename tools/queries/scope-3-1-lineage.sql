-- name: scope-3-1-lineage
-- purpose: The path of each presentation column to the database.
-- parameters: none
-- kind: scope
-- stage: 3
-- order: 1
SELECT 'lineage' AS "table", row_id FROM lineage WHERE presentation_column_id IN (SELECT row_id FROM scope WHERE "table" = 'presentation_columns')
