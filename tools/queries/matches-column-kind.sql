-- name: matches-column-kind
-- purpose: Which kind of column a row identifier names: how many presentation columns, logical columns and report columns have it (each 0 or 1).
-- parameters: :ident the row identifier
-- kind: check matches
-- order: 1
SELECT (SELECT count(*) FROM presentation_columns WHERE row_id = :ident) AS as_presentation,
       (SELECT count(*) FROM logical_columns WHERE row_id = :ident) AS as_logical,
       (SELECT count(*) FROM analysis_columns WHERE row_id = :ident) AS as_report
