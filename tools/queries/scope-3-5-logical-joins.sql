-- name: scope-3-5-logical-joins
-- purpose: The joins of the business model with either end on a logical table of the Slice.
-- parameters: none
-- kind: scope
-- stage: 3
-- order: 5
SELECT 'bmm_joins' AS "table", row_id FROM bmm_joins WHERE table1_id IN (SELECT table_id FROM logical_columns WHERE table_id <> '' AND row_id IN (SELECT row_id FROM scope WHERE "table" = 'logical_columns')) OR table2_id IN (SELECT table_id FROM logical_columns WHERE table_id <> '' AND row_id IN (SELECT row_id FROM scope WHERE "table" = 'logical_columns'))
