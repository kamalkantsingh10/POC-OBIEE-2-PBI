-- name: scope-8-3-gaps
-- purpose: The rows of what was not read that concern the Slice: a gap in a kind of object the Slice holds, and a withheld value of a variable of the Slice. Gaps that belong to no object (a type not modelled, a file not picked up) stay with the estate.
-- parameters: none
-- kind: scope
-- stage: 8
-- order: 3
-- rows: by rowid
SELECT 'unparsed' AS "table", n AS row_id FROM (
WITH type_table(object_type, kb_table) AS (VALUES
        ('PhysicalTable', 'physical_tables'), ('PhysicalColumn', 'physical_columns'), ('Schema', 'physical_tables'),
        ('Database', 'physical_tables'), ('ConnectionPool', 'physical_tables'), ('PhysicalForeignKey', 'physical_joins'),
        ('PhysicalKey', 'physical_keys'), ('LogicalKey', 'logical_keys'), ('ComplexJoin', 'physical_joins'),
        ('BusinessModel', 'logical_tables'), ('LogicalTable', 'logical_tables'), ('LogicalColumn', 'logical_columns'),
        ('AggrRule', 'aggregation_rules'), ('LogicalTableSource', 'logical_table_sources'), ('ColumnMapping', 'lts_column_map'),
        ('Link', 'lts_tables'), ('Join', 'lts_joins'), ('LogicalComplexJoin', 'bmm_joins'),
        ('Dimension', 'logical_dimensions'), ('LogicalLevel', 'logical_levels'), ('PresentationCatalog', 'presentation_subject_areas'),
        ('PresentationTable', 'presentation_tables'), ('PresentationColumn', 'presentation_columns'), ('PresentationHierarchy', 'presentation_hierarchies'),
        ('PresentationLevel', 'presentation_levels'), ('Variable', 'variables'), ('InitBlock', 'init_blocks'),
        ('ObjectPrivilege', 'security_rls'), ('PrivilegePackage', 'security_rls'), ('Group', 'security_rls'),
        ('dashboard', 'dashboards'), ('dashboardPage', 'dashboard_pages'), ('report', 'analyses'),
        ('savedFilterObject', 'saved_filters'))
SELECT u.rowid AS n, u.kind, u.object_type, u.occurrences,
       CASE
         WHEN u.kind = 'redacted_value' THEN
              instr(u.detail, ' — ') > 1
              AND substr(u.detail, 1, instr(u.detail, ' — ') - 1) IN
                  (SELECT name FROM variables WHERE name <> '' AND row_id IN (SELECT row_id FROM scope WHERE "table" = 'variables'))
         WHEN u.kind IN ('unmodelled_type', 'undiscovered_file', 'not_a_catalog_object', 'undecoded_name') THEN 0
         ELSE EXISTS (SELECT 1 FROM type_table t JOIN scope s ON s."table" = t.kb_table
                       WHERE u.object_type = t.object_type
                          OR substr(u.object_type, -length(t.object_type) - 1) = '}' || t.object_type)
       END AS kept
  FROM unparsed u
) WHERE kept
