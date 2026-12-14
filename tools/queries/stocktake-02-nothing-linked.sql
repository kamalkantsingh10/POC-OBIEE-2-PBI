-- name: stocktake-02-nothing-linked
-- purpose: A row when there is a catalog and not one report column is linked to a presentation column of the repository, so nothing reliable says what uses a subject area.
-- parameters: none
-- kind: stocktake problem
-- order: 2
SELECT 'The catalog has ' || (SELECT count(*) FROM analyses) || ' reports with ' || (SELECT count(*) FROM analysis_columns)
       || ' report columns, and not one report column is linked to a presentation column of the repository ('
       || coalesce((SELECT group_concat(said, ', ') FROM (SELECT resolution || ': ' || count(*) AS said FROM report_lineage GROUP BY resolution ORDER BY resolution)),
                   'no report column was looked up')
       || '). The repository has ' || (SELECT count(*) FROM presentation_subject_areas) || ' subject areas. '
       || 'Either the catalog and the repository come from different systems, or only one of them was extracted. '
       || 'What is in the catalog is listed below; what depends on which subject area, what nothing uses and the order of work cannot be worked out.' AS problem
WHERE (EXISTS (SELECT 1 FROM analyses) OR EXISTS (SELECT 1 FROM dashboards) OR EXISTS (SELECT 1 FROM dashboard_pages))
  AND NOT EXISTS (SELECT 1 FROM report_lineage WHERE resolution IN ('exact', 'case_normalised', 'alias'))
