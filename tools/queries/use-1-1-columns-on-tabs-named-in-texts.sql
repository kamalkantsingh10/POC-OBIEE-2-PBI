-- name: use-1-1-columns-on-tabs-named-in-texts
-- purpose: The presentation columns of the subject area that a tab uses only by name inside a text: a formula, a filter or a prompt of a report placed on a dashboard page, or a prompt placed on the page itself, as the extractor lists them (the names match as written, or when letter case is ignored).
-- parameters: :area the Row identifier of the subject area
-- kind: use
-- stage: 1
-- order: 1
-- needs-table: report_column_uses
SELECT 'presentation_columns' AS "table", c.row_id AS row_id,
       'named in ' || count(DISTINCT u.owner_table || ' ' || u.owner_id) || ' formula(s), filter(s) or prompt(s) of ' || count(DISTINCT coalesce(nullif(u.analysis_id, ''), u.owner_id))
         || ' report(s) or prompt(s) placed on ' || count(DISTINCT x.container_id) || ' tab(s)' AS why
  FROM report_column_uses u
  JOIN presentation_columns c ON c.row_id = u.presentation_column_id
  JOIN presentation_tables t ON t.row_id = c.table_id AND t.subject_area_id = :area
  JOIN dashboard_contents x ON x.target_id = coalesce(nullif(u.analysis_id, ''), u.owner_id)
  JOIN dashboard_pages p ON p.row_id = x.container_id
 WHERE u.resolution IN ('exact', 'case_normalised', 'alias')
 GROUP BY c.row_id
