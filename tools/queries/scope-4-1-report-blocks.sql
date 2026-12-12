-- name: scope-4-1-report-blocks
-- purpose: The report blocks built on the subject area (the name as the catalog wrote it, quotes off, matched exactly, else without regard to letter case), and the link of their columns to the repository.
-- parameters: :area the Row identifier of the subject area
-- kind: scope
-- stage: 4
-- order: 1
SELECT 'analysis_criteria' AS "table", c.row_id FROM analysis_criteria c JOIN presentation_subject_areas a ON a.row_id = :area
 WHERE trim(c.subject_area, '"') = a.name
        OR (NOT EXISTS (SELECT 1 FROM presentation_subject_areas x WHERE x.name = trim(c.subject_area, '"'))
            AND lower(trim(c.subject_area, '"')) = lower(a.name)
            AND a.rowid = (SELECT max(x.rowid) FROM presentation_subject_areas x
                            WHERE lower(x.name) = lower(trim(c.subject_area, '"'))))
UNION ALL
SELECT 'report_lineage', row_id FROM report_lineage WHERE criteria_id IN (SELECT row_id FROM scope WHERE "table" = 'analysis_criteria')
