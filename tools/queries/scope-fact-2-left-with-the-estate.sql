-- name: scope-fact-2-left-with-the-estate
-- purpose: The errors and gaps of the estate that were not copied into the Slice, by kind, and the gaps by kind and object type with their rows and occurrences.
-- parameters: none
-- kind: scope fact
-- order: 2
SELECT 'errors_not_copied' AS key,
       CASE WHEN count(*) = 0 THEN '0' ELSE sum(n) || ' (' || group_concat(n || ' ' || kind, ', ') || ')' END AS value
  FROM (SELECT kind, count(*) AS n FROM errors WHERE rowid NOT IN (SELECT CAST(row_id AS INTEGER) FROM scope WHERE "table" = 'errors') GROUP BY kind ORDER BY kind)
UNION ALL
SELECT 'unparsed_not_copied',
       CASE WHEN count(*) = 0 THEN '0' ELSE sum(n) || ' (' || group_concat(n || ' ' || kind, ', ') || ')' END
  FROM (SELECT kind, count(*) AS n FROM unparsed WHERE rowid NOT IN (SELECT CAST(row_id AS INTEGER) FROM scope WHERE "table" = 'unparsed') GROUP BY kind ORDER BY kind)
UNION ALL
SELECT 'unparsed_not_copied_by_type', COALESCE(group_concat(line, char(10)), '')
  FROM (SELECT kind || ' | ' || object_type || ' | ' || count(*) || ' | ' ||
               sum(CASE WHEN occurrences <> '' AND occurrences NOT GLOB '*[^0-9]*' THEN CAST(occurrences AS INTEGER) ELSE 1 END) AS line
          FROM unparsed WHERE rowid NOT IN (SELECT CAST(row_id AS INTEGER) FROM scope WHERE "table" = 'unparsed')
         GROUP BY kind, object_type ORDER BY kind || ' | ' || object_type)
