Status: draft, not reviewed

# Densification - US Crime By State — the semantic model as it exists today

**What this is.** A plain-language description of the Densification - US Crime By State subject area in OBIEE: what report authors see, what each number is, how the tables relate, where the data comes from and what the database tables hold. It describes the existing system only.

**How to read it.** Statements of fact end with a marker in square brackets. The marker names the row of the Knowledge Base the statement came from, so any statement can be checked. A marker that starts with "answer" means the statement rests on an answer a person gave, not on OBIEE. Text shown as code is copied from OBIEE exactly. Where the export does not settle something, the text points to a numbered open question near the end; each says how to find the answer and has an empty answer line for you.

| | |
|---|---|
| Subject area | Densification - US Crime By State |
| Estate | sampleapp (the manifest; no row identifier) |
| Knowledge Base extracted | 2026-12-11T00:00:00Z (the manifest; no row identifier) |
| Reports and dashboards | not examined: the estate has no Web Catalog half (the manifest; no row identifier) |

## The model in one page

- The subject area holds 2 tables that report authors see, US_CRIME_BY_STATE (6 fields) and US_CRIME_YEAR_2K_ONWARDS (1 field), each with its business table [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE] [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS].
- The business table US_CRIME_BY_STATE has 6 columns, of which CRIME_COUNT is the one measure, summed by its default rule [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE].
- The database tables:

| Database table | Columns | Key | Read by |
|---|---|---|---|
| US_CRIME_BY_STATE | 6 | PK_US_CRIME_BY_STATE [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.key.PK_US_CRIME_BY_STATE]; the repository does not say whether it is the primary key | the table source of the business table US_CRIME_BY_STATE [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE#table0] |
| US_CRIME_YEAR_2K_ONWARDS | 1 | US_CRIME_YEAR_2K_ONWARDS_Key [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_YEAR_2K_ONWARDS]; whether it is the primary key is not stated | the table source of the business table US_CRIME_YEAR_2K_ONWARDS, which reads a query kept in the repository [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS.src.US_CRIME_YEAR_2K_ONWARDS#table0] |

Three to five things to know before relying on a number:

- The join from US_CRIME_BY_STATE to US_CRIME_YEAR_2K_ONWARDS has the join type RightOuter, and its cardinality is not recorded (open question Q5) [kb:sampleapp::bmm::joins.Relationship_2004:28311395573922].
- What CRIME, TYPE_OF_CRIME and CRIME_COUNT hold is not recorded (open question Q2); which rows the query behind US_CRIME_YEAR_2K_ONWARDS selects is open (open question Q3).
- The names report authors see for the tables and fields may differ from the names here (open question Q6).
- Reports and dashboards were not examined, so whether any uses this subject area is open (open question Q1).

**Not examined.** Reports and dashboards, because the estate has no Web Catalog half (open question Q1). The export left 53 rows of content unread across the whole estate, among them the display names of presentation tables and fields (open question Q6).

**Open questions.** 6 (Q1 to Q6), none answered yet.

## What report authors see

The subject area is "Densification - US Crime By State", built on the business model of the same name [kb:sampleapp::pres::Densification - US Crime By State]. The implicit fact column (the measure OBIEE uses when a query names no measure): none recorded [kb:sampleapp::pres::Densification - US Crime By State]. No other name is recorded for this subject area. No displayed name that is a formula is recorded for this subject area.

The tables report authors see, with the business table behind each:

| Table | Fields (the printout's columns) | Business table behind it | Evidence |
|---|---|---|---|
| US_CRIME_BY_STATE | 6 | "US_CRIME_BY_STATE" | [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE] |
| US_CRIME_YEAR_2K_ONWARDS | 1 | "US_CRIME_YEAR_2K_ONWARDS" | [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS] |

### Counts

Counted from the tables of this subject area. A count has no row identifier, so none is cited (counted):

- tables report authors see: 2
- fields report authors see: 7; of which measures: 1
- business tables described: 2; business-table columns: 7; of which measures (those not shown to report authors are described with their business table): 1
- sources of the business tables: 2
- database tables: 2; their columns (every column of each table, mapped or not): 7; their keys: 2
- business-model joins: 1; database joins: 1
- drill paths: 0; hierarchies offered to report authors: 0
- variables: 0; security rows: 0
- reports built on the subject area: 0; dashboards placing them: 0; saved filters they use: 0
- errors about objects of the subject area: 0
- kinds of source content not read: 53

### Estate-wide items that are not in this subject area

These are counts from the manifest, with no row identifier. No unit describes them, and they are not covered in this description. They exist in the estate, and the counts are:

- object permissions whose target was not recorded: 2
- role privileges of packages that no permission here goes through: 1
- init blocks that set no variable used here: 2
- variables that no expression here names: 2

### What was examined

The estate is "sampleapp". The halves of the estate that were extracted: rpd. The estate has no Web Catalog half, so reports and dashboards were not examined. The Knowledge Base was extracted at 2026-12-11T00:00:00Z, with extractor version 0.1.0 (the manifest; no row identifier).

The counts of reports built on the subject area (0) and of dashboards placing them (0) are counted, and reports and dashboards were not examined, so the 0 is not settled whether any exists (open question Q1).

## US_CRIME_BY_STATE

US_CRIME_BY_STATE is a business table of the business model "Densification - US Crime By State" [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE]. The repository lists 6 columns for it, of which 1 is a measure, and 1 table source. Columns not shown to report authors in this subject area: 0 [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE].

### Keys

| Key | Primary key (as recorded) | Fields | Evidence |
|---|---|---|---|
| PK_US_CRIME_BY_STATE | true | CRIME, TYPE_OF_CRIME, YEAR_NUM, STATE_ID | [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.key.PK_US_CRIME_BY_STATE] |

### Measures

| Measure | How it is summarised | Can be typed into | In sources | Evidence |
|---|---|---|---|---|
| CRIME_COUNT (shown to report authors as CRIME_COUNT, in the presentation table US_CRIME_BY_STATE) | ` SUM("Densification - US Crime By State"."US_CRIME_BY_STATE"."CRIME_COUNT")`; the default rule: yes | no | 1 of 1: US_CRIME_BY_STATE | [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.CRIME_COUNT] [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.CRIME_COUNT#aggr0] [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.CRIME_COUNT] |

### Fields

Each field is shown to report authors under its own name, in the presentation table US_CRIME_BY_STATE: CRIME [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.CRIME], STATE [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.STATE], STATE_ID [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.STATE_ID], TYPE_OF_CRIME [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.TYPE_OF_CRIME], YEAR_NUM [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.YEAR_NUM].

| Field | In sources | Evidence |
|---|---|---|
| CRIME | 1 of 1: US_CRIME_BY_STATE | [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.CRIME] [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.CRIME] |
| STATE | 1 of 1: US_CRIME_BY_STATE | [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.STATE] [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.STATE] |
| STATE_ID | 1 of 1: US_CRIME_BY_STATE | [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.STATE_ID] [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.STATE_ID] |
| TYPE_OF_CRIME | 1 of 1: US_CRIME_BY_STATE | [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.TYPE_OF_CRIME] [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.TYPE_OF_CRIME] |
| YEAR_NUM | 1 of 1: US_CRIME_BY_STATE | [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.YEAR_NUM] [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.YEAR_NUM] |

### Measures and fields report authors do not see

There are none: the printout counts 0 columns not shown to report authors in this subject area [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE].

### Where the data comes from

#### Source US_CRIME_BY_STATE

- Active: true [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE]
- Priority group: not recorded (empty; it does not mean lowest) [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE]
- Level of detail: not recorded; the repository gives this source no level of detail [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE]
- Content filter: No content filter is recorded for this source.

The source is built on 1 physical table (one table, so the source makes no join) [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE].

Database tables it reads:

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| US_CRIME_BY_STATE | xe.SAMPLESALES | none | [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE#table0]; see the section Database table US_CRIME_BY_STATE |

Joins: This source reads one table, so it makes no join [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE].

Mapping:

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| TYPE_OF_CRIME | US_CRIME_BY_STATE.TYPE_OF_CRIME | type VARCHAR, precision 50, nullable true | [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE#map0] |
| YEAR_NUM | US_CRIME_BY_STATE.YEAR_NUM | type DOUBLE, precision 22, nullable true | [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE#map1] |
| CRIME | US_CRIME_BY_STATE.CRIME | type VARCHAR, precision 50, nullable true | [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE#map2] |
| CRIME_COUNT | US_CRIME_BY_STATE.CRIME_COUNT | type DOUBLE, precision 22, nullable true | [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE#map3] |
| STATE | US_CRIME_BY_STATE.STATE | type VARCHAR, precision 20, nullable true | [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE#map4] |
| STATE_ID | US_CRIME_BY_STATE.STATE_ID | type INT, nullable not stated | [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE#map5] |

### Points to note

- What CRIME, TYPE_OF_CRIME and CRIME_COUNT hold is not recorded in this unit; only their names, types and mappings are. See open question Q2.

## US_CRIME_YEAR_2K_ONWARDS

The logical table US_CRIME_YEAR_2K_ONWARDS, in the business model Densification - US Crime By State, has 1 column, no measure and 1 table source [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS], and 1 key [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS.key.US_CRIME_YEAR_2K_ONWARDS_Key].

### Keys

| Key | Primary key (as recorded) | Fields | Evidence |
|---|---|---|---|
| US_CRIME_YEAR_2K_ONWARDS_Key | true | Year | [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS.key.US_CRIME_YEAR_2K_ONWARDS_Key] |

### Measures

This table has no measures [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS].

### Fields

Report authors see the field Year in the presentation table US_CRIME_YEAR_2K_ONWARDS [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS.Year].

| Field | In sources | Evidence |
|---|---|---|
| Year | 1 of 1: US_CRIME_YEAR_2K_ONWARDS | [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS.Year] |

### Measures and fields report authors do not see

This table has no measure or field that report authors do not see [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS].

### Where the data comes from

#### Source "US_CRIME_YEAR_2K_ONWARDS"

Active: true [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS.src.US_CRIME_YEAR_2K_ONWARDS]. Priority group: not recorded (empty; it does not mean lowest) [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS.src.US_CRIME_YEAR_2K_ONWARDS]. Level of detail: not recorded: the repository gives this source no level of detail [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS.src.US_CRIME_YEAR_2K_ONWARDS].

No content filter is recorded for this source.

Database tables read by this source (see the section Database table US_CRIME_YEAR_2K_ONWARDS):

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| US_CRIME_YEAR_2K_ONWARDS | xe.SAMPLESALES | select (not a database table: it is a query kept in the repository) | [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS.src.US_CRIME_YEAR_2K_ONWARDS#table0] |

This source reads one database table, so it makes no join [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS.src.US_CRIME_YEAR_2K_ONWARDS].

Mapping:

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| Year | US_CRIME_YEAR_2K_ONWARDS.Year | type INT, nullable not stated | [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS.src.US_CRIME_YEAR_2K_ONWARDS#map0] |

### Points to note

The source reads a query kept in the repository, not a table in the database [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS.src.US_CRIME_YEAR_2K_ONWARDS#table0]. Which rows that query selects is not stated in this unit (open question Q3).

## Database table US_CRIME_BY_STATE

US_CRIME_BY_STATE is a database table in xe.SAMPLESALES, type none; it is not an alias of another table. The repository lists 6 columns for it, 6 of them mapped by a logical column of this subject area, and 1 key [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE]. Its object in the database, for the database type DefaultMulDB, is `US_CRIME_BY_STATE` [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.def.DefaultMulDB].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | CRIME | VARCHAR | 50 | not recorded | true | `samplesales` | US_CRIME_BY_STATE, field CRIME | [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.CRIME] |
| 2 | CRIME_COUNT | DOUBLE | 22 | not recorded | true | `samplesales` | US_CRIME_BY_STATE, field CRIME_COUNT | [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.CRIME_COUNT] |
| 3 | STATE | VARCHAR | 20 | not recorded | true | `samplesales` | US_CRIME_BY_STATE, field STATE | [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.STATE] |
| 4 | TYPE_OF_CRIME | VARCHAR | 50 | not recorded | true | `samplesales` | US_CRIME_BY_STATE, field TYPE_OF_CRIME | [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.TYPE_OF_CRIME] |
| 5 | YEAR_NUM | DOUBLE | 22 | not recorded | true | `samplesales` | US_CRIME_BY_STATE, field YEAR_NUM | [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.YEAR_NUM] |
| 6 | STATE_ID | INT | not recorded | not recorded | not stated | not recorded | US_CRIME_BY_STATE, field STATE_ID | [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.STATE_ID] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled. Whether the database requires any column to be filled is an open question (open question Q4).

### Keys

| Key | Columns | Evidence |
|---|---|---|
| PK_US_CRIME_BY_STATE | CRIME, TYPE_OF_CRIME, YEAR_NUM, STATE_ID | [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.key.PK_US_CRIME_BY_STATE] |

The repository does not say whether a physical key is the primary key (open question Q4). Foreign keys of this subject area that point at exactly these columns: 0 [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.key.PK_US_CRIME_BY_STATE].

### Foreign keys and joins

Foreign key US_CRIME_BY_STATE_Foreign Key#1: from this table ("YEAR_NUM") to "US_CRIME_YEAR_2K_ONWARDS" ("Year"). Stated in full in the section How the tables relate.

### Read by

The table source US_CRIME_BY_STATE, of the business table US_CRIME_BY_STATE (listed in the unit without a row identifier). Its source is stated in the section US_CRIME_BY_STATE, under Where the data comes from.

## Database table US_CRIME_YEAR_2K_ONWARDS

US_CRIME_YEAR_2K_ONWARDS is a physical table in xe.SAMPLESALES. Its type in the repository is `select`; the repository keeps it as a query, not as a database table. It is not an alias of another physical table. Its description in the repository is `Year 2000 to Year 2010`. The repository lists 1 column for it, of which 1 is mapped by a logical column of this subject area, and 1 key [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_YEAR_2K_ONWARDS].

Its query for the database type DefaultMulDB is shown below [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_YEAR_2K_ONWARDS.def.DefaultMulDB]:

```
SELECT '2010' YEAR FROM dual
UNION
SELECT '2009' Year from dual
UNION
SELECT '2008' Year from dual
UNION
SELECT '2007' Year from dual
UNION
SELECT '2006' Year from dual
UNION
SELECT '2005' Year from dual
UNION
SELECT '2004' Year from dual
UNION
SELECT '2003' Year from dual
UNION
SELECT '2002' Year from dual
UNION
SELECT '2001' Year from dual
UNION
SELECT '2000' Year from dual
```

The query lists the years from 2010 down to 2000, one per line, and the description reads `Year 2000 to Year 2010`; what the table holds is open (open question Q3) [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_YEAR_2K_ONWARDS.def.DefaultMulDB] [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_YEAR_2K_ONWARDS].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | Year | INT | not recorded | not recorded | not stated | not recorded | US_CRIME_YEAR_2K_ONWARDS, field Year | [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_YEAR_2K_ONWARDS.Year] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

| Key | Columns | Evidence |
|---|---|---|
| US_CRIME_YEAR_2K_ONWARDS_Key | Year | [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_YEAR_2K_ONWARDS.key.US_CRIME_YEAR_2K_ONWARDS_Key] |

The repository does not say whether a physical key is the primary key. One foreign key of this subject area points at exactly these columns.

### Foreign keys and joins

- Foreign key US_CRIME_BY_STATE_Foreign Key#1, from "US_CRIME_BY_STATE" (YEAR_NUM) to this table (Year): stated in full in the section How the tables relate.

### Read by

The table source US_CRIME_YEAR_2K_ONWARDS of the business table US_CRIME_YEAR_2K_ONWARDS (listed in the unit without a row identifier).

## How the tables relate

This section gives the one join between business tables and the one foreign key between database tables that the export records for this subject area.

### Business-model joins

| From | Rows (as printed) | To | Rows (as printed) | Join type | Evidence |
|---|---|---|---|---|---|
| business table US_CRIME_BY_STATE | 0..n | business table US_CRIME_YEAR_2K_ONWARDS | 0..1 | RightOuter | [kb:sampleapp::bmm::joins.Relationship_2004:28311395573922] |

The join type is RightOuter, as printed. The export records no reason for it and does not say which rows it keeps; see open question Q5.

### Database joins

| Kind | Name | From table | To table | Cardinality | Evidence |
|---|---|---|---|---|---|
| `foreign_key` | `US_CRIME_BY_STATE_Foreign Key#1` | US_CRIME_BY_STATE, column YEAR_NUM (type, precision and nullable are in the section Database table US_CRIME_BY_STATE) | US_CRIME_YEAR_2K_ONWARDS, column Year (type, precision and nullable are in the section Database table US_CRIME_YEAR_2K_ONWARDS) | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.US_CRIME_BY_STATE_Foreign Key#1] |

The foreign key lists one column on each side, YEAR_NUM and Year, so they pair with each other [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.US_CRIME_BY_STATE_Foreign Key#1]. The export records no cardinality for it. What the column Year holds in US_CRIME_YEAR_2K_ONWARDS is open (open question Q3), and so are the join type and the cardinality of the join (open question Q5).

## Drill paths

### Dimensions (drill paths) of the business model

This subject area holds no dimension (listed in the unit without a row identifier).

### Hierarchies offered to report authors

No hierarchy is offered to report authors in this subject area (listed in the unit without a row identifier).

## Values set per user or for the whole system

### Variables defined in the repository that this subject area uses

This subject area's database holds no variable: none of its expressions points at a variable the repository defines. (listed in the unit without a row identifier)

### Variable names used inside VALUEOF(...)

No text of this subject area names a variable inside VALUEOF(...). (listed in the unit without a row identifier)

## Security

### Row filters

The repository records no row filter for the table sources of this subject area. (listed in the unit without a row identifier)

### Permissions

The repository records no permission on the objects of this subject area. (listed in the unit without a row identifier)

No role is recorded for this subject area.

## Reports built on this subject area

The export does not cover the reports of this subject area. Its statement is that the estate has no Web Catalog half, so reports and dashboards were not examined, and that calculations, filters and prompts defined inside reports are unknown (listed in the unit without a row identifier). This unit therefore lists no report, and nothing here says what any report calculates, filters or prompts. Whether reports and dashboards are built on this subject area is open (open question Q1).

## What the export did not capture

This unit has no row identifiers, so the lines below carry no citation.

Errors: none. The extraction recorded no error about an object of this subject area.

### Totals

The totals are computed from the rows of the table unparsed in this subject area's database. A row is one attribute, element or text of one kind of object; its occurrences are how often it is in the source over the whole estate, not only in this subject area.

| Kind | Rows | Occurrences in the source |
|---|---|---|
| all kinds together | 53 | 1378 |
| unread_attribute | 49 | 1355 |
| unread_element | 4 | 23 |

### Source content no table holds

Over the whole estate. Each entry is followed by how often it occurs.

| Kind | Kind of object | Rows (identifiers included) | Occurrences in all | What was not read |
|---|---|---|---|---|
| unread_attribute | LogicalTable | 13 | 177 | LogicalColumn@isDerived (x2); MeasureDefn@isCommutative (x13); RefLogicalTableSource@logicalTableSourceRef (x17); RefObject@objectTypeId (x19) |
| unread_attribute | LogicalTableSource | 12 | 894 | RefObject@objectTypeId (x206) |
| unread_attribute | PhysicalTable | 10 | 89 | PhysicalColumn@lastUpdated (x2); PhysicalColumn@rowCount (x2); PhysicalTable@cacheExpiry (x1); PhysicalTable@iconIndex (x4); PhysicalTable@isCacheable (x4); PhysicalTable@lastUpdated (x4); PhysicalTable@rowCount (x4) |
| unread_attribute | PresentationCatalog | 4 | 26 | PresentationCatalog@hasDispDescription (x3); PresentationCatalog@hasDispName (x3); RefPresentationTable@presentationTableRef (x10) |
| unread_attribute | PresentationTable | 6 | 148 | PresentationColumn@hasDispDescription (x59); PresentationColumn@hasDispName (x59); PresentationTable@hasDispDescription (x10); PresentationTable@hasDispName (x10); RefPresentationHierarchy@presentationHierarchyRef (x5) |
| unread_element | PresentationCatalog | 2 | 13 | RefPresentationTable (x10); RefTables (x3) |
| unread_element | PresentationTable | 2 | 10 | RefHierarchies (x5); RefPresentationHierarchy (x5) |

Among the attributes not read are hasDispName and hasDispDescription of presentation tables and presentation columns (open question Q6).

### Identifiers that were not read

The printout states that these identifiers are counted in the totals above, and that each is only an internal identifier or internal name of an element whose content the Knowledge Base holds, so no meaning is missing.

| Attribute | Identifier of |
|---|---|
| @mdsid | AggrRule (x13), ComplexJoin (x4), Expr (x114), FragmentContent (x17), GroupBy (x17), LogicalColumnExpr (x95), LogicalComplexJoin (x9), LogicalKey (x8), MeasureDefn (x13), PhysicalForeignKey (x18), PhysicalKey (x14), WhereClause (x17) |
| @name | Expr (x114), FragmentContent (x17), GroupBy (x17), LogicalColumnExpr (x95), MeasureDefn (x13), WhereClause (x17) |
| @refId | RefColumn (x36), RefLogicalColumn (x12), RefLogicalTableSource (x17), RefObject (x226), RefPresentationHierarchy (x5), RefPresentationTable (x10) |

### What was left out of this subject area's database

This is the manifest. Errors of the estate that are not about an object of this subject area: 0. Rows of unparsed about whole object types or files with no reader, or about kinds of object this subject area does not hold: 57 (15 unmodelled_type, 29 unread_attribute, 11 unread_element, 2 unread_text). Rows that are here only so that a reference from another row resolves: 0.

An "unmodelled_type" is a whole type of object that has no reader: nothing of such an object is in the Knowledge Base, and its count is of objects. For the other kinds the count is of occurrences.

| Kind | Object type | Rows | Occurrences |
|---|---|---|---|
| unmodelled_type | LogicalSourceFolder | 11 | 11 |
| unmodelled_type | QueryPrivilege | 1 | 1 |
| unmodelled_type | User | 3 | 3 |
| unread_attribute | Dimension | 7 | 179 |
| unread_attribute | Group | 4 | 14 |
| unread_attribute | InitBlock | 5 | 9 |
| unread_attribute | ObjectPrivilege | 3 | 22 |
| unread_attribute | PresentationHierarchy | 6 | 87 |
| unread_attribute | PrivilegePackage | 2 | 4 |
| unread_attribute | Variable | 2 | 4 |
| unread_element | Dimension | 4 | 54 |
| unread_element | Group | 3 | 6 |
| unread_element | InitBlock | 4 | 8 |
| unread_text | Group | 1 | 2 |
| unread_text | InitBlock | 1 | 2 |

## Observations across sections

- The business table US_CRIME_BY_STATE has 6 columns, of which 1 is a measure [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE]; the overview counts "US_CRIME_BY_STATE (6 fields)" among the tables report authors see [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE] (section What report authors see; section US_CRIME_BY_STATE).
- The database foreign key US_CRIME_BY_STATE_Foreign Key#1 points at the column Year of US_CRIME_YEAR_2K_ONWARDS [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.US_CRIME_BY_STATE_Foreign Key#1]; the database table US_CRIME_YEAR_2K_ONWARDS has its key US_CRIME_YEAR_2K_ONWARDS_Key on Year [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_YEAR_2K_ONWARDS] (section How the tables relate; section Database table US_CRIME_YEAR_2K_ONWARDS).

## Open questions

These are the points the export could not settle. Each says how to find the answer and ends with an empty answer line. Write the answer on that line, or tell the agent; the document will then be updated.
### Q1. Are there any reports or dashboards built on the subject area "Densification - US Crime By State", and which are they?
Raised in: overview
Why it matters: The printout counts 0 reports built on the subject area and 0 dashboards placing them (counted). Its manifest says the estate has no Web Catalog half, so reports and dashboards were not examined (the manifest; no row identifier). As recorded, the 0 is not an answer to whether any report or dashboard uses the subject area.
Assumed meanwhile: nothing. The counts are copied as printed and are not read as a statement that no report or dashboard exists.
How to get the answer: Have the Web Catalog half of the estate sampleapp extracted, run the unit overview of the subject area again, and bring back the count of reports built on the subject area and the count of dashboards placing them, with the names of any reports and dashboards the unit lists.
Answer:

### Q2. What do the fields CRIME and TYPE_OF_CRIME hold, and what does the measure CRIME_COUNT count?
Raised in: table-01-us-crime-by-state
Why it matters: CRIME and TYPE_OF_CRIME are shown to report authors under their own names [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.CRIME] [kb:sampleapp::pres::Densification - US Crime By State.US_CRIME_BY_STATE.TYPE_OF_CRIME], each mapped from the database column of the same name, both of type VARCHAR with precision 50 [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE#map2] [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.src.US_CRIME_BY_STATE#map0], and both are among the columns of the key PK_US_CRIME_BY_STATE [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.key.PK_US_CRIME_BY_STATE]. CRIME_COUNT is the one measure of the table, summed by its default rule [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_BY_STATE.CRIME_COUNT#aggr0]. The printout gives no description of what these hold, so as recorded the difference between CRIME and TYPE_OF_CRIME, and what CRIME_COUNT counts, cannot be said.
Assumed meanwhile: nothing. The fields and the measure are described exactly as recorded, and no meaning is stated.
How to get the answer: In the OBIEE Administration Tool, open the business table US_CRIME_BY_STATE of the business model Densification - US Crime By State, and read any description or notes recorded for CRIME, TYPE_OF_CRIME and CRIME_COUNT; bring back that text, or note that there is none. Then run these two queries against the schema SAMPLESALES and bring back the results: select distinct CRIME, TYPE_OF_CRIME from US_CRIME_BY_STATE order by 1, 2; and select CRIME, TYPE_OF_CRIME, STATE, YEAR_NUM, CRIME_COUNT from US_CRIME_BY_STATE fetch first 20 rows only.
Answer:

### Q3. What rows does the query behind the table US_CRIME_YEAR_2K_ONWARDS select, and what does the table hold?
Raised in: table-02-us-crime-year-2k-onwards
Why it matters: the source "US_CRIME_YEAR_2K_ONWARDS" reads a query kept in the repository, not a table in the database [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS.src.US_CRIME_YEAR_2K_ONWARDS#table0]. Its one field, Year, is mapped from the column US_CRIME_YEAR_2K_ONWARDS.Year [kb:sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS.src.US_CRIME_YEAR_2K_ONWARDS#map0]. This unit does not state which rows the query returns, so the rows the table gives report authors cannot be read from it.
Assumed meanwhile: nothing. The table is described only as the printout gives it; no meaning is given to its name or to its rows.
How to get the answer: In the OBIEE Administration Tool, open the source US_CRIME_YEAR_2K_ONWARDS of the business table US_CRIME_YEAR_2K_ONWARDS, and copy the query that its physical table is defined by. Run that query against the schema SAMPLESALES and bring back the number of rows it returns, and the lowest and highest Year among them. Bring back also any description the repository holds for the table.
Answer:

### Q4. Which constraints does the database hold on US_CRIME_BY_STATE: is PK_US_CRIME_BY_STATE a primary key, and must any of its columns be filled?
Raised in: dbtable-01-us-crime-by-state
Why it matters: the repository declares the key PK_US_CRIME_BY_STATE on CRIME, TYPE_OF_CRIME, YEAR_NUM and STATE_ID, and does not say whether it is the primary key. Five columns are printed with nullable true; STATE_ID has nullable not stated. The export writes nullable only as true, so it is not recorded whether the database enforces any of these constraints.
Assumed meanwhile: nothing. The key and the nullable values are described exactly as recorded, and no constraint is stated for the database.
How to get the answer: in the database that holds the schema SAMPLESALES, run a query on the database's catalog of constraints for the table US_CRIME_BY_STATE, and bring back the constraint names, their types, and the columns each covers. Then bring back, for each column of the table, whether the database declares it as not allowing empty values. Compare the result with the key PK_US_CRIME_BY_STATE and with the list of nullable values above.
Answer:

### Q5. What does the join from US_CRIME_BY_STATE to US_CRIME_YEAR_2K_ONWARDS keep, why is its join type RightOuter, and what cardinality should the database foreign key on YEAR_NUM have?
Raised in: joins
Why it matters: the business join between US_CRIME_BY_STATE (0..n) and US_CRIME_YEAR_2K_ONWARDS (0..1) has the join type RightOuter [kb:sampleapp::bmm::joins.Relationship_2004:28311395573922]. The database foreign key pairs YEAR_NUM with Year, and no cardinality is recorded for it [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.US_CRIME_BY_STATE_Foreign Key#1]. As recorded, the export does not say which rows a report keeps from either table, or how many rows match a year.
Assumed meanwhile: nothing. The join type and the multiplicities are described as recorded, and no effect on rows is stated.
How to get the answer: in the OBIEE Administration Tool, open the business model "Densification - US Crime By State", open the join between US_CRIME_BY_STATE and US_CRIME_YEAR_2K_ONWARDS, and bring back its join type and both multiplicities as set there. Then open the physical foreign key US_CRIME_BY_STATE_Foreign Key#1 on US_CRIME_BY_STATE and bring back any cardinality it holds. Bring back also any design note or change record that gives the reason for RightOuter, if one exists.
Answer:

### Q6. Do the names that report authors see for the tables and fields of this subject area differ from the names in this document?
Raised in: gaps
Why it matters: the export did not read the attributes PresentationColumn@hasDispName (x59) and PresentationTable@hasDispName (x10), nor the hasDispDescription attributes of presentation columns and presentation tables (listed in the unit without a row identifier). The sections name the tables and fields as the export prints them, so the export does not settle whether report authors see other names.
Assumed meanwhile: that the names in the sections are the names the export prints, and no other name is stated.
How to get the answer: log in to OBIEE as a report author, open the subject area "Densification - US Crime By State", and write down the name shown for the tables US_CRIME_BY_STATE and US_CRIME_YEAR_2K_ONWARDS and for each of their fields. Compare that list with the names in this document, and bring back both lists.
Answer:

## Answered questions

Questions that have been answered. Statements that rest on an answer carry the question's number in their marker.

## Not described

Rows of the Knowledge Base that this document deliberately leaves out, each with the reason.
Nothing was left out: every required row is described above.

## Questions the export answered

Questions raised while one section was written and settled by a later section. Their numbers are not used again.
None.
