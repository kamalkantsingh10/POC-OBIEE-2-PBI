-- name: scope-7-1-variables
-- purpose: The variables a row of the Slice refers to in a reference list or names inside VALUEOF(...), and the init blocks that set them.
-- parameters: none
-- kind: scope
-- stage: 7.1
-- order: 1
SELECT 'variables' AS "table", l.value AS row_id FROM kb_links l JOIN scope s ON s."table" = l.from_table AND s.row_id = l.from_id
 WHERE l.value_table = 'variables' AND l.position <> ''
UNION ALL
SELECT 'variables', u.variable_id FROM variable_uses u JOIN scope s ON s."table" = u.owner_table AND s.row_id = u.owner_id
UNION ALL
SELECT 'init_blocks', init_block_id FROM variables WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'variables')
