-- name: used-10-facts
-- purpose: What the tabs use of the subject area, in figures, and what could not be counted in.
-- parameters: none
-- kind: used
-- order: 10
-- form: facts
-- note: A tab is a page of a dashboard. A row is used when the walk from the presentation columns that the reports on tabs are linked to reaches it: the same walk that cuts the Slice, from that start. Below the presentation columns it is as wide as the Slice: a logical table or a physical table with one column in use is used whole.
-- empty: The area database holds no fact about what the tabs use: there is no query of kind use.
SELECT meaning || ' (' || key || ')' AS fact, CASE WHEN value = '' THEN '(none)' ELSE value END AS value
FROM kb_used_facts
WHERE NOT (key = 'why_nothing' AND value = '')
ORDER BY rowid
