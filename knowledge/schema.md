# The Knowledge Base: its tables, how they are connected, and the watch-outs

Written by `python tools/kb.py load` from the Knowledge Base's own schema tables. Do not edit: it is written again on every load. It is the same for every estate, so it holds no row counts; for those, run `python tools/kb.py sql "SELECT [table], rows FROM kb_tables" --limit 100`.

## How to read this page

- The Knowledge Base is a set of tables. Each table is one CSV file under `full/csv/` and one table of the database `full/kb.sqlite`. Every column is text.
- A row is known by its **row identifier** (the column `row_id`). A column that **points at** another table holds row identifiers of that table. That is a link, and it can be followed in either direction.
- A column marked **list** holds several row identifiers in one cell, one to a line. The database has a table `<table>__<column>` for each, with one entry to a row: the `row_id` of the row that holds the list, `position` (from 1), `value`, and `value_table` (the table the entry is a row of).
- The tables are in 7 groups, by where their content comes from.

| Group | Holds | Tables |
| --- | --- | --- |
| [The database layer](#the-database-layer) (`phys`) | the tables and columns of the database, as the repository knows them | 5 |
| [The business model](#the-business-model) (`bmm`) | logical tables and columns, their formulas, and the sources that map them to the database | 12 |
| [What users see](#what-users-see) (`pres`) | subject areas with their tables and columns | 7 |
| [Variables](#variables) (`var`) | values the repository sets once or per user session, which formulas and filters use | 4 |
| [Security](#security) (`sec`) | who may see what | 2 |
| [The Web Catalog](#the-web-catalog) (`cat`) | each dashboard, its pages, and the reports placed on them | 12 |
| [About the extraction](#about-the-extraction) (`run`) | what was read, what was not, and the schema itself | 9 |

## How the groups are connected

An arrow goes from the group that holds the link to the group it points at. The number is how many columns make that link.

```mermaid
flowchart LR
    phys["The database layer<br/>(phys)"]
    bmm["The business model<br/>(bmm)"]
    pres["What users see<br/>(pres)"]
    var["Variables<br/>(var)"]
    sec["Security<br/>(sec)"]
    cat["The Web Catalog<br/>(cat)"]
    run["About the extraction<br/>(run)"]
    bmm -->|6| phys
    cat -->|1| bmm
    cat -->|1| phys
    cat -->|4| pres
    cat -->|1| run
    pres -->|6| bmm
    pres -->|2| phys
    var -->|1| run
```

## Watch-outs

The known traps in reading the Knowledge Base. An agent reads them before its first query. The watch-outs of one table are repeated under that table.

| No. | Applies to | Watch out |
| --- | --- | --- |
| W01 | all tables | An empty cell in a column that points at another table means the source had no link, or the link did not resolve. It never means that the link was looked for and there is none. Count the empty cells and state the count. |
| W02 | all tables | Before saying that something does not exist or is not used, look at errors (content that should have been read and was not) and unparsed (content that no table carries). What the extractor did not read cannot be found by any query. |
| W03 | all tables | A column whose schema row has holds_list 'true' holds several Row identifiers in one cell, one to a line. A join on such a column as it is finds nothing or too little. Split the cell on the line feed, or use the table the query tool makes for it, named &lt;table&gt;__&lt;column&gt;, with one identifier to a row. |
| W04 | all tables | The Web Catalog (dashboards, pages, reports) and the repository are linked in two places only: report_lineage (a report column) and report_column_uses (a column named inside a formula, filter or prompt). Count their rows by resolution before answering any question about which report or dashboard uses which column. When no row is 'exact', 'case_normalised' or 'alias', the Knowledge Base cannot answer such a question; the manifest says which halves of the estate were extracted. |
| W05 | `physical_tables` | A table can be an alias of another table: source_table_id then names the table it stands for. An alias has a row of its own, and columns, keys, joins and table sources can be recorded against the alias and not against the table it stands for. To find everything that uses a table, include every alias of it, and every alias of an alias: source_table_id goes one step only, so follow it until nothing new turns up. |
| W06 | `lineage` | lineage is not the whole of what depends on a database column. It has no row for a presentation column whose logical column is defined only by a formula, and its physical_column_id is only the first column a mapping reads. To find everything that reads a database column, start from lts_column_map.physical_expr_refs, then add the logical columns calculated from those (logical_columns.derived_expr_refs), to any depth. |
| W07 | `lts_column_map` | physical_column_id and logical_column_id are only the first entry of the mapping. A mapping computed from several columns lists all of them in physical_expr_refs; a filter on physical_column_id alone misses every mapping in which the column is not the first. |
| W08 | `logical_columns` | A calculated column (derived_expr_refs is not empty) has no mapping and reads nothing from the database itself. It depends on the columns it is calculated from, and those can be calculated in turn. Follow derived_expr_refs in both directions, to any depth, when asking what a column is built from or what depends on it. |
| W09 | `report_lineage` | A report column whose formula is a calculation has resolution 'not_a_column_reference' and no presentation column: the columns named inside the calculation were not looked for in this table. Such a report column can use a presentation column without any link here saying so. report_column_uses has one row for each column named inside it (W16); say how many report columns are of this kind. |
| W10 | `dashboard_contents` | A reference that did not resolve has an empty target_id; resolution says why. A report placed on a page through a reference that did not resolve is on that page all the same. Count the references by resolution before listing what a dashboard holds. |
| W11 | `analysis_criteria` | subject_area is kept as the catalog wrote it, and the double quotes around the name are part of the value. Do not compare it with presentation_subject_areas.name as it is. report_lineage.subject_area_id holds the subject area as a Row identifier where it was found. |
| W12 | `variables` | A variable is used by name inside the text of an expression, as VALUEOF(...), and not always through a link. To find where a variable is used, look for its Row identifier in the _refs columns and for its name in the text columns of expressions, filters and security rules. |
| W13 | `lts_tables` | A table source can list a physical table from which it maps no column. Such a table is still joined, and an inner join to it still drops rows. lts_column_map alone does not give every table a source depends on. |
| W14 | `physical_table_definitions` | A physical table can be defined by an SQL statement, kept here as text. The tables that statement reads are named only inside the text and no link points at them. To find everything that depends on a database table, also search this text for the table's name, and treat each table defined by a statement that names it as depending on it. |
| W15 | `variables` | A text can use a variable in two ways. It can refer to it, and then the variable's Row identifier is in the _refs list beside the text. Or it can only name it inside VALUEOF(...), and then no list holds it: variable_uses has one row for each such name. To find everything that uses a variable, read both. A name in variable_uses with an empty variable_id is used and not defined in this estate. |
| W16 | `report_column_uses` | A report uses a presentation column in two ways: as a column of its own (report_lineage, one row per report column, linked only when the formula is nothing but "Table"."Column") and inside a calculation, a filter or a prompt (this table, one row per reference in a text; a plain formula has a row here too). Read both. A saved filter's columns are here under its saved_filter_id, and reach a report through analysis_filters.target_id. Count the rows by resolution: an 'unresolved' row with subject_area_from 'none' had no subject area to look in. |

## The database layer

Group `phys`: the tables and columns of the database, as the repository knows them.

```mermaid
flowchart LR
    physical_columns[physical_columns]
    physical_joins[physical_joins]
    physical_keys[physical_keys]
    physical_table_definitions[physical_table_definitions]
    physical_tables[physical_tables]
    lineage([lineage])
    logical_table_sources([logical_table_sources])
    lts_column_map([lts_column_map])
    lts_joins([lts_joins])
    lts_tables([lts_tables])
    report_lineage([report_lineage])
    lineage -->|"physical_column_id"| physical_columns
    lineage -->|"physical_table_id"| physical_tables
    logical_table_sources -->|"closure_table_id"| physical_tables
    lts_column_map -->|"physical_column_id"| physical_columns
    lts_joins -->|"physical_join_id"| physical_joins
    lts_joins -->|"table1_id<br/>table2_id"| physical_tables
    lts_tables -->|"physical_table_id"| physical_tables
    physical_columns -->|"source_column_id"| physical_columns
    physical_columns -->|"table_id"| physical_tables
    physical_joins -->|"columns (list)<br/>referenced_columns (list)"| physical_columns
    physical_joins -->|"table1_id<br/>table2_id"| physical_tables
    physical_keys -->|"columns (list)"| physical_columns
    physical_keys -->|"table_id"| physical_tables
    physical_table_definitions -->|"table_id"| physical_tables
    physical_tables -->|"member_key_column_id<br/>parent_key_column_id<br/>distance_column_id<br/>leaf_column_id"| physical_columns
    physical_tables -->|"source_table_id"| physical_tables
    report_lineage -->|"physical_column_id"| physical_columns
    classDef outside stroke-dasharray: 4 3
    class lineage,logical_table_sources,lts_column_map,lts_joins,lts_tables,report_lineage outside
```

A box is a table of this group. A rounded box with a dashed edge is a table of another group. The label on an arrow is the column that holds the link.

| Table | What it holds |
| --- | --- |
| [`physical_tables`](#physical_tables) | The database tables the repository knows about, including aliases and tables that are really SQL statements. |
| [`physical_table_definitions`](#physical_table_definitions) | What each physical table stands for in the database: the SQL of a table of type 'select', or the database object's name for any other type. |
| [`physical_columns`](#physical_columns) | The columns of the physical tables. |
| [`physical_joins`](#physical_joins) | The joins between physical tables. Two kinds share the table: a foreign key declared on a table, and a complex join between two tables with a condition of its own. |
| [`physical_keys`](#physical_keys) | The keys declared on physical tables: each names the column or columns whose values identify a row of the table. A foreign key of another table points at one of these. Not in the first attempt's Knowledge Base (deliberate difference 28). |

### physical_tables

The database tables the repository knows about, including aliases and tables that are really SQL statements.

- **One row is:** One physical table object in the repository.
- **Key:** `row_id`
- **Pointed at by:** `lineage.physical_table_id`, `logical_table_sources.closure_table_id`, `lts_joins.table1_id`, `lts_joins.table2_id`, `lts_tables.physical_table_id`, `physical_columns.table_id`, `physical_joins.table1_id`, `physical_joins.table2_id`, `physical_keys.table_id`, `physical_table_definitions.table_id`, `physical_tables.source_table_id`
- **Watch out (W05):** A table can be an alias of another table: source_table_id then names the table it stands for. An alias has a row of its own, and columns, keys, joins and table sources can be recorded against the alias and not against the table it stands for. To find everything that uses a table, include every alias of it, and every alias of an alias: source_table_id goes one step only, so follow it until nothing new turns up.

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;estate&gt;::phys::&lt;container&gt;.&lt;table name&gt;. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `container` | The containers above the table, outermost first, joined with a dot; usually &lt;database&gt;.&lt;schema&gt;. |  |
| `name` | The table's name as the repository shows it. |  |
| `table_type` | The kind of table as the source gives it; 'select' means the table is an SQL statement (a view defined inside the repository), not a database table. |  |
| `max_conn` | The table's maximum-connections setting, as the source gives it. |  |
| `source_table_id` | For an alias, the table it stands for; empty when the table is not an alias. | [`physical_tables`](#physical_tables) |
| `description` | The description the repository keeps for the table; empty when it has none. |  |
| `member_key_column_id` | Filled only on the relationship table of a parent-child hierarchy: the column that holds a member. | [`physical_columns`](#physical_columns) |
| `parent_key_column_id` | On such a table: the column that holds an ancestor of the member (its parent, its parent's parent, and so on). | [`physical_columns`](#physical_columns) |
| `distance_column_id` | On such a table: the column that holds how many steps the ancestor is above the member. | [`physical_columns`](#physical_columns) |
| `leaf_column_id` | On such a table: the column that says whether the member is a leaf (has no members below it). | [`physical_columns`](#physical_columns) |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `name`: This is the repository's name. The name of the object in the database can differ; see physical_table_definitions.
- `table_type`: Read this before using physical_table_definitions.text: it says whether that text is SQL or an object name.
- `source_table_id`: One hop only: an alias of an alias is not followed. Also empty when the link did not resolve; errors.csv then has a row for this table.
- `description`: Kept exactly as the source wrote it; nothing is trimmed. Not in the first attempt's Knowledge Base (deliberate difference 37).
- `member_key_column_id`: A parent-child hierarchy (logical_dimensions.is_value_based) is answered from a relationship table with one row per member and ancestor. The table source that uses it names it in logical_table_sources.closure_table_id. What each of the four columns holds is stated here from OBIEE's names for them (member key, parent key, distance, leaf); the repository gives the link and nothing more. Empty on every other table, and when the link did not resolve (no error row is written). Not in the first attempt's Knowledge Base (deliberate difference 36).
- `parent_key_column_id`: A parent-child hierarchy (logical_dimensions.is_value_based) is answered from a relationship table with one row per member and ancestor. The table source that uses it names it in logical_table_sources.closure_table_id. What each of the four columns holds is stated here from OBIEE's names for them (member key, parent key, distance, leaf); the repository gives the link and nothing more. Empty on every other table, and when the link did not resolve (no error row is written). Not in the first attempt's Knowledge Base (deliberate difference 36).
- `distance_column_id`: A parent-child hierarchy (logical_dimensions.is_value_based) is answered from a relationship table with one row per member and ancestor. The table source that uses it names it in logical_table_sources.closure_table_id. What each of the four columns holds is stated here from OBIEE's names for them (member key, parent key, distance, leaf); the repository gives the link and nothing more. Empty on every other table, and when the link did not resolve (no error row is written). Not in the first attempt's Knowledge Base (deliberate difference 36).
- `leaf_column_id`: A parent-child hierarchy (logical_dimensions.is_value_based) is answered from a relationship table with one row per member and ancestor. The table source that uses it names it in logical_table_sources.closure_table_id. What each of the four columns holds is stated here from OBIEE's names for them (member key, parent key, distance, leaf); the repository gives the link and nothing more. Empty on every other table, and when the link did not resolve (no error row is written). Not in the first attempt's Knowledge Base (deliberate difference 36).

### physical_table_definitions

What each physical table stands for in the database: the SQL of a table of type 'select', or the database object's name for any other type.

- **One row is:** One definition of one physical table for one database type.
- **Key:** `row_id`
- **Watch out (W14):** A physical table can be defined by an SQL statement, kept here as text. The tables that statement reads are named only inside the text and no link points at them. To find everything that depends on a database table, also search this text for the table's name, and treat each table defined by a statement that names it as depending on it.

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;table row_id&gt;.def.&lt;database&gt;, or .def.unnamed-&lt;n&gt; when the source names no database type. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `table_id` | The physical table this definition belongs to. | [`physical_tables`](#physical_tables) |
| `database` | The database type the definition applies to, as the source names it. |  |
| `text` | The SQL statement when the table's table_type is 'select'; otherwise the name of the object in the database. |  |

Notes on the columns:

- `row_id`: Two definitions of one table for the same database type share a row_id; errors.csv then has a duplicate_identifier row.
- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `text`: Kept exactly as the source wrote it; nothing is trimmed. The SQL is not parsed, so the tables it reads are not recorded. May span several lines.

### physical_columns

The columns of the physical tables.

- **One row is:** One column of one physical table.
- **Key:** `row_id`
- **Pointed at by:** `lineage.physical_column_id`, `lts_column_map.physical_column_id`, `physical_columns.source_column_id`, `physical_joins.columns`, `physical_joins.referenced_columns`, `physical_keys.columns`, `physical_tables.distance_column_id`, `physical_tables.leaf_column_id`, `physical_tables.member_key_column_id`, `physical_tables.parent_key_column_id`, `report_lineage.physical_column_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;table row_id&gt;.&lt;column name&gt;. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `table_id` | The physical table the column belongs to. | [`physical_tables`](#physical_tables) |
| `name` | The column's name. |  |
| `data_type` | The data type as the source gives it, for example VARCHAR or DOUBLE. |  |
| `special_type` | The source's special-type marker for the column; usually 'none'. |  |
| `precision` | The precision (length) as the source gives it; empty when not recorded. |  |
| `nullable` | Whether the column may be empty, as the source gives it: 'true', or empty when the source does not carry the attribute. |  |
| `external_name` | The column's external name in the source, when it has one. |  |
| `scale` | The scale (the number of digits after the decimal point) as the source gives it; empty when not recorded. |  |
| `position` | The column's place among the table's columns in the repository, counting from 1; a whole number. |  |
| `source_column_id` | For a column of an alias table, the column of the aliased table it stands for; empty for any other column. | [`physical_columns`](#physical_columns) |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `nullable`: In both sample repositories the attribute is written only as 'true' (635 columns) and is absent on the rest (461 columns); 'false' never occurs. So the export appears to write it only when it is true, and an absent attribute most likely means the column is not nullable in the repository. The files do not state that, so the cell is left empty and nothing is filled in. The repository's setting is also not proof of the constraint in the database.
- `scale`: Empty means the source says nothing; it does not mean 0. Not in the first attempt's Knowledge Base (deliberate difference 31).
- `position`: The order the repository lists the columns in. Sort a table's columns by this number to get that order: the rows of this table are in Row identifier order. It is not proof of the order in the database. Numbers can have gaps (a column left out for having no name still takes its place). Not in the first attempt's Knowledge Base (deliberate difference 31).
- `source_column_id`: Also empty when the source gives an alias column no such link (the sampleapp repository has no alias; bi-analytics-2013 has the link on 101 columns), or the link did not resolve (no error row). Not in the first attempt's Knowledge Base (deliberate difference 37).

### physical_joins

The joins between physical tables. Two kinds share the table: a foreign key declared on a table, and a complex join between two tables with a condition of its own.

- **One row is:** One foreign key of one physical table, or one complex join.
- **Key:** `row_id`
- **Pointed at by:** `lts_joins.physical_join_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;table row_id&gt;.&lt;foreign key name&gt; for a foreign key (.fk when it has no name); &lt;estate&gt;::phys::joins.&lt;join name&gt; for a complex join. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `kind` | 'foreign_key' or 'complex_join'. |  |
| `name` | The foreign key's or the join's name in the source. |  |
| `table1_id` | For a foreign key, the table the key is declared on; for a complex join, the first of its two tables. | [`physical_tables`](#physical_tables) |
| `table2_id` | For a complex join, the second of its two tables; for a foreign key, the table it points at: the table that holds the key the foreign key refers to. | [`physical_tables`](#physical_tables) |
| `cardinality` | For a complex join, the cardinality as the source writes it, for example 'ONE TO ONE'; empty for a foreign key. |  |
| `expr_text` | The template text of the join condition of a complex join (always empty for a foreign key), with %1, %2 ... where it names other objects; empty when there is none. |  |
| `expr_text_desc` | The same text of the join condition of a complex join (always empty for a foreign key) with the names filled in, as OBIEE shows it; empty when there is none. |  |
| `expr_refs` | The objects that %1, %2 ... stand for in the join condition of a complex join (always empty for a foreign key), as Row identifiers. | **list**, rows of different tables |
| `columns` | For a foreign key, the key's own columns as Row identifiers of physical_columns, in source order; always empty for a complex join. | **list** of [`physical_columns`](#physical_columns) |
| `referenced_columns` | For a foreign key, the columns of the key it points at, as Row identifiers of physical_columns: columns of the table in table2_id. Always empty for a complex join. | **list** of [`physical_columns`](#physical_columns) |

Notes on the columns:

- `row_id`: A foreign key and a column of the same table with the same name have the same identifier text; they are rows of different tables. 'joins' in a complex join's identifier is a fixed word, not a database or schema.
- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `kind`: Read kind first: it decides which of the other columns are filled.
- `table1_id`: For a complex join, empty when the table was not found; no error row is written for that.
- `table2_id`: For a foreign key, empty when the source names no key or the key was not found (then errors.csv has an unresolved_reference row for the foreign key). The first attempt's Knowledge Base left it empty for every foreign key (deliberate difference 26).
- `cardinality`: Neither kind carries a join type (inner or outer); only logical joins do, in bmm_joins.
- `expr_text`: Kept exactly as the source wrote it; nothing is trimmed. Leading and trailing spaces are real. May start with '-' or '=' and may span several lines. %1, %2 ... stand for the entries of the matching _refs column, in order.
- `expr_text_desc`: Kept exactly as the source wrote it; nothing is trimmed. Written by OBIEE from the template; use it to read the formula, and the _refs column to follow it.
- `expr_refs`: One Row identifier per line, in placeholder order: line 1 is %1. Split on the line feed only; identifiers contain spaces. An empty line is a reference that did not resolve (errors.csv has an unresolved_reference row); a cell that is wholly empty is either no references or a single one that did not resolve. The entries point at different tables, so look an identifier up by its layer part and its shape.
- `columns`: One Row identifier per line; split on the line feed only. An empty line is a column that was not found. These are the columns of the table in table1_id; the columns they point at are in referenced_columns.
- `referenced_columns`: One Row identifier per line, in the source order of the referenced key; split on the line feed only. Line n pairs with line n of columns: the join is columns[n] = referenced_columns[n]. An empty line is a column that was not found; an empty cell on a foreign key row means the key it points at was not found. Not in the first attempt's Knowledge Base (deliberate difference 26).

### physical_keys

The keys declared on physical tables: each names the column or columns whose values identify a row of the table. A foreign key of another table points at one of these. Not in the first attempt's Knowledge Base (deliberate difference 28).

- **One row is:** One key of one physical table.
- **Key:** `row_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;table row_id&gt;.key.&lt;key name&gt; (.key.unnamed-&lt;n&gt; for the n-th key of the table when it has no name). |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `table_id` | The physical table the key is declared on. | [`physical_tables`](#physical_tables) |
| `name` | The key's name in the repository. |  |
| `columns` | The key's columns, as Row identifiers of physical_columns: columns of the table in table_id. | **list** of [`physical_columns`](#physical_columns) |

Notes on the columns:

- `row_id`: 'key' is a fixed word, so that a key and a column of the same name have different identifiers.
- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `name`: The repository's name; it need not be the name of a constraint in the database.
- `columns`: One Row identifier per line, in source order; split on the line feed only. An empty line is a column that was not found; a cell that is wholly empty is a key that lists no column, or one column that was not found. The repository has no flag that says whether a physical key is the table's primary key, so this table has no such column: a table with one key has one candidate, a table with several has several. A foreign key that points at this key has the same list in physical_joins.referenced_columns.

## The business model

Group `bmm`: logical tables and columns, their formulas, and the sources that map them to the database.

```mermaid
flowchart LR
    aggregation_rules[aggregation_rules]
    bmm_joins[bmm_joins]
    logical_columns[logical_columns]
    logical_dimensions[logical_dimensions]
    logical_keys[logical_keys]
    logical_level_keys[logical_level_keys]
    logical_levels[logical_levels]
    logical_table_sources[logical_table_sources]
    logical_tables[logical_tables]
    lts_column_map[lts_column_map]
    lts_joins[lts_joins]
    lts_tables[lts_tables]
    lineage([lineage])
    physical_columns([physical_columns])
    physical_joins([physical_joins])
    physical_tables([physical_tables])
    presentation_columns([presentation_columns])
    presentation_hierarchies([presentation_hierarchies])
    presentation_levels([presentation_levels])
    presentation_subject_areas([presentation_subject_areas])
    report_lineage([report_lineage])
    aggregation_rules -->|"logical_column_id"| logical_columns
    bmm_joins -->|"table1_id<br/>table2_id"| logical_tables
    lineage -->|"logical_column_id"| logical_columns
    lineage -->|"source_id"| logical_table_sources
    logical_columns -->|"descriptor_id_column_id<br/>sort_column_id"| logical_columns
    logical_columns -->|"table_id"| logical_tables
    logical_dimensions -->|"default_root_level_id"| logical_levels
    logical_keys -->|"columns (list)"| logical_columns
    logical_keys -->|"logical_table_id"| logical_tables
    logical_level_keys -->|"columns (list)"| logical_columns
    logical_level_keys -->|"level_id"| logical_levels
    logical_levels -->|"drill_key_column_id<br/>column_ids (list)"| logical_columns
    logical_levels -->|"dimension_id"| logical_dimensions
    logical_levels -->|"child_level_ids (list)<br/>parent_level_ids (list)<br/>preferred_drill_level_ids (list)"| logical_levels
    logical_table_sources -->|"logical_table_id"| logical_tables
    logical_table_sources -->|"closure_table_id"| physical_tables
    lts_column_map -->|"logical_column_id"| logical_columns
    lts_column_map -->|"source_id"| logical_table_sources
    lts_column_map -->|"physical_column_id"| physical_columns
    lts_joins -->|"source_id"| logical_table_sources
    lts_joins -->|"source_table_id"| lts_tables
    lts_joins -->|"physical_join_id"| physical_joins
    lts_joins -->|"table1_id<br/>table2_id"| physical_tables
    lts_tables -->|"source_id"| logical_table_sources
    lts_tables -->|"physical_table_id"| physical_tables
    presentation_columns -->|"logical_column_id"| logical_columns
    presentation_hierarchies -->|"dimension_id"| logical_dimensions
    presentation_levels -->|"logical_level_id"| logical_levels
    presentation_subject_areas -->|"implicit_fact_column_id"| logical_columns
    report_lineage -->|"logical_column_id"| logical_columns
    classDef outside stroke-dasharray: 4 3
    class lineage,physical_columns,physical_joins,physical_tables,presentation_columns,presentation_hierarchies,presentation_levels,presentation_subject_areas,report_lineage outside
```

A box is a table of this group. A rounded box with a dashed edge is a table of another group. The label on an arrow is the column that holds the link.

| Table | What it holds |
| --- | --- |
| [`logical_tables`](#logical_tables) | The tables of the business models: the logical facts and dimensions that measures and attributes are defined on. |
| [`logical_columns`](#logical_columns) | The columns of the logical tables, with their formulas exactly as written. This is where each measure and attribute is defined. |
| [`logical_keys`](#logical_keys) | The keys declared on logical tables: each names the logical column or columns whose values identify a row of the logical table. Not in the first attempt's Knowledge Base (deliberate difference 29). |
| [`aggregation_rules`](#aggregation_rules) | How each measure is aggregated: its default rule and any rule that replaces the default for particular dimensions. |
| [`logical_table_sources`](#logical_table_sources) | The table sources of the logical tables: each is one way a logical table is answered from physical tables, with its content filter, fragment and grain. |
| [`lts_column_map`](#lts_column_map) | The column mappings of the table sources: which physical expression supplies each logical column through each source. |
| [`lts_tables`](#lts_tables) | The physical tables each logical table source is built on, as the source itself lists them. A source with more than one joins them; see lts_joins. Not in the first attempt's Knowledge Base (deliberate difference 34). |
| [`lts_joins`](#lts_joins) | The joins each logical table source makes between its physical tables, with the join type. This is where an inner or outer join inside a source is recorded: it decides which rows a measure counts, and no formula shows it. Not in the first attempt's Knowledge Base (deliberate difference 34). |
| [`bmm_joins`](#bmm_joins) | The joins between logical tables, with the join type (inner or outer) and how many rows each side may have. An inner join drops rows that have no partner, so it can change a number without changing any formula. |
| [`logical_dimensions`](#logical_dimensions) | The logical dimensions: the drill structure behind each hierarchy, with flags for ragged, skip-level and parent-child hierarchies. |
| [`logical_levels`](#logical_levels) | The levels of the logical dimensions, each with the column a drill follows. |
| [`logical_level_keys`](#logical_level_keys) | The keys declared on the levels of logical dimensions: the column or columns whose values identify a member of the level, with the flags that say which key is the level's primary key, which gives the order in time, and which a drill shows. Not in the first attempt's Knowledge Base (deliberate difference 30). |

### logical_tables

The tables of the business models: the logical facts and dimensions that measures and attributes are defined on.

- **One row is:** One logical table of one business model.
- **Key:** `row_id`
- **Pointed at by:** `bmm_joins.table1_id`, `bmm_joins.table2_id`, `logical_columns.table_id`, `logical_keys.logical_table_id`, `logical_table_sources.logical_table_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;estate&gt;::bmm::&lt;business model&gt;.&lt;table name&gt;. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `business_model` | The name of the business model the table belongs to. |  |
| `name` | The logical table's name. |  |
| `source_count` | How many table sources the logical table declares; a whole number. |  |
| `is_lookup_table` | Whether the source marks the table as a lookup table (one read through the LOOKUP function, typically for translated names, and not joined like a dimension), as written. |  |

Notes on the columns:

- `row_id`: A logical dimension of the same business model with the same name has the same identifier text; it is a row of another table.
- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `source_count`: Counted from the table's own list of sources. logical_table_sources holds the sources themselves.
- `is_lookup_table`: 'true', 'false', or empty when the source does not carry the flag. Empty means the source says nothing; whether that amounts to 'false' is not recorded. Not in the first attempt's Knowledge Base (deliberate difference 37).

### logical_columns

The columns of the logical tables, with their formulas exactly as written. This is where each measure and attribute is defined.

- **One row is:** One column of one logical table.
- **Key:** `row_id`
- **Pointed at by:** `aggregation_rules.logical_column_id`, `lineage.logical_column_id`, `logical_columns.descriptor_id_column_id`, `logical_columns.sort_column_id`, `logical_keys.columns`, `logical_level_keys.columns`, `logical_levels.column_ids`, `logical_levels.drill_key_column_id`, `lts_column_map.logical_column_id`, `presentation_columns.logical_column_id`, `presentation_subject_areas.implicit_fact_column_id`, `report_lineage.logical_column_id`
- **Watch out (W08):** A calculated column (derived_expr_refs is not empty) has no mapping and reads nothing from the database itself. It depends on the columns it is calculated from, and those can be calculated in turn. Follow derived_expr_refs in both directions, to any depth, when asking what a column is built from or what depends on it.

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;logical table row_id&gt;.&lt;column name&gt;. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `table_id` | The logical table the column belongs to. | [`logical_tables`](#logical_tables) |
| `name` | The logical column's name. |  |
| `is_writeable` | The source's writeable flag, as written: 'true', 'false' or empty when not recorded. |  |
| `is_measure` | 'true' when the column is a measure (it has aggregation rules in aggregation_rules), otherwise 'false'. |  |
| `source_count` | How many table sources the column's logical table declares; a whole number. |  |
| `mapped_source_count` | How many table sources map this column; a whole number. |  |
| `time_series` | The time-series functions the column's formulas use: any of AGO, TODATE, PERIODROLLING, in that order, separated by single spaces; empty when none. |  |
| `derived_expr_text` | The template text of the column's own formula (a column computed from other logical columns), with %1, %2 ... where it names other objects; empty when there is none. |  |
| `derived_expr_text_desc` | The same text of the column's own formula (a column computed from other logical columns) with the names filled in, as OBIEE shows it; empty when there is none. |  |
| `derived_expr_refs` | The objects that %1, %2 ... stand for in the column's own formula (a column computed from other logical columns), as Row identifiers. | **list**, rows of different tables |
| `mapping_expr_text` | The template text of the definition the source keeps on the column itself (its attribute definition), with %1, %2 ... where it names other objects; empty when there is none. |  |
| `mapping_expr_text_desc` | The same text of the definition the source keeps on the column itself (its attribute definition) with the names filled in, as OBIEE shows it; empty when there is none. |  |
| `mapping_expr_refs` | The objects that %1, %2 ... stand for in the definition the source keeps on the column itself (its attribute definition), as Row identifiers. | **list**, rows of different tables |
| `descriptor_id_column_id` | The logical column that holds the identifier this column is the text of, when the source names one; empty otherwise. | [`logical_columns`](#logical_columns) |
| `sort_column_id` | The logical column whose values give this column's sort order (OBIEE's custom sort order), when the source names one; empty otherwise. | [`logical_columns`](#logical_columns) |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `source_count`: The table's count, repeated on each of its columns. Compare with mapped_source_count.
- `mapped_source_count`: Less than source_count when some source cannot supply the column. 0 for a column defined only by a formula: it has no lineage rows, and derived_expr_refs says what it is computed from.
- `time_series`: Found by searching the four text columns for the function name followed by '('; the formula is not parsed.
- `derived_expr_text`: Kept exactly as the source wrote it; nothing is trimmed. Leading and trailing spaces are real. May start with '-' or '=' and may span several lines. %1, %2 ... stand for the entries of the matching _refs column, in order.
- `derived_expr_text_desc`: Kept exactly as the source wrote it; nothing is trimmed. Written by OBIEE from the template; use it to read the formula, and the _refs column to follow it.
- `derived_expr_refs`: One Row identifier per line, in placeholder order: line 1 is %1. Split on the line feed only; identifiers contain spaces. An empty line is a reference that did not resolve (errors.csv has an unresolved_reference row); a cell that is wholly empty is either no references or a single one that did not resolve. The entries point at different tables, so look an identifier up by its layer part and its shape.
- `mapping_expr_text`: Kept exactly as the source wrote it; nothing is trimmed. Leading and trailing spaces are real. May start with '-' or '=' and may span several lines. %1, %2 ... stand for the entries of the matching _refs column, in order.
- `mapping_expr_text_desc`: Kept exactly as the source wrote it; nothing is trimmed. Written by OBIEE from the template; use it to read the formula, and the _refs column to follow it.
- `mapping_expr_refs`: One Row identifier per line, in placeholder order: line 1 is %1. Split on the line feed only; identifiers contain spaces. An empty line is a reference that did not resolve (errors.csv has an unresolved_reference row); a cell that is wholly empty is either no references or a single one that did not resolve. The entries point at different tables, so look an identifier up by its layer part and its shape.
- `descriptor_id_column_id`: OBIEE's 'descriptor ID': this column is shown to users and the column named here is what filters and joins use in its place. Also empty when the link did not resolve (no error row). Not in the first attempt's Knowledge Base (deliberate difference 37).
- `sort_column_id`: Typically a month name sorted by a month number. Sort by the column named here wherever this column is shown. Also empty when the link did not resolve (no error row). Not in the first attempt's Knowledge Base (deliberate difference 40, Story 10.3).

### logical_keys

The keys declared on logical tables: each names the logical column or columns whose values identify a row of the logical table. Not in the first attempt's Knowledge Base (deliberate difference 29).

- **One row is:** One key of one logical table.
- **Key:** `row_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;logical table row_id&gt;.key.&lt;key name&gt; (.key.unnamed-&lt;n&gt; when the key has no name). |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `logical_table_id` | The logical table the key is declared on. | [`logical_tables`](#logical_tables) |
| `name` | The key's name in the repository. |  |
| `is_primary` | Whether the source marks the key as the table's primary key, as written. |  |
| `columns` | The key's columns, as Row identifiers of logical_columns. | **list** of [`logical_columns`](#logical_columns) |

Notes on the columns:

- `row_id`: 'key' is a fixed word, so that a key and a column of the same name have different identifiers.
- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `is_primary`: 'true', 'false', or empty when the source does not carry the flag. Empty means the source says nothing; whether that amounts to 'false' is not recorded.
- `columns`: One Row identifier per line, in source order; split on the line feed only. An empty line is a column that was not found; a cell that is wholly empty is a key that lists no column, or one column that was not found.

### aggregation_rules

How each measure is aggregated: its default rule and any rule that replaces the default for particular dimensions.

- **One row is:** One aggregation rule of one measure.
- **Key:** `row_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;logical column row_id&gt;#aggr&lt;n&gt;, where n counts the measure's rules from 0 in source order. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `logical_column_id` | The measure the rule belongs to. | [`logical_columns`](#logical_columns) |
| `name` | The rule's name in the source. |  |
| `is_default` | 'true' for the measure's default rule, 'false' for a rule that replaces it for particular dimensions; as the source writes it. |  |
| `expr_text` | The template text of the rule, for example ' SUM("%1")', with %1, %2 ... where it names other objects; empty when there is none. |  |
| `expr_text_desc` | The same text of the rule, for example ' SUM("%1")' with the names filled in, as OBIEE shows it; empty when there is none. |  |
| `expr_refs` | The objects that %1, %2 ... stand for in the rule, for example ' SUM("%1")', as Row identifiers. | **list**, rows of different tables |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `is_default`: A measure can have several rows. Which dimension a non-default rule applies to is not captured.
- `expr_text`: Kept exactly as the source wrote it; nothing is trimmed. Leading and trailing spaces are real. May start with '-' or '=' and may span several lines. %1, %2 ... stand for the entries of the matching _refs column, in order.
- `expr_text_desc`: Kept exactly as the source wrote it; nothing is trimmed. Written by OBIEE from the template; use it to read the formula, and the _refs column to follow it.
- `expr_refs`: One Row identifier per line, in placeholder order: line 1 is %1. Split on the line feed only; identifiers contain spaces. An empty line is a reference that did not resolve (errors.csv has an unresolved_reference row); a cell that is wholly empty is either no references or a single one that did not resolve. The entries point at different tables, so look an identifier up by its layer part and its shape.

### logical_table_sources

The table sources of the logical tables: each is one way a logical table is answered from physical tables, with its content filter, fragment and grain.

- **One row is:** One table source of one logical table.
- **Key:** `row_id`
- **Pointed at by:** `lineage.source_id`, `lts_column_map.source_id`, `lts_joins.source_id`, `lts_tables.source_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;logical table row_id&gt;.src.&lt;source name&gt;. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `logical_table_id` | The logical table the source belongs to. | [`logical_tables`](#logical_tables) |
| `name` | The table source's name. |  |
| `is_active` | The source's active flag, as written: 'true', 'false' or empty when not recorded. |  |
| `priority` | The source's priority group, as written; empty when the source records none. |  |
| `fragment_text` | The template text of the fragment condition (which slice of the data this source holds, when a table is split over several sources), with %1, %2 ... where it names other objects; empty when there is none. |  |
| `fragment_text_desc` | The same text of the fragment condition (which slice of the data this source holds, when a table is split over several sources) with the names filled in, as OBIEE shows it; empty when there is none. |  |
| `fragment_refs` | The objects that %1, %2 ... stand for in the fragment condition (which slice of the data this source holds, when a table is split over several sources), as Row identifiers. | **list**, rows of different tables |
| `where_text` | The template text of the source's content filter (its WHERE clause), with %1, %2 ... where it names other objects; empty when there is none. |  |
| `where_text_desc` | The same text of the source's content filter (its WHERE clause) with the names filled in, as OBIEE shows it; empty when there is none. |  |
| `where_refs` | The objects that %1, %2 ... stand for in the source's content filter (its WHERE clause), as Row identifiers. | **list**, rows of different tables |
| `group_by_text` | The template text of the source's grain (the levels it is aggregated to), with %1, %2 ... where it names other objects; empty when there is none. |  |
| `group_by_text_desc` | The same text of the source's grain (the levels it is aggregated to) with the names filled in, as OBIEE shows it; empty when there is none. |  |
| `group_by_refs` | The objects that %1, %2 ... stand for in the source's grain (the levels it is aggregated to), as Row identifiers. | **list**, rows of different tables |
| `closure_table_id` | For a source of a parent-child hierarchy, the physical table that holds the parent-child relationships; empty otherwise. | [`physical_tables`](#physical_tables) |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `is_active`: An inactive source is still extracted and still appears in lineage.
- `priority`: Empty means not recorded. It does not mean lowest, and no order may be assumed from row order.
- `fragment_text`: Kept exactly as the source wrote it; nothing is trimmed. Leading and trailing spaces are real. May start with '-' or '=' and may span several lines. %1, %2 ... stand for the entries of the matching _refs column, in order.
- `fragment_text_desc`: Kept exactly as the source wrote it; nothing is trimmed. Written by OBIEE from the template; use it to read the formula, and the _refs column to follow it.
- `fragment_refs`: One Row identifier per line, in placeholder order: line 1 is %1. Split on the line feed only; identifiers contain spaces. An empty line is a reference that did not resolve (errors.csv has an unresolved_reference row); a cell that is wholly empty is either no references or a single one that did not resolve. The entries point at different tables, so look an identifier up by its layer part and its shape.
- `where_text`: Kept exactly as the source wrote it; nothing is trimmed. Leading and trailing spaces are real. May start with '-' or '=' and may span several lines. %1, %2 ... stand for the entries of the matching _refs column, in order.
- `where_text_desc`: Kept exactly as the source wrote it; nothing is trimmed. Written by OBIEE from the template; use it to read the formula, and the _refs column to follow it.
- `where_refs`: One Row identifier per line, in placeholder order: line 1 is %1. Split on the line feed only; identifiers contain spaces. An empty line is a reference that did not resolve (errors.csv has an unresolved_reference row); a cell that is wholly empty is either no references or a single one that did not resolve. The entries point at different tables, so look an identifier up by its layer part and its shape.
- `group_by_text`: Kept exactly as the source wrote it; nothing is trimmed. Leading and trailing spaces are real. May start with '-' or '=' and may span several lines. %1, %2 ... stand for the entries of the matching _refs column, in order.
- `group_by_text_desc`: Kept exactly as the source wrote it; nothing is trimmed. Written by OBIEE from the template; use it to read the formula, and the _refs column to follow it.
- `group_by_refs`: One Row identifier per line, in placeholder order: line 1 is %1. Split on the line feed only; identifiers contain spaces. An empty line is a reference that did not resolve (errors.csv has an unresolved_reference row); a cell that is wholly empty is either no references or a single one that did not resolve. The entries point at different tables, so look an identifier up by its layer part and its shape.
- `closure_table_id`: That table's row names the four columns that define the hierarchy (physical_tables.member_key_column_id and the three beside it). Also empty when the link did not resolve (no error row). Not in the first attempt's Knowledge Base (deliberate difference 36).

### lts_column_map

The column mappings of the table sources: which physical expression supplies each logical column through each source.

- **One row is:** One logical column mapped through one table source.
- **Key:** `row_id`
- **Watch out (W07):** physical_column_id and logical_column_id are only the first entry of the mapping. A mapping computed from several columns lists all of them in physical_expr_refs; a filter on physical_column_id alone misses every mapping in which the column is not the first.

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;table source row_id&gt;#map&lt;n&gt;, where n counts the source's mappings from 0 in source order. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `source_id` | The table source the mapping belongs to. | [`logical_table_sources`](#logical_table_sources) |
| `logical_column_id` | The logical column that is mapped: the first resolved entry of logical_expr_refs; empty when there is none. | [`logical_columns`](#logical_columns) |
| `physical_column_id` | The first physical column the mapping reads: the first resolved entry of physical_expr_refs; empty when the mapping reads none (a constant, for example). | [`physical_columns`](#physical_columns) |
| `logical_expr_text` | The template text of the logical side of the mapping (the column being mapped), with %1, %2 ... where it names other objects; empty when there is none. |  |
| `logical_expr_text_desc` | The same text of the logical side of the mapping (the column being mapped) with the names filled in, as OBIEE shows it; empty when there is none. |  |
| `logical_expr_refs` | The objects that %1, %2 ... stand for in the logical side of the mapping (the column being mapped), as Row identifiers. | **list**, rows of different tables |
| `physical_expr_text` | The template text of the physical side of the mapping (the database expression that supplies the column), with %1, %2 ... where it names other objects; empty when there is none. |  |
| `physical_expr_text_desc` | The same text of the physical side of the mapping (the database expression that supplies the column) with the names filled in, as OBIEE shows it; empty when there is none. |  |
| `physical_expr_refs` | The objects that %1, %2 ... stand for in the physical side of the mapping (the database expression that supplies the column), as Row identifiers. | **list**, rows of different tables |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `physical_column_id`: Only the first. A mapping computed from several columns lists all of them in physical_expr_refs.
- `logical_expr_text`: Kept exactly as the source wrote it; nothing is trimmed. Leading and trailing spaces are real. May start with '-' or '=' and may span several lines. %1, %2 ... stand for the entries of the matching _refs column, in order.
- `logical_expr_text_desc`: Kept exactly as the source wrote it; nothing is trimmed. Written by OBIEE from the template; use it to read the formula, and the _refs column to follow it.
- `logical_expr_refs`: One Row identifier per line, in placeholder order: line 1 is %1. Split on the line feed only; identifiers contain spaces. An empty line is a reference that did not resolve (errors.csv has an unresolved_reference row); a cell that is wholly empty is either no references or a single one that did not resolve. The entries point at different tables, so look an identifier up by its layer part and its shape.
- `physical_expr_text`: Kept exactly as the source wrote it; nothing is trimmed. Leading and trailing spaces are real. May start with '-' or '=' and may span several lines. %1, %2 ... stand for the entries of the matching _refs column, in order.
- `physical_expr_text_desc`: Kept exactly as the source wrote it; nothing is trimmed. Written by OBIEE from the template; use it to read the formula, and the _refs column to follow it.
- `physical_expr_refs`: One Row identifier per line, in placeholder order: line 1 is %1. Split on the line feed only; identifiers contain spaces. An empty line is a reference that did not resolve (errors.csv has an unresolved_reference row); a cell that is wholly empty is either no references or a single one that did not resolve. The entries point at different tables, so look an identifier up by its layer part and its shape.

### lts_tables

The physical tables each logical table source is built on, as the source itself lists them. A source with more than one joins them; see lts_joins. Not in the first attempt's Knowledge Base (deliberate difference 34).

- **One row is:** One physical table of one table source.
- **Key:** `row_id`
- **Pointed at by:** `lts_joins.source_table_id`
- **Watch out (W13):** A table source can list a physical table from which it maps no column. Such a table is still joined, and an inner join to it still drops rows. lts_column_map alone does not give every table a source depends on.

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;source row_id&gt;#table&lt;n&gt;, n being position. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `source_id` | The table source. | [`logical_table_sources`](#logical_table_sources) |
| `position` | The table's place in the source's list, counting from 0; a whole number. |  |
| `physical_table_id` | The physical table. | [`physical_tables`](#physical_tables) |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `position`: Source order. The source does not say that it is the order in which the tables are joined.
- `physical_table_id`: Empty when the link did not resolve; no error row is written. The tables a source maps columns from (lts_column_map) are normally among these; a table listed here from which no column is mapped is still joined, and an inner join to it still drops rows.

### lts_joins

The joins each logical table source makes between its physical tables, with the join type. This is where an inner or outer join inside a source is recorded: it decides which rows a measure counts, and no formula shows it. Not in the first attempt's Knowledge Base (deliberate difference 34).

- **One row is:** One join of one table source, as listed under one of the two tables it joins.
- **Key:** `row_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;lts_tables row_id&gt;.join&lt;n&gt;, n being position. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `source_id` | The table source that makes the join. | [`logical_table_sources`](#logical_table_sources) |
| `source_table_id` | The table of the source this join is listed under. | [`lts_tables`](#lts_tables) |
| `position` | The join's place among the joins listed under that table, counting from 0; a whole number. |  |
| `join_type` | The join type as the source writes it, for example 'Inner', 'LeftOuter' or 'RightOuter'. |  |
| `cardinality` | The cardinality as the source writes it, for example 'MANY TO ONE'. |  |
| `table1_id` | The first table of the join as this row states it. | [`physical_tables`](#physical_tables) |
| `table2_id` | The second table of the join as this row states it. | [`physical_tables`](#physical_tables) |
| `physical_join_id` | The physical join that gives the join its condition: a foreign key or a complex join. | [`physical_joins`](#physical_joins) |

Notes on the columns:

- `row_id`: The source lists a join under each of the tables it joins, so a join between A and B is normally two rows: one under A and one under B, with the cardinality and an outer join's side stated from that table's point of view. Rows with the same physical_join_id are the same join.
- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `join_type`: Kept exactly as the source wrote it; nothing is trimmed. Left and right refer to table1_id and table2_id of this row: 'LeftOuter' keeps every row of table1_id. Empty when the source gives none.
- `cardinality`: Kept exactly as the source wrote it; nothing is trimmed. The samples write ' ONE TO MANY' with a leading space. It reads from table1_id to table2_id.
- `table1_id`: In the samples it is the table the row is listed under. Empty when the link did not resolve.
- `table2_id`: Empty when the link did not resolve.
- `physical_join_id`: The columns or the condition are on that row. Empty when the source names no physical join or the link did not resolve; no error row is written.

### bmm_joins

The joins between logical tables, with the join type (inner or outer) and how many rows each side may have. An inner join drops rows that have no partner, so it can change a number without changing any formula.

- **One row is:** One join between two logical tables.
- **Key:** `row_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;estate&gt;::bmm::joins.&lt;join name&gt;. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `name` | The join's name in the source; usually a generated name. |  |
| `join_type` | The join type as the source writes it: 'Inner', 'LeftOuter', 'RightOuter' or another value the source uses. |  |
| `table1_id` | The first logical table of the join. | [`logical_tables`](#logical_tables) |
| `multiplicity1` | How many rows of the first table may match one row of the second, as written: for example '0..1', '1..1', '0..n', 'n..n'. |  |
| `is_aggregate1` | The source's aggregate flag for the first side, as written: 'true', 'false' or empty when not recorded. |  |
| `table2_id` | The second logical table of the join. | [`logical_tables`](#logical_tables) |
| `multiplicity2` | How many rows of the second table may match one row of the first, as written. |  |
| `is_aggregate2` | The source's aggregate flag for the second side, as written: 'true', 'false' or empty when not recorded. |  |

Notes on the columns:

- `row_id`: Not qualified by business model: joins of two models with the same name share an identifier, and errors.csv then has a duplicate_identifier row. 'joins' is a fixed word.
- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `join_type`: Left and right are relative to table1_id and table2_id as written here. The value is not mapped to a fixed list.
- `table1_id`: Empty when the table was not found; no error row is written for that.
- `table2_id`: Empty when the table was not found; no error row is written for that.

### logical_dimensions

The logical dimensions: the drill structure behind each hierarchy, with flags for ragged, skip-level and parent-child hierarchies.

- **One row is:** One logical dimension of one business model.
- **Key:** `row_id`
- **Pointed at by:** `logical_levels.dimension_id`, `presentation_hierarchies.dimension_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;estate&gt;::bmm::&lt;business model&gt;.&lt;dimension name&gt;. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `name` | The dimension's name. |  |
| `business_model` | The name of the business model the dimension belongs to. |  |
| `is_value_based` | 'true' for a parent-child hierarchy (each member points at its own parent), otherwise 'false'. |  |
| `is_ragged` | 'true' when a branch may stop above the lowest level (ragged), otherwise 'false'. |  |
| `is_skipped` | 'true' when a member may have no parent at the level directly above (skip-level), otherwise 'false'. |  |
| `default_root_level_id` | The level the source names as the dimension's default root; empty when it names none. | [`logical_levels`](#logical_levels) |
| `level_count` | How many levels the source gives the dimension; a whole number. |  |
| `is_time` | Whether the source marks the dimension as a time dimension, as written. |  |

Notes on the columns:

- `row_id`: A logical table of the same business model with the same name has the same identifier text; it is a row of another table.
- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `business_model`: A name, not an identifier. It equals logical_tables.business_model.
- `is_value_based`: A parent-child dimension can still have rows in logical_levels. Its presentation hierarchy has no levels; see presentation_hierarchies.display_column_id.
- `default_root_level_id`: Also empty when the link did not resolve; no error row is written for that.
- `level_count`: Counts a level that was left out for having no name, so it can exceed the number of logical_levels rows; errors.csv then says why.
- `is_time`: 'true', 'false', or empty when the source does not carry the flag. Empty means the source says nothing; whether that amounts to 'false' is not recorded. A time dimension is what time-series functions (AGO, TODATE) work on; its levels need a chronological key, see logical_level_keys.is_chronological. Not in the first attempt's Knowledge Base (deliberate difference 32).

### logical_levels

The levels of the logical dimensions, each with the column a drill follows.

- **One row is:** One level of one logical dimension.
- **Key:** `row_id`
- **Pointed at by:** `logical_dimensions.default_root_level_id`, `logical_level_keys.level_id`, `logical_levels.child_level_ids`, `logical_levels.parent_level_ids`, `logical_levels.preferred_drill_level_ids`, `presentation_levels.logical_level_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;dimension row_id&gt;.&lt;level name&gt;. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `dimension_id` | The logical dimension the level belongs to. | [`logical_dimensions`](#logical_dimensions) |
| `position` | The level's place among the dimension's levels in the source, counting from 0; a whole number. |  |
| `name` | The level's name. |  |
| `member_count` | The number of members the source records for the level, as written; often an estimate, and empty when not recorded. |  |
| `is_grand_total` | 'true' for the grand-total level (the single 'all' member at the top), otherwise 'false'. |  |
| `drill_key_column_id` | The logical column a drill on this level follows: the first column of the level's key marked for drill-down; empty when the level has none. | [`logical_columns`](#logical_columns) |
| `child_level_ids` | The levels the source lists as this level's children (the levels directly below it), as Row identifiers of logical_levels. | **list** of [`logical_levels`](#logical_levels) |
| `parent_level_ids` | The levels of the same dimension that list this level as a child (the levels directly above it), as Row identifiers of logical_levels. | **list** of [`logical_levels`](#logical_levels) |
| `column_ids` | Every logical column the level holds, as the source lists them on the level, as Row identifiers of logical_columns. | **list** of [`logical_columns`](#logical_columns) |
| `preferred_drill_level_ids` | The levels a user goes to when drilling down from this level, when the source sets a preferred drill path, as Row identifiers of logical_levels. | **list** of [`logical_levels`](#logical_levels) |

Notes on the columns:

- `row_id`: A logical column can have the same identifier text (a table named like the dimension, a column named like the level); it is a row of another table. Formulas' _refs cells may name a level.
- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `position`: Source order, which is not always depth: a dimension with two branches lists them one after the other. Which level is the child of which is in child_level_ids and parent_level_ids. Numbers can have gaps.
- `drill_key_column_id`: Only the first column of a key that has several; every key of the level, with all its columns and its flags, is in logical_level_keys. Usually empty for a grand-total level. No error row is written when it is empty.
- `child_level_ids`: One Row identifier per line; split on the line feed only. Not in the first attempt's Knowledge Base (deliberate difference 35). An empty line is a child that was not found. Empty for a lowest level.
- `parent_level_ids`: One Row identifier per line; split on the line feed only. Not in the first attempt's Knowledge Base (deliberate difference 35). Worked out from child_level_ids of the other levels, in source order; nothing else is inferred. Empty for a top level. A level with two entries sits on two drill paths.
- `column_ids`: One Row identifier per line, in source order; split on the line feed only. An empty line is an entry that was not found (no error row is written for it). These are the attributes that belong at this level of the hierarchy, the key columns included; the keys themselves are in logical_level_keys. Empty for a level that lists none, usually the grand-total level. Not in the first attempt's Knowledge Base (deliberate difference 39, Story 10.3).
- `preferred_drill_level_ids`: One Row identifier per line, in source order; split on the line feed only. An empty line is an entry that was not found (no error row is written for it). Can name a level of another dimension. Empty when the level sets none: a drill then goes to the level below, from child_level_ids. Not in the first attempt's Knowledge Base (deliberate difference 39, Story 10.3).

### logical_level_keys

The keys declared on the levels of logical dimensions: the column or columns whose values identify a member of the level, with the flags that say which key is the level's primary key, which gives the order in time, and which a drill shows. Not in the first attempt's Knowledge Base (deliberate difference 30).

- **One row is:** One key of one level of a logical dimension.
- **Key:** `row_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;level row_id&gt;.key.&lt;key name&gt; (.key.unnamed-&lt;n&gt; when the key has no name). |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `level_id` | The level the key is declared on. | [`logical_levels`](#logical_levels) |
| `name` | The key's name in the repository. |  |
| `is_primary` | Whether the source marks the key as the level's primary key (the one that identifies a member), as written. |  |
| `is_chronological` | Whether the source marks the key as a chronological key (its values give the order of the members in time; time-series functions such as AGO need one), as written. |  |
| `is_for_drill_down` | Whether the source marks the key as the one shown when a user drills, as written. |  |
| `columns` | The key's columns, as Row identifiers of logical_columns. | **list** of [`logical_columns`](#logical_columns) |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `is_primary`: 'true', 'false', or empty when the source does not carry the flag. Empty means the source says nothing; whether that amounts to 'false' is not recorded.
- `is_chronological`: 'true', 'false', or empty when the source does not carry the flag. Empty means the source says nothing; whether that amounts to 'false' is not recorded.
- `is_for_drill_down`: 'true', 'false', or empty when the source does not carry the flag. Empty means the source says nothing; whether that amounts to 'false' is not recorded. logical_levels.drill_key_column_id is the first column that resolved of the first key with 'true' here.
- `columns`: One Row identifier per line, in source order; split on the line feed only. An empty line is a column that was not found; a cell that is wholly empty is a key that lists no column, or one column that was not found.

## What users see

Group `pres`: subject areas with their tables and columns.

```mermaid
flowchart LR
    lineage[lineage]
    presentation_columns[presentation_columns]
    presentation_hierarchies[presentation_hierarchies]
    presentation_level_columns[presentation_level_columns]
    presentation_levels[presentation_levels]
    presentation_subject_areas[presentation_subject_areas]
    presentation_tables[presentation_tables]
    logical_columns([logical_columns])
    logical_dimensions([logical_dimensions])
    logical_levels([logical_levels])
    logical_table_sources([logical_table_sources])
    physical_columns([physical_columns])
    physical_tables([physical_tables])
    report_column_uses([report_column_uses])
    report_lineage([report_lineage])
    lineage -->|"logical_column_id"| logical_columns
    lineage -->|"source_id"| logical_table_sources
    lineage -->|"physical_column_id"| physical_columns
    lineage -->|"physical_table_id"| physical_tables
    lineage -->|"presentation_column_id"| presentation_columns
    presentation_columns -->|"logical_column_id"| logical_columns
    presentation_columns -->|"table_id"| presentation_tables
    presentation_hierarchies -->|"dimension_id"| logical_dimensions
    presentation_hierarchies -->|"display_column_id"| presentation_columns
    presentation_hierarchies -->|"table_id"| presentation_tables
    presentation_level_columns -->|"presentation_column_id"| presentation_columns
    presentation_level_columns -->|"level_id"| presentation_levels
    presentation_levels -->|"logical_level_id"| logical_levels
    presentation_levels -->|"hierarchy_id"| presentation_hierarchies
    presentation_subject_areas -->|"implicit_fact_column_id"| logical_columns
    presentation_tables -->|"subject_area_id"| presentation_subject_areas
    report_column_uses -->|"presentation_column_id"| presentation_columns
    report_column_uses -->|"subject_area_id"| presentation_subject_areas
    report_lineage -->|"presentation_column_id"| presentation_columns
    report_lineage -->|"subject_area_id"| presentation_subject_areas
    classDef outside stroke-dasharray: 4 3
    class logical_columns,logical_dimensions,logical_levels,logical_table_sources,physical_columns,physical_tables,report_column_uses,report_lineage outside
```

A box is a table of this group. A rounded box with a dashed edge is a table of another group. The label on an arrow is the column that holds the link.

| Table | What it holds |
| --- | --- |
| [`presentation_subject_areas`](#presentation_subject_areas) | The subject areas: the groups of presentation tables a report author chooses from. A report names its subject area. |
| [`presentation_tables`](#presentation_tables) | The tables of the subject areas, as a report author sees them (folders of columns). |
| [`presentation_columns`](#presentation_columns) | The columns of the presentation tables, as a report author sees them, each tied to the logical column it shows. |
| [`presentation_hierarchies`](#presentation_hierarchies) | The hierarchies a report author sees on a presentation table, each tied to its logical dimension. |
| [`presentation_levels`](#presentation_levels) | The levels of the presentation hierarchies, in drill order. |
| [`presentation_level_columns`](#presentation_level_columns) | The presentation columns shown at each level of a presentation hierarchy. |
| [`lineage`](#lineage) | Where each presentation column comes from: the path from presentation column through logical column and table source to physical table and column. Repository lineage only; report columns are not in this table. |

### presentation_subject_areas

The subject areas: the groups of presentation tables a report author chooses from. A report names its subject area.

- **One row is:** One subject area.
- **Key:** `row_id`
- **Pointed at by:** `presentation_tables.subject_area_id`, `report_column_uses.subject_area_id`, `report_lineage.subject_area_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;estate&gt;::pres::&lt;subject area name&gt;. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `name` | The subject area's name, as reports refer to it. |  |
| `business_model` | The name of the business model the subject area is built on; empty when the link did not resolve. |  |
| `implicit_fact_column_id` | The logical column used as the fact when a query selects only dimension columns; empty when the subject area has none. | [`logical_columns`](#logical_columns) |
| `is_auto_aggregate` | The source's automatic-aggregation flag, as written. |  |
| `aliases` | Other names the subject area answers to, separated by ' \| ' (space, bar, space); empty when it has none. |  |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `business_model`: A name, not an identifier. It equals logical_tables.business_model.
- `implicit_fact_column_id`: Also empty when the link did not resolve; no error row is written for that.
- `aliases`: Older reports may name the subject area by an alias. A report may still name the object by an alias; report_lineage and report_column_uses then link it with resolution 'alias'.

### presentation_tables

The tables of the subject areas, as a report author sees them (folders of columns).

- **One row is:** One presentation table of one subject area.
- **Key:** `row_id`
- **Pointed at by:** `presentation_columns.table_id`, `presentation_hierarchies.table_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;subject area row_id&gt;.&lt;table name&gt;. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `subject_area_id` | The subject area the table belongs to. | [`presentation_subject_areas`](#presentation_subject_areas) |
| `name` | The presentation table's name, as reports refer to it. |  |
| `display_name` | The source's display-name setting for the table; empty when it has none. |  |
| `aliases` | Other names the table answers to, separated by ' \| ' (space, bar, space); empty when it has none. |  |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `display_name`: Not a caption: where present it is usually an expression used for translation.
- `aliases`: A report may still name the object by an alias; report_lineage and report_column_uses then link it with resolution 'alias'.

### presentation_columns

The columns of the presentation tables, as a report author sees them, each tied to the logical column it shows.

- **One row is:** One column of one presentation table.
- **Key:** `row_id`
- **Pointed at by:** `lineage.presentation_column_id`, `presentation_hierarchies.display_column_id`, `presentation_level_columns.presentation_column_id`, `report_column_uses.presentation_column_id`, `report_lineage.presentation_column_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;presentation table row_id&gt;.&lt;column name&gt;. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `table_id` | The presentation table the column belongs to. | [`presentation_tables`](#presentation_tables) |
| `name` | The presentation column's name, as reports refer to it. |  |
| `logical_column_id` | The logical column this presentation column shows. | [`logical_columns`](#logical_columns) |
| `override_logical_name` | The source's flag saying the presentation name was set by hand and does not follow the logical column's name; as written: 'true', 'false' or empty. |  |
| `display_name` | The source's display-name setting for the column; empty when it has none. |  |
| `aliases` | Other names the column answers to (names it had before it was renamed), separated by ' \| ' (space, bar, space); empty when it has none. |  |

Notes on the columns:

- `row_id`: A presentation hierarchy of the same table with the same name has the same identifier text; it is a row of another table.
- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `logical_column_id`: Empty when the source has no link, or the link did not resolve; errors.csv then has an unresolved_reference row for the column.
- `display_name`: Not a caption: where present it is usually an expression used for translation.
- `aliases`: A report may still name the object by an alias; report_lineage and report_column_uses then link it with resolution 'alias'. Not in the first attempt's Knowledge Base (deliberate difference 41, Story 10.3).

### presentation_hierarchies

The hierarchies a report author sees on a presentation table, each tied to its logical dimension.

- **One row is:** One hierarchy of one presentation table.
- **Key:** `row_id`
- **Pointed at by:** `presentation_levels.hierarchy_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;presentation table row_id&gt;.&lt;hierarchy name&gt;. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `table_id` | The presentation table the hierarchy belongs to. | [`presentation_tables`](#presentation_tables) |
| `name` | The hierarchy's name, as reports refer to it. |  |
| `dimension_id` | The logical dimension the hierarchy shows; its flags say whether the hierarchy is ragged, skip-level or parent-child. | [`logical_dimensions`](#logical_dimensions) |
| `level_count` | How many levels the source gives the hierarchy; a whole number. 0 for a parent-child hierarchy. |  |
| `display_column_id` | For a parent-child hierarchy, the one presentation column it shows; empty for a hierarchy with levels. | [`presentation_columns`](#presentation_columns) |
| `aliases` | Other names the hierarchy answers to, separated by ' \| ' (space, bar, space); empty when it has none. |  |

Notes on the columns:

- `row_id`: A presentation column of the same table with the same name has the same identifier text; it is a row of another table.
- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `dimension_id`: Empty when the source has no link or the link did not resolve; no error row is written for that.
- `level_count`: Counts a level that was left out for having no name.
- `display_column_id`: Taken from the hierarchy's own column list: the first that resolves. The columns of a hierarchy with levels are in presentation_level_columns.
- `aliases`: Older reports may name the hierarchy by an alias. Not in the first attempt's Knowledge Base (deliberate difference 41, Story 10.3).

### presentation_levels

The levels of the presentation hierarchies, in drill order.

- **One row is:** One level of one presentation hierarchy.
- **Key:** `row_id`
- **Pointed at by:** `presentation_level_columns.level_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;hierarchy row_id&gt;.&lt;level name&gt;. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `hierarchy_id` | The presentation hierarchy the level belongs to. | [`presentation_hierarchies`](#presentation_hierarchies) |
| `position` | The level's place in the hierarchy, counting from 0 at the top; a whole number. This is the drill order. |  |
| `name` | The level's name, as reports show it. |  |
| `logical_level_id` | The logical level this presentation level shows. | [`logical_levels`](#logical_levels) |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `position`: Sort on it as a number, not as text. Numbers can have gaps when a level was left out for having no name.
- `logical_level_id`: Empty when the source has no link or the link did not resolve; no error row is written for that.

### presentation_level_columns

The presentation columns shown at each level of a presentation hierarchy.

- **One row is:** One presentation column shown at one level.
- **Key:** `row_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;presentation level row_id&gt;.&lt;n&gt;, where n is the column's place at the level, counting from 0. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `level_id` | The presentation level the column is shown at. | [`presentation_levels`](#presentation_levels) |
| `position` | The column's place among the level's columns, counting from 0; a whole number. |  |
| `presentation_column_id` | The presentation column shown. | [`presentation_columns`](#presentation_columns) |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `position`: A column whose link did not resolve has no row here and keeps its number, so numbers can have gaps; errors.csv has a row for it.

### lineage

Where each presentation column comes from: the path from presentation column through logical column and table source to physical table and column. Repository lineage only; report columns are not in this table.

- **One row is:** One path: one presentation column through one table source that maps its logical column.
- **Key:** `row_id`
- **Watch out (W06):** lineage is not the whole of what depends on a database column. It has no row for a presentation column whose logical column is defined only by a formula, and its physical_column_id is only the first column a mapping reads. To find everything that reads a database column, start from lts_column_map.physical_expr_refs, then add the logical columns calculated from those (logical_columns.derived_expr_refs), to any depth.

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;presentation column row_id&gt;#&lt;table source row_id&gt;. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `presentation_column_id` | The presentation column the path starts at. | [`presentation_columns`](#presentation_columns) |
| `logical_column_id` | The logical column the presentation column shows. | [`logical_columns`](#logical_columns) |
| `source_id` | The table source that maps the logical column on this path. | [`logical_table_sources`](#logical_table_sources) |
| `physical_table_id` | The physical table the path ends at; empty when the mapping reads no physical column. | [`physical_tables`](#physical_tables) |
| `physical_column_id` | The physical column the path ends at; empty when the mapping reads no physical column. | [`physical_columns`](#physical_columns) |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `presentation_column_id`: A presentation column has one row per table source that maps its logical column, and no row at all when no source maps it (a column defined only by a formula; see logical_columns.derived_expr_refs) or when it has no logical column.
- `source_id`: Inactive sources are included; check logical_table_sources.is_active.
- `physical_table_id`: For an alias this is the alias; follow physical_tables.source_table_id to the table it stands for. For a table of type 'select' the SQL is in physical_table_definitions and is not followed further.
- `physical_column_id`: Only the first column of a mapping that uses several; the others are in lts_column_map.physical_expr_refs.

## Variables

Group `var`: values the repository sets once or per user session, which formulas and filters use.

```mermaid
flowchart LR
    init_block_queries[init_block_queries]
    init_blocks[init_blocks]
    variable_uses[variable_uses]
    variables[variables]
    schema_tables([schema_tables])
    init_block_queries -->|"init_block_id"| init_blocks
    init_blocks -->|"predecessor_ids (list)"| init_blocks
    variable_uses -->|"owner_table"| schema_tables
    variable_uses -->|"variable_id"| variables
    variables -->|"init_block_id"| init_blocks
    classDef outside stroke-dasharray: 4 3
    class schema_tables outside
```

A box is a table of this group. A rounded box with a dashed edge is a table of another group. The label on an arrow is the column that holds the link.

| Table | What it holds |
| --- | --- |
| [`variables`](#variables) | The repository and session variables, with their default values. A formula or filter that uses a variable changes its result when the variable changes. |
| [`init_blocks`](#init_blocks) | The initialization blocks: the queries that fill variables when the server starts or a user signs in. |
| [`init_block_queries`](#init_block_queries) | The queries an initialization block keeps, one for each type of database it can run on. The block runs the one for the database type of its connection pool. Not in the first attempt's Knowledge Base (deliberate difference 38, Story 10.3). |
| [`variable_uses`](#variable_uses) | Where a text names a variable inside VALUEOF(...). A formula can use a variable without referring to it: the name is only in the text and no _refs list holds the variable. This table makes those uses rows that can be joined. |

### variables

The repository and session variables, with their default values. A formula or filter that uses a variable changes its result when the variable changes.

- **One row is:** One variable.
- **Key:** `row_id`
- **Pointed at by:** `variable_uses.variable_id`
- **Watch out (W12):** A variable is used by name inside the text of an expression, as VALUEOF(...), and not always through a link. To find where a variable is used, look for its Row identifier in the _refs columns and for its name in the text columns of expressions, filters and security rules.
- **Watch out (W15):** A text can use a variable in two ways. It can refer to it, and then the variable's Row identifier is in the _refs list beside the text. Or it can only name it inside VALUEOF(...), and then no list holds it: variable_uses has one row for each such name. To find everything that uses a variable, read both. A name in variable_uses with an empty variable_id is used and not defined in this estate.

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;estate&gt;::var::&lt;variable name&gt;. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `name` | The variable's name, as formulas refer to it. |  |
| `is_session` | 'true' for a session variable (one value per user session); empty for a repository variable (one value for everyone). |  |
| `init_block_id` | The initialization block that fills the variable; empty when it has none (a fixed value). | [`init_blocks`](#init_blocks) |
| `security_mask` | The source's security-mask setting for the variable, as written; empty when not recorded. |  |
| `redacted` | 'true' when the value was withheld as a credential, otherwise 'false'. |  |
| `expr_text` | The template text of the variable's default value (empty when redacted is 'true'), with %1, %2 ... where it names other objects; empty when there is none. |  |
| `expr_text_desc` | The same text of the variable's default value (empty when redacted is 'true') with the names filled in, as OBIEE shows it; empty when there is none. |  |
| `expr_refs` | The objects that %1, %2 ... stand for in the variable's default value (empty when redacted is 'true'), as Row identifiers. | **list**, rows of different tables |
| `description` | The description the repository keeps for the variable; empty when it has none. |  |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `is_session`: As the source writes it. Empty means the source does not mark it as a session variable.
- `init_block_id`: Also empty when the link did not resolve; no error row is written for that.
- `redacted`: Read this before the three expr_ columns: when 'true' they are empty by decision, not because the variable has no value. A value is withheld when the variable's name suggests a credential, and when it is the same as such a variable's value; unparsed.csv has a redacted_value row for each, saying which. A credential under an innocent name, with a value found nowhere else, is not recognised: 'false' is not a promise that the value is harmless.
- `expr_text`: Kept exactly as the source wrote it; nothing is trimmed. Leading and trailing spaces are real. May start with '-' or '=' and may span several lines. %1, %2 ... stand for the entries of the matching _refs column, in order.
- `expr_text_desc`: Kept exactly as the source wrote it; nothing is trimmed. Written by OBIEE from the template; use it to read the formula, and the _refs column to follow it.
- `expr_refs`: One Row identifier per line, in placeholder order: line 1 is %1. Split on the line feed only; identifiers contain spaces. An empty line is a reference that did not resolve (errors.csv has an unresolved_reference row); a cell that is wholly empty is either no references or a single one that did not resolve. The entries point at different tables, so look an identifier up by its layer part and its shape.
- `description`: Kept exactly as the source wrote it; nothing is trimmed. May span several lines. Not withheld when the value is: it says what the variable is for. Not in the first attempt's Knowledge Base (deliberate difference 43, Story 10.3).

### init_blocks

The initialization blocks: the queries that fill variables when the server starts or a user signs in.

- **One row is:** One initialization block.
- **Key:** `row_id`
- **Pointed at by:** `init_block_queries.init_block_id`, `init_blocks.predecessor_ids`, `variables.init_block_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;estate&gt;::var::init.&lt;block name&gt;. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `name` | The block's name. |  |
| `refresh_period` | How often the block runs again, in seconds, as written; empty when the source records none. |  |
| `is_session` | 'true' when the block fills session variables (it runs when a user signs in); as written, empty when not recorded. |  |
| `is_enabled` | The source's enabled flag, as written: 'false' for a block that is switched off. |  |
| `init_string` | The block's query, usually SQL; empty when the source has none. |  |
| `predecessor_ids` | The blocks that must run before this one, as Row identifiers of init_blocks. | **list** of [`init_blocks`](#init_blocks) |
| `description` | The description the repository keeps for the block; empty when it has none. |  |
| `is_row_wise` | 'true' when the block is row-wise: it sets variables from the rows its query returns, the first column naming the variable and the second giving its value; as written, empty when the source does not say so. |  |

Notes on the columns:

- `row_id`: 'init' is a fixed word. A variable named 'init.&lt;something&gt;' could have the same identifier text; it is a row of another table.
- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `is_enabled`: Empty means the source says nothing, which is the usual case for a block that is in use; it does not mean 'false'.
- `init_string`: Kept exactly as the source wrote it; nothing is trimmed. May span several lines. Never withheld: only variable values are (variables.redacted). This is the block's default query; the query it keeps for each type of database is in init_block_queries, and often differs from this one. Which variables the block fills is on the variable: variables.init_block_id.
- `predecessor_ids`: One Row identifier per line, in source order; split on the line feed only. An empty line is an entry that was not found (no error row is written for it). A block usually needs a variable a predecessor fills. Not in the first attempt's Knowledge Base (deliberate difference 38, Story 10.3).
- `description`: Kept exactly as the source wrote it; nothing is trimmed. May span several lines. Not in the first attempt's Knowledge Base (deliberate difference 38, Story 10.3).
- `is_row_wise`: The variables a row-wise block sets (often GROUP, which assigns a user's roles, or lists of allowed values for row-level security) have no row in variables and no init_block_id pointing here: they are found only by reading the block's query (init_string, init_block_queries). Not in the first attempt's Knowledge Base (deliberate difference 38, Story 10.3).

### init_block_queries

The queries an initialization block keeps, one for each type of database it can run on. The block runs the one for the database type of its connection pool. Not in the first attempt's Knowledge Base (deliberate difference 38, Story 10.3).

- **One row is:** One query of one initialization block, for one type of database.
- **Key:** `row_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;init block row_id&gt;#&lt;database type&gt;. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `init_block_id` | The initialization block the query belongs to. | [`init_blocks`](#init_blocks) |
| `database_type` | The type of database the query is written for, exactly as the repository names it, for example 'Oracle9i', 'SQLServer70' or 'DefaultMulDB'. |  |
| `query_text` | The query, usually SQL; empty when the source has none. |  |

Notes on the columns:

- `row_id`: When the database type is blank or contains '::', the ending is #query&lt;n&gt; instead, n being the query's place in the block from 0.
- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `database_type`: The repository's own word, not a database or connection name. 'DefaultMulDB' is the default used when no other type fits.
- `query_text`: Kept exactly as the source wrote it; nothing is trimmed. May span several lines. Never withheld. Compare with init_blocks.init_string: the two often differ.

### variable_uses

Where a text names a variable inside VALUEOF(...). A formula can use a variable without referring to it: the name is only in the text and no _refs list holds the variable. This table makes those uses rows that can be joined.

- **One row is:** One name in one text, for one variable of that name.
- **Key:** `row_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;owner_id&gt;#&lt;column&gt;#use&lt;n&gt;, where n counts the rows of that text from 0. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `owner_table` | The table of the row whose text names the variable. | [`schema_tables`](#schema_tables) |
| `owner_id` | The Row identifier of the row whose text names the variable. |  |
| `column` | The column of that row that holds the text. |  |
| `name` | The name as the text writes it, without NQ_SESSION. and without quotes. |  |
| `variable_id` | The variable of that name; empty when the estate defines no variable of that name. | [`variables`](#variables) |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `owner_id`: A row of the table named in owner_table.
- `name`: Kept in the letter case of the text, which can differ from the variable's own.
- `variable_id`: Matched on the exact name; when no variable has exactly that name, on the name without regard to letter case. When several variables match, there is one row for each.

## Security

Group `sec`: who may see what.

```mermaid
flowchart LR
    roles[roles]
    security_rls[security_rls]
    roles -->|"child_role_ids (list)"| roles
```

A box is a table of this group. A rounded box with a dashed edge is a table of another group. The label on an arrow is the column that holds the link.

| Table | What it holds |
| --- | --- |
| [`security_rls`](#security_rls) | The repository's security: which role holds which query privilege, which permission a privilege package has on which object, and the row filters on table sources. Three kinds of row share the table. |
| [`roles`](#roles) | The application roles of the repository, with the roles nested inside each. What a role may do is in security_rls, which names the role by its name. Not in the first attempt's Knowledge Base (deliberate difference 42, Story 10.3). |

### security_rls

The repository's security: which role holds which query privilege, which permission a privilege package has on which object, and the row filters on table sources. Three kinds of row share the table.

- **One row is:** One query privilege of one role, one object one permission applies to, or one row filter.
- **Key:** `row_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;estate&gt;::sec::pkg.&lt;package name&gt;.q&lt;n&gt; for a query privilege, &lt;estate&gt;::sec::obj.&lt;privilege name&gt;.o&lt;n&gt; for an object privilege (n counts from 0; a missing name is written '?'), and &lt;table source row_id&gt;#filter for a row filter. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `kind` | 'query_privilege', 'object_privilege' or 'row_filter'. |  |
| `role` | For a query_privilege row, the name of the role that holds the privilege; always empty for the other two kinds. |  |
| `subject_id` | What the row is about. query_privilege: the name of the query privilege. object_privilege: the Row identifier of the object the permission applies to. row_filter: the Row identifier of the logical table that is filtered. |  |
| `detail` | query_privilege: the privilege package's name. object_privilege: '&lt;permission&gt; via &lt;package identifier&gt;', for example 'read via &lt;estate&gt;::sec::pkg.&lt;package name&gt;'. row_filter: the table source's name. |  |
| `expr_text` | The template text of the row filter (always empty for the other two kinds), with %1, %2 ... where it names other objects; empty when there is none. |  |
| `expr_text_desc` | The same text of the row filter (always empty for the other two kinds) with the names filled in, as OBIEE shows it; empty when there is none. |  |
| `expr_refs` | The objects that %1, %2 ... stand for in the row filter (always empty for the other two kinds), as Row identifiers. | **list**, rows of different tables |
| `role_display_name` | For a query_privilege row, the display name the role's own object records, for example 'BI Author Role'; always empty for the other two kinds. |  |
| `role_guid` | For a query_privilege row, the guid the role's own object records, for example 'BIAuthor'; always empty for the other two kinds. |  |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `kind`: Read kind first: it decides what role, subject_id and detail hold.
- `role`: A name, not a Row identifier. For an object_privilege row, find the role through the package: the package identifier ends detail, and query_privilege rows of that package (their row_id starts with it) carry the role. A package with no query privilege has no such row. For a row_filter row the role is not known: the source keeps it only inside the filter text.
- `subject_id`: Polymorphic: read kind first. query_privilege: a plain name, not an identifier, and it joins to no table. object_privilege: an identifier of any table, usually presentation_subject_areas, presentation_tables or presentation_columns; find the table by the identifier's layer part and shape; empty when the privilege lists no object or the object was not found. row_filter: logical_tables.row_id.
- `detail`: The permission is the source's own word (observed: read, write, none). The package identifier is empty when the package was not found. For a row_filter row the table source is the row_id without its '#filter' ending.
- `expr_text`: Kept exactly as the source wrote it; nothing is trimmed. Leading and trailing spaces are real. May start with '-' or '=' and may span several lines. %1, %2 ... stand for the entries of the matching _refs column, in order.
- `expr_text_desc`: Kept exactly as the source wrote it; nothing is trimmed. Written by OBIEE from the template; use it to read the formula, and the _refs column to follow it.
- `expr_refs`: One Row identifier per line, in placeholder order: line 1 is %1. Split on the line feed only; identifiers contain spaces. An empty line is a reference that did not resolve (errors.csv has an unresolved_reference row); a cell that is wholly empty is either no references or a single one that did not resolve. The entries point at different tables, so look an identifier up by its layer part and its shape.
- `role_display_name`: Use it to name the role to a person: role can be an opaque text (the sample has a role whose name is two 64-character hexadecimal strings with a space between them; that is one name of one role). Empty when the source records none. Not in the first attempt's Knowledge Base (deliberate difference 27).
- `role_guid`: The identifier the security provider knows the application role by. Empty when the source records none. Not in the first attempt's Knowledge Base (deliberate difference 27).

### roles

The application roles of the repository, with the roles nested inside each. What a role may do is in security_rls, which names the role by its name. Not in the first attempt's Knowledge Base (deliberate difference 42, Story 10.3).

- **One row is:** One role (a Group object of the repository) that has a name.
- **Key:** `row_id`
- **Pointed at by:** `roles.child_role_ids`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;estate&gt;::sec::&lt;role name&gt;. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `name` | The role's name, as security_rls.role writes it. |  |
| `display_name` | The display name the repository keeps for the role, for example 'BI Author Role'; empty when it has none. |  |
| `description` | The description the repository keeps for the role; empty when it has none. |  |
| `child_role_ids` | The roles the source lists as nested in this one, as Row identifiers of roles. | **list** of [`roles`](#roles) |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `name`: Can be an opaque text: the sample has a role whose name is two 64-character hexadecimal strings with a space between them. Use display_name to name a role to a person.
- `description`: Kept exactly as the source wrote it; nothing is trimmed.
- `child_role_ids`: One Row identifier per line, in source order; split on the line feed only. An empty line is an entry that was not found (no error row is written for it). A user who holds this role also holds the roles listed here, and what they may do.

## The Web Catalog

Group `cat`: each dashboard, its pages, and the reports placed on them.

```mermaid
flowchart LR
    analyses[analyses]
    analysis_columns[analysis_columns]
    analysis_criteria[analysis_criteria]
    analysis_filters[analysis_filters]
    analysis_prompts[analysis_prompts]
    analysis_views[analysis_views]
    dashboard_contents[dashboard_contents]
    dashboard_pages[dashboard_pages]
    dashboards[dashboards]
    report_column_uses[report_column_uses]
    report_lineage[report_lineage]
    saved_filters[saved_filters]
    logical_columns([logical_columns])
    physical_columns([physical_columns])
    presentation_columns([presentation_columns])
    presentation_subject_areas([presentation_subject_areas])
    schema_tables([schema_tables])
    analysis_columns -->|"analysis_id"| analyses
    analysis_columns -->|"criteria_id"| analysis_criteria
    analysis_criteria -->|"analysis_id"| analyses
    analysis_filters -->|"parent_id"| analysis_filters
    analysis_prompts -->|"analysis_id"| analyses
    analysis_views -->|"analysis_id"| analyses
    dashboard_pages -->|"dashboard_id"| dashboards
    report_column_uses -->|"analysis_id"| analyses
    report_column_uses -->|"criteria_id"| analysis_criteria
    report_column_uses -->|"presentation_column_id"| presentation_columns
    report_column_uses -->|"subject_area_id"| presentation_subject_areas
    report_column_uses -->|"saved_filter_id"| saved_filters
    report_column_uses -->|"owner_table"| schema_tables
    report_lineage -->|"analysis_id"| analyses
    report_lineage -->|"analysis_column_id"| analysis_columns
    report_lineage -->|"criteria_id"| analysis_criteria
    report_lineage -->|"logical_column_id"| logical_columns
    report_lineage -->|"physical_column_id"| physical_columns
    report_lineage -->|"presentation_column_id"| presentation_columns
    report_lineage -->|"subject_area_id"| presentation_subject_areas
    classDef outside stroke-dasharray: 4 3
    class logical_columns,physical_columns,presentation_columns,presentation_subject_areas,schema_tables outside
```

A box is a table of this group. A rounded box with a dashed edge is a table of another group. The label on an arrow is the column that holds the link.

| Table | What it holds |
| --- | --- |
| [`dashboards`](#dashboards) | The dashboards in the Web Catalog. A dashboard is a layout object that lists its pages. |
| [`dashboard_pages`](#dashboard_pages) | The dashboard pages in the Web Catalog, each with the dashboard that lists it. |
| [`dashboard_contents`](#dashboard_contents) | What dashboards and pages hold: a dashboard's references to its pages, and a page's references to reports, dashboard prompts, scorecard views and folders, each with how the reference resolved. |
| [`analyses`](#analyses) | The reports in the Web Catalog. OBIEE calls a report an analysis, and the tables keep that word. |
| [`analysis_criteria`](#analysis_criteria) | The criteria blocks of reports. A criteria block is one query definition: a subject area, columns and filters. A report that combines queries has several. |
| [`analysis_columns`](#analysis_columns) | The columns of reports, each with its formula exactly as written. This is where a calculation that exists only in a report is defined. |
| [`analysis_views`](#analysis_views) | The views inside reports: what each report is shown as (a table, a pivot table, a chart, a title, a layout that arranges other views). |
| [`analysis_filters`](#analysis_filters) | Filters: every expression of the filters inside reports, every expression of the saved filters, and the dashboard prompts placed on dashboard pages. Read scope first. |
| [`analysis_prompts`](#analysis_prompts) | The prompts defined inside reports. Dashboard prompts are separate catalog objects, which are not read, so this table holds only the few prompts that sit inside a report. |
| [`saved_filters`](#saved_filters) | The saved filters in the Web Catalog: filters kept as objects of their own, which reports refer to by path. The conditions of each are in analysis_filters. |
| [`report_lineage`](#report_lineage) | Each report column followed towards the repository: the presentation column its formula names and, through repository lineage, the logical and physical column; or the reason there is no link. With report_column_uses, which reads the columns inside calculations, filters and prompts, it is one of the two tables that join the Web Catalog to the repository. |
| [`report_column_uses`](#report_column_uses) | Every reference to a presentation column inside a text of the catalog: in a report column's formula (a calculation as well as a plain "Table"."Column"), in a filter expression of a report or of a saved filter, and in a report's prompt; with the presentation column it names, or the reason there is none. report_lineage links a report column only when its formula is nothing but one reference; the columns inside a calculation, a filter or a prompt are found only by reading the text, and this table is that reading, done once by the extractor. |

### dashboards

The dashboards in the Web Catalog. A dashboard is a layout object that lists its pages.

- **One row is:** One dashboard layout object.
- **Key:** `row_id`
- **Pointed at by:** `dashboard_pages.dashboard_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;estate&gt;::cat::&lt;catalog_path&gt;. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `name` | The dashboard's name: the name of the folder that holds the layout object. |  |
| `catalog_path` | The path of the layout object below the catalog root. |  |
| `xml_version` | The version the object declares in the source. |  |
| `page_count` | How many page references the dashboard holds; a whole number. |  |

Notes on the columns:

- `row_id`: The whole path is one part of the identifier; do not split it on dots or slashes.
- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `name`: The layout object itself is usually called 'dashboard layout', so the folder carries the name. For an object at the top of the catalog it is the object's own name. Names are not unique; use row_id.
- `catalog_path`: Folder and object names joined with '/', decoded from the names on disk ('+' is a space, '%XX' a byte). Letter case is as on disk, which is often lower case where the catalog shows mixed case. Names can contain dots, commas and '#'.
- `xml_version`: Text, never interpreted. Empty means the object declares no version, which is common.
- `page_count`: Counts references, including those that did not resolve, so it can be larger than the number of dashboard_pages rows that name this dashboard. The references are the dashboard_contents rows whose container_id is this row.

### dashboard_pages

The dashboard pages in the Web Catalog, each with the dashboard that lists it.

- **One row is:** One dashboard page object.
- **Key:** `row_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;estate&gt;::cat::&lt;catalog_path&gt;. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `dashboard_id` | The dashboard that lists this page; empty when no dashboard refers to it. | [`dashboards`](#dashboards) |
| `position` | The page's place among its dashboard's pages, counting from 0; a whole number. |  |
| `name` | The page's name: the last part of its path. |  |
| `catalog_path` | The path of the page object below the catalog root. |  |
| `xml_version` | The version the object declares in the source. |  |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `dashboard_id`: Taken from a page reference that resolved, never from the folder the page is in. When several dashboards refer to one page, the first in file order is given; dashboard_contents has them all.
- `position`: 0 with an empty dashboard_id means 'no dashboard', not 'first page'. Hidden pages and page groups are not recorded.
- `catalog_path`: Folder and object names joined with '/', decoded from the names on disk ('+' is a space, '%XX' a byte). Letter case is as on disk, which is often lower case where the catalog shows mixed case. Names can contain dots, commas and '#'.
- `xml_version`: Text, never interpreted. Empty means the object declares no version, which is common.

### dashboard_contents

What dashboards and pages hold: a dashboard's references to its pages, and a page's references to reports, dashboard prompts, scorecard views and folders, each with how the reference resolved.

- **One row is:** One reference written in a dashboard or a dashboard page.
- **Key:** `row_id`
- **Watch out (W10):** A reference that did not resolve has an empty target_id; resolution says why. A report placed on a page through a reference that did not resolve is on that page all the same. Count the references by resolution before listing what a dashboard holds.

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;container row_id&gt;#page&lt;n&gt; for a dashboard's page reference, &lt;container row_id&gt;#item&lt;n&gt; for a reference on a page. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `container_id` | The dashboard or the page that holds the reference. |  |
| `position` | The reference's number within its container, counting from 0; a whole number. |  |
| `element` | The full name of the referring element, as {namespace}local-name: dashboardPageRef (a page), reportRef (a report), globalFilterView (a dashboard prompt), scorecardViewRef or folderView. |  |
| `reference` | The path the source wrote. |  |
| `resolution` | How the reference resolved: 'exact', 'case_normalised' (matched only after ignoring letter case), 'ambiguous' (several paths match once case is ignored) or 'unresolved'. |  |
| `target_id` | The Row identifier of the catalog object or folder the reference points at; empty when it did not resolve. |  |
| `target_kind` | 'object' or 'folder': what the path names; empty when the reference did not resolve. |  |
| `detail` | Why the reference did not resolve, or that it resolved to a folder where an object was expected (or the reverse); empty otherwise. |  |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `container_id`: Polymorphic: a row of dashboards when element ends in 'dashboardPageRef', otherwise a row of dashboard_pages. Read element first.
- `position`: On a dashboard this is page order. On a page it is NOT layout order: all report references come first, then dashboard prompts, then scorecard views, then folder views, each group in source order.
- `reference`: Kept exactly as the source wrote it; nothing is trimmed. A path starting with '/shared/' is absolute; one with no leading '/' is relative to the container's folder; any other root (for example '/company_shared/') is outside this catalog export.
- `resolution`: Read this before target_id. 'ambiguous' and 'unresolved' rows have an empty target_id and a row in errors.csv.
- `target_id`: Polymorphic: &lt;estate&gt;::cat::&lt;path&gt; of whatever is at that path. It is a row of dashboard_pages for a page reference; for the others it is a report, a saved prompt, a scorecard object or a folder, which may have no table in this Knowledge Base (folders and object types that are not read never have one). A value with no matching row is not an error.

### analyses

The reports in the Web Catalog. OBIEE calls a report an analysis, and the tables keep that word.

- **One row is:** One report object.
- **Key:** `row_id`
- **Pointed at by:** `analysis_columns.analysis_id`, `analysis_criteria.analysis_id`, `analysis_prompts.analysis_id`, `analysis_views.analysis_id`, `report_column_uses.analysis_id`, `report_lineage.analysis_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;estate&gt;::cat::&lt;catalog_path&gt;. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `name` | The report's name: the last part of its path. |  |
| `catalog_path` | The path of the report below the catalog root. |  |
| `xml_version` | The version the object declares in the source. |  |
| `criteria_count` | How many criteria blocks (query definitions) the report holds, nested ones included; a whole number. |  |
| `column_count` | How many analysis_columns rows the report has; a whole number. |  |

Notes on the columns:

- `row_id`: The whole path is one part of the identifier; do not split it on dots or slashes.
- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `name`: A Visual Analyzer project is stored as a report whose file is called '_projectdefn'; its own formulas are not read (see unparsed.csv). Names are not unique; use row_id.
- `catalog_path`: Folder and object names joined with '/', decoded from the names on disk ('+' is a space, '%XX' a byte). Letter case is as on disk, which is often lower case where the catalog shows mixed case. Names can contain dots, commas and '#'.
- `xml_version`: Text, never interpreted. Empty means the object declares no version, which is common.
- `criteria_count`: More than 1 means the report combines queries; the blocks are the analysis_criteria rows whose analysis_id is this row.

### analysis_criteria

The criteria blocks of reports. A criteria block is one query definition: a subject area, columns and filters. A report that combines queries has several.

- **One row is:** One criteria block of one report.
- **Key:** `row_id`
- **Pointed at by:** `analysis_columns.criteria_id`, `report_column_uses.criteria_id`, `report_lineage.criteria_id`
- **Watch out (W11):** subject_area is kept as the catalog wrote it, and the double quotes around the name are part of the value. Do not compare it with presentation_subject_areas.name as it is. report_lineage.subject_area_id holds the subject area as a Row identifier where it was found.

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;analysis row_id&gt;#criteria&lt;n&gt;, n being the block's position. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `analysis_id` | The report the block belongs to. | [`analyses`](#analyses) |
| `position` | The block's number within its report, in source order; counting from 0; a whole number. |  |
| `subject_area` | The subject area the block queries, as the catalog wrote it; empty when the block names none. |  |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `position`: Blocks nest: the operands of a set operation (a union, say) are blocks inside the outer block and are numbered after it. The nesting itself is not recorded.
- `subject_area`: Kept exactly as the source wrote it; nothing is trimmed. The double quotes around the name are part of the value: "A - Sample Sales". Remove them before comparing with presentation_subject_areas.name. A value of the form XSA(...) is an uploaded dataset, not a subject area. The outer block of a set operation has none.

### analysis_columns

The columns of reports, each with its formula exactly as written. This is where a calculation that exists only in a report is defined.

- **One row is:** One column of one criteria block of a report.
- **Key:** `row_id`
- **Pointed at by:** `report_lineage.analysis_column_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;analysis row_id&gt;#c&lt;i&gt;.&lt;j&gt;, i being the criteria block's position and j the column's. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `analysis_id` | The report the column belongs to. | [`analyses`](#analyses) |
| `criteria_id` | The criteria block the column belongs to: the nearest block around it. | [`analysis_criteria`](#analysis_criteria) |
| `position` | The column's number within its criteria block, in source order; counting from 0; a whole number. |  |
| `column_id` | The identifier the report gives the column; the report's views and filters refer to the column by it. |  |
| `heading` | The column heading the author typed in place of the default; empty when the default is used. |  |
| `table_heading` | The table heading the author typed in place of the default; empty when the default is used. |  |
| `formula_construct` | The full name of the source element that carried the formula, as {namespace}local-name; empty when the column has no formula. |  |
| `formula_type` | The type the source gives the formula's expression, in the source's own words; empty when there is none. |  |
| `formula` | The column's formula; empty when it has none. |  |
| `is_computation` | 'true' when the source types the column as something other than a regular column. |  |
| `uses_eval` | 'true' when a formula of the column calls a database function directly (EVALUATE). |  |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `column_id`: Unique within a report at most. Not a Row identifier.
- `heading`: Kept exactly as the source wrote it; nothing is trimmed.
- `table_heading`: Kept exactly as the source wrote it; nothing is trimmed.
- `formula_construct`: Only columnFormula is read. The result columns of the outer block of a set operation have no formula.
- `formula_type`: Usually 'sawx:sqlExpression'. 'sawx:binned' is a column that puts values into bins: its formula cell then holds the text of the base formula followed by the text of the bin rules.
- `formula`: Kept exactly as the source wrote it; nothing is trimmed. This is the whole text of the expression element: all the character data inside it in source order, including the text of elements nested in it and the text between and after them. Tags and attributes of nested elements are not part of it, so the text of nested parts follows on with nothing in between. (Filter rows follow a narrower rule, because their nested expressions are rows: see analysis_filters.expr_text.) The catalog holds an expression once; there is no template form and no list of references. When a column has more than one formula element, this is the first; the others are counted in unparsed.csv.
- `is_computation`: 'true' or 'false'. Taken from the column element's type, never from the formula. 'false' does NOT mean the formula is a bare column reference: a regular column can hold count(distinct ...). Read the formula to know.
- `uses_eval`: 'true' or 'false'. The logic of such a call is in the database, not in OBIEE.

### analysis_views

The views inside reports: what each report is shown as (a table, a pivot table, a chart, a title, a layout that arranges other views).

- **One row is:** One view inside one report.
- **Key:** `row_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;analysis row_id&gt;#view&lt;n&gt;, n being the view's position. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `analysis_id` | The report the view belongs to. | [`analyses`](#analyses) |
| `position` | The view's number within its report, in source order; counting from 0; a whole number. |  |
| `view_type` | The view's type in the source's own words, for example 'saw:pivotTableView'; '(no xsi:type)' when the view declares none. |  |
| `name` | The view's name within the report, for example 'compoundView!1'. |  |
| `references_views` | How many cells of this view name another view; a whole number. |  |
| `bound_column_count` | How many elements inside the view are bound to a report column; a whole number. |  |
| `display_type` | For a chart, its kind in the source's own words, for example 'bar', 'line', 'pie'; empty for other views. |  |
| `display_subtype` | For a chart, the variant of its kind, for example 'stacked', 'horizontal', 'default'; empty for other views. |  |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `view_type`: Never translated and never checked against a list: a type this program has not met is written as it is. It is not a Power BI visual.
- `name`: A layout view refers to the views it arranges by this name.
- `references_views`: Greater than 0 marks a layout view that arranges others.
- `bound_column_count`: Counts elements, not distinct columns, at any depth; a view that holds another view counts that view's bindings too. Greater than 0 marks a view that shows data.

### analysis_filters

Filters: every expression of the filters inside reports, every expression of the saved filters, and the dashboard prompts placed on dashboard pages. Read scope first.

- **One row is:** One expression of a filter (scope 'analysis' or 'saved_filter'), or one dashboard prompt placed on a page (scope 'dashboard').
- **Key:** `row_id`
- **Pointed at by:** `analysis_filters.parent_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;analysis row_id&gt;#f&lt;i&gt;.&lt;k&gt; for a report (i the criteria block's position, k the expression's number within the block), &lt;saved filter row_id&gt;#f&lt;k&gt; for a saved filter, &lt;page row_id&gt;#gfilter&lt;k&gt; for a dashboard prompt on a page. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `scope` | Which kind of row: 'analysis' (an expression of a filter inside a report), 'saved_filter' (an expression of a saved filter object) or 'dashboard' (a dashboard prompt placed on a page, which restricts every report on that page). |  |
| `owner_id` | The report, the saved filter or the dashboard page the row belongs to. |  |
| `position` | The row's number among the rows of its owner (for a report: of its criteria block), in source order; counting from 0; a whole number. |  |
| `op` | The expression's operator, as the source wrote it: 'and', 'or', 'equal', 'in', 'between', 'prompted' and others; empty when it has none. |  |
| `expr_type` | The type the source gives the expression, in the source's own words: 'sawx:logical' (an and/or group), 'sawx:comparison', 'sawx:sqlExpression' (a column or formula), 'xsd:string' (a literal), 'sawx:savedFilter' (a reference to a saved filter) and others. |  |
| `expr_text` | The text of the expression. |  |
| `reference` | The catalog path the row names, as the source wrote it: the saved filter an expression refers to, or the dashboard prompt placed on the page; empty when the expression names none. |  |
| `target_id` | The Row identifier of the catalog object the reference points at; empty when there is no reference, when it was not resolved, or when it did not resolve. |  |
| `resolution` | How the reference resolved: 'exact', 'case_normalised', 'ambiguous' or 'unresolved'; empty when no resolution was attempted. |  |
| `uses_eval` | 'true' when the expression, or one nested in it, calls a database function directly (EVALUATE). |  |
| `parent_id` | The row of the expression that directly encloses this one; empty for the outermost expression of a filter and for 'dashboard' rows. | [`analysis_filters`](#analysis_filters) |
| `depth` | How many expressions of the same filter enclose this one: 0 for the outermost; a whole number. |  |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `scope`: Decides what owner_id points at. A 'dashboard' row has a reference and no expression: op, expr_type and expr_text are empty.
- `owner_id`: Polymorphic: analyses.row_id when scope is 'analysis', saved_filters.row_id when 'saved_filter', dashboard_pages.row_id when 'dashboard'. A report's criteria block is only in the &lt;i&gt; of row_id.
- `position`: A filter is a tree of expressions written parent first, then its children in order (pre-order). Use parent_id and depth to rebuild the tree; position alone does not show the grouping.
- `op`: Never checked against a list. 'prompted' means the value comes from a dashboard prompt at run time and is not in the report.
- `expr_type`: Never checked against a list.
- `expr_text`: Kept exactly as the source wrote it; nothing is trimmed. This is the expression's own text: all the character data directly inside the expression element, before, between and after the elements nested in it, together with the whole text of nested elements that are not expressions. The text of a nested expression is NOT included: every nested expression is a row of its own in analysis_filters (follow parent_id). So a leaf row holds its column, formula or literal; the row of an and/or group or a comparison usually holds only the white space the source has between its parts, or nothing. Empty for a 'dashboard' row.
- `reference`: Kept exactly as the source wrote it; nothing is trimmed.
- `target_id`: Read resolution first. &lt;estate&gt;::cat::&lt;path&gt; of whatever is at that path: a row of saved_filters for a saved-filter reference that resolved to a saved filter; for a dashboard prompt, an object of a type that is not read, with no table. A value with no matching row is not an error.
- `resolution`: Attempted for an expression of type 'sawx:savedFilter' that has a path, and for every 'dashboard' row. 'ambiguous' and 'unresolved' rows have a row in errors.csv. A 'dashboard' row repeats the outcome of the dashboard_contents row for the same placement; the reference is resolved once.
- `uses_eval`: 'true' or 'false'. Every row that encloses such a call is flagged, not only the call itself.
- `parent_id`: The nearest enclosing expression of the same filter; source elements between the two that are not expressions are passed over.

### analysis_prompts

The prompts defined inside reports. Dashboard prompts are separate catalog objects, which are not read, so this table holds only the few prompts that sit inside a report.

- **One row is:** One prompt inside one report.
- **Key:** `row_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;analysis row_id&gt;#p&lt;n&gt;, n being the prompt's position. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `analysis_id` | The report the prompt is in. | [`analyses`](#analyses) |
| `position` | The prompt's number among the prompt elements of its report, in source order; counting from 0; a whole number. |  |
| `prompt_type` | The prompt's type in the source's own words, for example 'saw:columnFilterPrompt'. |  |
| `column_type` | The type the source gives the expression the prompt asks about; empty when it has none. |  |
| `column_formula` | The column or formula the prompt asks about; empty when it has none. |  |
| `set_variable` | The variables the prompt sets, joined with ' \| '; empty when it sets none. |  |
| `operator` | The operator the prompt applies, for example 'in'; empty when it states none. |  |
| `ui_control` | The kind of control the prompt shows, in the source's own words, for example 'saw:browse'; empty when it states none. |  |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `position`: An untyped prompt element is a plain text parameter: it has no row and still uses up a number, so the numbers can have gaps.
- `column_formula`: Kept exactly as the source wrote it; nothing is trimmed. This is the whole text of the expression element: all the character data inside it in source order, including the text of elements nested in it and the text between and after them. Tags and attributes of nested elements are not part of it, so the text of nested parts follows on with nothing in between. (Filter rows follow a narrower rule, because their nested expressions are rows: see analysis_filters.expr_text.) The catalog holds an expression once; there is no template form and no list of references.
- `set_variable`: A formula elsewhere in the report may read such a variable.
- `ui_control`: Labels, default values and choice lists are not read.

### saved_filters

The saved filters in the Web Catalog: filters kept as objects of their own, which reports refer to by path. The conditions of each are in analysis_filters.

- **One row is:** One saved filter object.
- **Key:** `row_id`
- **Pointed at by:** `report_column_uses.saved_filter_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;estate&gt;::cat::&lt;catalog_path&gt;. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `name` | The saved filter's name: the last part of its path. |  |
| `catalog_path` | The path of the saved filter below the catalog root. |  |
| `xml_version` | The version the object declares in the source. |  |
| `op` | The operator of the filter's outermost expression; empty when it has none. |  |
| `expr_type` | The type the source gives the outermost expression, in the source's own words; empty when the filter holds no expression. |  |
| `expr_text` | The outermost expression's own text; empty when the filter holds no expression. |  |
| `uses_eval` | 'true' when any expression of the filter calls a database function directly (EVALUATE). |  |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `catalog_path`: Folder and object names joined with '/', decoded from the names on disk ('+' is a space, '%XX' a byte). Letter case is as on disk, which is often lower case where the catalog shows mixed case. Names can contain dots, commas and '#'.
- `xml_version`: Text, never interpreted. Empty means the object declares no version, which is common.
- `op`: Usually 'and': the group that holds the conditions. The conditions are the analysis_filters rows with scope 'saved_filter' whose owner_id is this row; the outermost expression is the one with position 0.
- `expr_text`: Kept exactly as the source wrote it; nothing is trimmed. This is the expression's own text: all the character data directly inside the expression element, before, between and after the elements nested in it, together with the whole text of nested elements that are not expressions. The text of a nested expression is NOT included: every nested expression is a row of its own in analysis_filters (follow parent_id). So a leaf row holds its column, formula or literal; the row of an and/or group or a comparison usually holds only the white space the source has between its parts, or nothing. It is the same value as expr_text of the analysis_filters row with position 0 of this saved filter.
- `uses_eval`: 'true' or 'false'.

### report_lineage

Each report column followed towards the repository: the presentation column its formula names and, through repository lineage, the logical and physical column; or the reason there is no link. With report_column_uses, which reads the columns inside calculations, filters and prompts, it is one of the two tables that join the Web Catalog to the repository.

- **One row is:** One report column: exactly one row for every row of analysis_columns.
- **Key:** `row_id`
- **Watch out (W09):** A report column whose formula is a calculation has resolution 'not_a_column_reference' and no presentation column: the columns named inside the calculation were not looked for in this table. Such a report column can use a presentation column without any link here saying so. report_column_uses has one row for each column named inside it (W16); say how many report columns are of this kind.

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;analysis_columns row_id&gt;#lineage. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `analysis_id` | The report the column belongs to. | [`analyses`](#analyses) |
| `criteria_id` | The criteria block the column belongs to. | [`analysis_criteria`](#analysis_criteria) |
| `analysis_column_id` | The report column this row is about. | [`analysis_columns`](#analysis_columns) |
| `subject_area` | The subject area the criteria block names, as the catalog wrote it, quotes included; empty when the block names none. |  |
| `subject_area_id` | The subject area of this estate's repository with that name; empty when there is none. | [`presentation_subject_areas`](#presentation_subject_areas) |
| `reference_text` | The report column's formula, as stored in analysis_columns.formula. |  |
| `presentation_column_id` | The presentation column the formula names; empty unless resolution is 'exact', 'case_normalised' or 'alias'. | [`presentation_columns`](#presentation_columns) |
| `resolution` | How the formula was linked: 'exact', 'case_normalised', 'alias', 'ambiguous', 'unresolved', 'not_a_column_reference' or 'outside_semantic_model'. |  |
| `logical_column_id` | The logical column behind the presentation column, from repository lineage; empty unless source_state is 'sourced'. | [`logical_columns`](#logical_columns) |
| `physical_column_id` | The physical column the logical column is mapped to, from repository lineage; empty when there is none. | [`physical_columns`](#physical_columns) |
| `source_state` | Whether the presentation column reaches a database column: 'sourced', 'computed_not_sourced', or empty. |  |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `subject_area`: Kept exactly as the source wrote it; nothing is trimmed. The same value as analysis_criteria.subject_area. A value starting with XSA( names an uploaded dataset, not a subject area.
- `subject_area_id`: Matched by name: the double quotes at both ends are taken off, then the name is looked up exactly and, failing that, ignoring letter case; failing both, the one subject area with that alias (Story 10.3), the same two ways. Filled whether or not the column itself resolves, so a filled value here with resolution 'unresolved' means the subject area exists and the column was not found in it.
- `reference_text`: Kept exactly as the source wrote it; nothing is trimmed. For the lookup only, white space at both ends is ignored.
- `presentation_column_id`: Matched by subject area name, presentation table name and column name within the estate; failing that, by the aliases the repository keeps for each of the three (Story 10.3). Display names are never used. If two presentation columns differ only in letter case and neither matches exactly, the one read last from the repository is taken.
- `resolution`: Read this first. 'exact': the formula is nothing but "Table"."Column" and the names match as written. 'case_normalised': they match only when letter case is ignored. 'alias': no name matches, and exactly one presentation column fits when the aliases of the subject area, table and column count (as written, else ignoring case; of several, the one needing the fewest aliases); an old report still naming a renamed object. 'ambiguous': through aliases more than one fits; none is named. 'alias' and 'ambiguous' are not in the first attempt's Knowledge Base (deliberate difference 41). 'unresolved': the formula is such a reference and the estate has no presentation column with those names (or the criteria block names no subject area, or the estate has no repository; manifest.csv says which halves were present). 'not_a_column_reference': the formula is empty or is a calculation; the columns inside a calculation are NOT looked for here: report_column_uses has them. 'outside_semantic_model': the formula starts with XSA( , an uploaded dataset that was never in the repository. Only the first five say anything about a lookup; the last two are facts about the formula.
- `logical_column_id`: For a column that is 'computed_not_sourced' this is empty; presentation_columns.logical_column_id still gives its logical column, and logical_columns.derived_expr_refs what that is computed from.
- `physical_column_id`: ONE of possibly several. When lineage has more than one row for the presentation column (one per table source that maps it), this row uses the first of them in lineage.csv order, that is the one with the smallest row_id. It is a fixed choice, not the source the BI Server would pick. For every path, read lineage where presentation_column_id is this row's.
- `source_state`: 'sourced': lineage has a row for the presentation column (its physical_column_id can still be empty, when the mapping reads no physical column). 'computed_not_sourced': the presentation column was found and lineage has no row for it, because it is calculated in the business model or has no logical column. Empty: no presentation column was found.

### report_column_uses

Every reference to a presentation column inside a text of the catalog: in a report column's formula (a calculation as well as a plain "Table"."Column"), in a filter expression of a report or of a saved filter, and in a report's prompt; with the presentation column it names, or the reason there is none. report_lineage links a report column only when its formula is nothing but one reference; the columns inside a calculation, a filter or a prompt are found only by reading the text, and this table is that reading, done once by the extractor.

- **One row is:** One reference in one text: the same reference written twice in a text is two rows.
- **Key:** `row_id`
- **Watch out (W16):** A report uses a presentation column in two ways: as a column of its own (report_lineage, one row per report column, linked only when the formula is nothing but "Table"."Column") and inside a calculation, a filter or a prompt (this table, one row per reference in a text; a plain formula has a row here too). Read both. A saved filter's columns are here under its saved_filter_id, and reach a report through analysis_filters.target_id. Count the rows by resolution: an 'unresolved' row with subject_area_from 'none' had no subject area to look in.

| Column | What it holds | Points at |
| --- | --- | --- |
| `row_id` | Row identifier: &lt;owner_id&gt;#&lt;column&gt;#use&lt;n&gt;, where n is position. |  |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `owner_table` | The table of the row whose text holds the reference: analysis_columns, analysis_filters or analysis_prompts. | [`schema_tables`](#schema_tables) |
| `owner_id` | The Row identifier of the row whose text holds the reference. |  |
| `column` | The column of that row that holds the text: formula, expr_text or column_formula. |  |
| `position` | The reference's number among the references of its text, in the order of the text, counting from 0; a whole number. |  |
| `reference_text` | The reference exactly as the text writes it, quotes and any white space around the dots included; for an uploaded dataset, from XSA( on. |  |
| `written_subject_area` | The subject area the reference itself names, without quotes, when it has three parts ("Area"."Table"."Column"); for an uploaded dataset, XSA(...) as written; otherwise empty. |  |
| `written_table` | The presentation table the reference names, without quotes; empty for a reference of four parts or more. |  |
| `written_column` | The column the reference names, without quotes; empty for a reference of four parts or more. |  |
| `analysis_id` | The report the text belongs to; empty for a filter expression of a saved filter. | [`analyses`](#analyses) |
| `criteria_id` | The criteria block whose subject area applies to the text: for a report column its own block, for a filter the block it is written in, for a prompt the report's first block; empty for a saved filter. | [`analysis_criteria`](#analysis_criteria) |
| `saved_filter_id` | The saved filter the text belongs to; empty for a text of a report. | [`saved_filters`](#saved_filters) |
| `subject_area_from` | Where the subject area of the lookup came from: 'reference' (written in the reference: three parts, or XSA(...)), 'criteria_block' (the block in criteria_id) or 'none'. |  |
| `subject_area_id` | The subject area of this estate's repository with that name; empty when there is none. | [`presentation_subject_areas`](#presentation_subject_areas) |
| `presentation_column_id` | The presentation column the reference names; empty unless resolution is 'exact', 'case_normalised' or 'alias'. | [`presentation_columns`](#presentation_columns) |
| `resolution` | How the reference was linked: 'exact', 'case_normalised', 'alias', 'ambiguous', 'unresolved' or 'outside_semantic_model'. |  |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `owner_table`: A filter expression of a saved filter is a row of analysis_filters (with scope 'saved_filter'); saved_filters.expr_text is not read, because it repeats the text of that filter's first analysis_filters row. An analysis_filters row that is a literal value (expr_type xsd:..., sawx:untypedLiteral) or a variable (sawx:variable) is not read.
- `owner_id`: A row of the table named in owner_table.
- `reference_text`: Kept exactly as the source wrote it; nothing is trimmed.
- `written_subject_area`: A doubled quote inside a name is kept as one quote here.
- `saved_filter_id`: A report that uses a saved filter names it in analysis_filters.target_id; the saved filter's columns are the rows here with this saved_filter_id.
- `subject_area_from`: 'none' with resolution 'unresolved': nothing names a subject area. A saved filter's own subject area is not read, so its two-part references are 'none'; a reference of four parts or more is 'none' too.
- `subject_area_id`: Matched as report_lineage.subject_area_id: quotes at both ends taken off, then exactly, else ignoring letter case, else by alias. Filled whether or not the column resolves.
- `presentation_column_id`: Matched as report_lineage matches a plain reference: subject area, presentation table and column name within the estate, by name and, failing that, by alias. Unlike report_lineage, when several presentation columns differ only in letter case and none matches exactly, none is taken: the row says 'ambiguous'.
- `resolution`: Read this first. 'exact': the names match as written. 'case_normalised': they match only when letter case is ignored. 'alias': no name matches and one presentation column fits through the aliases the repository keeps, as in report_lineage. 'ambiguous': more than one presentation column fits and nothing says which. 'unresolved': no presentation column has those names, or no subject area is known, or the reference has four parts or more, or the estate has no repository (manifest.csv says which halves were present). 'outside_semantic_model': the reference is to an uploaded dataset (XSA(...)), or its criteria block's subject area is one.

## About the extraction

Group `run`: what was read, what was not, and the schema itself.

```mermaid
flowchart LR
    catalog_versions[catalog_versions]
    coverage[coverage]
    coverage_summary[coverage_summary]
    errors[errors]
    manifest[manifest]
    schema[schema]
    schema_tables[schema_tables]
    schema_watch_outs[schema_watch_outs]
    unparsed[unparsed]
    report_column_uses([report_column_uses])
    variable_uses([variable_uses])
    report_column_uses -->|"owner_table"| schema_tables
    schema -->|"table<br/>references_table"| schema_tables
    variable_uses -->|"owner_table"| schema_tables
    classDef outside stroke-dasharray: 4 3
    class report_column_uses,variable_uses outside
```

A box is a table of this group. A rounded box with a dashed edge is a table of another group. The label on an arrow is the column that holds the link.

| Table | What it holds |
| --- | --- |
| [`unparsed`](#unparsed) | Known gaps: content that is in the source and is not carried by any Knowledge Base table. Nothing here is a failure. |
| [`errors`](#errors) | Things that went wrong: content that should have been captured and was not. Empty when the run was clean. |
| [`coverage`](#coverage) | How many source objects of each type were read into the Knowledge Base and how many were skipped. |
| [`catalog_versions`](#catalog_versions) | How many Web Catalog objects of each type declare each format version. |
| [`coverage_summary`](#coverage_summary) | What share of the Web Catalog's files was read: files seen, files that are XML, files that are not catalog objects, objects of a type that is read, and objects of a type that is not. |
| [`schema_tables`](#schema_tables) | The list of tables in this Knowledge Base and what each holds. Start here. |
| [`schema`](#schema) | Every column of every table: what it means and which other table it points at. |
| [`schema_watch_outs`](#schema_watch_outs) | The known traps in reading this Knowledge Base. Read the rows for a table, and those for '\*', before the first query on that table. |
| [`manifest`](#manifest) | What produced this Knowledge Base, from what, and the list of its tables. |

### unparsed

Known gaps: content that is in the source and is not carried by any Knowledge Base table. Nothing here is a failure.

- **One row is:** One kind of content that was not read, for one object type, with how often it occurs.
- **Key:** none

| Column | What it holds | Points at |
| --- | --- | --- |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `kind` | What sort of gap: unmodelled_type (a whole object type with no reader), unread_attribute, unread_element, unread_text (parts of an object that was read), undiscovered_file (a file the reader never opened), not_a_catalog_object (files in the catalog that are not XML: images, templates, documents), excluded_by_scope (styling attributes, left out on purpose), undecoded_name (a catalog file name with a malformed escape), redacted_value or out_of_scope (a BI Publisher report or data model of the catalog, counted and not read). |  |
| `object_type` | The type of source object the gap is in: for a repository, the object-type folder of the file (for example PhysicalTable); for a catalog, the full name of the object's root element; 'File' for an undiscovered file, a file that is not a catalog object, or a file name that could not be decoded; 'BI Publisher report' or 'BI Publisher data model' for out_of_scope. |  |
| `detail` | What was not read: 'Tag@attribute' for an attribute, 'Tag' for an element, 'Tag#text' for text, a file name for unmodelled_type, a path for undiscovered_file, the variable's name and the reason for redacted_value. For a catalog: unmodelled_type gives the number of objects and the path of one of them, not_a_catalog_object gives what the files are, out_of_scope gives the folder's catalog path (decoded, as far as it decodes), and tags are full names, {namespace}local-name. |  |
| `occurrences` | How many times it occurs across all objects of that type; for a catalog's unmodelled_type and not_a_catalog_object rows, how many files; for out_of_scope, how many files the folder holds; a whole number. |  |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `kind`: Read kind first: it decides what object_type and detail mean. out_of_scope rows are BI Publisher reports (.xdo) and data models (.xdm): they move to Power BI paginated reports as a separate piece of work, so nothing in them is read. The files inside such a folder make no other row here, though the census, coverage and catalog_versions still count them. A data model folder inside a report folder is a row of its own and its files are not also the report's. Not in the first attempt's Knowledge Base, where these files were unmodelled types and files that are not catalog objects (deliberate difference 44, Story 10.5).
- `detail`: An element is named by its tag alone, not by its path, so the same tag under different parents is one row.

### errors

Things that went wrong: content that should have been captured and was not. Empty when the run was clean.

- **One row is:** One problem found during the run.
- **Key:** none

| Column | What it holds | Points at |
| --- | --- | --- |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `kind` | What went wrong: malformed_xml, unreadable, missing_name, invalid_name, unresolved_reference, ambiguous_reference or duplicate_identifier. 'unreadable' is also a text of the catalog whose quoted name, string literal or comment is never closed: the column references after the break are not in report_column_uses. |  |
| `source_id` | What the problem is about: a Row identifier where one exists, otherwise a file name, a path, or the source's own id for the object. For a catalog problem: the catalog path of the object that holds the reference (the catalog_path of a dashboard, a page, a report or a saved filter). |  |
| `object_type` | The type of object the problem is in; for duplicate_identifier, the table that holds the duplicates; for a text that could not be read to its end, the table of the row that holds it; for a catalog reference that did not resolve, the full name of the referring element. |  |
| `reason` | A sentence saying what happened. |  |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `kind`: Read kind first: it decides what source_id holds.
- `source_id`: Not a reliable join column: only some values are Row identifiers, and for duplicate_identifier the identifier names more than one row.
- `object_type`: Some values are not real object types: 'Directory', 'File', 'Catalog', 'ExpressionRef' and 'RefPresentationColumn' mark where the problem was found.
- `reason`: May contain text from the XML parser or the operating system, which can span several lines.

### coverage

How many source objects of each type were read into the Knowledge Base and how many were skipped.

- **One row is:** The counts for one object type in one store of one estate.
- **Key:** none

| Column | What it holds | Points at |
| --- | --- | --- |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `layer` | The store the objects come from: 'rpd' for the repository, 'cat' for the Web Catalog. |  |
| `object_type` | The source object type. Parts of an object are counted under their own type, for example PhysicalColumn. For a catalog: the full name of the object's root element. |  |
| `parsed` | How many objects of this type were read; a whole number. |  |
| `skipped` | How many were not read: one for each object of a type with no reader, and one for each error; a whole number. |  |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `layer`: This is the store, not the layer part of a Row identifier.
- `object_type`: Each errors.csv row adds one to 'skipped' under its own object_type, so marker types such as 'ExpressionRef' and 'Directory' appear here, and so do catalog reference elements such as reportRef: their 'skipped' counts references that did not resolve, not objects.
- `skipped`: An object can be counted in both columns: read, with one of its references in error.

### catalog_versions

How many Web Catalog objects of each type declare each format version.

- **One row is:** One object type with one declared version, and how many objects have both.
- **Key:** none

| Column | What it holds | Points at |
| --- | --- | --- |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `object_type` | The object's type: the full name of its root element, as {namespace}local-name, or the bare name when it has no namespace. |  |
| `xml_version` | The version the objects declare, or '(none)' when they declare none. |  |
| `objects` | How many objects; a whole number. |  |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `object_type`: Covers every catalog file that is XML, including types that are not read; files that are not XML are not counted here.
- `xml_version`: '(none)' is written here only; the xml_version columns of other tables are empty in that case.

### coverage_summary

What share of the Web Catalog's files was read: files seen, files that are XML, files that are not catalog objects, objects of a type that is read, and objects of a type that is not.

- **One row is:** One count of catalog files for one estate.
- **Key:** none

| Column | What it holds | Points at |
| --- | --- | --- |
| `rpd_id` | The estate this row belongs to: the name of the estate folder that was extracted. |  |
| `measure` | What is counted: files_seen, parsed_as_xml, not_a_catalog_object, modelled_object or unmodelled_object. |  |
| `count` | How many files; a whole number. |  |
| `of_files_seen` | The estate's files_seen count, repeated on every row; a whole number. |  |
| `percent` | count as a percentage of of_files_seen, rounded to a whole number and followed by '%'; 'n/a' when no file was seen. |  |

Notes on the columns:

- `rpd_id`: Named rpd_id for compatibility with the first Knowledge Base; it holds the estate name.
- `measure`: parsed_as_xml + not_a_catalog_object = files_seen, less any file that could not be read (errors.csv). modelled_object + unmodelled_object = parsed_as_xml, less any object left out for its name (errors.csv, invalid_name). A measure that counted nothing has no row; an estate with no catalog has no rows.
- `percent`: Rounded, so the rows need not add up to 100%. Use count for arithmetic.

### schema_tables

The list of tables in this Knowledge Base and what each holds. Start here.

- **One row is:** One table (one CSV file) of the Knowledge Base.
- **Key:** `table`
- **Pointed at by:** `report_column_uses.owner_table`, `schema.references_table`, `schema.table`, `variable_uses.owner_table`

| Column | What it holds | Points at |
| --- | --- | --- |
| `table` | The table's name; its file is &lt;table&gt;.csv. |  |
| `description` | What the table holds. |  |
| `row_meaning` | What one row of the table stands for. |  |
| `key_column` | The column that identifies a row; empty when no single column does. |  |
| `layer` | Where the table's content comes from: phys, bmm or pres (repository layers), var (repository variables), sec (repository security), cat (Web Catalog) or run (about the extraction itself). |  |

Notes on the columns:

- `key_column`: A key can repeat when the source has two objects with the same names; errors.csv reports each case as duplicate_identifier.

### schema

Every column of every table: what it means and which other table it points at.

- **One row is:** One column of one table.
- **Key:** none

| Column | What it holds | Points at |
| --- | --- | --- |
| `table` | The table the column is in. | [`schema_tables`](#schema_tables) |
| `position` | The column's place in the file, counting from 1. |  |
| `column` | The column's name, as in the file's header row. |  |
| `meaning` | What the column holds. |  |
| `is_key` | 'true' when the column identifies a row of its table, otherwise 'false'. |  |
| `references_table` | The table whose rows this column's values point at; empty when it points at none. | [`schema_tables`](#schema_tables) |
| `references_column` | The column in references_table that holds the matching value. |  |
| `holds_list` | 'true' when a cell of the column holds several Row identifiers, one to a line; otherwise 'false'. |  |
| `note` | Anything to know before joining on or parsing the column; empty when there is nothing. |  |

Notes on the columns:

- `references_column`: Join on equality. An empty value in the referring column means the source had no link, or the link did not resolve.
- `holds_list`: Such a column cannot be joined on as it is: split the cell on the line feed first. An empty line is an entry that did not resolve. When references_table is given, every entry is a row of that table; when it is empty, the entries can be rows of different tables.

### schema_watch_outs

The known traps in reading this Knowledge Base. Read the rows for a table, and those for '\*', before the first query on that table.

- **One row is:** One trap: what goes wrong, and what to do instead.
- **Key:** `watch_out_id`

| Column | What it holds | Points at |
| --- | --- | --- |
| `watch_out_id` | The watch-out's identifier, W01 onwards. |  |
| `applies_to_table` | The table the watch-out is about, or '\*' when it applies whatever the table. |  |
| `watch_out` | The trap and what to do about it, in plain sentences. |  |

Notes on the columns:

- `applies_to_table`: A table name as in schema_tables.table, or the single character '\*'. A trap that belongs to one column is in that column's note in schema, not here.

### manifest

What produced this Knowledge Base, from what, and the list of its tables.

- **One row is:** One fact about the run, as a key and a value.
- **Key:** `key`

| Column | What it holds | Points at |
| --- | --- | --- |
| `key` | The fact's name: extractor_version, extracted_at, corpus_root, rpd_ids, halves_present:&lt;estate&gt;, pairing:&lt;estate&gt; or tables. |  |
| `value` | The fact's value. |  |

Notes on the columns:

- `value`: For 'tables': the table names separated by single spaces; read the table list from here, not from the folder. 'extracted_at' is the only time stamp in the Knowledge Base.

## Lists that are not drawn

These list columns can hold rows of several tables in one cell (the things a formula names), so no single arrow stands for them. In the database, `value_table` of the list table says which table each entry is a row of.

`aggregation_rules.expr_refs`, `logical_columns.derived_expr_refs`, `logical_columns.mapping_expr_refs`, `logical_table_sources.fragment_refs`, `logical_table_sources.where_refs`, `logical_table_sources.group_by_refs`, `lts_column_map.logical_expr_refs`, `lts_column_map.physical_expr_refs`, `physical_joins.expr_refs`, `security_rls.expr_refs`, `variables.expr_refs`
