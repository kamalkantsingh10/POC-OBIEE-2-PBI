-- name: matches-named-in-report
-- purpose: The presentation columns, with their logical columns, that the formulas of one report's columns name inside a calculation, as the extractor linked them (report_column_uses, exact, case_normalised or alias). The report uses them as much as the columns it shows.
-- parameters: :report the report's row identifier
-- kind: check matches
-- order: 11
-- needs-table: report_column_uses
SELECT DISTINCT u.presentation_column_id AS presentation_ident,
       COALESCE(p.logical_column_id, '') AS logical_ident
  FROM report_column_uses u
  LEFT JOIN presentation_columns p ON p.row_id = u.presentation_column_id
 WHERE u.owner_table = 'analysis_columns' AND u.analysis_id = :report
   AND u.resolution IN ('exact', 'case_normalised', 'alias') AND u.presentation_column_id <> ''
 ORDER BY u.presentation_column_id
