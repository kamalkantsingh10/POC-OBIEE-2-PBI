-- name: units-4-whole-area
-- purpose: The four units every subject area has after its tables: joins, hierarchies, variables, security.
-- parameters: none
-- kind: units
-- order: 40
SELECT unit_id, NULL AS number, NULL AS name, kind, title, '' AS subject
FROM (SELECT 1 AS place, 'joins' AS unit_id, 'joins' AS kind, 'Joins: how the tables relate' AS title
      UNION ALL SELECT 2, 'hierarchies', 'hierarchies', 'Hierarchies: the drill paths'
      UNION ALL SELECT 3, 'variables', 'variables', 'Variables: values set per user or per repository'
      UNION ALL SELECT 4, 'security', 'security', 'Security: who may see or change what')
ORDER BY place
