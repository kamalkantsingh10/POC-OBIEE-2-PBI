-- name: scope-8-2-errors
-- purpose: The extraction errors about an object of the Slice: by its Row identifier or, for a catalog object, its path.
-- parameters: none
-- kind: scope
-- stage: 8
-- order: 2
-- rows: by rowid
SELECT 'errors' AS "table", e.rowid AS row_id FROM errors e
 WHERE e.source_id <> '' AND (e.source_id IN (SELECT row_id FROM scope)
    OR e.source_id IN (SELECT catalog_path FROM analyses WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'analyses'))
    OR e.source_id IN (SELECT catalog_path FROM dashboards WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'dashboards'))
    OR e.source_id IN (SELECT catalog_path FROM dashboard_pages WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'dashboard_pages'))
    OR e.source_id IN (SELECT catalog_path FROM saved_filters WHERE row_id IN (SELECT row_id FROM scope WHERE "table" = 'saved_filters')))
