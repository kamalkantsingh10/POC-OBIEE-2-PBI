-- name: scope-2-1-named-in-formulas
-- purpose: Logical columns that a formula, an aggregation rule, a source or a row filter of the Slice refers to, and the hierarchy of a level referred to.
-- parameters: none
-- kind: scope
-- stage: 2
-- order: 1
SELECT 'logical_columns' AS "table", l.value AS row_id FROM kb_links l JOIN scope s ON s."table" = l.from_table AND s.row_id = l.from_id
 WHERE l.value_table = 'logical_columns' AND l.from_table || '.' || l.from_column IN (
        'logical_columns.derived_expr_refs', 'logical_columns.mapping_expr_refs', 'aggregation_rules.expr_refs',
        'logical_table_sources.fragment_refs', 'logical_table_sources.where_refs',
        'logical_table_sources.group_by_refs', 'lts_column_map.logical_expr_refs', 'security_rls.expr_refs')
UNION ALL
SELECT 'logical_dimensions', v.dimension_id FROM kb_links l JOIN scope s ON s."table" = l.from_table AND s.row_id = l.from_id
  JOIN logical_levels v ON v.row_id = l.value
 WHERE l.value_table = 'logical_levels' AND l.from_table || '.' || l.from_column IN (
        'logical_columns.derived_expr_refs', 'logical_columns.mapping_expr_refs', 'aggregation_rules.expr_refs',
        'logical_table_sources.fragment_refs', 'logical_table_sources.where_refs',
        'logical_table_sources.group_by_refs', 'lts_column_map.logical_expr_refs', 'security_rls.expr_refs')
