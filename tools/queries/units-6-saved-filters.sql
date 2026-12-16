-- name: units-6-saved-filters
-- purpose: One unit for the saved filters the reports use, when there is any.
-- parameters: none
-- kind: units
-- order: 60
SELECT 'saved-filters' AS unit_id, NULL AS number, NULL AS name, 'saved_filters' AS kind,
       'Saved filters the reports use' AS title, '' AS subject
WHERE EXISTS (SELECT 1 FROM saved_filters)
