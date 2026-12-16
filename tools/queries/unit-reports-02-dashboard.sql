-- name: unit-reports-02-dashboard
-- purpose: The dashboard.
-- parameters: :subject the row identifier of the dashboard (or, for the reports of a folder, the word folder, a colon and the folder)
-- kind: unit reports
-- order: 20
-- verbatim: catalog path
SELECT d.name AS "dashboard",
       d.catalog_path AS "catalog path",
       d.page_count AS "pages it lists",
       (SELECT count(*) FROM dashboard_pages p WHERE p.dashboard_id = d.row_id) AS "of which described below (only the pages that place a report built on this subject area)",
       d.row_id AS cite
FROM dashboards d
WHERE d.row_id = :subject
