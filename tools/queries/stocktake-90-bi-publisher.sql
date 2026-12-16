-- name: stocktake-90-bi-publisher
-- purpose: The BI Publisher reports (.xdo) and data models (.xdm) of the catalog, counted by top-level catalog folder. They are out of scope: they move to Power BI paginated reports as a separate piece of work, and nothing in them was read.
-- parameters: none
-- kind: stocktake
-- order: 90
-- title: Out of scope: BI Publisher
-- note: Each is one out_of_scope row of unparsed.csv, its catalog path as the detail. A data model kept inside a report's folder is counted as a data model of its own. Mobile App Designer apps (.xma) and BI Publisher sub-templates and style templates (.xsb, .xss) are not counted here.
-- empty: The catalog holds no BI Publisher report and no BI Publisher data model.
SELECT folder AS "top-level catalog folder", reports, "data models" FROM (
  SELECT 0 AS place,
         CASE WHEN instr(detail, '/') > 0 THEN substr(detail, 1, instr(detail, '/') - 1) ELSE '(top of the catalog)' END AS folder,
         sum(object_type = 'BI Publisher report') AS reports, sum(object_type = 'BI Publisher data model') AS "data models"
  FROM unparsed WHERE kind = 'out_of_scope' GROUP BY folder
  UNION ALL
  SELECT 1, 'total', t.reports, t.models
  FROM (SELECT count(*) AS n, sum(object_type = 'BI Publisher report') AS reports, sum(object_type = 'BI Publisher data model') AS models
        FROM unparsed WHERE kind = 'out_of_scope') t
  WHERE t.n > 0)
ORDER BY place, folder
