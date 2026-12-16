-- name: unit-reports-01-none
-- purpose: Reports built on the subject area.
-- parameters: none
-- kind: unit reports
-- order: 10
SELECT CASE WHEN instr(coalesce((SELECT value FROM manifest
                                 WHERE key = 'halves_present:' || coalesce((SELECT value FROM manifest WHERE key = 'rpd_ids'), '')), ''), 'catalog') > 0
            THEN 'No report of the estate''s Web Catalog names this subject area.'
            ELSE 'The estate has no Web Catalog half, so reports and dashboards were not examined. Calculations, filters and prompts defined inside reports are unknown.'
       END AS "reports"
WHERE NOT EXISTS (SELECT 1 FROM analyses)
