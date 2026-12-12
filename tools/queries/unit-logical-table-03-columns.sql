-- name: unit-logical-table-03-columns
-- purpose: Columns: what the logical table offers. Under each column: the presentation columns that show it to report authors in this subject area, its aggregation rules, and what is recorded about it for table sources of other logical tables. What each of its own table sources maps it from is in the next block.
-- parameters: :subject the row identifier of the logical table
-- kind: unit logical_table
-- order: 30
-- note: A column not shown to report authors is described because its logical table is part of the model behind the subject area. "writeable" and "name set by hand" are printed only when the repository does not say false.
-- verbatim: formula (calculated from other logical objects), definition kept on the column itself, time-series functions its formulas use, name shown to users (display name), aggregation rule, is mapped from
WITH area_tables AS (
       SELECT row_id FROM presentation_tables
       WHERE subject_area_id = (SELECT value FROM manifest WHERE key = 'subject_area_id')),
     own AS (SELECT row_id FROM logical_table_sources WHERE logical_table_id = :subject),
     cols AS (SELECT * FROM logical_columns WHERE table_id = :subject)
SELECT depth, "logical column", "is", "writeable", "mapped in", "shown to report authors",
       "its identifier is held by logical column (OBIEE's descriptor ID: this column is the text shown, filters use that one)",
       "time-series functions its formulas use", "formula (calculated from other logical objects)",
       "definition kept on the column itself",
       "shown to report authors as", "in presentation table", "name set by hand", "name shown to users (display name)",
       "aggregation rule", "is the default rule",
       "in table source (of another logical table)", "is mapped from", "physical column",
       "lineage: feeds presentation column", "through table source", "from",
       "placeholders (the text is printed as a template: each stands for the row named)",
       cite, required
FROM (
  SELECT c.row_id AS col, 0 AS section, '' AS place, 0 AS depth,
         c.name AS "logical column",
         CASE WHEN c.is_measure = 'true' THEN 'MEASURE' ELSE 'not a measure' END AS "is",
         CASE WHEN c.is_writeable = '' THEN 'not recorded' WHEN c.is_writeable <> 'false' THEN c.is_writeable END AS "writeable",
         c.mapped_source_count || ' of ' || c.source_count || ' table sources'
           || coalesce(': ' || (SELECT group_concat(said, ', ')
                                FROM (SELECT DISTINCT '"' || s.name || '"' AS said
                                      FROM lts_column_map m JOIN logical_table_sources s ON s.row_id = m.source_id
                                      WHERE m.logical_column_id = c.row_id AND s.logical_table_id = :subject
                                      ORDER BY m.row_id)), '') AS "mapped in",
         CASE WHEN NOT EXISTS (SELECT 1 FROM presentation_columns p
                               WHERE p.logical_column_id = c.row_id AND p.table_id IN (SELECT row_id FROM area_tables))
              THEN 'NO (it has no presentation column in this subject area)' END AS "shown to report authors",
         CASE WHEN c.descriptor_id_column_id <> ''
              THEN coalesce((SELECT '"' || coalesce((SELECT t.name FROM logical_tables t WHERE t.row_id = d.table_id), d.table_id) || '"."' || d.name || '"'
                             FROM logical_columns d WHERE d.row_id = c.descriptor_id_column_id), '(a column that is not in this subject area''s database)') END
           AS "its identifier is held by logical column (OBIEE's descriptor ID: this column is the text shown, filters use that one)",
         nullif(c.time_series, '') AS "time-series functions its formulas use",
         nullif(CASE WHEN c.derived_expr_text_desc <> '' THEN c.derived_expr_text_desc ELSE c.derived_expr_text END, '') AS "formula (calculated from other logical objects)",
         nullif(CASE WHEN c.mapping_expr_text_desc <> '' THEN c.mapping_expr_text_desc ELSE c.mapping_expr_text END, '') AS "definition kept on the column itself",
         NULL AS "shown to report authors as", NULL AS "in presentation table", NULL AS "name set by hand", NULL AS "name shown to users (display name)",
         NULL AS "aggregation rule", NULL AS "is the default rule",
         NULL AS "in table source (of another logical table)", NULL AS "is mapped from", NULL AS "physical column",
         NULL AS "lineage: feeds presentation column", NULL AS "through table source", NULL AS "from",
         nullif(CASE WHEN c.derived_expr_text_desc = '' AND c.derived_expr_text <> '' THEN coalesce('in the formula: ' || (SELECT group_concat(said, '; ') FROM (SELECT '%' || l.position || ' = ' || CASE WHEN l.value = '' THEN '(did not resolve)' ELSE l.value END AS said FROM logical_columns__derived_expr_refs l WHERE l.row_id = c.row_id ORDER BY CAST(l.position AS INTEGER))) || '. ', '') ELSE '' END
                || CASE WHEN c.mapping_expr_text_desc = '' AND c.mapping_expr_text <> '' THEN coalesce('in the definition: ' || (SELECT group_concat(said, '; ') FROM (SELECT '%' || l.position || ' = ' || CASE WHEN l.value = '' THEN '(did not resolve)' ELSE l.value END AS said FROM logical_columns__mapping_expr_refs l WHERE l.row_id = c.row_id ORDER BY CAST(l.position AS INTEGER))) || '. ', '') ELSE '' END, '') AS "placeholders (the text is printed as a template: each stands for the row named)",
         c.row_id AS cite,
         CASE WHEN c.is_measure = 'true' THEN 'logical_columns' END AS required
  FROM cols c
  UNION ALL
  SELECT c.row_id, 1, p.row_id, 1,
         NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         p.name,
         coalesce((SELECT t.name FROM presentation_tables t WHERE t.row_id = p.table_id), p.table_id),
         CASE WHEN p.override_logical_name NOT IN ('', 'false') THEN p.override_logical_name END,
         nullif(p.display_name, ''),
         NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         NULL,
         p.row_id, 'presentation_columns'
  FROM cols c JOIN presentation_columns p ON p.logical_column_id = c.row_id
  WHERE p.table_id IN (SELECT row_id FROM area_tables)
  UNION ALL
  SELECT c.row_id, 2, r.row_id, 1,
         NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL,
         CASE WHEN r.expr_text_desc <> '' THEN r.expr_text_desc ELSE r.expr_text END,
         CASE WHEN r.is_default = 'true' THEN 'yes' ELSE 'no (' || coalesce(nullif(r.is_default, ''), 'not recorded') || ')' END,
         NULL, NULL, NULL, NULL, NULL, NULL,
         nullif(CASE WHEN r.expr_text_desc = '' AND r.expr_text <> '' THEN coalesce('' || (SELECT group_concat(said, '; ') FROM (SELECT '%' || l.position || ' = ' || CASE WHEN l.value = '' THEN '(did not resolve)' ELSE l.value END AS said FROM aggregation_rules__expr_refs l WHERE l.row_id = r.row_id ORDER BY CAST(l.position AS INTEGER))) || '. ', '') ELSE '' END, ''),
         r.row_id, NULL
  FROM cols c JOIN aggregation_rules r ON r.logical_column_id = c.row_id
  WHERE CASE WHEN r.expr_text_desc <> '' THEN r.expr_text_desc ELSE r.expr_text END <> ''
  UNION ALL
  SELECT c.row_id, 3, m.row_id, 1,
         NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL, NULL, NULL,
         coalesce((SELECT s.name FROM logical_table_sources s WHERE s.row_id = m.source_id), m.source_id),
         CASE WHEN m.physical_expr_text_desc <> '' THEN m.physical_expr_text_desc ELSE m.physical_expr_text END,
         CASE WHEN m.physical_column_id = '' THEN 'none recorded'
              ELSE coalesce((SELECT '"' || coalesce((SELECT pt.name FROM physical_tables pt WHERE pt.row_id = pc.table_id), pc.table_id) || '"."' || pc.name
                                    || '" (type ' || coalesce(nullif(pc.data_type, ''), 'not recorded')
                                    || CASE WHEN pc.precision <> '' THEN ', precision ' || pc.precision ELSE '' END
                                    || CASE WHEN pc.scale <> '' THEN ', scale ' || pc.scale ELSE '' END
                                    || ', nullable ' || CASE WHEN pc.nullable = '' THEN 'not stated' ELSE pc.nullable END || ')'
                             FROM physical_columns pc WHERE pc.row_id = m.physical_column_id), '(a column that is not in this subject area''s database)') END,
         NULL, NULL, NULL,
         nullif(CASE WHEN m.physical_expr_text_desc = '' AND m.physical_expr_text <> '' THEN coalesce('' || (SELECT group_concat(said, '; ') FROM (SELECT '%' || l.position || ' = ' || CASE WHEN l.value = '' THEN '(did not resolve)' ELSE l.value END AS said FROM lts_column_map__physical_expr_refs l WHERE l.row_id = m.row_id ORDER BY CAST(l.position AS INTEGER))) || '. ', '') ELSE '' END, ''),
         m.row_id, NULL
  FROM cols c JOIN lts_column_map m ON m.logical_column_id = c.row_id
  WHERE m.source_id NOT IN (SELECT row_id FROM own)
  UNION ALL
  SELECT c.row_id, 4, l.row_id, 1,
         NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         coalesce((SELECT '"' || coalesce((SELECT t.name FROM presentation_tables t WHERE t.row_id = p.table_id), p.table_id) || '"."' || p.name || '"'
                   FROM presentation_columns p WHERE p.row_id = l.presentation_column_id), l.presentation_column_id),
         coalesce((SELECT s.name FROM logical_table_sources s WHERE s.row_id = l.source_id), l.source_id),
         CASE WHEN l.physical_column_id <> ''
              THEN 'physical column ' || coalesce((SELECT '"' || coalesce((SELECT pt.name FROM physical_tables pt WHERE pt.row_id = pc.table_id), pc.table_id) || '"."' || pc.name || '"'
                                                   FROM physical_columns pc WHERE pc.row_id = l.physical_column_id), '(not in this subject area''s database)')
              WHEN l.physical_table_id <> ''
              THEN 'physical table "' || coalesce((SELECT pt.name FROM physical_tables pt WHERE pt.row_id = l.physical_table_id), l.physical_table_id) || '"'
              ELSE 'no physical column' END,
         NULL,
         l.row_id, NULL
  FROM cols c JOIN lineage l ON l.logical_column_id = c.row_id
  WHERE l.source_id NOT IN (SELECT row_id FROM own))
ORDER BY col, section, place
