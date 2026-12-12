-- name: used-40-rows-by-table
-- purpose: Rows a tab uses against rows of the Slice, table by table (the tables whose rows have a Row identifier).
-- parameters: none
-- kind: used
-- order: 40
-- empty: The Slice holds no row with a Row identifier.
SELECT i."table" AS "table", count(*) AS "rows in the Slice",
       (SELECT count(*) FROM kb_used u WHERE u."table" = i."table") AS "of which a tab uses"
FROM kb_ids i
GROUP BY i."table"
ORDER BY i."table"
