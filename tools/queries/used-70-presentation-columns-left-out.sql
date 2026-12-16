-- name: used-70-presentation-columns-left-out
-- purpose: Left out: the presentation columns of the subject area that no tab uses.
-- parameters: none
-- kind: used
-- order: 70
-- cap: 100
-- note: A shared design lists these as left out, with the count, and does not design them. A column named only inside a calculation, a filter or a prompt of a report is not linked, so a column listed here can still be used that way: the figures at the top count those places.
-- empty: None: a tab uses every presentation column of the subject area.
SELECT t.name AS "presentation table", c.name AS "presentation column",
       nullif((SELECT count(DISTINCT l.analysis_id) FROM report_lineage l
                WHERE l.presentation_column_id = c.row_id AND l.resolution IN ('exact', 'case_normalised', 'alias')), 0) AS "reports on no tab that use it",
       c.row_id AS cite
FROM presentation_columns c
JOIN presentation_tables t ON t.row_id = c.table_id
WHERE t.subject_area_id = (SELECT value FROM manifest WHERE key = 'subject_area_id')
  AND NOT EXISTS (SELECT 1 FROM kb_used u WHERE u."table" = 'presentation_columns' AND u.row_id = c.row_id)
ORDER BY t.row_id, c.row_id
