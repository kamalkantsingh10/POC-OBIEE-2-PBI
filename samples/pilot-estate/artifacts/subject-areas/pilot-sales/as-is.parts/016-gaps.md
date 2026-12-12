## What the export did not capture

### Errors

The extraction recorded no error about an object of this subject area.

### Totals

The export holds 62 rows of source content that no table of the Knowledge Base holds, with 321 occurrences in the source over the whole estate, not only in this subject area. Of the 62 rows, 55 are unread attributes (309 occurrences), 6 are unread elements (11 occurrences) and 1 is unread text (1 occurrence). These totals are counted from the table of unparsed content and have no row identifier.

### Content that was not read

One line per kind of gap and kind of object, over the whole estate. The number in brackets after each item is how often it occurs.

| Kind | In | Rows (identifiers included) | Occurrences | What was not read |
|---|---|---|---|---|
| unread attribute | InitBlock | 1 | 1 | InitBlock@connectionPoolRef (x1) |
| unread attribute | LogicalTable | 11 | 50 | RefLogicalTableSource@logicalTableSourceRef (x5); RefObject@objectTypeId (x6) |
| unread attribute | LogicalTableSource | 12 | 161 | ColumnMapping@name (x15); RefObject@objectTypeId (x31) |
| unread attribute | PresentationCatalog | 2 | 10 | RefPresentationTable@presentationTableRef (x5) |
| unread attribute | PresentationHierarchy | 2 | 6 | PresentationLevel@containerRef (x3) |
| unread attribute | {com.siebel.analytics.web/dashboard/v1.1}dashboard | 2 | 4 | {com.siebel.analytics.web/dashboard/v1.1}dashboardPageRef@hidden (x2); {com.siebel.analytics.web/dashboard/v1.1}dashboardPageRef@type (x2) |
| unread attribute | {com.siebel.analytics.web/dashboard/v1.1}dashboardPage | 5 | 15 | {com.siebel.analytics.web/dashboard/v1.1}dashboardColumn@name (x3); {com.siebel.analytics.web/dashboard/v1.1}dashboardPage@isEmpty (x2); {com.siebel.analytics.web/dashboard/v1.1}dashboardSection@name (x5); {com.siebel.analytics.web/dashboard/v1.1}globalFilterView@name (x1); {com.siebel.analytics.web/dashboard/v1.1}reportView@name (x4) |
| unread attribute | {com.siebel.analytics.web/report/v1.1}report | 10 | 41 | {com.siebel.analytics.web/report/v1.1}criteria@withinHierarchy (x5); {com.siebel.analytics.web/report/v1.1}criteria@{http://www.w3.org/2001/XMLSchema-instance}type (x5); {com.siebel.analytics.web/report/v1.1}edge@axis (x5); {com.siebel.analytics.web/report/v1.1}edgeLayer@type (x20); {com.siebel.analytics.web/report/v1.1}prompt@columnID (x1); {com.siebel.analytics.web/report/v1.1}prompt@required (x1); {com.siebel.analytics.web/report/v1.1}prompt@subjectArea (x1); {com.siebel.analytics.web/report/v1.1}promptSource@{http://www.w3.org/2001/XMLSchema-instance}type (x1); {com.siebel.analytics.web/report/v1.1}prompts@scope (x1); {com.siebel.analytics.web/report/v1.1}prompts@subjectArea (x1) |
| unread element | PresentationCatalog | 2 | 7 | RefPresentationTable (x5); RefTables (x2) |
| unread element | {com.siebel.analytics.web/report/v1.1}report | 4 | 4 | {com.siebel.analytics.web/report/v1.1}caption (x1); {com.siebel.analytics.web/report/v1.1}label (x1); {com.siebel.analytics.web/report/v1.1}promptSource (x1); {com.siebel.analytics.web/report/v1.1}text (x1) |
| unread text | {com.siebel.analytics.web/report/v1.1}report | 1 | 1 | {com.siebel.analytics.web/report/v1.1}text#text (x1) |

These are only named and counted: no statement is made about what they hold.

### Identifiers that were not read

These identifiers were not read, while the content of their elements is read, and they are counted in the totals above. Each is only an internal identifier or internal name of an element whose content the Knowledge Base holds, so no meaning is missing. They are not content that was not read.

- attribute @mdsid, identifier of: AggrRule (x4), ColumnMapping (x15), Expr (x21), Join (x1), Link (x6), LogicalColumnExpr (x15), LogicalComplexJoin (x3), LogicalKey (x6), MeasureDefn (x4), ObjectPrivilege (x1), PhysicalForeignKey (x3), PhysicalKey (x3), WhereClause (x1)
- attribute @name, identifier of: Expr (x21), LogicalColumnExpr (x15), MeasureDefn (x4), WhereClause (x1)
- attribute @refId, identifier of: RefLogicalColumn (x6), RefLogicalLevel (x2), RefLogicalTableSource (x5), RefObject (x38), RefPresentationColumn (x3), RefPresentationTable (x5)

### Left out of the database

Two whole types of object have no reader, so nothing of them is in the Knowledge Base. The count is of objects. No row identifier.

```
unmodelled_type | QueryPrivilege | 1 | 1
unmodelled_type | {com.siebel.analytics.web/report/v1.1}view | 1 | 1
```

No row that exists only so that a reference resolves was found in this subject area.
