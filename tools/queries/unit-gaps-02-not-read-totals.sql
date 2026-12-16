-- name: unit-gaps-02-not-read-totals
-- purpose: Totals of the source content that no table holds (computed from the rows of the table unparsed in this subject area's database; no row identifier).
-- parameters: none
-- kind: unit gaps
-- order: 20
-- note: A row is one attribute, element or text of one kind of object; its occurrences are how often it is in the source over the whole estate, not only in this subject area.
SELECT what AS "kind", rows AS "rows", occurrences AS "occurrences in the source"
FROM (SELECT 0 AS place, 'all kinds together' AS what, t.rows, t.occurrences
      FROM (SELECT count(*) AS rows,
                   coalesce(sum(CASE WHEN u.occurrences GLOB '[0-9]*' AND u.occurrences NOT GLOB '*[^0-9]*' THEN CAST(u.occurrences AS INTEGER) ELSE 0 END), 0) AS occurrences
            FROM unparsed u) t
      WHERE t.rows > 0
      UNION ALL
      SELECT 1, u.kind, count(*),
             sum(CASE WHEN u.occurrences GLOB '[0-9]*' AND u.occurrences NOT GLOB '*[^0-9]*' THEN CAST(u.occurrences AS INTEGER) ELSE 0 END)
      FROM unparsed u
      GROUP BY u.kind)
ORDER BY place, what
