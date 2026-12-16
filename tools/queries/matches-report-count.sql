-- name: matches-report-count
-- purpose: How many reports the Knowledge Base holds; none when it was built without a catalog.
-- parameters: none
-- kind: check matches
-- order: 6
SELECT count(*) AS reports FROM analyses
