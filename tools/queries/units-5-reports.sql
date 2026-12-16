-- name: units-5-reports
-- purpose: One unit for each dashboard, then one for each catalog folder that holds a report no dashboard here places; a single unit when the subject area has no report. A report belongs to the first dashboard that places it (by row identifier), otherwise to its folder.
-- parameters: none
-- kind: units
-- order: 50
WITH first_on AS (
       SELECT c.target_id AS report, min(p.dashboard_id) AS dashboard
       FROM dashboard_contents c
       JOIN dashboard_pages p ON p.row_id = c.container_id
       WHERE c.target_id IN (SELECT row_id FROM analyses)
       GROUP BY c.target_id),
     home AS (
       SELECT a.row_id AS report,
              (SELECT d.row_id FROM dashboards d WHERE d.row_id = f.dashboard) AS dashboard,
              length(rtrim(a.catalog_path, replace(a.catalog_path, '/', ''))) AS upto,
              a.catalog_path AS path
       FROM analyses a LEFT JOIN first_on f ON f.report = a.row_id),
     folders AS (
       SELECT DISTINCT CASE WHEN upto = 0 THEN '' ELSE substr(path, 1, upto - 1) END AS folder
       FROM home WHERE dashboard IS NULL),
     sets AS (
       SELECT 0 AS section, row_id AS place, name,
              'Reports on dashboard "' || replace(replace(name, char(13), ' '), char(10), ' ') || '"' AS title,
              row_id AS subject
       FROM dashboards
       UNION ALL
       SELECT 1, folder,
              CASE WHEN folder = '' THEN 'catalog-root'
                   ELSE substr(folder, length(rtrim(folder, replace(folder, '/', ''))) + 1) END,
              'Reports in catalog folder "' || CASE WHEN folder = '' THEN '/' ELSE replace(replace(folder, char(13), ' '), char(10), ' ') END
                || '" that no dashboard in the slice places',
              'folder:' || folder
       FROM folders)
SELECT 'reports' AS unit_id, number, name, 'reports' AS kind, title, subject
FROM (SELECT row_number() OVER (ORDER BY section, place) AS number, name, title, subject FROM sets)
WHERE EXISTS (SELECT 1 FROM analyses)
UNION ALL
SELECT 'reports', NULL, NULL, 'reports', 'Reports built on the subject area', ''
WHERE NOT EXISTS (SELECT 1 FROM analyses)
ORDER BY number
