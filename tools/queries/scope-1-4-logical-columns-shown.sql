-- name: scope-1-4-logical-columns-shown
-- purpose: The logical column behind each presentation column, and the subject area's implicit fact column.
-- parameters: :area the Row identifier of the subject area
-- kind: scope
-- stage: 1
-- order: 4
SELECT 'logical_columns' AS "table", logical_column_id AS row_id FROM presentation_columns WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'presentation_columns')
UNION ALL
SELECT 'logical_columns', implicit_fact_column_id FROM presentation_subject_areas WHERE row_id = :area
