-- name: find-pages-report-areas
-- purpose: The subject area each report names, as the report writes it, one row for each of the report's criteria.
-- parameters: none
-- kind: find pages
-- order: 4
SELECT c.analysis_id AS report_ident, c.subject_area AS area
FROM analysis_criteria c
ORDER BY c.rowid
