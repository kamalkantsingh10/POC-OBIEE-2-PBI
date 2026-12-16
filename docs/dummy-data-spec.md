# The dummy-data specification

`python tools/kb.py dummy-data --area "<subject area>"` makes invented rows for the new tables of one subject area. It reads one file and nothing else:

```text
artifacts/subject-areas/<area>/code/dummy-data/spec.csv
```

and writes one `dummy-<table>.csv` per table beside it. It does not open the Knowledge Base. A worked example is `tools/fixtures/dummy-data/spec.csv`.

Dummy data shows that a model holds together. It cannot show that a number matches OBIEE.

## The file

- UTF-8 text, comma-separated. A value that holds a comma or a double quote stands in double quotes, with a double quote written twice: `"Sales, ""Net"""`. A cell cannot hold a line break.
- **The first line is a comment that says the data is invented.** It begins with `#` and holds the word `invented`. Without it the file is refused.
- Every other line that begins with `#`, and every empty line, is skipped.
- The first line that is not a comment is the header, exactly:

```text
table,rows,column,type,role,rule,arguments,empty,source
```

- After it, **one row per column of every table**, in the order the columns are to have in the file. Tables may come in any order; the tool fills a table after the tables it refers to.
- Words (types, roles, rules, argument names) are read whatever their case. Names of tables and columns must match letter for letter.

| Cell | What it holds |
|---|---|
| `table` | The table's name. The file is `dummy-<table>.csv`; letters, digits, `_` and `-` are kept and every run of other characters becomes one `-`. |
| `rows` | The table's number of rows: a whole number from 1 to 5000000, the same on every row of the table. |
| `column` | The column's name. |
| `type` | `text`, `whole number`, `number`, `date`, `date and time`, `true/false`. |
| `role` | `key`, `reference`, `level`, `measure`, `attribute`. See below. |
| `rule` | How the values are made: one of the eleven rules below. |
| `arguments` | The rule's arguments as `name=value`, separated by `;`. A value cannot hold `;`, and a value in a list cannot hold a vertical bar. |
| `empty` | Empty for a column that is never empty. Otherwise the share of rows left empty, `1%` to `99%`. |
| `source` | Free text for the person reading: what the row rests on. The tool does not read it. Trailing empty cells may be left out. |

Values are written: a date as `2024-03-31`, a date and time as `2024-03-31 14:05:00`, true/false as `true` and `false`, a number with a point (`12.50`).

## Roles

| Role | Meaning | What the tool holds it to |
|---|---|---|
| `key` | The column, or the columns together, that identify a row. Two or more columns of one table with the role `key` are a composite key: unique together. | Never empty. Unique. Not `determined by` or `date part`. The rule must be able to give enough distinct values. |
| `reference` | Points at another table's key. | The rule must be `reference`. |
| `level` | A level of a hierarchy. | Nothing by itself: give a level that must agree with the level below it the rule `determined by`. |
| `measure` | A number to be added up. | Type `whole number` or `number`. |
| `attribute` | Anything else. | Nothing. |

A key that is also a reference (a bridge table, or a table that extends another one to one) has the role `key` and the rule `reference`.

## Rules

Each example is the cells `type,role,rule,arguments`.

| Rule | Arguments | Fills | Example |
|---|---|---|---|
| `sequence` | `start` (default 1), `step` (default 1, at least 1), `pattern` (text only, must hold `{n}`) | whole number, number, text, date | `whole number,key,sequence,start=1; step=1` gives 1, 2, 3. `text,key,sequence,pattern=C{n:04d}` gives C0001, C0002. `date,key,sequence,start=2024-01-01` gives one day after another. |
| `one of` | `values=A\|B\|C`, optional `weights=3\|1\|1` (whole numbers, one per value) | any type | `text,attribute,one of,values=North\|South\|East; weights=2\|1\|1`. Every value appears at least once when the table has at least as many rows as there are values. As a key, the values are given in their order. |
| `whole number` | `min`, `max` (both included) | whole number, number | `whole number,measure,whole number,min=1; max=20` |
| `decimal` | `min`, `max`, `places` (default 2, at most 10) | number | `number,measure,decimal,min=0.50; max=2500; places=2` |
| `date` | `from`, `to` (both included) | date | `date,attribute,date,from=2024-01-01; to=2024-12-31` |
| `date and time` | `from`, `to` (to the second; a date alone means midnight) | date and time | `date and time,attribute,date and time,from=2024-01-01 08:00:00; to=2024-12-31 18:00:00` |
| `pattern` | `text`, in which `{n}` is the row's number from 1 and `{n:04d}` the same with leading zeros | text | `text,attribute,pattern,text=Customer {n:04d}` |
| `constant` | `value` | any type | `text,attribute,constant,value=EUR` |
| `determined by` | `column` (a column of the same table) and either `map=child>parent\|child>parent` or `values=A\|B\|C` | any type | `text,level,determined by,column=city; map=Northport>Upper State\|Eastvale>Upper State\|Southmere>Lower State`. The same city always gets the same state. |
| `date part` | `column` (a date, or date and time, column of the same table), `part` | see below | `text,level,date part,column=date_key; part=year-month` |
| `reference` | `to=table.column`, optional `spread` = `even` (default), `random` or `skewed` | the type of the key referred to | `whole number,reference,reference,to=dim_product.product_key; spread=skewed` |

**`determined by`** is how a hierarchy is made to roll up: the column gets its value from another column of the same row, so a child value never has two parents.
- `map=` names the parent of every value of the followed column. That column's values must be listed (its rule is `one of`, `constant` or `determined by`), and the map must name every one of them, once.
- `values=` lets the tool give the parents out, in equal shares, one fixed parent per child value. Use it when the children are many (`column=product_key; values=Brand A|Brand B`).
- Where the followed column is empty, this column is empty; its own `empty` cell stays empty.

**`date part`**: `year` (2024), `quarter` (1 to 4), `month` (1 to 12), `day` (1 to 31), `weekday` (1 Monday to 7 Sunday), which fill whole number, number or text; and `month name` (January), `weekday name` (Monday), `year-month` (2024-03), `year-quarter` (2024-Q1), which fill text.

**`reference`**: the column named must be the key of its table, and that key must be one column of the same type.
- `even`: every parent gets the same number of children, to within one.
- `random`: every parent at least one child where there are enough rows, the rest by chance.
- `skewed`: every parent at least one child where there are enough rows, the rest mostly to a few parents.
- Two columns may refer to the same table (an order date and a ship date).
- **A table may refer to its own key** (an employee's manager): `to=` names the table itself, the role is `reference`, and `spread` is not given. The first row is the root and has no parent; every later row's parent is an earlier row, so there is no circle. A share in `empty` gives more roots.
- Tables that refer to each other in a circle (A to B, B to A) are refused.

**Keys.** A key of one column with the rule `sequence`, or `pattern` with `{n}`, is unique by itself. Any other key (also a composite one) is drawn without repeats from all the values its rules can give, and the rows are sorted by it; the table cannot have more rows than there are such values. In a composite key that holds a `sequence`, the other columns are filled by their rules.

**Empty.** `30%` leaves 30 of every 100 rows empty (rounded down, but at least one row and never every row). Not allowed for a key.

**A column for a security rule** is an ordinary column with `one of` and at least two values: both sides of the rule then have rows.

## An example

```text
# DUMMY DATA SPECIFICATION. Every value made from this file is invented: no value comes from a real system.
table,rows,column,type,role,rule,arguments,empty,source
dim_office,40,office_key,text,key,sequence,start=1; step=1; pattern=OFF-{n:03d},,shared design: table dim_office
dim_office,40,city,text,level,one of,values=Northport|Eastvale|Southmere,,
dim_office,40,state,text,level,determined by,column=city; map=Northport>Upper State|Eastvale>Upper State|Southmere>Lower State,,
dim_office,40,sales_region,text,attribute,one of,values=North|South,,the security rule filters on this column
fact_sales,5000,sale_id,text,key,sequence,pattern=S{n:06d},,
fact_sales,5000,office_key,text,reference,reference,to=dim_office.office_key,,
fact_sales,5000,amount,number,measure,decimal,min=1.00; max=2500.00; places=2,,
fact_sales,5000,promotion_code,text,attribute,one of,values=SPRING|SUMMER,70%,most sales have no promotion
```

## Running it

```text
python tools/kb.py dummy-data --area "<subject area>" [--rows-scale <n>] [--artifacts <folder>]
```

- `--area` is the subject area's name or the name of its folder.
- `--rows-scale 10` multiplies every row count (`0.5` halves it; never below one row). A table whose key cannot give that many distinct values gets as many rows as its key can give, and the output says so; references still resolve.
- The same specification always gives the same bytes, on every run and every platform: no clock is read, and each column's values depend only on the names of its table and column, its rule and the row count.
- Each file: UTF-8 without a byte-order mark, `\n` line ends, a header row, every field in double quotes, an empty value as `""`.
- A `dummy-*.csv` file in that folder whose table is no longer in the specification is removed, and the output names it. Nothing else is removed.
- The output lists the files with their row counts and ends with `dummy data: invented values, not from OBIEE`.

## Checks

**Before anything is written, the specification is checked, and every problem is listed with its line number:** the first line; the header; the number of cells; an unknown type, role, rule, argument, spread or part; a missing argument; a `one of` with no values, a value twice, or a value not of the column's type; weights that do not match the values; a row count that is not a whole number above 0, or differs between rows of one table; a column twice in a table; `min` above `max`; a date range the wrong way round; a date that does not exist; a rule that cannot fill the column's type; a reference to a table or column that is not in the specification, is not a key, is part of a composite key, or is of another type; tables that refer to each other in a circle; a key that may be empty, or whose rules cannot give as many distinct values as the table has rows; a `determined by` whose column is missing or whose map leaves out or adds a value; two tables that would be written to the same file.

**After the values are made and before they are written, the data is checked:** every key is unique (a composite key as a whole); every reference is to a value that exists; every hierarchy rolls up (a value of the followed column always has the same value here, and never none); no table is empty; no column that is never to be empty has an empty cell.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | The files were written. |
| 2 | Wrong usage, no specification at the place above, or the specification has problems. One `error:` line, then one line per problem as `line <n>: ...`. Nothing was written. |
| 3 | The data failed a check. One line per failure as `failed: ...`. Nothing was written, and files from an earlier run are left as they were. |
