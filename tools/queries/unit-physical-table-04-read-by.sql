-- name: unit-physical-table-04-read-by
-- purpose: Logical table sources of this subject area that read the table (no row identifier here: each source is stated in the unit of its logical table).
-- parameters: :subject the row identifier of the physical table
-- kind: unit physical_table
-- order: 40
-- empty: None. The table is here because another row points at it (an alias of it, or a join).
WITH readers AS (
       SELECT m.source_id AS source
       FROM lts_column_map m JOIN physical_columns c ON c.row_id = m.physical_column_id
       WHERE c.table_id = :subject
       UNION
       SELECT m.source_id
       FROM lts_column_map__physical_expr_refs r
       JOIN lts_column_map m ON m.row_id = r.row_id
       JOIN physical_columns c ON c.row_id = r.value
       WHERE c.table_id = :subject
       UNION
       SELECT l.source_id FROM lineage l WHERE l.physical_table_id = :subject AND l.source_id <> '')
SELECT coalesce(s.name, '(a source that is not in this subject area''s database)') AS "table source",
       CASE WHEN s.row_id IS NOT NULL
            THEN coalesce((SELECT t.name FROM logical_tables t WHERE t.row_id = s.logical_table_id), s.logical_table_id) END AS "of logical table"
FROM readers r LEFT JOIN logical_table_sources s ON s.row_id = r.source
ORDER BY r.source
