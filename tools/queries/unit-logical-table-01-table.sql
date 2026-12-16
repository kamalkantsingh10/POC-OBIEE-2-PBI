-- name: unit-logical-table-01-table
-- purpose: The logical table.
-- parameters: :subject the row identifier of the logical table
-- kind: unit logical_table
-- order: 10
SELECT t.name AS "logical table",
       t.business_model AS "business model",
       t.source_count AS "table sources the repository declares for it",
       nullif(t.is_lookup_table, '') AS "marked as a lookup table (read through the LOOKUP function, typically for translated names; not joined like a dimension)",
       (SELECT count(*) FROM logical_columns c WHERE c.table_id = t.row_id) AS "columns (counted)",
       (SELECT count(*) FROM logical_columns c WHERE c.table_id = t.row_id AND c.is_measure = 'true') AS "of which measures",
       (SELECT count(*) FROM logical_columns c WHERE c.table_id = t.row_id
          AND NOT EXISTS (SELECT 1 FROM presentation_columns p JOIN presentation_tables pt ON pt.row_id = p.table_id
                          WHERE p.logical_column_id = c.row_id
                            AND pt.subject_area_id = (SELECT value FROM manifest WHERE key = 'subject_area_id'))) AS "not shown to report authors in this subject area",
       (SELECT count(*) FROM logical_table_sources s WHERE s.logical_table_id = t.row_id) AS "table sources described below",
       t.row_id AS cite,
       'logical_tables' AS required
FROM logical_tables t
WHERE t.row_id = :subject
