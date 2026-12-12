-- name: unit-logical-table-04-sources
-- purpose: Table sources: where the logical table's data comes from. Under each source: the physical tables it reads, the joins it makes between them, what it maps each logical column from, and under a mapping the presentation columns it feeds (lineage).
-- parameters: :subject the row identifier of the logical table
-- kind: unit logical_table
-- order: 40
-- empty: This subject area's database holds no table source for this logical table.
-- note: Each physical table is stated whole (what it is in the database, every column, its keys) in the unit of that physical table. In a join, "left" and "right" in the join type and the cardinality read from the first table named to the second; the repository lists a join once under each of the two tables it joins. A "feeds presentation column" line without "from" is fed from the physical column of the mapping above it.
-- verbatim: level of detail (grain; the source's group by), content filter (where), fragmentation, is mapped from, join condition
WITH own AS (SELECT * FROM logical_table_sources WHERE logical_table_id = :subject),
     maps AS (SELECT m.* FROM lts_column_map m WHERE m.source_id IN (SELECT row_id FROM own)),
     lines AS (SELECT l.* FROM lineage l WHERE l.source_id IN (SELECT row_id FROM own)),
     listed AS (SELECT x.* FROM lts_tables x WHERE x.source_id IN (SELECT row_id FROM own)),
     mapped_from AS (
       SELECT m.source_id AS source, pc.table_id AS tab
       FROM maps m JOIN physical_columns pc ON pc.row_id = m.physical_column_id
       UNION
       SELECT l.source_id, l.physical_table_id FROM lines l WHERE l.physical_table_id <> ''),
     reads AS (
       SELECT x.source_id AS source, x.physical_table_id AS tab, x.row_id AS listed_as, CAST(x.position AS INTEGER) AS place
       FROM listed x
       WHERE x.physical_table_id <> ''
         AND NOT EXISTS (SELECT 1 FROM listed o
                         WHERE o.source_id = x.source_id AND o.physical_table_id = x.physical_table_id
                           AND (CAST(o.position AS INTEGER) < CAST(x.position AS INTEGER)
                                OR (CAST(o.position AS INTEGER) = CAST(x.position AS INTEGER) AND o.row_id < x.row_id)))
       UNION ALL
       SELECT f.source, f.tab, NULL, 1000000000
       FROM mapped_from f
       WHERE NOT EXISTS (SELECT 1 FROM listed o WHERE o.source_id = f.source AND o.physical_table_id = f.tab)),
     first_map AS (
       SELECT source_id, logical_column_id, min(row_id) AS map
       FROM maps WHERE logical_column_id <> '' GROUP BY source_id, logical_column_id)
SELECT depth, "table source", "active", "priority group", "level of detail (grain; the source's group by)", "level of detail",
       "content filter (where)", "fragmentation", "row filter", "parent-child hierarchy: the relationships are held in physical table",
       "physical tables it is built on",
       "reads physical table", "in", "type", "an alias of physical table", "remark",
       "joins", "join type", "cardinality", "listed under", "on", "join condition",
       "logical column", "is mapped from", "physical column",
       "feeds presentation column", "from",
       "placeholders (the text is printed as a template: each stands for the row named)",
       cite, required
FROM (
  SELECT s.row_id AS source, 0 AS section, 0 AS n1, '' AS s2, 0 AS n3, '' AS s4, 0 AS depth,
         s.name AS "table source",
         coalesce(nullif(s.is_active, ''), 'not recorded') AS "active",
         CASE WHEN s.priority = '' THEN 'not recorded (empty; it does not mean lowest)' ELSE s.priority END AS "priority group",
         nullif(CASE WHEN s.group_by_text_desc <> '' THEN s.group_by_text_desc ELSE s.group_by_text END, '') AS "level of detail (grain; the source's group by)",
         CASE WHEN s.group_by_text_desc = '' AND s.group_by_text = ''
              THEN 'not recorded: the repository gives this source no level of detail' END AS "level of detail",
         nullif(CASE WHEN s.where_text_desc <> '' THEN s.where_text_desc ELSE s.where_text END, '') AS "content filter (where)",
         nullif(CASE WHEN s.fragment_text_desc <> '' THEN s.fragment_text_desc ELSE s.fragment_text END, '') AS "fragmentation",
         CASE WHEN EXISTS (SELECT 1 FROM security_rls r WHERE r.row_id = s.row_id || '#filter')
              THEN 'yes: a row filter restricts this source; it is stated in the unit security' END AS "row filter",
         CASE WHEN s.closure_table_id <> ''
              THEN '"' || coalesce((SELECT pt.name FROM physical_tables pt WHERE pt.row_id = s.closure_table_id), s.closure_table_id)
                   || '" (its closure table; the unit of that physical table names the member, parent, distance and leaf columns)' END
           AS "parent-child hierarchy: the relationships are held in physical table",
         CASE (SELECT count(*) FROM reads r WHERE r.source = s.row_id)
              WHEN 0 THEN 'none recorded, and no mapping here reads one'
              ELSE (SELECT count(*) FROM reads r WHERE r.source = s.row_id)
                   || CASE WHEN NOT EXISTS (SELECT 1 FROM listed x WHERE x.source_id = s.row_id)
                           THEN ' (the source''s own list of tables is not recorded; taken from its mappings)'
                           WHEN (SELECT count(*) FROM reads r WHERE r.source = s.row_id) = 1 THEN ' (one table, so the source makes no join)'
                           ELSE ' (more than one, so the source joins them)' END
                   || CASE WHEN (SELECT count(*) FROM listed x WHERE x.source_id = s.row_id) > 1
                                AND NOT EXISTS (SELECT 1 FROM lts_joins j WHERE j.source_id = s.row_id)
                           THEN '; joins between them: not recorded' ELSE '' END
         END AS "physical tables it is built on",
         NULL AS "reads physical table", NULL AS "in", NULL AS "type", NULL AS "an alias of physical table", NULL AS "remark",
         NULL AS "joins", NULL AS "join type", NULL AS "cardinality", NULL AS "listed under", NULL AS "on", NULL AS "join condition",
         NULL AS "logical column", NULL AS "is mapped from", NULL AS "physical column",
         NULL AS "feeds presentation column", NULL AS "from",
         nullif(CASE WHEN s.group_by_text_desc = '' AND s.group_by_text <> '' THEN coalesce('in the level of detail: ' || (SELECT group_concat(said, '; ') FROM (SELECT '%' || l.position || ' = ' || CASE WHEN l.value = '' THEN '(did not resolve)' ELSE l.value END AS said FROM logical_table_sources__group_by_refs l WHERE l.row_id = s.row_id ORDER BY CAST(l.position AS INTEGER))) || '. ', '') ELSE '' END
                || CASE WHEN s.where_text_desc = '' AND s.where_text <> '' THEN coalesce('in the content filter: ' || (SELECT group_concat(said, '; ') FROM (SELECT '%' || l.position || ' = ' || CASE WHEN l.value = '' THEN '(did not resolve)' ELSE l.value END AS said FROM logical_table_sources__where_refs l WHERE l.row_id = s.row_id ORDER BY CAST(l.position AS INTEGER))) || '. ', '') ELSE '' END
                || CASE WHEN s.fragment_text_desc = '' AND s.fragment_text <> '' THEN coalesce('in the fragmentation: ' || (SELECT group_concat(said, '; ') FROM (SELECT '%' || l.position || ' = ' || CASE WHEN l.value = '' THEN '(did not resolve)' ELSE l.value END AS said FROM logical_table_sources__fragment_refs l WHERE l.row_id = s.row_id ORDER BY CAST(l.position AS INTEGER))) || '. ', '') ELSE '' END, '') AS "placeholders (the text is printed as a template: each stands for the row named)",
         s.row_id AS cite, 'logical_table_sources' AS required
  FROM own s
  UNION ALL
  SELECT r.source, 1, r.place, r.tab, 0, '', 1,
         NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         coalesce(pt.name, '(a table that is not in this subject area''s database)'),
         pt.container,
         pt.table_type || CASE WHEN pt.table_type = 'select' THEN ' (not a database table: it is a query kept in the repository)' ELSE '' END,
         CASE WHEN pt.source_table_id <> '' THEN coalesce((SELECT a.name FROM physical_tables a WHERE a.row_id = pt.source_table_id), pt.source_table_id) END,
         nullif(CASE WHEN pt.row_id IS NOT NULL AND r.listed_as IS NULL AND EXISTS (SELECT 1 FROM listed x WHERE x.source_id = r.source)
                     THEN 'it is not in the source''s own list of tables; a mapping reads it. ' ELSE '' END
                || CASE WHEN pt.row_id IS NOT NULL AND NOT EXISTS (SELECT 1 FROM mapped_from f WHERE f.source = r.source AND f.tab = r.tab)
                        THEN 'no column here is mapped from it; the source still joins it.' ELSE '' END, ''),
         NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         NULL,
         CASE WHEN pt.row_id IS NOT NULL THEN r.listed_as END, NULL
  FROM reads r LEFT JOIN physical_tables pt ON pt.row_id = r.tab
  UNION ALL
  SELECT x.source_id, 2, CAST(x.position AS INTEGER), x.row_id, 0, '', 1,
         NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         '(table ' || x.position || ' of the source''s list did not resolve to a physical table)', NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         NULL,
         x.row_id, NULL
  FROM listed x WHERE x.physical_table_id = ''
  UNION ALL
  SELECT j.source_id, 3,
         coalesce((SELECT CAST(x.position AS INTEGER) FROM listed x WHERE x.row_id = j.source_table_id), 1000000000),
         '', CAST(j.position AS INTEGER), j.row_id, 1,
         NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL, NULL,
         CASE WHEN j.table1_id = '' THEN 'a table that was not recorded'
              ELSE '"' || coalesce((SELECT pt.name FROM physical_tables pt WHERE pt.row_id = j.table1_id), j.table1_id) || '"' END
           || ' joined to '
           || CASE WHEN j.table2_id = '' THEN 'a table that was not recorded'
                   ELSE '"' || coalesce((SELECT pt.name FROM physical_tables pt WHERE pt.row_id = j.table2_id), j.table2_id) || '"' END,
         coalesce(nullif(j.join_type, ''), 'not recorded'),
         coalesce(nullif(j.cardinality, ''), 'not recorded'),
         coalesce((SELECT CASE WHEN x.physical_table_id = '' THEN 'a table that was not recorded'
                               ELSE '"' || coalesce((SELECT pt.name FROM physical_tables pt WHERE pt.row_id = x.physical_table_id), x.physical_table_id) || '"' END
                   FROM lts_tables x WHERE x.row_id = j.source_table_id), 'a table that is not in this subject area''s database'),
         CASE WHEN j.physical_join_id = '' THEN 'physical join not recorded, so the condition is not known'
              WHEN pj.row_id IS NULL THEN 'a physical join that is not in this subject area''s database'
              WHEN pj.kind = 'foreign_key'
              THEN 'foreign key "' || pj.name || '": '
                   || CASE WHEN pj.table1_id = '' THEN 'a table that was not recorded'
                           ELSE '"' || coalesce((SELECT pt.name FROM physical_tables pt WHERE pt.row_id = pj.table1_id), pj.table1_id) || '"' END
                   || coalesce(' (' || (SELECT group_concat(said, ', ')
                                        FROM (SELECT CASE WHEN l.value = '' THEN 'a column that did not resolve'
                                                          ELSE coalesce((SELECT '"' || pc.name || '"' FROM physical_columns pc WHERE pc.row_id = l.value), '(a column not in this subject area''s database)') END AS said
                                              FROM physical_joins__columns l WHERE l.row_id = pj.row_id ORDER BY CAST(l.position AS INTEGER))) || ')', '')
                   || ' = '
                   || CASE WHEN pj.table2_id = '' THEN 'a table that was not recorded'
                           ELSE '"' || coalesce((SELECT pt.name FROM physical_tables pt WHERE pt.row_id = pj.table2_id), pj.table2_id) || '"' END
                   || coalesce(' (' || (SELECT group_concat(said, ', ')
                                        FROM (SELECT CASE WHEN l.value = '' THEN 'a column that did not resolve'
                                                          ELSE coalesce((SELECT '"' || pc.name || '"' FROM physical_columns pc WHERE pc.row_id = l.value), '(a column not in this subject area''s database)') END AS said
                                              FROM physical_joins__referenced_columns l WHERE l.row_id = pj.row_id ORDER BY CAST(l.position AS INTEGER))) || ')', '')
              ELSE coalesce(nullif(pj.kind, ''), 'not recorded') || ' "' || pj.name || '"' END,
         CASE WHEN pj.kind <> 'foreign_key'
              THEN nullif(CASE WHEN pj.expr_text_desc <> '' THEN pj.expr_text_desc ELSE pj.expr_text END, '') END,
         NULL, NULL, NULL, NULL, NULL,
         nullif(CASE WHEN pj.expr_text_desc = '' AND pj.expr_text <> '' THEN coalesce('' || (SELECT group_concat(said, '; ') FROM (SELECT '%' || l.position || ' = ' || CASE WHEN l.value = '' THEN '(did not resolve)' ELSE l.value END AS said FROM physical_joins__expr_refs l WHERE l.row_id = pj.row_id ORDER BY CAST(l.position AS INTEGER))) || '. ', '') ELSE '' END, ''),
         j.row_id, 'lts_joins'
  FROM lts_joins j LEFT JOIN physical_joins pj ON pj.row_id = j.physical_join_id AND j.physical_join_id <> ''
  WHERE j.source_id IN (SELECT row_id FROM own)
  UNION ALL
  SELECT m.source_id, 4, 0, m.row_id, 0, '', 1,
         NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         CASE WHEN m.logical_column_id = '' THEN '(not recorded)'
              ELSE coalesce((SELECT c.name FROM logical_columns c WHERE c.row_id = m.logical_column_id), '(a column that is not in this subject area''s database)') END,
         CASE WHEN m.physical_expr_text_desc <> '' THEN m.physical_expr_text_desc ELSE m.physical_expr_text END,
         CASE WHEN m.physical_column_id = '' THEN 'none recorded'
              ELSE coalesce((SELECT '"' || coalesce((SELECT pt.name FROM physical_tables pt WHERE pt.row_id = pc.table_id), pc.table_id) || '"."' || pc.name
                                    || '" (type ' || coalesce(nullif(pc.data_type, ''), 'not recorded')
                                    || CASE WHEN pc.precision <> '' THEN ', precision ' || pc.precision ELSE '' END
                                    || CASE WHEN pc.scale <> '' THEN ', scale ' || pc.scale ELSE '' END
                                    || ', nullable ' || CASE WHEN pc.nullable = '' THEN 'not stated' ELSE pc.nullable END || ')'
                             FROM physical_columns pc WHERE pc.row_id = m.physical_column_id), '(a column that is not in this subject area''s database)') END,
         NULL, NULL,
         nullif(CASE WHEN m.physical_expr_text_desc = '' AND m.physical_expr_text <> '' THEN coalesce('' || (SELECT group_concat(said, '; ') FROM (SELECT '%' || l.position || ' = ' || CASE WHEN l.value = '' THEN '(did not resolve)' ELSE l.value END AS said FROM lts_column_map__physical_expr_refs l WHERE l.row_id = m.row_id ORDER BY CAST(l.position AS INTEGER))) || '. ', '') ELSE '' END, ''),
         m.row_id, NULL
  FROM maps m
  UNION ALL
  SELECT l.source_id, CASE WHEN f.map IS NULL THEN 5 ELSE 4 END, 0, coalesce(f.map, ''), 1, l.row_id,
         CASE WHEN f.map IS NULL THEN 1 ELSE 2 END,
         NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
         NULL, NULL, NULL,
         coalesce((SELECT '"' || coalesce((SELECT t.name FROM presentation_tables t WHERE t.row_id = p.table_id), p.table_id) || '"."' || p.name || '"'
                   FROM presentation_columns p WHERE p.row_id = l.presentation_column_id), l.presentation_column_id),
         CASE WHEN f.map IS NOT NULL AND l.physical_column_id <> ''
                   AND l.physical_column_id = (SELECT m.physical_column_id FROM maps m WHERE m.row_id = f.map) THEN NULL
              WHEN l.physical_column_id <> ''
              THEN 'physical column ' || coalesce((SELECT '"' || coalesce((SELECT pt.name FROM physical_tables pt WHERE pt.row_id = pc.table_id), pc.table_id) || '"."' || pc.name || '"'
                                                   FROM physical_columns pc WHERE pc.row_id = l.physical_column_id), '(not in this subject area''s database)')
              WHEN l.physical_table_id <> ''
              THEN 'physical table "' || coalesce((SELECT pt.name FROM physical_tables pt WHERE pt.row_id = l.physical_table_id), l.physical_table_id) || '"'
              ELSE 'no physical column' END,
         NULL,
         l.row_id, NULL
  FROM lines l LEFT JOIN first_map f ON f.source_id = l.source_id AND f.logical_column_id = l.logical_column_id)
ORDER BY source, section, n1, s2, n3, s4
