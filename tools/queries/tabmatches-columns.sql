-- name: tabmatches-columns
-- purpose: The columns of one report, in the report's order: caption, formula, and what the Knowledge Base says of its link to the repository: the presentation column it uses (linked is 1), or why there is none (reason, with the recorded value in outcome); kind is measure or attribute by the logical column behind it, calculation for a formula that is not one column reference, else not_known. No formula is taken apart here.
-- parameters: :report the report's row identifier
-- kind: tab matches
-- order: 3
SELECT c.row_id AS ident,
       COALESCE(k.position, '') AS block,
       c.position AS position,
       COALESCE(k.subject_area, '') AS area_as_written,
       c.heading AS heading,
       c.formula AS formula,
       CASE WHEN l.resolution IN ('exact', 'case_normalised', 'alias') AND l.presentation_column_id <> '' THEN 1 ELSE 0 END AS linked,
       COALESCE(l.resolution, 'no row') AS outcome,
       'report_lineage resolution' AS outcome_read_from,
       CASE WHEN l.resolution = 'exact' THEN 'the names match as written'
            WHEN l.resolution = 'case_normalised' THEN 'the names match only when letter case is ignored'
            ELSE '' END AS how,
       CASE WHEN l.row_id IS NULL THEN 'the Knowledge Base has no row that links this report column to the repository'
            WHEN l.resolution IN ('exact', 'case_normalised', 'alias') AND l.presentation_column_id <> '' THEN ''
            WHEN l.resolution = 'unresolved' AND l.subject_area_id = '' AND trim(l.subject_area, char(9, 10, 13, 32)) = ''
              THEN 'the formula is one column reference, and the report names no subject area to look for it in'
            WHEN l.resolution = 'unresolved' AND l.subject_area_id = ''
              THEN 'the formula is one column reference, and the subject area the report names, ' || l.subject_area || ', is not in the repository'
            WHEN l.resolution = 'unresolved'
              THEN 'the formula is one column reference, and the subject area has no presentation column with those names'
            WHEN l.resolution = 'not_a_column_reference' AND trim(c.formula, char(9, 10, 13, 32)) = ''
              THEN 'the report column has no formula'
            WHEN l.resolution = 'not_a_column_reference'
              THEN 'the formula is not a plain "Table"."Column" reference (it is a calculation, or names the column another way), and the columns named inside it were not looked for'
            WHEN l.resolution = 'outside_semantic_model'
              THEN 'the formula reads an uploaded dataset, which was never in the repository'
            ELSE 'the Knowledge Base records no presentation column for it' END AS reason,
       CASE WHEN l.source_state = 'computed_not_sourced'
              THEN 'the repository records no database column for it: it is calculated in the business model or has no logical column'
            ELSE '' END AS caution,
       COALESCE(l.presentation_column_id, '') AS column_ident,
       COALESCE(p.name, '') AS column_label,
       CASE WHEN l.resolution IN ('exact', 'case_normalised', 'alias') AND l.presentation_column_id <> '' AND lc.is_measure = 'true' THEN 'measure'
            WHEN l.resolution IN ('exact', 'case_normalised', 'alias') AND l.presentation_column_id <> '' AND lc.row_id IS NOT NULL THEN 'attribute'
            WHEN c.is_computation = 'true' THEN 'calculation'
            WHEN l.resolution = 'not_a_column_reference' AND trim(c.formula, char(9, 10, 13, 32)) <> '' THEN 'calculation'
            ELSE 'not_known' END AS kind
FROM analysis_columns c
LEFT JOIN analysis_criteria k ON k.row_id = c.criteria_id
LEFT JOIN report_lineage l ON l.rowid = (SELECT min(x.rowid) FROM report_lineage x WHERE x.analysis_column_id = c.row_id)
LEFT JOIN presentation_columns p ON p.row_id = l.presentation_column_id AND l.presentation_column_id <> ''
LEFT JOIN logical_columns lc ON lc.row_id = p.logical_column_id AND p.logical_column_id <> ''
WHERE c.analysis_id = :report
ORDER BY CASE WHEN k.position GLOB '[0-9]*' AND k.position NOT GLOB '*[^0-9]*' THEN CAST(k.position AS INTEGER) ELSE 2147483647 END,
         CASE WHEN c.position GLOB '[0-9]*' AND c.position NOT GLOB '*[^0-9]*' THEN CAST(c.position AS INTEGER) ELSE 2147483647 END,
         c.rowid
