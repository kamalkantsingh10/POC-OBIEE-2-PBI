-- name: units-1-overview
-- purpose: The first unit of a subject area: its overview.
-- parameters: none
-- kind: units
-- order: 10
SELECT 'overview' AS unit_id, NULL AS number, NULL AS name, 'overview' AS kind,
       'Overview of subject area "' || coalesce((SELECT value FROM manifest WHERE key = 'subject_area'), '') || '"' AS title,
       '' AS subject
