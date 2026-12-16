-- name: used-60-presentation-tables-left-out
-- purpose: Left out: the presentation tables of the subject area with no column that a tab uses.
-- parameters: none
-- kind: used
-- order: 60
-- cap: 100
-- note: A shared design lists these as left out, with the count, and does not design them. The columns of these tables are in the list below as well.
-- empty: None: every presentation table of the subject area has a column that a tab uses.
SELECT t.name AS "presentation table",
       (SELECT count(*) FROM presentation_columns c WHERE c.table_id = t.row_id) AS columns,
       t.row_id AS cite
FROM presentation_tables t
WHERE t.subject_area_id = (SELECT value FROM manifest WHERE key = 'subject_area_id')
  AND NOT EXISTS (SELECT 1 FROM kb_used u WHERE u."table" = 'presentation_tables' AND u.row_id = t.row_id)
ORDER BY t.row_id
