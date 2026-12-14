-- name: use-fact-1-what-the-tabs-use
-- purpose: How much of the subject area the tabs use, where that was found, and, when it is nothing, why.
-- parameters: :area the Row identifier of the subject area
-- kind: use fact
-- order: 1
WITH cols AS (
       SELECT c.row_id FROM presentation_columns c JOIN presentation_tables t ON t.row_id = c.table_id
        WHERE t.subject_area_id = :area),
     linked AS (
       -- a report uses the subject area when one of its columns is linked to a presentation column of it
       SELECT DISTINCT l.analysis_id AS report FROM report_lineage l
        WHERE l.resolution IN ('exact', 'case_normalised', 'alias') AND l.presentation_column_id IN (SELECT row_id FROM cols)),
     built AS (
       SELECT DISTINCT l.analysis_id AS report FROM report_lineage l WHERE l.subject_area_id = :area),
     placed AS (
       SELECT DISTINCT x.container_id AS tab, x.target_id AS report
         FROM dashboard_contents x JOIN dashboard_pages p ON p.row_id = x.container_id
        WHERE x.target_id IN (SELECT report FROM linked))
SELECT 'used_rows' AS key, (SELECT count(*) FROM used) AS value, 'rows of the Slice that a tab uses' AS meaning
UNION ALL SELECT 'slice_rows', (SELECT count(*) FROM scope s JOIN kb_ids i ON i."table" = s."table" AND i.id = s.row_id),
       'rows of the Slice that have a Row identifier'
UNION ALL SELECT 'start_rows', (SELECT count(*) FROM used_start), 'rows the walk started from (the table kb_used_start says why each)'
UNION ALL SELECT 'presentation_columns_used', (SELECT count(*) FROM used WHERE "table" = 'presentation_columns'),
       'presentation columns of the subject area that a tab uses'
UNION ALL SELECT 'presentation_columns', (SELECT count(*) FROM cols), 'presentation columns the subject area has'
UNION ALL SELECT 'tabs', (SELECT count(DISTINCT tab) FROM placed), 'tabs (dashboard pages) that place a report with a column linked to the subject area'
UNION ALL SELECT 'reports_on_tabs', (SELECT count(DISTINCT report) FROM placed), 'reports placed on a tab with a column linked to the subject area'
UNION ALL SELECT 'why_nothing',
       CASE WHEN EXISTS (SELECT 1 FROM used) THEN ''
            WHEN NOT EXISTS (SELECT 1 FROM analyses)
              THEN 'the Knowledge Base holds no report: the estate was extracted without a Web Catalog, or its catalog has none'
            WHEN NOT EXISTS (SELECT 1 FROM built)
              THEN 'no report is built on this subject area'
            WHEN NOT EXISTS (SELECT 1 FROM linked)
              THEN (SELECT count(*) FROM built) || ' report(s) are built on this subject area and none of their columns is linked to a presentation column of it'
            ELSE (SELECT count(*) FROM linked) || ' report(s) have a column linked to this subject area and no dashboard page places any of them'
       END,
       'why no row is used; empty when rows are used'
