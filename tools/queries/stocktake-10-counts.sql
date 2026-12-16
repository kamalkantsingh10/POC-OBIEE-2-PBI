-- name: stocktake-10-counts
-- purpose: How much there is: subject areas, dashboards, tabs (a tab is a page of a dashboard), reports, report columns, and how many report columns are linked to a presentation column of the repository and how many are not, each reason counted.
-- parameters: none
-- kind: stocktake
-- order: 10
-- title: Counts
-- note: A report column that is not linked can still use a presentation column: a calculation names columns inside its formula, and no link says so. Read the counts of reasons before trusting any statement below that something is not used.
SELECT what, n AS "count" FROM (
  SELECT 10 AS place, '' AS sub, 'subject areas' AS what, (SELECT count(*) FROM presentation_subject_areas) AS n
  UNION ALL SELECT 20, '', 'dashboards', (SELECT count(*) FROM dashboards)
  UNION ALL SELECT 30, '', 'tabs', (SELECT count(*) FROM dashboard_pages)
  UNION ALL SELECT 40, '', 'reports', (SELECT count(*) FROM analyses)
  UNION ALL SELECT 41, '', 'reports placed on at least one tab',
                   (SELECT count(DISTINCT c.target_id) FROM dashboard_contents c JOIN dashboard_pages p ON p.row_id = c.container_id JOIN analyses a ON a.row_id = c.target_id)
  UNION ALL SELECT 42, '', 'references to a report on a tab that lead to no report of this Knowledge Base: not resolved, or resolved to something that was not extracted as a report (a report is on the tab all the same, and is not in the lists below)',
                   (SELECT count(*) FROM dashboard_contents c JOIN dashboard_pages p ON p.row_id = c.container_id
                    WHERE c.element LIKE '%}reportRef' AND NOT EXISTS (SELECT 1 FROM analyses a WHERE a.row_id = c.target_id))
  UNION ALL SELECT 50, '', 'report columns', (SELECT count(*) FROM analysis_columns)
  UNION ALL SELECT 60, '', 'report columns linked to the repository', (SELECT count(*) FROM report_lineage WHERE resolution IN ('exact', 'case_normalised', 'alias'))
  UNION ALL SELECT 61, resolution,
                   'linked: ' || CASE resolution WHEN 'exact' THEN 'the names match as written (exact)'
                                                 WHEN 'case_normalised' THEN 'the names match only when letter case is ignored (case_normalised)'
                                                 WHEN 'alias' THEN 'a name matches only through an alias the repository keeps (alias)'
                                                 ELSE resolution END, count(*)
            FROM report_lineage WHERE resolution IN ('exact', 'case_normalised', 'alias') GROUP BY resolution
  UNION ALL SELECT 70, '', 'report columns not linked to the repository',
                   (SELECT count(*) FROM analysis_columns) - (SELECT count(*) FROM report_lineage WHERE resolution IN ('exact', 'case_normalised', 'alias'))
  UNION ALL SELECT 71, resolution,
                   'not linked: ' || CASE resolution
                       WHEN 'not_a_column_reference' THEN 'the formula is a calculation, so the columns named inside it were not looked for (not_a_column_reference)'
                       WHEN 'unresolved' THEN 'the formula names a column and the repository has none of that name in that subject area (unresolved)'
                       WHEN 'outside_semantic_model' THEN 'the report queries something that is not a subject area, such as an uploaded dataset (outside_semantic_model)'
                       WHEN '' THEN 'no reason recorded'
                       ELSE resolution END, count(*)
            FROM report_lineage WHERE resolution NOT IN ('exact', 'case_normalised', 'alias') GROUP BY resolution
  UNION ALL SELECT 72, '', 'not linked: the report column has no row in the table of links', missing.n
            FROM (SELECT count(*) AS n FROM analysis_columns c WHERE NOT EXISTS (SELECT 1 FROM report_lineage l WHERE l.analysis_column_id = c.row_id)) missing
            WHERE missing.n > 0)
ORDER BY place, sub
