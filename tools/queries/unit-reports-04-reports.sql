-- name: unit-reports-04-reports
-- purpose: The reports described in this unit: under each report its criteria blocks with their columns, then its filter, its prompts and its views.
-- parameters: :subject the row identifier of the dashboard, or for the reports of a folder the word folder, a colon and the folder
-- kind: unit reports
-- order: 40
-- note: A column is a CALCULATION when the report types it as a computation or its formula is more than one column reference. The filter is a tree: a deeper line is inside the line above it.
-- verbatim: catalog path, on subject area, id, heading, table heading, formula, refers to, text, it asks about, sets variable(s), operator
WITH
     first_on AS (
       SELECT c.target_id AS report, min(p.dashboard_id) AS dashboard
       FROM dashboard_contents c
       JOIN dashboard_pages p ON p.row_id = c.container_id
       WHERE c.target_id IN (SELECT row_id FROM analyses)
       GROUP BY c.target_id),
     home AS (
       SELECT a.row_id AS report,
              coalesce((SELECT d.row_id FROM dashboards d WHERE d.row_id = f.dashboard),
                       'folder:' || CASE WHEN length(rtrim(a.catalog_path, replace(a.catalog_path, '/', ''))) = 0 THEN ''
                                         ELSE substr(a.catalog_path, 1, length(rtrim(a.catalog_path, replace(a.catalog_path, '/', ''))) - 1) END) AS subject
       FROM analyses a LEFT JOIN first_on f ON f.report = a.row_id),
     mine AS (SELECT a.* FROM analyses a JOIN home h ON h.report = a.row_id WHERE h.subject = :subject),
     crit AS (
       SELECT c.*, CASE WHEN c.position GLOB '[0-9]*' AND c.position NOT GLOB '*[^0-9]*' THEN CAST(c.position AS INTEGER) ELSE 2147483647 END AS place
       FROM analysis_criteria c WHERE c.analysis_id IN (SELECT row_id FROM mine)),
     cols AS (
       SELECT c.*, k.analysis_id AS report, k.place AS crit_place,
              CASE WHEN c.position GLOB '[0-9]*' AND c.position NOT GLOB '*[^0-9]*' THEN CAST(c.position AS INTEGER) ELSE 2147483647 END AS place,
              trim(c.formula, char(9, 10, 11, 12, 13, 28, 29, 30, 31, 32, 133, 160, 5760, 8192, 8193, 8194, 8195, 8196, 8197, 8198, 8199, 8200, 8201, 8202, 8232, 8233, 8239, 8287, 12288)) AS f
       FROM analysis_columns c JOIN crit k ON k.row_id = c.criteria_id),
     kinds AS (
       SELECT c.row_id,
              CASE WHEN c.is_computation = 'true' THEN 1
                   WHEN c.f = '' THEN 0
                   WHEN length(c.f) >= 2 AND substr(c.f, 1, 1) = '"' AND substr(c.f, length(c.f), 1) = '"'
                        AND (length(c.f) - 2 - length(replace(substr(c.f, 2, length(c.f) - 2), '"."', ''))) IN (3, 6)
                        AND instr(replace(substr(c.f, 2, length(c.f) - 2), '"."', ''), '"') = 0
                        AND substr(c.f, 2, 3) <> '"."'
                        AND substr(c.f, length(c.f) - 3, 3) <> '"."'
                        AND instr(c.f, '".""."') = 0
                   THEN 0
                   ELSE 1 END AS calculation
       FROM cols c)
SELECT depth, "report", "catalog path", "criteria blocks", "columns",
       "criteria block", "on subject area",
       "column", "id", "is", "heading", "table heading", "formula type", "typed by the source as a computation",
       "calls a database function directly (EVALUATE)", "formula",
       "it is presentation column", "matched", "source state", "it names",
       "filter: operator", "expression type", "refers to", "reference", "refers to object", "text",
       "prompt", "type", "operator", "sets variable(s)", "control", "it asks about",
       "view", "view type", "chart kind", "elements bound to a report column", "arranges other views",
       cite, required
FROM (
  SELECT a.row_id AS report_id, 0 AS section, 0 AS n1, '' AS s1, 0 AS n2, '' AS s2, 0 AS n3, 0 AS depth,
         a.name AS "report", a.catalog_path AS "catalog path", a.criteria_count AS "criteria blocks", a.column_count AS "columns",
         NULL AS "criteria block", NULL AS "on subject area",
         NULL AS "column", NULL AS "id", NULL AS "is", NULL AS "heading", NULL AS "table heading", NULL AS "formula type",
         NULL AS "typed by the source as a computation", NULL AS "calls a database function directly (EVALUATE)", NULL AS "formula",
         NULL AS "it is presentation column", NULL AS "matched", NULL AS "source state", NULL AS "it names",
         NULL AS "filter: operator", NULL AS "expression type", NULL AS "refers to", NULL AS "reference", NULL AS "refers to object", NULL AS "text",
         NULL AS "prompt", NULL AS "type", NULL AS "operator", NULL AS "sets variable(s)", NULL AS "control", NULL AS "it asks about",
         NULL AS "view", NULL AS "view type", NULL AS "chart kind", NULL AS "elements bound to a report column", NULL AS "arranges other views",
         a.row_id AS cite, NULL AS required
  FROM mine a
  UNION ALL
  SELECT k.analysis_id, 1, k.place, k.row_id, -1, '', 0, 1,
         NULL, NULL, NULL, NULL,
         k.position, CASE WHEN k.subject_area = '' THEN NULL ELSE k.subject_area END,
         NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, CASE WHEN k.subject_area = '' THEN 'no subject area (none stated)' END,
         NULL, NULL, NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL, NULL,
         k.row_id, NULL
  FROM crit k
  UNION ALL
  SELECT c.report, 1, c.crit_place, c.criteria_id, c.place, c.row_id, 0, 2,
         NULL, NULL, NULL, NULL, NULL, NULL,
         c.position, nullif(c.column_id, ''),
         CASE WHEN x.calculation = 1 THEN 'CALCULATION' WHEN c.formula = '' THEN 'no formula' ELSE 'plain column' END,
         nullif(c.heading, ''), nullif(c.table_heading, ''),
         CASE WHEN c.formula_type NOT IN ('', 'sawx:sqlExpression') THEN c.formula_type END,
         CASE WHEN c.is_computation = 'true' THEN 'yes' END,
         CASE WHEN c.uses_eval = 'true' THEN 'yes' END,
         nullif(c.formula, ''),
         NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL, NULL,
         c.row_id, CASE WHEN x.calculation = 1 THEN 'analysis_columns' END
  FROM cols c JOIN kinds x ON x.row_id = c.row_id
  UNION ALL
  SELECT c.report, 1, c.crit_place, c.criteria_id, c.place, c.row_id, 1, 3,
         NULL, NULL, NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         CASE WHEN l.resolution IN ('exact', 'case_normalised', 'alias')
              THEN coalesce((SELECT '"' || coalesce((SELECT t.name FROM presentation_tables t WHERE t.row_id = p.table_id), p.table_id) || '"."' || p.name || '"'
                             FROM presentation_columns p WHERE p.row_id = l.presentation_column_id),
                            '(a column of another subject area) ' || l.presentation_column_id) END,
         CASE WHEN l.resolution IN ('exact', 'case_normalised', 'alias') THEN l.resolution END,
         CASE WHEN l.resolution IN ('exact', 'case_normalised', 'alias') THEN coalesce(nullif(l.source_state, ''), 'not recorded') END,
         CASE l.resolution WHEN 'unresolved' THEN 'a column that matches no presentation column of this estate (resolution unresolved)'
                           WHEN 'outside_semantic_model' THEN 'an uploaded dataset, not the repository (resolution outside_semantic_model)' END,
         NULL, NULL, NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL, NULL,
         l.row_id, NULL
  FROM cols c JOIN report_lineage l ON l.row_id = c.row_id || '#lineage'
  WHERE l.resolution IN ('exact', 'case_normalised', 'alias', 'unresolved', 'outside_semantic_model')
  UNION ALL
  SELECT f.owner_id, 2,
         CASE WHEN substr(f.tail, 1, 1) = 'f' AND instr(f.tail, '.') > 0 THEN CAST(substr(f.tail, 2) AS INTEGER) ELSE 0 END, '',
         CASE WHEN f.position GLOB '[0-9]*' AND f.position NOT GLOB '*[^0-9]*' THEN CAST(f.position AS INTEGER) ELSE 2147483647 END, f.row_id, 0,
         1 + CASE WHEN CAST(f.depth AS INTEGER) > 12 THEN 12 WHEN f.depth GLOB '[0-9]*' THEN CAST(f.depth AS INTEGER) ELSE 12 END,
         NULL, NULL, NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         CASE WHEN f.uses_eval = 'true' THEN 'yes' END, NULL,
         NULL, NULL, NULL, NULL,
         coalesce(nullif(f.op, ''), '(none)'),
         nullif(f.expr_type, ''),
         nullif(f.reference, ''),
         CASE WHEN f.reference <> '' THEN coalesce(nullif(f.resolution, ''), 'not recorded') END,
         CASE WHEN f.target_id <> ''
              THEN coalesce((SELECT 'saved filter "' || s.name || '"' FROM saved_filters s WHERE s.row_id = f.target_id),
                            (SELECT 'presentation column "' || coalesce((SELECT t.name FROM presentation_tables t WHERE t.row_id = p.table_id), p.table_id) || '"."' || p.name || '"'
                             FROM presentation_columns p WHERE p.row_id = f.target_id),
                            f.target_id) END,
         CASE WHEN trim(f.expr_text, char(9, 10, 11, 12, 13, 28, 29, 30, 31, 32, 133, 160)) <> '' THEN f.expr_text END,
         NULL, NULL, NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL, NULL,
         f.row_id, NULL
  FROM (SELECT x.*, replace(x.row_id, rtrim(x.row_id, replace(x.row_id, '#', '')), '') AS tail
        FROM analysis_filters x WHERE x.owner_id IN (SELECT row_id FROM mine)) f
  UNION ALL
  SELECT p.analysis_id, 3,
         CASE WHEN p.position GLOB '[0-9]*' AND p.position NOT GLOB '*[^0-9]*' THEN CAST(p.position AS INTEGER) ELSE 2147483647 END, p.row_id, 0, '', 0, 1,
         NULL, NULL, NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL, NULL, NULL,
         p.position, coalesce(nullif(p.prompt_type, ''), 'not recorded'), nullif(p.operator, ''), nullif(p.set_variable, ''),
         nullif(p.ui_control, ''), nullif(p.column_formula, ''),
         NULL, NULL, NULL, NULL, NULL,
         p.row_id, NULL
  FROM analysis_prompts p WHERE p.analysis_id IN (SELECT row_id FROM mine)
  UNION ALL
  SELECT v.analysis_id, 4,
         CASE WHEN v.position GLOB '[0-9]*' AND v.position NOT GLOB '*[^0-9]*' THEN CAST(v.position AS INTEGER) ELSE 2147483647 END, v.row_id, 0, '', 0, 1,
         NULL, NULL, NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL, NULL, NULL,
         v.position || ' ' || v.name, coalesce(nullif(v.view_type, ''), 'not recorded'),
         CASE WHEN v.display_type <> '' THEN v.display_type || CASE WHEN v.display_subtype <> '' THEN ' / ' || v.display_subtype ELSE '' END END,
         v.bound_column_count,
         CASE WHEN v.references_views <> '0' THEN v.references_views END,
         v.row_id, NULL
  FROM analysis_views v WHERE v.analysis_id IN (SELECT row_id FROM mine))
ORDER BY report_id, section, n1, s1, n2, s2, n3
