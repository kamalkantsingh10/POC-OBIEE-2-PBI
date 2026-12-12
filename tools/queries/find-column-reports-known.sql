-- name: find-column-reports-known
-- purpose: How many report columns the Knowledge Base holds; none means no catalog was extracted.
-- parameters: none
-- kind: find columns
-- order: 7
SELECT count(*) AS number
FROM analysis_columns
