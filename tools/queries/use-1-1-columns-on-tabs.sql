-- name: use-1-1-columns-on-tabs
-- purpose: The presentation columns of the subject area that a tab uses: a column of a report placed on a dashboard page is linked to it (the names match as written, or when letter case is ignored).
-- parameters: :area the Row identifier of the subject area
-- kind: use
-- stage: 1
-- order: 1
SELECT 'presentation_columns' AS "table", c.row_id AS row_id,
       'linked from ' || count(DISTINCT l.analysis_column_id) || ' report column(s) of ' || count(DISTINCT l.analysis_id)
         || ' report(s) placed on ' || count(DISTINCT x.container_id) || ' tab(s)' AS why
  FROM report_lineage l
  JOIN presentation_columns c ON c.row_id = l.presentation_column_id
  JOIN presentation_tables t ON t.row_id = c.table_id AND t.subject_area_id = :area
  JOIN dashboard_contents x ON x.target_id = l.analysis_id
  JOIN dashboard_pages p ON p.row_id = x.container_id
 WHERE l.resolution IN ('exact', 'case_normalised', 'alias')
 GROUP BY c.row_id
