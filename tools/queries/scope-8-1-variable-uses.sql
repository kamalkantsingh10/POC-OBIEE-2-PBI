-- name: scope-8-1-variable-uses
-- purpose: The places where a text of the Slice names a variable.
-- parameters: none
-- kind: scope
-- stage: 8
-- order: 1
SELECT 'variable_uses' AS "table", u.row_id FROM variable_uses u JOIN scope s ON s."table" = u.owner_table AND s.row_id = u.owner_id
