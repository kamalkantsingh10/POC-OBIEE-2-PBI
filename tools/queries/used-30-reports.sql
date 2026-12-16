-- name: used-30-reports
-- purpose: The reports the start came from: each report placed on a tab that has a column linked to the subject area.
-- parameters: none
-- kind: used
-- order: 30
-- verbatim: catalog path
-- note: A calculation is a report column whose formula is not one column reference: the columns named inside it were not looked for, so they are not among the columns used unless another report column uses them.
-- empty: None.
WITH mine AS (
       SELECT DISTINCT l.analysis_id AS report, l.presentation_column_id AS col
       FROM report_lineage l
       JOIN kb_used_start s ON s."table" = 'presentation_columns' AND s.row_id = l.presentation_column_id
       WHERE l.resolution IN ('exact', 'case_normalised', 'alias')),
     placed AS (
       SELECT DISTINCT c.container_id AS tab, c.target_id AS report
       FROM dashboard_contents c JOIN dashboard_pages p ON p.row_id = c.container_id
       WHERE c.target_id IN (SELECT report FROM mine))
SELECT a.name AS report, a.catalog_path AS "catalog path",
       (SELECT count(*) FROM placed x WHERE x.report = a.row_id) AS "tabs that place it",
       (SELECT count(*) FROM mine m WHERE m.report = a.row_id) AS "presentation columns of the subject area it uses",
       (SELECT count(*) FROM report_lineage l WHERE l.analysis_id = a.row_id AND l.resolution = 'not_a_column_reference'
           AND l.subject_area_id = (SELECT value FROM manifest WHERE key = 'subject_area_id')
           AND trim(l.reference_text, char(9, 10, 13, 32)) <> '') AS "calculations on the subject area",
       a.row_id AS cite
FROM analyses a
WHERE a.row_id IN (SELECT report FROM placed)
ORDER BY a.catalog_path, a.row_id
