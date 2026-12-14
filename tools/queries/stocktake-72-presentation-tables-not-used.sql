-- name: stocktake-72-presentation-tables-not-used
-- purpose: The presentation tables no report uses, in the subject areas that some report does use: no report column is linked to any column of the table.
-- parameters: none
-- kind: stocktake
-- order: 72
-- title: Presentation tables no report uses
-- needs: no problem
-- note: The tables of a subject area that no report uses are not repeated here: the section before counts them. A column named only inside a calculation, a filter or a prompt is not linked, so a table listed here can still be used that way: see the count of calculations in the first section.
-- empty: Every presentation table of a subject area in use has a column that a report column is linked to.
-- cap: 100
SELECT s.name AS "subject area", t.name AS "presentation table",
       (SELECT count(*) FROM presentation_columns c WHERE c.table_id = t.row_id) AS "columns",
       t.row_id AS cite
FROM presentation_tables t
JOIN presentation_subject_areas s ON s.row_id = t.subject_area_id
WHERE EXISTS (SELECT 1 FROM report_lineage l WHERE l.subject_area_id = s.row_id)
  AND NOT EXISTS (SELECT 1 FROM report_lineage l JOIN presentation_columns c ON c.row_id = l.presentation_column_id
                  WHERE c.table_id = t.row_id AND l.resolution IN ('exact', 'case_normalised', 'alias'))
ORDER BY s.name, s.row_id, t.name, t.row_id
