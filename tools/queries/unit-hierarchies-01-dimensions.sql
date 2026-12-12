-- name: unit-hierarchies-01-dimensions
-- purpose: Dimensions (drill paths) of the business model: under each its levels from the top down, and under a level its keys.
-- parameters: none
-- kind: unit hierarchies
-- order: 10
-- empty: This subject area holds no dimension.
SELECT depth, "dimension", "business model", "levels", "kind", "marked as a time dimension", "default root level",
       "parent-child relationships are held in",
       "level", "name", "member count as recorded", "key column", "level directly above (parent)", "level(s) directly below (children)",
       "level key", "primary key of the level", "chronological key", "used for drill-down", "made of column(s)",
       cite, required
FROM (
  SELECT d.row_id AS dim, 0 AS section, 0 AS n1, '' AS s2, '' AS s3, 0 AS depth,
         d.name AS "dimension",
         d.business_model AS "business model",
         d.level_count AS "levels",
         nullif(CASE WHEN d.is_value_based = 'true' THEN 'parent-child (value based: the depth is not fixed); ' ELSE '' END
                || CASE WHEN d.is_ragged = 'true' THEN 'ragged; ' ELSE '' END
                || CASE WHEN d.is_skipped = 'true' THEN 'levels can be skipped; ' ELSE '' END, '') AS "kind",
         coalesce(nullif(d.is_time, ''), 'not recorded') AS "marked as a time dimension",
         CASE WHEN d.default_root_level_id <> ''
              THEN coalesce((SELECT l.name FROM logical_levels l WHERE l.row_id = d.default_root_level_id), d.default_root_level_id) END AS "default root level",
         CASE WHEN d.is_value_based = 'true'
              THEN coalesce((SELECT group_concat(said, '; ')
                             FROM (SELECT DISTINCT 'physical table "' || coalesce((SELECT pt.name FROM physical_tables pt WHERE pt.row_id = s.closure_table_id), s.closure_table_id)
                                          || '", named by table source "' || s.name || '" of logical table "'
                                          || coalesce((SELECT t.name FROM logical_tables t WHERE t.row_id = s.logical_table_id), s.logical_table_id)
                                          || '" (cite it from the unit of that logical table; the member, parent, distance and leaf columns are in the unit of the physical table)' AS said
                                   FROM logical_table_sources s
                                   WHERE s.closure_table_id <> ''
                                     AND s.logical_table_id IN (
                                           SELECT c.table_id FROM logical_levels l JOIN logical_columns c ON c.row_id = l.drill_key_column_id
                                           WHERE l.dimension_id = d.row_id
                                           UNION
                                           SELECT c.table_id FROM logical_levels l
                                           JOIN logical_level_keys k ON k.level_id = l.row_id
                                           JOIN logical_level_keys__columns kc ON kc.row_id = k.row_id
                                           JOIN logical_columns c ON c.row_id = kc.value
                                           WHERE l.dimension_id = d.row_id)
                                   ORDER BY s.row_id)),
                            'not recorded: no table source of the logical table(s) its level keys are on names a relationship table') END
           AS "parent-child relationships are held in",
         NULL AS "level", NULL AS "name", NULL AS "member count as recorded", NULL AS "key column",
         NULL AS "level directly above (parent)", NULL AS "level(s) directly below (children)",
         NULL AS "level key", NULL AS "primary key of the level", NULL AS "chronological key", NULL AS "used for drill-down", NULL AS "made of column(s)",
         d.row_id AS cite, 'logical_dimensions' AS required
  FROM logical_dimensions d
  UNION ALL
  SELECT l.dimension_id, 1, CASE WHEN l.position GLOB '[0-9]*' AND l.position NOT GLOB '*[^0-9]*' THEN CAST(l.position AS INTEGER) ELSE 2147483647 END, l.row_id, '', 1,
         NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         l.position,
         l.name || CASE WHEN l.is_grand_total = 'true' THEN ' (grand total)' ELSE '' END,
         nullif(l.member_count, ''),
         CASE WHEN l.drill_key_column_id = '' THEN 'none recorded'
              ELSE coalesce((SELECT '"' || coalesce((SELECT t.name FROM logical_tables t WHERE t.row_id = c.table_id), c.table_id) || '"."' || c.name || '"'
                             FROM logical_columns c WHERE c.row_id = l.drill_key_column_id), '(a column that is not in this subject area''s database)') END,
         coalesce((SELECT group_concat(said, ', ')
                   FROM (SELECT CASE WHEN x.value = '' THEN '(a level that did not resolve)'
                                     ELSE '"' || coalesce((SELECT o.name FROM logical_levels o WHERE o.row_id = x.value), x.value) || '"' END AS said
                         FROM logical_levels__parent_level_ids x WHERE x.row_id = l.row_id ORDER BY CAST(x.position AS INTEGER))),
                  'none recorded (a top level)'),
         coalesce((SELECT group_concat(said, ', ')
                   FROM (SELECT CASE WHEN x.value = '' THEN '(a level that did not resolve)'
                                     ELSE '"' || coalesce((SELECT o.name FROM logical_levels o WHERE o.row_id = x.value), x.value) || '"' END AS said
                         FROM logical_levels__child_level_ids x WHERE x.row_id = l.row_id ORDER BY CAST(x.position AS INTEGER))),
                  'none recorded (a lowest level)'),
         NULL, NULL, NULL, NULL, NULL,
         l.row_id, NULL
  FROM logical_levels l
  WHERE l.dimension_id IN (SELECT row_id FROM logical_dimensions)
  UNION ALL
  SELECT l.dimension_id, 1, CASE WHEN l.position GLOB '[0-9]*' AND l.position NOT GLOB '*[^0-9]*' THEN CAST(l.position AS INTEGER) ELSE 2147483647 END, l.row_id, k.row_id, 2,
         NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL, NULL, NULL,
         k.name,
         coalesce(nullif(k.is_primary, ''), 'not recorded'),
         coalesce(nullif(k.is_chronological, ''), 'not recorded'),
         coalesce(nullif(k.is_for_drill_down, ''), 'not recorded'),
         coalesce((SELECT group_concat(said, ', ')
                   FROM (SELECT CASE WHEN x.value = '' THEN '(a column that did not resolve)'
                                     ELSE coalesce((SELECT '"' || coalesce((SELECT t.name FROM logical_tables t WHERE t.row_id = c.table_id), c.table_id) || '"."' || c.name || '"'
                                                    FROM logical_columns c WHERE c.row_id = x.value), '(a column that is not in this subject area''s database)') END AS said
                         FROM logical_level_keys__columns x WHERE x.row_id = k.row_id ORDER BY CAST(x.position AS INTEGER))),
                  'none recorded'),
         k.row_id, NULL
  FROM logical_level_keys k JOIN logical_levels l ON l.row_id = k.level_id
  WHERE l.dimension_id IN (SELECT row_id FROM logical_dimensions))
ORDER BY dim, section, n1, s2, s3
