-- name: unit-security-03-roles
-- purpose: Roles that hold a privilege package, one role and one query privilege per line.
-- parameters: none
-- kind: unit security
-- order: 30
-- note: A role's name is one text even when it holds a space.
-- verbatim: query privilege, of privilege package
SELECT coalesce(nullif(r.role_display_name, ''), 'not recorded in the repository') AS "role display name",
       coalesce(nullif(r.role, ''), 'not recorded in the repository') AS "role name in the repository",
       coalesce(nullif(r.role_guid, ''), 'not recorded in the repository') AS "role guid",
       r.subject_id AS "query privilege",
       r.detail AS "of privilege package",
       coalesce(nullif(r.kind, ''), 'not recorded') AS "kind",
       r.row_id AS cite,
       'security_rls' AS required
FROM security_rls r
WHERE r.kind NOT IN ('row_filter', 'object_privilege')
ORDER BY r.row_id
