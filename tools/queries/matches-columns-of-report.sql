-- name: matches-columns-of-report
-- purpose: The columns of one report, in the order of the Knowledge Base: heading, formula, and the presentation and logical column of its first link to the repository (links is 0 when it has none).
-- parameters: :report the report's row identifier
-- kind: check matches
-- order: 10
SELECT c.rowid AS position,
       c.row_id AS ident,
       c.heading AS heading,
       c.formula AS formula,
       (SELECT count(*) FROM report_lineage l WHERE l.analysis_column_id = c.row_id) AS links,
       (SELECT l.presentation_column_id FROM report_lineage l WHERE l.analysis_column_id = c.row_id ORDER BY l.rowid LIMIT 1) AS presentation_ident,
       (SELECT l.logical_column_id FROM report_lineage l WHERE l.analysis_column_id = c.row_id ORDER BY l.rowid LIMIT 1) AS logical_ident
FROM analysis_columns c
WHERE c.analysis_id = :report
ORDER BY c.rowid
