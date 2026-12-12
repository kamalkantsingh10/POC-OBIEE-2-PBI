-- name: unit-overview-01-subject-area
-- purpose: The subject area.
-- parameters: none
-- kind: unit overview
-- order: 10
-- verbatim: other names (aliases), auto-aggregate setting
SELECT a.name AS "subject area",
       a.business_model AS "built on business model",
       CASE WHEN a.implicit_fact_column_id = '' THEN 'none recorded'
            ELSE coalesce((SELECT '"' || coalesce((SELECT t.name FROM logical_tables t WHERE t.row_id = c.table_id), c.table_id) || '"."' || c.name || '"'
                           FROM logical_columns c WHERE c.row_id = a.implicit_fact_column_id), '(a column that is not in this subject area''s database)')
       END AS "implicit fact column (the measure OBIEE uses when a query names no measure)",
       nullif(a.aliases, '') AS "other names (aliases)",
       nullif(a.is_auto_aggregate, '') AS "auto-aggregate setting",
       a.row_id AS cite
FROM presentation_subject_areas a
WHERE a.row_id = (SELECT value FROM manifest WHERE key = 'subject_area_id')
