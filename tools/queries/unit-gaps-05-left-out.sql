-- name: unit-gaps-05-left-out
-- purpose: What was left out of this subject area's database (the manifest; no row identifier).
-- parameters: none
-- kind: unit gaps
-- order: 50
-- note: An "unmodelled_type" is a whole type of object that has no reader: nothing of such an object is in the Knowledge Base, and its count is of objects. For the other kinds the count is of occurrences.
-- verbatim: left out per kind | object type | rows | occurrences
SELECT (SELECT value FROM manifest WHERE key = 'errors_not_copied') AS "errors of the estate that are not about an object of this subject area",
       (SELECT value FROM manifest WHERE key = 'unparsed_not_copied') AS "rows of unparsed about whole object types or files with no reader, or about kinds of object this subject area does not hold",
       (SELECT nullif(value, '') FROM manifest WHERE key = 'unparsed_not_copied_by_type') AS "left out per kind | object type | rows | occurrences",
       (SELECT value FROM manifest WHERE key = 'boundary_rows') AS "rows that are here only so that a reference from another row resolves (for example the table at the far end of a join)"
