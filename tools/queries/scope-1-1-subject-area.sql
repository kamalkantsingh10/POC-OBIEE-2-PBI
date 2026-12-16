-- name: scope-1-1-subject-area
-- purpose: The subject area itself.
-- parameters: :area the Row identifier of the subject area
-- kind: scope
-- stage: 1
-- order: 1
SELECT 'presentation_subject_areas' AS "table", row_id FROM presentation_subject_areas WHERE row_id = :area
