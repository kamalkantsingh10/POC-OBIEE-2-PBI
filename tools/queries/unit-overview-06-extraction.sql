-- name: unit-overview-06-extraction
-- purpose: Where this came from (the manifest; no row identifier).
-- parameters: none
-- kind: unit overview
-- order: 60
SELECT e.estate,
       coalesce(nullif((SELECT value FROM manifest WHERE key = 'halves_present:' || e.estate), ''), 'not recorded') AS "halves of the estate that were extracted",
       CASE WHEN instr(coalesce((SELECT value FROM manifest WHERE key = 'halves_present:' || e.estate), ''), 'catalog') = 0
            THEN 'the estate has no Web Catalog half, so reports and dashboards were not examined' END AS "web catalog",
       CASE WHEN instr(coalesce((SELECT value FROM manifest WHERE key = 'halves_present:' || e.estate), ''), 'rpd') = 0
            THEN 'the estate has no repository half' END AS repository,
       (SELECT value FROM manifest WHERE key = 'kb_extracted_at') AS "Knowledge Base extracted at",
       (SELECT value FROM manifest WHERE key = 'kb_extractor_version') AS "extractor version"
FROM (SELECT coalesce((SELECT value FROM manifest WHERE key = 'rpd_ids'), '') AS estate) e
