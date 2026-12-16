-- name: find-areas
-- purpose: Every subject area, with its row identifier and its name.
-- parameters: none
-- kind: find columns
-- order: 1
SELECT a.row_id AS ident, a.name AS label
FROM presentation_subject_areas a
ORDER BY a.rowid
