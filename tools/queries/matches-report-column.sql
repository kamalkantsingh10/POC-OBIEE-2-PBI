-- name: matches-report-column
-- purpose: One report column: whether it is a computation, its formula, and its first link to the repository (how many links, the database column, the state of the source and the resolution); the last value is the name of where the resolution is read from, for the finding's sentence.
-- parameters: :ident the report column's row identifier
-- kind: check matches
-- order: 5
SELECT c.is_computation AS computed,
       c.formula AS formula,
       (SELECT count(*) FROM report_lineage l WHERE l.analysis_column_id = c.row_id) AS links,
       (SELECT l.physical_column_id FROM report_lineage l WHERE l.analysis_column_id = c.row_id ORDER BY l.rowid LIMIT 1) AS database_ident,
       (SELECT l.source_state FROM report_lineage l WHERE l.analysis_column_id = c.row_id ORDER BY l.rowid LIMIT 1) AS state,
       (SELECT l.resolution FROM report_lineage l WHERE l.analysis_column_id = c.row_id ORDER BY l.rowid LIMIT 1) AS outcome,
       'report_lineage resolution' AS outcome_read_from
FROM analysis_columns c
WHERE c.row_id = :ident
ORDER BY c.rowid DESC
LIMIT 1
