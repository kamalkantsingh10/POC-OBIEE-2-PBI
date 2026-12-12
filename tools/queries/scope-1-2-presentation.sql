-- name: scope-1-2-presentation
-- purpose: Its presentation tables and their columns.
-- parameters: :area the Row identifier of the subject area
-- kind: scope
-- stage: 1
-- order: 2
SELECT 'presentation_tables' AS "table", row_id FROM presentation_tables WHERE subject_area_id = :area
UNION ALL
SELECT 'presentation_columns', row_id FROM presentation_columns WHERE table_id IN (SELECT row_id FROM scope WHERE "table" = 'presentation_tables')
