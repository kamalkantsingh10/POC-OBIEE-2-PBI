-- name: tabmatches-named
-- purpose: The presentation columns one report column names inside its formula, each once, in the order the formula first names them, as the extractor linked them (report_column_uses, exact, case_normalised or alias). For a calculation these are the columns its value is computed from.
-- parameters: :column the report column's row identifier
-- kind: tab matches
-- order: 4
-- needs-table: report_column_uses
SELECT u.presentation_column_id AS column_ident,
       COALESCE(p.name, '') AS column_label,
       MIN(CAST(u.position AS INTEGER)) AS first_position,
       COUNT(*) AS times
  FROM report_column_uses u
  LEFT JOIN presentation_columns p ON p.row_id = u.presentation_column_id
 WHERE u.owner_table = 'analysis_columns' AND u.owner_id = :column
   AND u.resolution IN ('exact', 'case_normalised', 'alias') AND u.presentation_column_id <> ''
 GROUP BY u.presentation_column_id
 ORDER BY first_position, u.presentation_column_id
