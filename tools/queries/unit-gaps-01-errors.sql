-- name: unit-gaps-01-errors
-- purpose: Errors the extraction recorded about objects of this subject area. These rows have no row identifier: state them without a citation and name the table errors.
-- parameters: none
-- kind: unit gaps
-- order: 10
-- empty: None: the extraction recorded no error about an object of this subject area.
-- verbatim: about, reason
SELECT e.kind AS "error", e.object_type AS "in", e.source_id AS "about", e.reason AS "reason"
FROM errors e
ORDER BY e.kind, e.object_type, e.source_id, e.reason
