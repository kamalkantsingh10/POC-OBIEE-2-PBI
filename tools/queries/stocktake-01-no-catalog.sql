-- name: stocktake-01-no-catalog
-- purpose: A row when the Knowledge Base holds no catalog (no dashboard, no tab and no report), so nothing says what uses a subject area.
-- parameters: none
-- kind: stocktake problem
-- order: 1
SELECT 'This Knowledge Base holds no catalog: no dashboard, no tab and no report was extracted. Nothing says which tab uses which subject area, '
       || 'so the subject areas are listed below and no order is proposed. Extract the Web Catalog of the same system as the repository, then run the stocktake again.' AS problem
WHERE NOT EXISTS (SELECT 1 FROM analyses) AND NOT EXISTS (SELECT 1 FROM dashboards) AND NOT EXISTS (SELECT 1 FROM dashboard_pages)
