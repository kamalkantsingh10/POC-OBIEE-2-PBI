-- name: unit-variables-01-defined
-- purpose: Variables defined in the repository that this subject area uses: under each the init block that sets it.
-- parameters: none
-- kind: unit variables
-- order: 10
-- empty: This subject area's database holds no variable: none of its expressions points at a variable the repository defines.
-- verbatim: default value, the init block's query, security mask
WITH pointed AS (
       SELECT r.value AS variable, 'logical column "' || c.name || '" (formula)' AS said
       FROM logical_columns__derived_expr_refs r JOIN logical_columns c ON c.row_id = r.row_id
       UNION
       SELECT r.value, 'logical column "' || c.name || '" (definition kept on the column)'
       FROM logical_columns__mapping_expr_refs r JOIN logical_columns c ON c.row_id = r.row_id
       UNION
       SELECT r.value, 'aggregation rule of logical column "' || coalesce((SELECT c.name FROM logical_columns c WHERE c.row_id = a.logical_column_id), a.logical_column_id) || '"'
       FROM aggregation_rules__expr_refs r JOIN aggregation_rules a ON a.row_id = r.row_id
       UNION
       SELECT r.value, 'table source "' || s.name || '" (content filter)'
       FROM logical_table_sources__where_refs r JOIN logical_table_sources s ON s.row_id = r.row_id
       UNION
       SELECT r.value, 'table source "' || s.name || '" (level of detail)'
       FROM logical_table_sources__group_by_refs r JOIN logical_table_sources s ON s.row_id = r.row_id
       UNION
       SELECT r.value, 'table source "' || s.name || '" (fragmentation)'
       FROM logical_table_sources__fragment_refs r JOIN logical_table_sources s ON s.row_id = r.row_id
       UNION
       SELECT r.value, 'mapping of logical column "' || coalesce((SELECT c.name FROM logical_columns c WHERE c.row_id = m.logical_column_id), m.logical_column_id)
                       || '" in table source "' || coalesce((SELECT s.name FROM logical_table_sources s WHERE s.row_id = m.source_id), m.source_id) || '"'
       FROM (SELECT row_id, value FROM lts_column_map__physical_expr_refs UNION SELECT row_id, value FROM lts_column_map__logical_expr_refs) r
       JOIN lts_column_map m ON m.row_id = r.row_id
       UNION
       SELECT r.value, 'physical join "' || j.name || '"'
       FROM physical_joins__expr_refs r JOIN physical_joins j ON j.row_id = r.row_id
       UNION
       SELECT r.value, 'security rule on "' || x.detail || '"'
       FROM security_rls__expr_refs r JOIN security_rls x ON x.row_id = r.row_id
       UNION
       SELECT r.value, 'default value of variable "' || v.name || '"'
       FROM variables__expr_refs r JOIN variables v ON v.row_id = r.row_id)
SELECT depth, "variable", "kind", "security mask", "default value", "set by init block", "pointed at by (a placeholder of the formula stands for it)",
       "placeholders (the text is printed as a template: each stands for the row named)",
       "init block", "session", "enabled", "refresh period", "the init block's query",
       cite, required
FROM (
  SELECT v.row_id AS var, 0 AS section, 0 AS depth,
         v.name AS "variable",
         CASE WHEN v.is_session = 'true' THEN 'session variable (a value per user, set at login)'
              ELSE 'repository variable (one value for everyone); is_session ' || coalesce(nullif(v.is_session, ''), 'not recorded') END AS "kind",
         nullif(v.security_mask, '') AS "security mask",
         CASE WHEN v.redacted = 'true' THEN NULL
              ELSE nullif(CASE WHEN v.expr_text_desc <> '' THEN v.expr_text_desc ELSE v.expr_text END, '') END AS "default value",
         CASE WHEN v.redacted = 'true' THEN 'its value was withheld by the extractor because it is, or equals, a credential. '
              ELSE '' END
           || CASE WHEN v.init_block_id = '' THEN 'none recorded'
                   WHEN EXISTS (SELECT 1 FROM init_blocks i WHERE i.row_id = v.init_block_id) THEN 'see the next line'
                   ELSE 'one that is not in this subject area''s database' END AS "set by init block",
         (SELECT group_concat(said, '; ') FROM (SELECT p.said FROM pointed p WHERE p.variable = v.row_id ORDER BY p.said))
           AS "pointed at by (a placeholder of the formula stands for it)",
         CASE WHEN v.expr_text_desc = '' AND v.expr_text <> '' AND v.redacted <> 'true' THEN (SELECT group_concat(said, '; ') FROM (SELECT '%' || l.position || ' = ' || CASE WHEN l.value = '' THEN '(did not resolve)' ELSE l.value END AS said FROM variables__expr_refs l WHERE l.row_id = v.row_id ORDER BY CAST(l.position AS INTEGER))) END AS "placeholders (the text is printed as a template: each stands for the row named)",
         NULL AS "init block", NULL AS "session", NULL AS "enabled", NULL AS "refresh period", NULL AS "the init block's query",
         v.row_id AS cite, 'variables' AS required
  FROM variables v
  UNION ALL
  SELECT v.row_id, 1, 1,
         NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         i.name,
         coalesce(nullif(i.is_session, ''), 'not recorded'),
         coalesce(nullif(i.is_enabled, ''), 'not recorded'),
         coalesce(nullif(i.refresh_period, ''), 'not recorded'),
         i.init_string,
         i.row_id, NULL
  FROM variables v JOIN init_blocks i ON i.row_id = v.init_block_id AND v.init_block_id <> '')
ORDER BY var, section
