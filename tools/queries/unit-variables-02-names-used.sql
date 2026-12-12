-- name: unit-variables-02-names-used
-- purpose: Variable names the expressions, display-name formulas, filters and SQL texts of this subject area use inside VALUEOF(...), each with whether the repository defines it and where it is used (a name has no row identifier).
-- parameters: none
-- kind: unit variables
-- order: 20
-- empty: No text of this subject area names a variable inside VALUEOF(...).
-- note: A name the repository does not define can be a session variable the server sets itself, or one set outside the repository; the repository does not say which. State it as "used by name, not defined in the repository".
-- verbatim: name
WITH uses AS (
       SELECT DISTINCT u.name,
              CASE u.owner_table
                WHEN 'logical_columns' THEN 'logical column ' || coalesce((SELECT '"' || coalesce((SELECT t.name FROM logical_tables t WHERE t.row_id = c.table_id), c.table_id) || '"."' || c.name || '"' FROM logical_columns c WHERE c.row_id = u.owner_id), u.owner_id)
                WHEN 'aggregation_rules' THEN 'aggregation rule of logical column ' || coalesce((SELECT '"' || c.name || '"' FROM aggregation_rules a JOIN logical_columns c ON c.row_id = a.logical_column_id WHERE a.row_id = u.owner_id), u.owner_id)
                WHEN 'logical_table_sources' THEN 'table source ' || coalesce((SELECT '"' || s.name || '"' FROM logical_table_sources s WHERE s.row_id = u.owner_id), u.owner_id)
                WHEN 'lts_column_map' THEN 'mapping ' || coalesce((SELECT 'of logical column "' || coalesce((SELECT c.name FROM logical_columns c WHERE c.row_id = m.logical_column_id), m.logical_column_id)
                                                                 || '" in table source "' || coalesce((SELECT s.name FROM logical_table_sources s WHERE s.row_id = m.source_id), m.source_id) || '"'
                                                          FROM lts_column_map m WHERE m.row_id = u.owner_id), u.owner_id)
                WHEN 'physical_joins' THEN 'physical join ' || coalesce((SELECT '"' || j.name || '"' FROM physical_joins j WHERE j.row_id = u.owner_id), u.owner_id)
                WHEN 'physical_table_definitions' THEN 'definition of physical table ' || coalesce((SELECT '"' || coalesce((SELECT t.name FROM physical_tables t WHERE t.row_id = d.table_id), d.table_id) || '"' FROM physical_table_definitions d WHERE d.row_id = u.owner_id), u.owner_id)
                WHEN 'presentation_tables' THEN 'presentation table ' || coalesce((SELECT '"' || t.name || '"' FROM presentation_tables t WHERE t.row_id = u.owner_id), u.owner_id)
                WHEN 'presentation_columns' THEN 'presentation column ' || coalesce((SELECT '"' || coalesce((SELECT t.name FROM presentation_tables t WHERE t.row_id = c.table_id), c.table_id) || '"."' || c.name || '"' FROM presentation_columns c WHERE c.row_id = u.owner_id), u.owner_id)
                WHEN 'security_rls' THEN 'security rule on ' || coalesce((SELECT '"' || r.detail || '"' FROM security_rls r WHERE r.row_id = u.owner_id), u.owner_id)
                WHEN 'variables' THEN 'default value of variable ' || coalesce((SELECT '"' || v.name || '"' FROM variables v WHERE v.row_id = u.owner_id), u.owner_id)
                WHEN 'init_blocks' THEN 'init block ' || coalesce((SELECT '"' || i.name || '"' FROM init_blocks i WHERE i.row_id = u.owner_id), u.owner_id)
                WHEN 'saved_filters' THEN 'saved filter ' || coalesce((SELECT '"' || s.name || '"' FROM saved_filters s WHERE s.row_id = u.owner_id), u.owner_id)
                ELSE replace(u.owner_table, '_', ' ') || ' ' || u.owner_id
              END AS said
       FROM variable_uses u)
SELECT n.name AS "name",
       CASE WHEN EXISTS (SELECT 1 FROM variable_uses u JOIN variables v ON v.row_id = u.variable_id WHERE u.name = n.name AND v.name = n.name)
            THEN 'defines it (stated above)'
            WHEN EXISTS (SELECT 1 FROM variable_uses u WHERE u.name = n.name AND u.variable_id <> '')
            THEN 'defines it in another letter case'
                 || coalesce(', as "' || (SELECT min(v.name) FROM variable_uses u JOIN variables v ON v.row_id = u.variable_id WHERE u.name = n.name) || '" (stated above)', '')
            ELSE 'does NOT define it: used by name, not defined in the repository' END AS "the repository",
       (SELECT group_concat(said, '; ') FROM (SELECT u.said FROM uses u WHERE u.name = n.name ORDER BY u.said)) AS "used in"
FROM (SELECT DISTINCT name FROM variable_uses) n
ORDER BY n.name
