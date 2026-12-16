-- name: unit-reports-03-pages
-- purpose: The pages of the dashboard: under each page what the dashboard records about listing it, then what the page places, in order. A dashboard prompt restricts the reports on its page; under it are the conditions it sets.
-- parameters: :subject the row identifier of the dashboard
-- kind: unit reports
-- order: 30
-- verbatim: catalog path, listed by the dashboard as, places dashboard prompt, text, refers to
WITH
     first_on AS (
       SELECT c.target_id AS report, min(p.dashboard_id) AS dashboard
       FROM dashboard_contents c
       JOIN dashboard_pages p ON p.row_id = c.container_id
       WHERE c.target_id IN (SELECT row_id FROM analyses)
       GROUP BY c.target_id),
     home AS (
       SELECT a.row_id AS report,
              coalesce((SELECT d.row_id FROM dashboards d WHERE d.row_id = f.dashboard),
                       'folder:' || CASE WHEN length(rtrim(a.catalog_path, replace(a.catalog_path, '/', ''))) = 0 THEN ''
                                         ELSE substr(a.catalog_path, 1, length(rtrim(a.catalog_path, replace(a.catalog_path, '/', ''))) - 1) END) AS subject
       FROM analyses a LEFT JOIN first_on f ON f.report = a.row_id),
     pages AS (
       SELECT p.*, CASE WHEN p.position GLOB '[0-9]*' AND p.position NOT GLOB '*[^0-9]*' THEN CAST(p.position AS INTEGER) ELSE 2147483647 END AS place
       FROM dashboard_pages p WHERE p.dashboard_id = :subject),
     items AS (
       SELECT i.*, p.place AS page_place,
              CASE WHEN i.position GLOB '[0-9]*' AND i.position NOT GLOB '*[^0-9]*' THEN CAST(i.position AS INTEGER) ELSE 2147483647 END AS place,
              (SELECT a.row_id FROM analyses a WHERE a.row_id = i.target_id AND i.target_id <> '') AS report
       FROM dashboard_contents i JOIN pages p ON p.row_id = i.container_id)
SELECT depth, "page", "name", "catalog path", "listed by the dashboard as",
       "places report", "described", "places dashboard prompt", "reference", "prompt target",
       "condition: operator", "expression type", "refers to", "text",
       cite
FROM (
  SELECT p.place AS n1, p.row_id AS s1, 0 AS section, 0 AS n2, '' AS s2, '' AS s3, 0 AS depth,
         p.position AS "page", p.name AS "name", p.catalog_path AS "catalog path", NULL AS "listed by the dashboard as",
         NULL AS "places report", NULL AS "described", NULL AS "places dashboard prompt", NULL AS "reference", NULL AS "prompt target",
         NULL AS "condition: operator", NULL AS "expression type", NULL AS "refers to", NULL AS "text",
         p.row_id AS cite
  FROM pages p
  UNION ALL
  SELECT p.place, p.row_id, 1, 0, c.row_id, '', 1,
         NULL, NULL, NULL, c.reference,
         NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         c.row_id
  FROM pages p JOIN dashboard_contents c ON c.container_id = :subject AND c.target_id = p.row_id
  UNION ALL
  SELECT i.page_place, i.container_id, 2, i.place, i.row_id, '', 1,
         NULL, NULL, NULL, NULL,
         (SELECT a.name FROM analyses a WHERE a.row_id = i.report),
         CASE WHEN i.report IS NULL THEN NULL
              WHEN (SELECT h.subject FROM home h WHERE h.report = i.report) = :subject THEN 'in this unit, below'
              ELSE 'in the unit of '
                   || coalesce((SELECT 'dashboard "' || d.name || '"' FROM dashboards d JOIN home h ON h.subject = d.row_id WHERE h.report = i.report),
                               'its catalog folder') END,
         CASE WHEN i.report IS NULL THEN i.reference END,
         CASE WHEN i.report IS NULL THEN coalesce(nullif(i.resolution, ''), 'not recorded') END,
         CASE WHEN i.report IS NULL AND i.target_id <> '' THEN i.target_id END,
         NULL, NULL, NULL, NULL,
         i.row_id
  FROM items i
  UNION ALL
  SELECT i.page_place, i.container_id, 2, i.place, i.row_id, f.row_id, 2,
         NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         coalesce(nullif(f.op, ''), '(none)'),
         nullif(f.expr_type, ''),
         nullif(f.reference, ''),
         CASE WHEN trim(f.expr_text, char(9, 10, 11, 12, 13, 32)) <> '' THEN f.expr_text END,
         f.row_id
  FROM items i JOIN analysis_filters f ON f.owner_id = i.container_id AND f.scope = 'dashboard' AND f.reference = i.reference
  WHERE i.report IS NULL)
ORDER BY n1, s1, section, n2, s2, s3
