-- name: use-1-4-logical-columns-shown
-- purpose: The logical column behind each presentation column a tab uses, and the subject area's implicit fact column.
-- parameters: :area the Row identifier of the subject area
-- kind: use
-- stage: 1
-- order: 4
SELECT 'logical_columns' AS "table", logical_column_id AS row_id, 'behind ' || count(*) || ' presentation column(s) that a tab uses' AS why
  FROM presentation_columns WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'presentation_columns')
 GROUP BY logical_column_id
UNION ALL
SELECT 'logical_columns', implicit_fact_column_id, 'the implicit fact column of the subject area'
  FROM presentation_subject_areas
 WHERE row_id = :area AND row_id IN (SELECT row_id FROM scope WHERE "table" = 'presentation_subject_areas')
