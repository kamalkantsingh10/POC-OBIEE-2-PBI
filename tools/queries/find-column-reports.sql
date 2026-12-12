-- name: find-column-reports
-- purpose: The report columns that use one column users see, each with its heading and the catalog path of its report.
-- parameters: :column the row identifier of the column users see
-- kind: find columns
-- order: 6
SELECT u.analysis_column_id AS ident,
       COALESCE(rc.heading, '') AS heading,
       COALESCE(r.catalog_path, '') AS path
FROM report_lineage u
LEFT JOIN analysis_columns rc ON rc.row_id = u.analysis_column_id
LEFT JOIN analyses r ON r.row_id = u.analysis_id
WHERE u.presentation_column_id = :column
ORDER BY u.rowid
