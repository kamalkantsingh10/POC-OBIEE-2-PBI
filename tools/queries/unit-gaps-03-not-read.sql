-- name: unit-gaps-03-not-read
-- purpose: Source content that no table holds, one line per kind of gap and kind of object over the whole estate (the table unparsed; no row identifier). In "what", each entry is followed by how often it occurs.
-- parameters: none
-- kind: unit gaps
-- order: 30
-- empty: None recorded for the kinds of object in this subject area, apart from identifiers (next block, when there are any).
WITH ids AS (SELECT char(10) || coalesce((SELECT value FROM manifest WHERE key = 'unparsed_identifiers_only'), '') || char(10) AS list),
     rows AS (
       SELECT u.kind, u.object_type, u.detail, u.occurrences,
              CASE WHEN u.occurrences GLOB '[0-9]*' AND u.occurrences NOT GLOB '*[^0-9]*' THEN CAST(u.occurrences AS INTEGER) ELSE 0 END AS n,
              u.kind = 'unread_attribute' AND instr((SELECT list FROM ids), char(10) || u.detail || char(10)) > 0 AS identifier
       FROM unparsed u)
SELECT r.kind AS "kind", r.object_type AS "in",
       (SELECT count(*) FROM rows a WHERE a.kind = r.kind AND a.object_type = r.object_type) AS "rows (identifiers included)",
       (SELECT sum(a.n) FROM rows a WHERE a.kind = r.kind AND a.object_type = r.object_type) AS "occurrences in all",
       (SELECT group_concat(said, '; ')
        FROM (SELECT a.detail || ' (x' || a.occurrences || ')' AS said
              FROM rows a WHERE a.kind = r.kind AND a.object_type = r.object_type AND NOT a.identifier
              ORDER BY a.detail)) AS "what"
FROM (SELECT DISTINCT kind, object_type FROM rows WHERE NOT identifier) r
ORDER BY r.kind, r.object_type
