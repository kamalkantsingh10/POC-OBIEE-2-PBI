-- name: stocktake-00-head
-- purpose: The lines at the top of the stocktake: the estate, when its Knowledge Base was extracted and by which extractor, and which halves (repository, catalog) were extracted.
-- parameters: none
-- kind: stocktake head
-- order: 0
SELECT what, value FROM (
  SELECT 1 AS place, 'Estate' AS what, replace(value, ' ', ', ') AS value FROM manifest WHERE key = 'rpd_ids'
  UNION ALL SELECT 2, 'Knowledge Base extracted at', value FROM manifest WHERE key = 'extracted_at'
  UNION ALL SELECT 3, 'Extractor version', value FROM manifest WHERE key = 'extractor_version'
  UNION ALL SELECT 4, 'Halves extracted for ' || substr(key, length('halves_present:') + 1),
                   CASE WHEN value = '' THEN 'none' ELSE replace(replace(value, 'rpd', 'repository'), ' ', ' and ') END
            FROM manifest WHERE key LIKE 'halves_present:%')
ORDER BY place, what
