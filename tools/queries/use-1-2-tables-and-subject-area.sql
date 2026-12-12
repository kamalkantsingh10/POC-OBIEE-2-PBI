-- name: use-1-2-tables-and-subject-area
-- purpose: The presentation tables of those columns, and the subject area itself when a tab uses a column of it.
-- parameters: :area the Row identifier of the subject area
-- kind: use
-- stage: 1
-- order: 2
SELECT 'presentation_tables' AS "table", table_id AS row_id, 'holds ' || count(*) || ' presentation column(s) that a tab uses' AS why
  FROM presentation_columns WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'presentation_columns')
 GROUP BY table_id
UNION ALL
SELECT 'presentation_subject_areas', row_id, 'the subject area: a tab uses a column of it'
  FROM presentation_subject_areas
 WHERE row_id = :area AND EXISTS (SELECT 1 FROM scope WHERE "table" = 'presentation_columns')
