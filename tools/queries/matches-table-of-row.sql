-- name: matches-table-of-row
-- purpose: The table a row identifier is a row of, among the tables a match could have been copied from by mistake; the first in the manifest's order.
-- parameters: :ident the row identifier
-- kind: check matches
-- order: 2
SELECT k."table" AS table_name
FROM kb_ids k
WHERE k.id = :ident
  AND k."table" IN ('presentation_columns', 'logical_columns', 'lineage', 'lts_column_map', 'analysis_columns',
                    'report_lineage', 'analyses', 'dashboards', 'dashboard_pages', 'dashboard_contents',
                    'presentation_tables', 'presentation_subject_areas', 'logical_tables', 'physical_tables',
                    'physical_columns')
ORDER BY instr(' ' || (SELECT value FROM manifest WHERE key = 'tables') || ' ', ' ' || k."table" || ' ')
LIMIT 1
