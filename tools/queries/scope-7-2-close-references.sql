-- name: scope-7-2-close-references
-- purpose: Rows that a row of the Slice points at and nothing above brought: only the row pointed at, so that every reference resolves inside the Slice.
-- parameters: none
-- kind: scope
-- stage: 7.2
-- order: 1
SELECT l.value_table AS "table", l.value AS row_id FROM kb_links l JOIN scope s ON s."table" = l.from_table AND s.row_id = l.from_id
 WHERE l.from_table <> 'variable_uses'
