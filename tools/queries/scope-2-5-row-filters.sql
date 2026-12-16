-- name: scope-2-5-row-filters
-- purpose: Security rules attached to a logical table or a source of the Slice.
-- parameters: none
-- kind: scope
-- stage: 2
-- order: 5
SELECT 'security_rls' AS "table", row_id FROM security_rls
 WHERE subject_id IN (SELECT table_id FROM logical_columns WHERE table_id <> '' AND row_id IN (SELECT row_id FROM scope WHERE "table" = 'logical_columns')) OR subject_id IN (SELECT row_id FROM scope WHERE "table" = 'logical_table_sources')
