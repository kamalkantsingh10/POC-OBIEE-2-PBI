-- name: use-fact-2-not-counted-in
-- purpose: What is left out of what the tabs use, or cannot be found: reports no dashboard page places, and the places where a report on a tab names columns only inside a text (a calculation, a filter, a prompt), which the Knowledge Base does not link to a presentation column.
-- parameters: :area the Row identifier of the subject area
-- kind: use fact
-- order: 2
WITH cols AS (
       SELECT c.row_id FROM presentation_columns c JOIN presentation_tables t ON t.row_id = c.table_id
        WHERE t.subject_area_id = :area),
     on_tab AS (
       SELECT DISTINCT x.target_id AS report
         FROM dashboard_contents x JOIN dashboard_pages p ON p.row_id = x.container_id),
     linked AS (
       SELECT DISTINCT l.analysis_id AS report, l.presentation_column_id AS col FROM report_lineage l
        WHERE l.resolution IN ('exact', 'case_normalised', 'alias') AND l.presentation_column_id IN (SELECT row_id FROM cols)),
     mine AS (
       -- the reports on a tab that are built on the subject area
       SELECT DISTINCT l.analysis_id AS report FROM report_lineage l
        WHERE l.subject_area_id = :area AND l.analysis_id IN (SELECT report FROM on_tab))
SELECT 'reports_on_no_tab' AS key,
       (SELECT count(DISTINCT report) FROM linked WHERE report NOT IN (SELECT report FROM on_tab)) AS value,
       'reports with a column linked to the subject area that no dashboard page places: what they use is not counted as used' AS meaning
UNION ALL SELECT 'presentation_columns_only_reports_on_no_tab_use',
       (SELECT count(DISTINCT col) FROM linked WHERE col NOT IN (SELECT row_id FROM used WHERE "table" = 'presentation_columns')),
       'presentation columns that only such reports use: not counted as used'
UNION ALL SELECT 'calculated_report_columns_on_tabs',
       (SELECT count(*) FROM report_lineage l WHERE l.subject_area_id = :area AND l.resolution = 'not_a_column_reference'
           AND trim(l.reference_text, char(9, 10, 13, 32)) <> '' AND l.analysis_id IN (SELECT report FROM on_tab)),
       'columns of reports on a tab whose formula is a calculation: a column named inside one counts as used only where the extractor linked the name (report_column_uses, named_in_texts_on_tabs below); a Knowledge Base without that table does not count them'
UNION ALL SELECT 'unresolved_report_columns_on_tabs',
       (SELECT count(*) FROM report_lineage l WHERE l.subject_area_id = :area AND l.resolution = 'unresolved'
           AND l.analysis_id IN (SELECT report FROM on_tab)),
       'columns of reports on a tab that name a column the subject area does not have'
UNION ALL SELECT 'filter_expressions_not_linked',
       (SELECT count(*) FROM analysis_filters f WHERE f.scope = 'analysis' AND f.owner_id IN (SELECT report FROM mine)
           AND trim(f.expr_text, char(9, 10, 13, 32)) <> ''),
       'filter expressions with a text of their own (a column, a formula or a value) in reports on a tab: a column named in one counts as used only where the extractor linked the name (report_column_uses, named_in_texts_on_tabs below); a Knowledge Base without that table does not count them'
UNION ALL SELECT 'prompt_columns_not_linked',
       (SELECT count(*) FROM analysis_prompts q WHERE q.analysis_id IN (SELECT report FROM mine)
           AND trim(q.column_formula, char(9, 10, 13, 32)) <> ''),
       'prompts of reports on a tab that ask about a column or formula: a column named in one counts as used only where the extractor linked the name (report_column_uses, named_in_texts_on_tabs below); a Knowledge Base without that table does not count them'
UNION ALL SELECT 'dashboard_prompts_on_tabs',
       (SELECT count(*) FROM dashboard_contents x
         WHERE substr(x.element, -16) = 'globalFilterView'
           AND x.container_id IN (SELECT y.container_id FROM dashboard_contents y JOIN dashboard_pages p ON p.row_id = y.container_id
                                   WHERE y.target_id IN (SELECT report FROM mine))),
       'dashboard prompts placed on those tabs: the prompt object is not read, so the columns it asks about are not known'
