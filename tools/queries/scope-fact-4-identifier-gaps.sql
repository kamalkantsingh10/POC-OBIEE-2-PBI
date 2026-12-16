-- name: scope-fact-4-identifier-gaps
-- purpose: The gaps of the Slice that are only an identifier of an element whose content is read (an mdsid, the refId of a reference, the name of an expression element), so that they can be listed apart from gaps that lose something.
-- parameters: none
-- kind: scope fact
-- order: 4
SELECT 'unparsed_identifiers_only' AS key, COALESCE(group_concat(detail, char(10)), '') AS value
  FROM (SELECT DISTINCT u.detail
          FROM unparsed u
         WHERE u.rowid IN (SELECT CAST(row_id AS INTEGER) FROM scope WHERE "table" = 'unparsed')
           AND u.kind = 'unread_attribute'
           AND substr(u.detail, 1, 1) <> '{'
           AND instr(u.detail, '@') > 1
           AND instr(substr(u.detail, instr(u.detail, '@') + 1), '@') = 0
           AND (substr(u.detail, instr(u.detail, '@') + 1) = 'mdsid'
                OR (substr(u.detail, instr(u.detail, '@') + 1) = 'refId' AND substr(u.detail, 1, 3) = 'Ref')
                OR (substr(u.detail, instr(u.detail, '@') + 1) = 'name'
                    AND substr(u.detail, 1, instr(u.detail, '@') - 1) IN ('Expr', 'WhereClause', 'FragmentContent', 'GroupBy', 'LogicalColumnExpr', 'MeasureDefn', 'AttrDefn')))
         ORDER BY u.detail)
