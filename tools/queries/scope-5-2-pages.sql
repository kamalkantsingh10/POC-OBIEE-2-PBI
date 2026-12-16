-- name: scope-5-2-pages
-- purpose: The dashboard pages that place a report of the Slice, their dashboards, the dashboard prompts on those pages, and the filters of those pages.
-- parameters: none
-- kind: scope
-- stage: 5
-- order: 2
SELECT 'dashboard_contents' AS "table", row_id FROM dashboard_contents
 WHERE target_id IN (SELECT analysis_id FROM analysis_criteria WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'analysis_criteria')) AND container_id IN (SELECT row_id FROM dashboard_pages)
UNION ALL
SELECT 'dashboard_pages', container_id FROM dashboard_contents WHERE target_id IN (SELECT analysis_id FROM analysis_criteria WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'analysis_criteria'))
UNION ALL
SELECT 'dashboards', dashboard_id FROM dashboard_pages WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'dashboard_pages')
UNION ALL
SELECT 'dashboard_contents', row_id FROM dashboard_contents
 WHERE (container_id IN (SELECT row_id FROM scope WHERE "table" = 'dashboards') AND target_id IN (SELECT row_id FROM scope WHERE "table" = 'dashboard_pages'))
    OR (container_id IN (SELECT row_id FROM scope WHERE "table" = 'dashboard_pages') AND substr(element, -16) = 'globalFilterView')
UNION ALL
SELECT 'analysis_filters', row_id FROM analysis_filters WHERE scope = 'dashboard' AND owner_id IN (SELECT row_id FROM scope WHERE "table" = 'dashboard_pages')
