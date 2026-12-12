-- name: matches-existing-kind
-- purpose: What the thing a tab replaces is: how many reports, dashboards and dashboard pages have the row identifier (each 0 or 1).
-- parameters: :ident the row identifier
-- kind: check matches
-- order: 7
SELECT (SELECT count(*) FROM analyses WHERE row_id = :ident) AS as_report,
       (SELECT count(*) FROM dashboards WHERE row_id = :ident) AS as_dashboard,
       (SELECT count(*) FROM dashboard_pages WHERE row_id = :ident) AS as_page
