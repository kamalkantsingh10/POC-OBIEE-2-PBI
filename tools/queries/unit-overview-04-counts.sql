-- name: unit-overview-04-counts
-- purpose: Counts, counted from the tables of this subject area. A count has no row identifier: state it without a citation.
-- parameters: none
-- kind: unit overview
-- order: 40
SELECT (SELECT count(*) FROM presentation_tables WHERE subject_area_id = a.id) AS "presentation tables",
       (SELECT count(*) FROM presentation_columns c JOIN presentation_tables t ON t.row_id = c.table_id WHERE t.subject_area_id = a.id) AS "presentation columns",
       (SELECT count(*) FROM presentation_columns c JOIN presentation_tables t ON t.row_id = c.table_id
        JOIN logical_columns lc ON lc.row_id = c.logical_column_id
        WHERE t.subject_area_id = a.id AND lc.is_measure = 'true' AND lc.table_id IN (SELECT row_id FROM logical_tables)) AS "of which measures",
       (SELECT count(*) FROM logical_tables t WHERE EXISTS (SELECT 1 FROM logical_columns c WHERE c.table_id = t.row_id)) AS "logical tables described",
       (SELECT count(*) FROM logical_columns) AS "logical columns",
       (SELECT count(*) FROM logical_columns WHERE is_measure = 'true') AS "of which measures (those not shown to report authors are described with their logical table)",
       (SELECT count(*) FROM logical_table_sources) AS "logical table sources",
       (SELECT count(*) FROM physical_tables) AS "physical tables",
       (SELECT count(*) FROM physical_columns) AS "their columns (every column of each table, mapped or not)",
       (SELECT count(*) FROM physical_keys) AS "their keys",
       (SELECT count(*) FROM bmm_joins) AS "business-model joins",
       (SELECT count(*) FROM physical_joins) AS "physical joins",
       (SELECT count(*) FROM logical_dimensions) AS "dimensions (drill paths)",
       (SELECT count(*) FROM presentation_hierarchies) AS "hierarchies offered to report authors",
       (SELECT count(*) FROM variables) AS variables,
       (SELECT count(*) FROM security_rls) AS "security rows",
       (SELECT count(*) FROM analyses) AS "reports built on the subject area",
       (SELECT count(*) FROM dashboards) AS "dashboards placing them",
       (SELECT count(*) FROM saved_filters) AS "saved filters they use",
       (SELECT count(*) FROM errors) AS "errors about objects of the subject area",
       (SELECT count(*) FROM unparsed) AS "kinds of source content not read"
FROM (SELECT (SELECT value FROM manifest WHERE key = 'subject_area_id') AS id) a
