-- name: stocktake-74-presentation-columns-not-used
-- purpose: The presentation columns no report uses, in the presentation tables that some report does use: no report column is linked to the column.
-- parameters: none
-- kind: stocktake
-- order: 74
-- title: Presentation columns no report uses
-- needs: no problem
-- note: The columns of a table that no report uses are not repeated here: the section before counts them. A column named only inside a calculation, a filter or a prompt is not linked, so a column listed here can still be used that way.
-- empty: Every column of a presentation table in use has a report column linked to it.
-- cap: 100
SELECT s.name AS "subject area", t.name AS "presentation table", c.name AS "presentation column", c.row_id AS cite
FROM presentation_columns c
JOIN presentation_tables t ON t.row_id = c.table_id
JOIN presentation_subject_areas s ON s.row_id = t.subject_area_id
WHERE EXISTS (SELECT 1 FROM report_lineage l JOIN presentation_columns o ON o.row_id = l.presentation_column_id
              WHERE o.table_id = t.row_id AND l.resolution IN ('exact', 'case_normalised', 'alias'))
  AND NOT EXISTS (SELECT 1 FROM report_lineage l WHERE l.presentation_column_id = c.row_id AND l.resolution IN ('exact', 'case_normalised', 'alias'))
ORDER BY s.name, s.row_id, t.name, t.row_id, c.name, c.row_id
