-- name: scope-6-2-role-privileges
-- purpose: The rows that say which role holds a privilege package a permission of the Slice goes through.
-- parameters: none
-- kind: scope
-- stage: 6
-- order: 2
SELECT 'security_rls' AS "table", r.row_id
  FROM security_rls r
  JOIN (SELECT DISTINCT substr(detail, instr(detail, ' via ') + 5) AS package FROM security_rls
         WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'security_rls') AND kind = 'object_privilege'
           AND instr(detail, ' via ') > 0 AND length(detail) > instr(detail, ' via ') + 4) p
    ON substr(r.row_id, 1, length(p.package) + 2) = p.package || '.q'
   AND instr(substr(r.row_id, length(p.package) + 3), '.q') = 0
 WHERE r.kind = 'query_privilege'
