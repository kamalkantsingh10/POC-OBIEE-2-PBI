-- name: unit-gaps-04-identifiers
-- purpose: Identifiers that were not read, while the content of their elements is read (the table unparsed; no row identifier). They are counted in the totals above. Each is only an internal identifier or internal name of an element whose content the Knowledge Base holds, so no meaning is missing: do not report them as content that was not read.
-- parameters: none
-- kind: unit gaps
-- order: 40
WITH ids AS (SELECT char(10) || coalesce((SELECT value FROM manifest WHERE key = 'unparsed_identifiers_only'), '') || char(10) AS list),
     rows AS (
       SELECT substr(u.detail, instr(u.detail, '@')) AS attribute,
              substr(u.detail, 1, instr(u.detail, '@') - 1) AS element,
              CASE WHEN u.occurrences GLOB '[0-9]*' AND u.occurrences NOT GLOB '*[^0-9]*' THEN CAST(u.occurrences AS INTEGER) ELSE 0 END AS n
       FROM unparsed u
       WHERE u.kind = 'unread_attribute' AND instr(u.detail, '@') > 0
         AND instr((SELECT list FROM ids), char(10) || u.detail || char(10)) > 0)
SELECT a.attribute AS "attribute",
       (SELECT group_concat(said, ', ')
        FROM (SELECT e.element || ' (x' || sum(e.n) || ')' AS said
              FROM rows e WHERE e.attribute = a.attribute GROUP BY e.element ORDER BY e.element)) AS "identifier of"
FROM (SELECT DISTINCT attribute FROM rows) a
ORDER BY a.attribute
