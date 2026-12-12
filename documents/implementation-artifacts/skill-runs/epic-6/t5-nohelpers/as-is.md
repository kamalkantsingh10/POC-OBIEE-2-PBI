Status: reviewed 2026-12-11 (7 findings corrected, 0 turned into questions, 3 questions open; reviewed in the same session as the writing)

# Population — the semantic model as it exists today

**What this is.** A plain-language description of the Population subject area in OBIEE: what report authors see, what each number is, how the tables relate, where the data comes from and what the database tables hold. It describes the existing system only.

**How to read it.** Statements of fact end with a marker in square brackets. The marker names the row of the Knowledge Base the statement came from, so any statement can be checked. A marker that starts with "answer" means the statement rests on an answer a person gave, not on OBIEE. Text shown as code is copied from OBIEE exactly. Where the export does not settle something, the text points to a numbered open question near the end; each says how to find the answer and has an empty answer line for you.

| | |
|---|---|
| Subject area | Population |
| Estate | sampleapp |
| Knowledge Base extracted | 2026-12-11T00:00:00Z |
| Reports and dashboards | Not examined: the estate has no Web Catalog half. |

## The model in one page

The subject area "Population" is built on the business model "Population" [kb:sampleapp::pres::Population]. It shows two tables to report authors: Facts, with one measure, "Population" [kb:sampleapp::pres::Population.Facts.Population], and Region, with the drill path "RegionDim" of three levels, Grand Total, State and City [kb:sampleapp::pres::Population.Region.RegionDim]. Its business tables are "Population" [kb:sampleapp::bmm::Population.Population] and "Region" [kb:sampleapp::bmm::Population.Region]. It has 3 database tables, 8 columns in all, and 2 keys; it has no variable and no security row, and the count of reports built on it is 0, which was not checked against the reports themselves (they were not examined).

| Database table | Columns | Key | Read by |
|---|---|---|---|
| POP_CITY | 3 | ID (the export does not say whether it is the primary key) [kb:sampleapp::phys::xe.SAMPLESALES.POP_CITY.key.ID] | Region, source "POP_CITY" [kb:sampleapp::bmm::Population.Region.src.POP_CITY] |
| POP_POPULATION | 3 | none recorded [kb:sampleapp::phys::xe.SAMPLESALES.POP_POPULATION] | Population, source "POP_POPULATION" [kb:sampleapp::bmm::Population.Population.src.POP_POPULATION] |
| POP_STATE | 2 | ID (the export does not say whether it is the primary key) [kb:sampleapp::phys::xe.SAMPLESALES.POP_STATE.key.ID] | Region, source "POP_STATE" [kb:sampleapp::bmm::Population.Region.src.POP_STATE] |

Things a reader must know before relying on a number:

- The measure "Population" is summed over the rows of POP_POPULATION [kb:sampleapp::bmm::Population.Population.Population#aggr0]. That table has no key recorded, and its only source records no level of detail [kb:sampleapp::bmm::Population.Population.src.POP_POPULATION]; what one row holds is open (Q1).
- The business tables "Region" and "Population" are joined with the join type Inner, but the export records no columns for the join [kb:sampleapp::bmm::joins.Relationship_2004:22541384662481] (Q3).
- In the source "POP_CITY", the fields City ID and State ID are both mapped from the database column POP_CITY.ID [kb:sampleapp::bmm::Population.Region.src.POP_CITY#map2] [kb:sampleapp::bmm::Population.Region.src.POP_CITY#map0] (Q2).
- Two columns of the business table "Population", CITY_ID and STATE_ID, are not shown to report authors in this subject area [kb:sampleapp::bmm::Population.Population.CITY_ID] [kb:sampleapp::bmm::Population.Population.STATE_ID].

**Not examined.** Reports and dashboards: the estate has no Web Catalog half, so they were not examined. The export also did not capture the content listed in the section What the export did not capture (70 rows of unread content over the whole estate).

**Open questions.** Three are open: Q1, Q2 and Q3, at the end of the document. Each says how to find the answer.

## What report authors see

The subject area "Population" is built on the business model "Population". No implicit fact column is recorded: the measure OBIEE uses when a query names none is not recorded [kb:sampleapp::pres::Population]. The subject area shows two tables to report authors.

| Table | Fields | Business table behind it | Evidence |
|---|---|---|---|
| Facts | 1 | Population. Other name (alias): `Population#1` | [kb:sampleapp::pres::Population.Facts] |
| Region | 2 | Region | [kb:sampleapp::pres::Population.Region] |

### Counts

These counts are copied from the export (counted from the tables of this subject area; they carry no marker):

- presentation tables: 2; presentation fields: 3, of which measures: 1;
- business tables described: 2; business-table columns: 7, of which measures: 1 (those not shown to report authors are described with their business table);
- sources of business tables: 3;
- database tables: 3, with 8 columns in all (every column of each table, mapped or not), and 2 keys;
- business-model joins: 1; database joins: 2;
- drill paths: 1; hierarchies offered to report authors: 1;
- variables: 0; security rows: 0;
- reports built on the subject area: 0; dashboards placing them: 0; saved filters they use: 0;
- errors about objects of the subject area: 0;
- kinds of source content not read: 70.

### Estate-wide items outside this subject area

These are counts from the manifest, with no marker. They are not part of this subject area and are not described in it:

- object permissions whose target was not recorded: 2;
- role privileges of packages that no permission of this subject area goes through: 1;
- init blocks that set no variable used in this subject area: 2;
- variables that no expression of this subject area names: 2.

### What was examined

The estate "sampleapp" was extracted in its repository half (rpd). Its web catalog half is absent, so reports and dashboards were not examined. The Knowledge Base was extracted at 2026-12-11T00:00:00Z, with extractor version 0.1.0 (from the manifest, no marker).

## Population

The business table "Population" is in the business model "Population". It has 3 columns, of which 1 is a measure, and 1 table source. Two of its columns are not shown to report authors in this subject area [kb:sampleapp::bmm::Population.Population].

### Keys

The export records no key for this business table: "Keys: not recorded" [kb:sampleapp::bmm::Population.Population].

### Measures

| Measure | How it is summarised | Can be typed into | In sources | Evidence |
|---|---|---|---|---|
| Population | `SUM("Population"."Population"."Population")`; the default rule is yes | no | 1 of 1: POP_POPULATION | [kb:sampleapp::bmm::Population.Population.Population#aggr0] [kb:sampleapp::bmm::Population.Population.Population] |

Report authors see this measure as "Population" in the presentation table "Facts" [kb:sampleapp::pres::Population.Facts.Population].

### Fields

This business table has no field that report authors see in this subject area.

### Measures and fields report authors do not see

| Field | In sources | Evidence |
|---|---|---|
| CITY_ID | 1 of 1: POP_POPULATION | [kb:sampleapp::bmm::Population.Population.CITY_ID] |
| STATE_ID | 1 of 1: POP_POPULATION | [kb:sampleapp::bmm::Population.Population.STATE_ID] |

### Where the data comes from

#### Source "POP_POPULATION"

- Active: true. Priority group: not recorded (empty; it does not mean lowest). Level of detail: not recorded; the export gives this source no level of detail [kb:sampleapp::bmm::Population.Population.src.POP_POPULATION].
- No content filter is recorded for this source.
- No parent-child hierarchy is recorded for this source.
- Database tables it reads:

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| POP_POPULATION (see the section Database table POP_POPULATION) | xe.SAMPLESALES | none | [kb:sampleapp::bmm::Population.Population.src.POP_POPULATION#table0] |

- This source reads one table, so it makes no join.
- The mapping:

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| CITY_ID | POP_POPULATION.CITY_ID | DOUBLE, precision 22, nullable true | [kb:sampleapp::bmm::Population.Population.src.POP_POPULATION#map0] |
| Population | POP_POPULATION.POPULATION | DOUBLE, precision 22, nullable not stated | [kb:sampleapp::bmm::Population.Population.src.POP_POPULATION#map1] |
| STATE_ID | POP_POPULATION.STATE_ID | DOUBLE, precision 22, nullable true | [kb:sampleapp::bmm::Population.Population.src.POP_POPULATION#map2] |

### Points to note

- The measure "Population" is summed over the rows of POP_POPULATION, using the rule quoted above [kb:sampleapp::bmm::Population.Population.Population#aggr0]. The export does not say what one row of that table holds, so whether a sum is over cities, states or periods is open (open question Q1).
- The only source of this business table has no level of detail recorded [kb:sampleapp::bmm::Population.Population.src.POP_POPULATION].

## Region

The business table "Region" is in the business model "Population". It has 4 columns, none of them a measure, and 2 table sources. Two of its columns are not shown to report authors in this subject area [kb:sampleapp::bmm::Population.Region].

### Keys

| Key | Primary key (as recorded) | Fields | Evidence |
|---|---|---|---|
| ID | yes | City ID | [kb:sampleapp::bmm::Population.Region.key.ID] |

### Measures

This business table has no measures.

### Fields

| Field | In sources | Evidence |
|---|---|---|
| City | 1 of 2: POP_CITY. Report authors see it as "City" in the presentation table "Region" | [kb:sampleapp::bmm::Population.Region.City] [kb:sampleapp::pres::Population.Region.City] |
| State | 1 of 2: POP_STATE. Report authors see it as "State" in the presentation table "Region" | [kb:sampleapp::bmm::Population.Region.State] [kb:sampleapp::pres::Population.Region.State] |

### Measures and fields report authors do not see

| Field | In sources | Evidence |
|---|---|---|
| City ID | 1 of 2: POP_CITY | [kb:sampleapp::bmm::Population.Region.City ID] |
| State ID | 2 of 2: POP_CITY, POP_STATE | [kb:sampleapp::bmm::Population.Region.State ID] |

### Where the data comes from

#### Source "POP_CITY"

- Active: true. Priority group: not recorded (empty; it does not mean lowest). Level of detail: not recorded; the export gives this source no level of detail [kb:sampleapp::bmm::Population.Region.src.POP_CITY].
- No content filter is recorded for this source.
- No parent-child hierarchy is recorded for this source.
- Database tables it reads:

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| POP_CITY (see the section Database table POP_CITY) | xe.SAMPLESALES | none | [kb:sampleapp::bmm::Population.Region.src.POP_CITY#table0] |

- This source reads one table, so it makes no join.
- The mapping:

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| City ID | POP_CITY.ID | DOUBLE, precision 22, nullable not stated | [kb:sampleapp::bmm::Population.Region.src.POP_CITY#map2] |
| City | POP_CITY.CITY | VARCHAR, precision 100, nullable not stated | [kb:sampleapp::bmm::Population.Region.src.POP_CITY#map1] |
| State ID | POP_CITY.ID | DOUBLE, precision 22, nullable not stated | [kb:sampleapp::bmm::Population.Region.src.POP_CITY#map0] |

#### Source "POP_STATE"

- Active: true. Priority group: not recorded (empty; it does not mean lowest). Level of detail: not recorded; the export gives this source no level of detail [kb:sampleapp::bmm::Population.Region.src.POP_STATE].
- No content filter is recorded for this source.
- No parent-child hierarchy is recorded for this source.
- Database tables it reads:

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| POP_STATE (see the section Database table POP_STATE) | xe.SAMPLESALES | none | [kb:sampleapp::bmm::Population.Region.src.POP_STATE#table0] |

- This source reads one table, so it makes no join.
- The mapping:

| Field | Database column | Type, precision, nullable | Evidence |
|---|---|---|---|
| State ID | POP_STATE.ID | DOUBLE, precision 22, nullable not stated | [kb:sampleapp::bmm::Population.Region.src.POP_STATE#map0] |
| State | POP_STATE.STATE | VARCHAR, precision 100, nullable not stated | [kb:sampleapp::bmm::Population.Region.src.POP_STATE#map1] |

### Points to note

- In the source "POP_CITY", the two fields City ID and State ID are both mapped from the database column POP_CITY.ID [kb:sampleapp::bmm::Population.Region.src.POP_CITY#map0] [kb:sampleapp::bmm::Population.Region.src.POP_CITY#map2]. The export does not say what either means in this source (open question Q2).
- The key of the business table is "City ID" [kb:sampleapp::bmm::Population.Region.key.ID].
- State ID is mapped in both sources, from POP_CITY.ID and from POP_STATE.ID [kb:sampleapp::bmm::Population.Region.State ID].

## Database table POP_CITY

POP_CITY is a database table in xe.SAMPLESALES, type "none"; it is not an alias of another table. The repository lists 3 columns for it, 2 of them mapped by a field of this subject area, and 1 key [kb:sampleapp::phys::xe.SAMPLESALES.POP_CITY]. No object name in the database is recorded for this table: the export holds no SQL and no separate object name for it.

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | CITY | VARCHAR | 100 | not recorded | not stated | `samplesales` | Region, City | [kb:sampleapp::phys::xe.SAMPLESALES.POP_CITY.CITY] |
| 2 | ID | DOUBLE | 22 | not recorded | not stated | `samplesales` | Region, State ID; Region, City ID | [kb:sampleapp::phys::xe.SAMPLESALES.POP_CITY.ID] |
| 3 | STATE_ID | DOUBLE | 22 | not recorded | true | `samplesales` | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.POP_CITY.STATE_ID] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

| Key | Columns | Evidence |
|---|---|---|
| ID | ID | [kb:sampleapp::phys::xe.SAMPLESALES.POP_CITY.key.ID] |

The export does not say whether this physical key is the primary key.

### Foreign keys and joins

- One foreign key points at this table: from POP_POPULATION (CITY_ID) to POP_CITY (ID). Stated in full in the section How the tables relate.

### Read by

- The source "POP_CITY" of the business table Region (listed in the unit without a row identifier; see the section Region).

## Database table POP_POPULATION

POP_POPULATION is a database table in xe.SAMPLESALES, type "none"; it is not an alias of another table. The repository lists 3 columns for it, all 3 of them mapped by a field of this subject area, and no key [kb:sampleapp::phys::xe.SAMPLESALES.POP_POPULATION]. No object name in the database is recorded for this table: the export holds no SQL and no separate object name for it.

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | CITY_ID | DOUBLE | 22 | not recorded | true | `samplesales` | Population, CITY_ID | [kb:sampleapp::phys::xe.SAMPLESALES.POP_POPULATION.CITY_ID] |
| 2 | POPULATION | DOUBLE | 22 | not recorded | not stated | `samplesales` | Population, Population | [kb:sampleapp::phys::xe.SAMPLESALES.POP_POPULATION.POPULATION] |
| 3 | STATE_ID | DOUBLE | 22 | not recorded | true | `samplesales` | Population, STATE_ID | [kb:sampleapp::phys::xe.SAMPLESALES.POP_POPULATION.STATE_ID] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

Keys: not recorded. The export declares no key for this table, so nothing in the export says which column or columns identify a row (the business table "Population" that reads it is described in the section Population, and the open question about its rows is Q1).

### Foreign keys and joins

- From this table, CITY_ID to POP_CITY (ID): stated in full in the section How the tables relate.
- From this table, STATE_ID to POP_STATE (ID): stated in full in the section How the tables relate.

### Read by

- The source "POP_POPULATION" of the business table Population (listed in the unit without a row identifier; see the section Population).

## Database table POP_STATE

POP_STATE is a database table in xe.SAMPLESALES, type "none"; it is not an alias of another table. The repository lists 2 columns for it, both mapped by a field of this subject area, and 1 key [kb:sampleapp::phys::xe.SAMPLESALES.POP_STATE]. No object name in the database is recorded for this table: the export holds no SQL and no separate object name for it.

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | ID | DOUBLE | 22 | not recorded | not stated | `samplesales` | Region, State ID | [kb:sampleapp::phys::xe.SAMPLESALES.POP_STATE.ID] |
| 2 | STATE | VARCHAR | 100 | not recorded | not stated | `samplesales` | Region, State | [kb:sampleapp::phys::xe.SAMPLESALES.POP_STATE.STATE] |

Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled.

### Keys

| Key | Columns | Evidence |
|---|---|---|
| ID | ID | [kb:sampleapp::phys::xe.SAMPLESALES.POP_STATE.key.ID] |

The export does not say whether this physical key is the primary key.

### Foreign keys and joins

- One foreign key points at this table: from POP_POPULATION (STATE_ID) to POP_STATE (ID). Stated in full in the section How the tables relate.

### Read by

- The source "POP_STATE" of the business table Region (listed in the unit without a row identifier; see the section Region).

## How the tables relate

### Business-model joins

| From | Rows (as printed) | To | Rows (as printed) | Join type | Evidence |
|---|---|---|---|---|---|
| Region | 0..1 | Population | n..n | Inner | [kb:sampleapp::bmm::joins.Relationship_2004:22541384662481] |

The export records no columns for this join: which fields of "Region" and "Population" it is made on is open (open question Q3).

### Database joins

| Kind | Name | From table (column) | To table (column) | Cardinality | Evidence |
|---|---|---|---|---|---|
| foreign key | CITY_ID | POP_POPULATION (CITY_ID); type as recorded in the section Database table POP_POPULATION | POP_CITY (ID); type as recorded in the section Database table POP_CITY | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.POP_POPULATION.CITY_ID] |
| foreign key | STATE_ID | POP_POPULATION (STATE_ID); type as recorded in the section Database table POP_POPULATION | POP_STATE (ID); type as recorded in the section Database table POP_STATE | not recorded | [kb:sampleapp::phys::xe.SAMPLESALES.POP_POPULATION.STATE_ID] |

No join condition is recorded for either database join. The export pairs the columns of each foreign key with the columns of the key it points at, in the order given, when the two lists have the same length.

## Drill paths

### RegionDim

The drill path "RegionDim" of the business model "Population" has levels, not a parent-child structure. It has 3 levels. Marked as a time dimension: not recorded. Its default root level is "Grand Total" [kb:sampleapp::bmm::Population.RegionDim].

The path, from the top down: Grand Total, State, City.

| Level | Level above | Level(s) below | Key column | Keys | Member count as recorded | Shown to report authors as | Evidence |
|---|---|---|---|---|---|---|---|
| Grand Total (grand total) | none recorded (a top level) | State | none recorded | No key is recorded for this level. | 1 | Level 0, "Grand Total" | [kb:sampleapp::bmm::Population.RegionDim.Grand Total] |
| State | Grand Total | City | "Region"."State" | STATE: primary key of the level not recorded; used for drill-down: true; made of "Region"."State". State ID: primary key of the level: true; used for drill-down not recorded; made of "Region"."State ID" | 1 | Level 1, "State", showing the column State | [kb:sampleapp::bmm::Population.RegionDim.State] [kb:sampleapp::bmm::Population.RegionDim.State.key.STATE] [kb:sampleapp::bmm::Population.RegionDim.State.key.State ID] |
| City | State | none recorded (a lowest level) | "Region"."City" | CITY: primary key of the level: true; used for drill-down: true; made of "Region"."City". City ID: primary key of the level not recorded; used for drill-down not recorded; made of "Region"."City ID" | 1 | Level 2, "City", showing the column City | [kb:sampleapp::bmm::Population.RegionDim.City] [kb:sampleapp::bmm::Population.RegionDim.City.key.CITY] [kb:sampleapp::bmm::Population.RegionDim.City.key.City ID] |

Report authors are offered this drill path: the hierarchy "RegionDim" is in the presentation table "Region", with its 3 levels [kb:sampleapp::pres::Population.Region.RegionDim].

The row for Grand Total has no key line in the export, so its evidence is the level's own line. The "Shown to report authors as" column repeats the presentation levels and their columns, each with its marker [kb:sampleapp::pres::Population.Region.RegionDim.Grand Total] [kb:sampleapp::pres::Population.Region.RegionDim.State] [kb:sampleapp::pres::Population.Region.RegionDim.State.0] [kb:sampleapp::pres::Population.Region.RegionDim.City] [kb:sampleapp::pres::Population.Region.RegionDim.City.0].

## Values set per user or for the whole system

This subject area's database holds no variable: none of its expressions points at a variable the repository defines. No text of this subject area names a variable inside VALUEOF(...). What a value holds at run time is not recorded.

## Security

The export records no row filter for the table sources of this subject area, so no row filter is recorded.

The export records no permission on the objects of this subject area. No role is listed for it in the export.

## Reports built on this subject area

The estate has no Web Catalog half, so reports and dashboards were not examined. The count of reports built on this subject area is 0 (counted from the tables), but no report was read to check it. Calculations, filters and prompts defined inside reports are unknown.

## What the export did not capture

### Errors

None: the export recorded no error about an object of this subject area.

### Totals of the source content no table holds

These totals are computed from the rows of the unparsed table for this subject area's database. A row is one attribute, element or text of one kind of object; its occurrences are how often it is in the source over the whole estate, not only in this subject area.

- All kinds together: 70 rows, 1698 occurrences in the source.
- Unread attributes: 62 rows, 1621 occurrences.
- Unread elements: 8 rows, 77 occurrences.

### What was not read, by kind of object

Each line names what was not read, with how often it occurs over the whole estate. Only that it was not read is stated here; the export does not say what it holds.

| Kind | Object type | Rows (identifiers included) | Occurrences | What was not read |
|---|---|---|---|---|
| unread attribute | Dimension | 7 | 179 | LogicalLevel@isFDUC (x22); LogicalLevel@levelConst (x22); RefLogicalColumn@logicalColumnRef (x34); RefLogicalLevel@logicalLevelRef (x1) |
| unread attribute | LogicalTable | 13 | 177 | LogicalColumn@isDerived (x2); MeasureDefn@isCommutative (x13); RefLogicalTableSource@logicalTableSourceRef (x17); RefObject@objectTypeId (x19) |
| unread attribute | LogicalTableSource | 12 | 894 | RefObject@objectTypeId (x206) |
| unread attribute | PhysicalTable | 10 | 89 | PhysicalColumn@lastUpdated (x2); PhysicalColumn@rowCount (x2); PhysicalTable@cacheExpiry (x1); PhysicalTable@iconIndex (x4); PhysicalTable@isCacheable (x4); PhysicalTable@lastUpdated (x4); PhysicalTable@rowCount (x4) |
| unread attribute | PresentationCatalog | 4 | 26 | PresentationCatalog@hasDispDescription (x3); PresentationCatalog@hasDispName (x3); RefPresentationTable@presentationTableRef (x10) |
| unread attribute | PresentationHierarchy | 6 | 87 | PresentationHierarchy@hasDispDescription (x5); PresentationHierarchy@hasDispName (x5); PresentationLevel@containerRef (x20); PresentationLevel@hasDispDescription (x20); PresentationLevel@hasDispName (x20) |
| unread attribute | PresentationTable | 6 | 148 | PresentationColumn@hasDispDescription (x59); PresentationColumn@hasDispName (x59); PresentationTable@hasDispDescription (x10); PresentationTable@hasDispName (x10); RefPresentationHierarchy@presentationHierarchyRef (x5) |
| unread element | Dimension | 4 | 54 | RefLogicalColumn (x34); RefLogicalColumns (x18); RefLogicalLevel (x1); RefPreferredDrillDown (x1) |
| unread element | PresentationCatalog | 2 | 13 | RefPresentationTable (x10); RefTables (x3) |
| unread element | PresentationTable | 2 | 10 | RefHierarchies (x5); RefPresentationHierarchy (x5) |

### Identifiers that were not read

The export counts these within the totals above. Each is only an internal identifier or internal name of an element whose content the Knowledge Base holds, so no meaning is missing; they are not to be reported as content that was not read:

- attribute @mdsid, identifier of: AggrRule (x13), ComplexJoin (x4), Expr (x114), FragmentContent (x17), GroupBy (x17), LogicalColumnExpr (x95), LogicalComplexJoin (x9), LogicalKey (x32), MeasureDefn (x13), PhysicalForeignKey (x18), PhysicalKey (x14), WhereClause (x17);
- attribute @name, identifier of: Expr (x114), FragmentContent (x17), GroupBy (x17), LogicalColumnExpr (x95), MeasureDefn (x13), WhereClause (x17);
- attribute @refId, identifier of: RefColumn (x36), RefLogicalColumn (x70), RefLogicalLevel (x18), RefLogicalTableSource (x17), RefObject (x226), RefPresentationColumn (x17), RefPresentationHierarchy (x5), RefPresentationTable (x10).

### What was left out of the database of other object types

From the manifest, with no row identifier. An unmodelled type is a whole type of object that has no reader: nothing of such an object is in the Knowledge Base, and its count is of objects. For the other kinds the count is of occurrences.

- Errors of the estate that are not about an object of this subject area: 0.
- Rows of unparsed content about whole object types or files with no reader, or about kinds of object this subject area does not hold: 40 (15 unmodelled type, 16 unread attribute, 7 unread element, 2 unread text).
- Rows that are here only so that a reference from another row resolves: 0.

| Kind | Object type | Rows | Occurrences |
|---|---|---|---|
| unmodelled type | LogicalSourceFolder | 11 | 11 |
| unmodelled type | QueryPrivilege | 1 | 1 |
| unmodelled type | User | 3 | 3 |
| unread attribute | Group | 4 | 14 |
| unread attribute | InitBlock | 5 | 9 |
| unread attribute | ObjectPrivilege | 3 | 22 |
| unread attribute | PrivilegePackage | 2 | 4 |
| unread attribute | Variable | 2 | 4 |
| unread element | Group | 3 | 6 |
| unread element | InitBlock | 4 | 8 |
| unread text | Group | 1 | 2 |
| unread text | InitBlock | 1 | 2 |

## Observations across sections

- The database table POP_CITY has a column STATE_ID that no field of this subject area maps [kb:sampleapp::phys::xe.SAMPLESALES.POP_CITY.STATE_ID] (section Database table POP_CITY). The source "POP_CITY" of the business table Region maps State ID from the database column POP_CITY.ID [kb:sampleapp::bmm::Population.Region.src.POP_CITY#map0] (section Region).

## Open questions

These are the points the export could not settle. Each says how to find the answer and ends with an empty answer line. Write the answer on that line, or tell the agent; the document will then be updated.
### Q1. What does one row of POP_POPULATION hold, and is the measure "Population" meant to be summed over all its rows?
Raised in: table-01-population
Why it matters: the measure "Population" is summed over the rows of POP_POPULATION, using the rule quoted in the section Population [kb:sampleapp::bmm::Population.Population.Population#aggr0]. The only source of the business table reads that table alone and records no level of detail for it [kb:sampleapp::bmm::Population.Population.src.POP_POPULATION]. As recorded, it cannot be said whether one row is one city, one state or one period, so it cannot be said what a sum over the rows adds up to.
Assumed meanwhile: nothing. The sum is described exactly as recorded, and no grain is stated.
How to get the answer: in the database, schema SAMPLESALES, run this query and bring back the three numbers: select count(*), count(distinct CITY_ID), count(distinct STATE_ID) from POP_POPULATION. Then run select * from POP_POPULATION where rownum <= 10, read what one row's values describe, and bring back what the database table's documentation says about its rows, if any documentation exists.
Answer:

### Q2. Why do the sources of "Region" map both "City ID" and "State ID" from the same database column POP_CITY.ID, and what does each of those two fields hold?
Raised in: table-02-region
Why it matters: in the source "POP_CITY" the fields City ID and State ID are both mapped from the database column POP_CITY.ID [kb:sampleapp::bmm::Population.Region.src.POP_CITY#map2] [kb:sampleapp::bmm::Population.Region.src.POP_CITY#map0]. The key of the business table "Region" is "City ID" [kb:sampleapp::bmm::Population.Region.key.ID], and the source "POP_STATE" maps "State ID" from its own column POP_STATE.ID [kb:sampleapp::bmm::Population.Region.src.POP_STATE#map0]. As recorded, the export does not say whether the two names stand for the same values in "POP_CITY" or which of them identifies a city or a state.
Assumed meanwhile: nothing. Both mappings are described exactly as recorded, and no meaning is stated for either field.
How to get the answer: in the OBIEE Administration Tool, open the business table "Region", then its source "POP_CITY", and bring back the column mapping shown for City ID and for State ID. In the database, schema SAMPLESALES, run select count(*), count(distinct ID) from POP_CITY and bring back the numbers. If a data dictionary or description of the database table POP_CITY exists, bring back what it says about its column ID.
Answer:

### Q3. Which fields of "Region" and "Population" is the business-model join between them made on?
Raised in: joins
Why it matters: the join between the business tables "Region" and "Population" is recorded with the rows "0..1" for Region and "n..n" for Population, and the join type Inner [kb:sampleapp::bmm::joins.Relationship_2004:22541384662481]. The export records no column pair for it, so as recorded it cannot be said which values of the two tables are matched when a report combines them.
Assumed meanwhile: nothing. The join is described as recorded, and no columns are stated.
How to get the answer: in the OBIEE Administration Tool, open the business model "Population" and its join between the logical tables "Region" and "Population", and bring back the column pair or expression the join is made on, exactly as the tool shows it.
Answer:

## Answered questions

Questions that have been answered. Statements that rest on an answer carry the question's number in their marker.

## Not described

Rows of the Knowledge Base that this document deliberately leaves out, each with the reason.

Nothing was left out: every required row is described above.

## Questions the export answered

Questions raised while one section was written and settled by a later section. Their numbers are not used again.

None.
