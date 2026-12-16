-- name: table-lineage
-- purpose: The table-lineage sheet: one row per chain from a presentation table to the database (subject area, presentation table, logical table, logical table source, physical alias and the table it stands for, intermediate view, final table or the view's SQL), the same rows as table-lineage.jar gives. A presentation table that reaches no physical table still has a row; an empty cell means "not recorded". The first column, area_id, is the subject area's row identifier, for writing one sheet per subject area; it is not part of the sheet.
-- parameters: none
-- kind: table-lineage
WITH
  -- (presentation table, logical table) for every presentation column: the chains, before any source.
  shown AS (
    SELECT DISTINCT pc.table_id AS ptab, COALESCE(lc.table_id, '') AS ltab
    FROM presentation_columns pc
    LEFT JOIN logical_columns lc ON lc.row_id = pc.logical_column_id
  ),
  -- the (source, physical table) pairs each chain reaches, from the column-level lineage.
  pairs AS (
    SELECT DISTINCT pc.table_id AS ptab, COALESCE(lc.table_id, '') AS ltab,
           l.source_id AS source_id, l.physical_table_id AS ptid
    FROM lineage l
    JOIN presentation_columns pc ON pc.row_id = l.presentation_column_id
    LEFT JOIN logical_columns lc ON lc.row_id = l.logical_column_id
  ),
  chains AS (
    SELECT ptab, ltab FROM shown
    UNION
    SELECT ptab, ltab FROM pairs
  ),
  -- each physical table: the alias (when it stands for another table) and the original.
  phys AS (
    SELECT t.row_id AS tid,
           CASE WHEN o.row_id IS NULL THEN NULL ELSE t.row_id END AS alias_id,
           COALESCE(o.row_id, t.row_id) AS orig_id
    FROM physical_tables t
    LEFT JOIN physical_tables o ON t.source_table_id <> '' AND o.row_id = t.source_table_id
  ),
  -- the definitions recorded for it: the original's, then an alias's own.
  texts AS (
    SELECT DISTINCT p.tid AS tid, d.database AS db, d.text AS text
    FROM phys p
    JOIN physical_table_definitions d
      ON d.table_id = p.orig_id OR (p.alias_id IS NOT NULL AND d.table_id = p.alias_id)
  ),
  -- one text when all agree; otherwise each on its own line as "[database] text", sorted.
  recorded AS (
    SELECT x.tid AS tid,
           CASE WHEN COUNT(DISTINCT x.text) = 1 THEN MIN(x.text)
                ELSE (SELECT group_concat(line, char(10))
                      FROM (SELECT '[' || y.db || '] ' || y.text AS line
                            FROM texts y WHERE y.tid = x.tid ORDER BY y.db, y.text))
           END AS rec
    FROM texts x
    GROUP BY x.tid
  ),
  -- the four physical cells of one mapped table.
  cells AS (
    SELECT p.tid AS tid,
           CASE WHEN p.alias_id IS NULL THEN ''
                WHEN a.container = '' THEN a.name ELSE a.container || '.' || a.name END AS alias,
           CASE WHEN o.container = '' THEN o.name ELSE o.container || '.' || o.name END AS original,
           CASE WHEN o.table_type = 'select'
                THEN CASE WHEN o.container = '' THEN o.name ELSE o.container || '.' || o.name END
                ELSE '' END AS view_name,
           CASE WHEN o.table_type = 'select' THEN COALESCE(r.rec, '')
                WHEN COALESCE(r.rec, '') = '' THEN o.name ELSE r.rec END AS final
    FROM phys p
    JOIN physical_tables o ON o.row_id = p.orig_id
    LEFT JOIN physical_tables a ON a.row_id = p.alias_id
    LEFT JOIN recorded r ON r.tid = p.tid
  ),
  sheet AS (
    -- a presentation table with no column at all
    SELECT pt.subject_area_id AS area_id, pt.rpd_id AS rpd_id, pt.subject_area_id AS sa, pt.name AS ptname,
           '' AS logical, '' AS source, '' AS alias, '' AS original, '' AS view_name, '' AS final
    FROM presentation_tables pt
    WHERE NOT EXISTS (SELECT 1 FROM chains c WHERE c.ptab = pt.row_id)
    UNION ALL
    -- a chain that reaches no physical table
    SELECT pt.subject_area_id, pt.rpd_id, pt.subject_area_id, pt.name,
           c.ltab, '', '', '', '', ''
    FROM presentation_tables pt
    JOIN chains c ON c.ptab = pt.row_id
    WHERE NOT EXISTS (SELECT 1 FROM pairs p WHERE p.ptab = c.ptab AND p.ltab = c.ltab)
    UNION ALL
    -- a chain with each (source, physical table) it reaches
    SELECT pt.subject_area_id, pt.rpd_id, pt.subject_area_id, pt.name,
           p.ltab, p.source_id,
           COALESCE(ce.alias, ''), COALESCE(ce.original, p.ptid), COALESCE(ce.view_name, ''), COALESCE(ce.final, '')
    FROM presentation_tables pt
    JOIN pairs p ON p.ptab = pt.row_id
    LEFT JOIN cells ce ON ce.tid = p.ptid
  )
-- names are shown where the row is found; an identifier that resolves to nothing is shown as itself
SELECT s.area_id AS area_id,
       s.rpd_id AS rpd_id,
       COALESCE(sa.name, s.sa) AS subject_area,
       s.ptname AS presentation_table,
       COALESCE(lt.name, s.logical) AS logical_table,
       COALESCE(src.name, s.source) AS logical_table_source,
       s.alias AS physical_table_alias,
       s.original AS physical_table_original,
       s.view_name AS intermediate_view,
       s.final AS final_table,
       '' AS comment
FROM sheet s
LEFT JOIN presentation_subject_areas sa ON sa.row_id = s.sa
LEFT JOIN logical_tables lt ON lt.row_id = s.logical
LEFT JOIN logical_table_sources src ON src.row_id = s.source
