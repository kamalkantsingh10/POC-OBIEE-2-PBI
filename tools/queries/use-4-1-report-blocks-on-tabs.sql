-- name: use-4-1-report-blocks-on-tabs
-- purpose: The report blocks built on the subject area in reports placed on a dashboard page, when a tab uses a column of it (the name matched as for the Slice), and the link of their columns to the repository.
-- parameters: :area the Row identifier of the subject area
-- kind: use
-- stage: 4
-- order: 1
SELECT 'analysis_criteria' AS "table", c.row_id AS row_id, 'a block on the subject area in a report placed on a tab' AS why
  FROM analysis_criteria c JOIN presentation_subject_areas a ON a.row_id = :area
 WHERE (trim(c.subject_area, '"') = a.name
        OR (NOT EXISTS (SELECT 1 FROM presentation_subject_areas x WHERE x.name = trim(c.subject_area, '"'))
            AND lower(trim(c.subject_area, '"')) = lower(a.name)
            AND a.rowid = (SELECT max(x.rowid) FROM presentation_subject_areas x
                            WHERE lower(x.name) = lower(trim(c.subject_area, '"')))))
   AND EXISTS (SELECT 1 FROM scope WHERE "table" = 'presentation_columns')
   AND EXISTS (SELECT 1 FROM dashboard_contents x JOIN dashboard_pages p ON p.row_id = x.container_id
                WHERE x.target_id = c.analysis_id)
UNION ALL
SELECT 'report_lineage', row_id, 'the link of a column of such a block to the repository'
  FROM report_lineage WHERE criteria_id IN (SELECT row_id FROM scope WHERE "table" = 'analysis_criteria')
