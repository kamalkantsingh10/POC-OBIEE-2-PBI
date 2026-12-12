-- name: gold-names-1-columns
-- purpose: Every database table of the subject area and every column of it, for the list Data Engineering fills in with gold names (Architecture AD-31): the table first, on a line of its own with no column, then its columns in the order the repository lists them. Used by a tab when the row is one of the rows the tabs use.
-- parameters: none
-- kind: gold-names
-- order: 10
SELECT t.container AS obiee_schema,
       t.name AS obiee_table,
       '' AS obiee_column,
       CASE WHEN EXISTS (SELECT 1 FROM kb_used u WHERE u."table" = 'physical_tables' AND u.row_id = t.row_id)
                 OR EXISTS (SELECT 1 FROM physical_columns c JOIN kb_used u ON u."table" = 'physical_columns' AND u.row_id = c.row_id
                            WHERE c.table_id = t.row_id)
            THEN 'yes' ELSE 'no' END AS used_by_tab,
       t.row_id AS row_id,
       0 AS position
FROM physical_tables t
UNION ALL
SELECT t.container, t.name, c.name,
       CASE WHEN EXISTS (SELECT 1 FROM kb_used u WHERE u."table" = 'physical_columns' AND u.row_id = c.row_id)
            THEN 'yes' ELSE 'no' END,
       c.row_id,
       CASE WHEN c.position GLOB '[0-9]*' AND c.position NOT GLOB '*[^0-9]*' THEN CAST(c.position AS INTEGER) ELSE 2147483647 END
FROM physical_columns c
JOIN physical_tables t ON t.row_id = c.table_id
ORDER BY 1, 2, 6, 3
