-- name: areas-list
-- purpose: Every subject area with the number of its presentation columns and how many of those are measures.
-- parameters: none
-- kind: areas
-- order: 1
SELECT a.row_id, a.name,
       (SELECT count(*) FROM presentation_columns c JOIN presentation_tables t ON t.row_id = c.table_id
         WHERE t.subject_area_id = a.row_id) AS columns,
       (SELECT count(*) FROM presentation_columns c JOIN presentation_tables t ON t.row_id = c.table_id
          JOIN logical_columns l ON l.row_id = c.logical_column_id
         WHERE t.subject_area_id = a.row_id AND l.is_measure = 'true') AS measures
  FROM presentation_subject_areas a
 ORDER BY a.row_id
