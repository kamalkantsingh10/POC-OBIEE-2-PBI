-- name: stocktake-70-subject-areas-not-used
-- purpose: The subject areas no report uses: no criteria block of any report queries them.
-- parameters: none
-- kind: stocktake
-- order: 70
-- title: Subject areas no report uses
-- needs: no problem
-- note: Only the reports of the extracted catalog are looked at. What a person queries directly, and what the extractor did not read, is not seen here.
-- empty: Every subject area is used by at least one report.
-- cap: 200
SELECT s.name AS "subject area",
       (SELECT count(*) FROM presentation_tables t WHERE t.subject_area_id = s.row_id) AS "presentation tables",
       (SELECT count(*) FROM presentation_columns c JOIN presentation_tables t ON t.row_id = c.table_id WHERE t.subject_area_id = s.row_id) AS "presentation columns",
       s.row_id AS cite
FROM presentation_subject_areas s
WHERE NOT EXISTS (SELECT 1 FROM report_lineage l WHERE l.subject_area_id = s.row_id)
ORDER BY s.name, s.row_id
