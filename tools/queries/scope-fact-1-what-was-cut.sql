-- name: scope-fact-1-what-was-cut
-- purpose: What the Slice was cut from and by what, and how many rows are in it only so that a reference resolves.
-- parameters: :area the Row identifier of the subject area
-- kind: scope fact
-- order: 1
SELECT 'kb_extracted_at' AS key, value FROM manifest WHERE key = 'extracted_at'
UNION ALL SELECT 'kb_extractor_version', value FROM manifest WHERE key = 'extractor_version'
UNION ALL SELECT 'cut_by', 'subject_area'
UNION ALL SELECT 'subject_area', name FROM presentation_subject_areas WHERE row_id = :area
UNION ALL SELECT 'subject_area_id', :area
UNION ALL SELECT 'boundary_rows', COALESCE(sum(rows), 0) FROM scope_log WHERE query = 'scope-7-2-close-references'
UNION ALL SELECT 'rows', count(*) FROM scope
