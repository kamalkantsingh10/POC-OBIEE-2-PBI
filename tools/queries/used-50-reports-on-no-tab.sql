-- name: used-50-reports-on-no-tab
-- purpose: Not counted as used: the reports with a column linked to the subject area that no dashboard page places.
-- parameters: none
-- kind: used
-- order: 50
-- cap: 50
-- verbatim: catalog path
-- note: A report can be opened from its folder without being on a dashboard. What only such reports use is listed as left out below, with the number of them against each column.
-- empty: None: every report with a column linked to this subject area is placed on a tab.
SELECT a.name AS report, a.catalog_path AS "catalog path",
       (SELECT count(DISTINCT l.presentation_column_id) FROM report_lineage l
          JOIN presentation_columns c ON c.row_id = l.presentation_column_id
          JOIN presentation_tables t ON t.row_id = c.table_id
         WHERE l.analysis_id = a.row_id AND l.resolution IN ('exact', 'case_normalised', 'alias')
           AND t.subject_area_id = (SELECT value FROM manifest WHERE key = 'subject_area_id')) AS "presentation columns of the subject area it uses",
       a.row_id AS cite
FROM analyses a
WHERE EXISTS (SELECT 1 FROM report_lineage l
                JOIN presentation_columns c ON c.row_id = l.presentation_column_id
                JOIN presentation_tables t ON t.row_id = c.table_id
               WHERE l.analysis_id = a.row_id AND l.resolution IN ('exact', 'case_normalised', 'alias')
                 AND t.subject_area_id = (SELECT value FROM manifest WHERE key = 'subject_area_id'))
  AND NOT EXISTS (SELECT 1 FROM dashboard_contents x JOIN dashboard_pages p ON p.row_id = x.container_id WHERE x.target_id = a.row_id)
ORDER BY a.catalog_path, a.row_id
