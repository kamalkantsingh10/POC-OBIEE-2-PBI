-- name: use-fact-3-named-in-texts
-- purpose: What the extractor's list of the columns named inside formulas, filters and prompts adds to what the tabs use, and what in it could not be linked.
-- parameters: :area the Row identifier of the subject area
-- kind: use fact
-- order: 3
-- needs-table: report_column_uses
WITH on_tab AS (
       SELECT DISTINCT x.target_id AS owner
         FROM dashboard_contents x JOIN dashboard_pages p ON p.row_id = x.container_id),
     mine AS (
       SELECT u.* FROM report_column_uses u
        WHERE coalesce(nullif(u.analysis_id, ''), u.owner_id) IN (SELECT owner FROM on_tab)
          AND (u.presentation_column_id IN (SELECT c.row_id FROM presentation_columns c
                                              JOIN presentation_tables t ON t.row_id = c.table_id
                                             WHERE t.subject_area_id = :area)
               OR u.analysis_id IN (SELECT l.analysis_id FROM report_lineage l WHERE l.subject_area_id = :area)))
SELECT 'named_in_texts_on_tabs' AS key, (SELECT count(*) FROM mine WHERE resolution IN ('exact', 'case_normalised', 'alias')) AS value,
       'names of a presentation column of the subject area inside a formula, a filter or a prompt on a tab, linked to the column' AS meaning
UNION ALL SELECT 'presentation_columns_named_only_in_texts',
       (SELECT count(*) FROM used_start WHERE "table" = 'presentation_columns'
           AND row_id IN (SELECT presentation_column_id FROM mine WHERE resolution IN ('exact', 'case_normalised', 'alias'))
           AND row_id NOT IN (SELECT l.presentation_column_id FROM report_lineage l
                               JOIN dashboard_contents x ON x.target_id = l.analysis_id
                               JOIN dashboard_pages p ON p.row_id = x.container_id
                              WHERE l.resolution IN ('exact', 'case_normalised', 'alias') AND l.presentation_column_id IS NOT NULL)),
       'presentation columns a tab uses that only a formula, a filter or a prompt names: no report column is linked to them'
UNION ALL SELECT 'named_in_texts_not_linked', (SELECT count(*) FROM mine WHERE resolution NOT IN ('exact', 'case_normalised', 'alias')),
       'names inside a formula, a filter or a prompt on a tab that the extractor could not link to a presentation column: not counted as used'
