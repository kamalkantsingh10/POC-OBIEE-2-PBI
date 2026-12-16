-- name: scope-6-1-permissions
-- purpose: Security rules about any row of the Slice.
-- parameters: none
-- kind: scope
-- stage: 6
-- order: 1
SELECT 'security_rls' AS "table", row_id FROM security_rls
 WHERE subject_id IN (SELECT row_id FROM scope WHERE "table" <> 'security_rls')
