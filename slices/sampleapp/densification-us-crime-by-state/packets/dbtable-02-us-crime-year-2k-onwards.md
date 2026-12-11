# Physical table "US_CRIME_YEAR_2K_ONWARDS"
Unit: dbtable-02-us-crime-year-2k-onwards
Kind: physical_table
Subject area: Densification - US Crime By State (estate sampleapp)
Facts from: physical_columns, physical_keys, physical_table_definitions, physical_tables
Rows of this packet a document must cover: 4. Each is on a line that ends with (REQUIRED).
To cite a fact, copy the marker in square brackets that follows it, exactly as written. "->" points at another row.

## The table, as the repository knows it

- Physical table "US_CRIME_YEAR_2K_ONWARDS" in `xe.SAMPLESALES` (the containers above it in the repository, outermost first; usually database and schema); type `select` (not a database table: it is a query kept in the repository). [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_YEAR_2K_ONWARDS] (REQUIRED)
    - It is not an alias of another physical table.
    - Description in the repository: `Year 2000 to Year 2010` [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_YEAR_2K_ONWARDS]
    - Its SQL for database type `DefaultMulDB`, exactly as extracted, between the two fence lines: [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_YEAR_2K_ONWARDS.def.DefaultMulDB] (REQUIRED)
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
- Columns the repository lists for it: 1, of which mapped by a logical column of this slice: 1; not mapped by any: 0. Keys: 1. (counted; no Row identifier)
- Logical table sources of this slice that read it: 1.
    - Source "US_CRIME_YEAR_2K_ONWARDS" of logical table "US_CRIME_YEAR_2K_ONWARDS" (unit table-02-us-crime-year-2k-onwards) -> sampleapp::bmm::Densification - US Crime By State.US_CRIME_YEAR_2K_ONWARDS.src.US_CRIME_YEAR_2K_ONWARDS

## Keys

- Key "US_CRIME_YEAR_2K_ONWARDS_Key" of physical table "US_CRIME_YEAR_2K_ONWARDS": made of column(s) "Year". [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_YEAR_2K_ONWARDS.key.US_CRIME_YEAR_2K_ONWARDS_Key] (REQUIRED)
    - Key 1 of 1 the repository declares for the table. The repository does not say whether a physical key is the primary key; this is the only key it declares for the table. Foreign keys of this slice that point at exactly these column(s): 1.

## Foreign keys and joins (each is stated in full in the joins unit)

- Foreign key "US_CRIME_BY_STATE_Foreign Key#1" of "US_CRIME_BY_STATE" ("YEAR_NUM") TO this table ("Year"). -> sampleapp::phys::xe.SAMPLESALES.US_CRIME_BY_STATE.US_CRIME_BY_STATE_Foreign Key#1

## Columns, in the order the repository lists them

- Each line below is one column: its place, name, data type, precision (length), scale (digits after the decimal point), whether it may be empty (nullable), its external name, and whether a logical column of this slice is mapped from it. "not recorded" means the repository says nothing; it does not mean no, and it does not mean 0.
- About nullable: the repository export writes the nullable attribute only as true; it never writes false. "nullable not stated" therefore means the attribute is absent: most likely the column is not nullable in the repository, but the file does not say so, and the repository is not proof of the constraint in the database.
- Column 1 "Year": type INT; precision not recorded; scale not recorded; nullable not stated; external name not recorded; MAPPED by logical column(s) "US_CRIME_YEAR_2K_ONWARDS"."Year". [kb:sampleapp::phys::xe.SAMPLESALES.US_CRIME_YEAR_2K_ONWARDS.Year] (REQUIRED)

