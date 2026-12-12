-- name: unit-security-01-row-filters
-- purpose: Row filters: rules that restrict which rows a user sees.
-- parameters: none
-- kind: unit security
-- order: 10
-- empty: The repository records no row filter for the table sources of this subject area.
-- verbatim: the filter
SELECT r.detail AS "row filter on table source",
       coalesce((SELECT t.name FROM logical_tables t WHERE t.row_id = r.subject_id), r.subject_id) AS "of logical table",
       nullif(r.role, '') AS "role",
       nullif(CASE WHEN r.expr_text_desc <> '' THEN r.expr_text_desc ELSE r.expr_text END, '') AS "the filter",
       nullif(CASE WHEN r.expr_text_desc = '' AND r.expr_text <> '' THEN coalesce('' || (SELECT group_concat(said, '; ') FROM (SELECT '%' || l.position || ' = ' || CASE WHEN l.value = '' THEN '(did not resolve)' ELSE l.value END AS said FROM security_rls__expr_refs l WHERE l.row_id = r.row_id ORDER BY CAST(l.position AS INTEGER))) || '. ', '') ELSE '' END, '') AS "placeholders (the text is printed as a template: each stands for the row named)",
       r.row_id AS cite,
       'security_rls' AS required
FROM security_rls r
WHERE r.kind = 'row_filter'
ORDER BY r.row_id
