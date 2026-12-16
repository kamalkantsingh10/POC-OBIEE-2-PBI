-- name: unit-security-02-permissions
-- purpose: Permissions on objects, each with the roles that hold it through its privilege package.
-- parameters: none
-- kind: unit security
-- order: 20
-- empty: The repository records no permission on the objects of this subject area.
-- note: A role is written by its display name, then its name in the repository in round brackets when the two differ.
-- verbatim: permission, privilege package
WITH packs AS (
       SELECT r.row_id, r.detail,
              CASE WHEN instr(r.detail, ' via ') > 0 THEN substr(r.detail, 1, instr(r.detail, ' via ') - 1) ELSE r.detail END AS permission,
              CASE WHEN instr(r.detail, ' via ') > 0 THEN substr(r.detail, instr(r.detail, ' via ') + 5) ELSE '' END AS pack
       FROM security_rls r WHERE r.kind = 'object_privilege'),
     holders AS (
       SELECT DISTINCT
              CASE WHEN instr(q.row_id, '.q') > 0 THEN rtrim(rtrim(q.row_id, replace(q.row_id, '.', '')), '.') ELSE q.row_id END AS pack,
              CASE WHEN q.role_display_name <> '' THEN q.role_display_name ELSE '(display name not recorded)' END
                || CASE WHEN q.role <> '' AND q.role <> q.role_display_name THEN ' (' || q.role || ')' ELSE '' END AS role
       FROM security_rls q WHERE q.kind = 'query_privilege')
SELECT p.permission AS "permission",
       CASE WHEN r.subject_id = '' THEN 'an object that was not recorded'
            ELSE coalesce(
              (SELECT 'subject area "' || x.name || '"' FROM presentation_subject_areas x WHERE x.row_id = r.subject_id),
              (SELECT 'presentation table "' || x.name || '"' FROM presentation_tables x WHERE x.row_id = r.subject_id),
              (SELECT 'presentation column "' || coalesce((SELECT t.name FROM presentation_tables t WHERE t.row_id = x.table_id), x.table_id) || '"."' || x.name || '"' FROM presentation_columns x WHERE x.row_id = r.subject_id),
              (SELECT 'logical table "' || x.name || '"' FROM logical_tables x WHERE x.row_id = r.subject_id),
              (SELECT 'logical column "' || coalesce((SELECT t.name FROM logical_tables t WHERE t.row_id = x.table_id), x.table_id) || '"."' || x.name || '"' FROM logical_columns x WHERE x.row_id = r.subject_id),
              (SELECT 'table source "' || x.name || '"' FROM logical_table_sources x WHERE x.row_id = r.subject_id),
              (SELECT 'physical table "' || x.name || '"' FROM physical_tables x WHERE x.row_id = r.subject_id),
              (SELECT 'physical column "' || coalesce((SELECT t.name FROM physical_tables t WHERE t.row_id = x.table_id), x.table_id) || '"."' || x.name || '"' FROM physical_columns x WHERE x.row_id = r.subject_id),
              'an object that is not in this subject area''s database') END AS "on",
       CASE WHEN p.pack = '' THEN NULL ELSE p.pack END AS "privilege package",
       CASE WHEN p.pack = '' THEN 'privilege package not recorded'
            ELSE coalesce((SELECT group_concat(role, '; ') FROM (SELECT h.role FROM holders h WHERE h.pack = p.pack ORDER BY h.role)),
                          'no role is recorded in this subject area''s database for that privilege package') END AS "held by role(s)",
       r.row_id AS cite,
       'security_rls' AS required
FROM security_rls r JOIN packs p ON p.row_id = r.row_id
ORDER BY r.row_id
