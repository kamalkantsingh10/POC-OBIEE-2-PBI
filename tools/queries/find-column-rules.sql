-- name: find-column-rules
-- purpose: Every aggregation rule: the logical column it belongs to, whether it is the default, and its text.
-- parameters: none
-- kind: find columns
-- order: 3
SELECT r.logical_column_id AS logical_ident,
       r.row_id AS ident,
       r.is_default AS is_default,
       r.expr_text AS template,
       r.expr_text_desc AS formula
FROM aggregation_rules r
ORDER BY r.rowid
