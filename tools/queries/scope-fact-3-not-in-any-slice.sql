-- name: scope-fact-3-not-in-any-slice
-- purpose: What belongs to no subject area and is easy to miss: permissions with no target, role privileges, init blocks and variables that are not in the Slice.
-- parameters: none
-- kind: scope fact
-- order: 3
SELECT 'not_in_slice:permissions_without_target' AS key, count(*) AS value FROM security_rls WHERE kind = 'object_privilege' AND subject_id = ''
UNION ALL
SELECT 'not_in_slice:role_privileges', count(*) FROM security_rls
 WHERE kind = 'query_privilege' AND row_id NOT IN (SELECT row_id FROM scope WHERE "table" = 'security_rls')
UNION ALL
SELECT 'not_in_slice:init_blocks', count(*) FROM init_blocks WHERE row_id NOT IN (SELECT row_id FROM scope WHERE "table" = 'init_blocks')
UNION ALL
SELECT 'not_in_slice:variables', count(*) FROM variables WHERE row_id NOT IN (SELECT row_id FROM scope WHERE "table" = 'variables')
