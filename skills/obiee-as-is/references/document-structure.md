# As-is document: what each section holds

Read this once before you write the first section. It says how to word a section and what goes into the section for each kind of unit. Questions and observations are in `questions.md`, beside this page. The steps are in `../SKILL.md`.

## Who reads the document

Business owners, report authors and data engineers who will never open OBIEE. They will confirm the document, and other people will build tables from it. So: short sentences, plain words, reference material in tables. A wrong sentence that reads well is the worst thing you can write; "not recorded" plus an open question is always acceptable.

## Words to use

| The printout says | Write |
|---|---|
| logical table | business table |
| presentation table / column | table / field that report authors see |
| logical table source | source |
| physical table / column | database table / column |
| aggregation rule | how it is summarised |
| dimension, level | drill path, level |
| session variable | a value set per user at login |
| repository variable | a value set once for the whole system |
| init block | the query that sets the value |

Give the OBIEE name once in quotes where a reader may need to look it up.

## What must be in a section

The printout is what `python tools/kb.py unit <unit-id> --area "<area>"` prints: three lines about the unit, then blocks. Each block starts with a `## ` line that says what the block holds, sometimes followed by a line of explanation; then its lines, each starting with `- `, with the lines that belong to an item indented under it. A value is printed as `name: value`, the values of a line separated by semicolons.

1. **Lines marked `REQUIRED`.** The printout ends a line with `REQUIRED` when it states a row the document must cover, and its third line gives their number. The marker of each such line must be in your section. If you truly have nothing to say about one, list it under Not described with a reason instead. Do not copy the word `REQUIRED` into the document.
2. **Every item of the printout.** An item is a line that starts with `- ` at the left margin: one source, table, column, key, join, drill path, variable, rule or report, or one statement about counts or about where the data came from. Each appears in the section, with what its indented lines say, at least as a row of a table or an entry of a list. There is no block of a printout that goes only to your notes. Count: when the printout says "not shown to report authors in this subject area: 7" or "levels: 5", your table has 7 rows or 5 rows.
3. **Logic, exactly.** Anything the printout shows between backticks or fence lines, other than a mapping that is one database column (below), is logic: a formula, a rule, a filter, a query, a join condition, a default value. Quote it exactly.

The indented lines "feeds presentation column" (lineage) repeat the mapping lines above them. You need not restate them.

**An empty block keeps its heading.** When the layout below names a block and the printout has nothing for it, write the heading and one sentence: "This table has no measures." "This source reads one table, so it makes no join." The same everywhere, so that a reader never wonders whether a block was forgotten.

**Saying that something is absent.** Two cases, two fixed forms:

- The printout says so ("priority group: not recorded", "nullable: not stated", "Keys: not recorded"). Repeat the printout's words, with that line's marker if it has one. Never sharpen them: "not stated" does not become "not null", "not recorded" does not become "none".
- The printout has nothing at all for a thing the layout names (a source with no content filter; a database table with no line for its object name or query). Then the absence itself must be stated, in this form and with no marker: "No content filter is recorded for this source." "No object name in the database is recorded for this table." Such a sentence is required, and the review does not treat it as unsupported.

## Backticks and fences are for exact quotes only

`check-doc` compares every text you put between backticks or between fence lines with the units' printouts, character for character, and fails the document if the text is not there. So:

- Use backticks, or a fenced block, only for text copied from the printout: a formula, a query, a condition, a value, a name the printout prints. The printout shows source text between back quotes or fence lines; copy from there. Copy every character, including spaces, quotation marks and letter case. A piece of a longer text is fine if the piece is exact.
- Put a quote in backticks in the sentence; if it is longer than about 80 characters, spans lines, or contains `|`, put it in a fenced block directly under the sentence or table, with the marker on the sentence that introduces it.
- Never put your own words between backticks: not a file name, not a path, not a query you suggest, not a made-up example, not a word you want to stress. Write them as ordinary text; use bold for stress. This holds in every part, the questions included.
- **A mapping that is one database column** is the one thing you may reword. When the printout says a column "is mapped from" a text that is nothing but one database column, such as "xe".""."SAMPLESALES"."EMPLOYEE"."EMP_ID" (the printout then names that same column after "physical column"), write it as EMPLOYEE.EMP_ID, without backticks, with the line's marker. A mapping with anything more in it (a number, an operator, a function, a second column) is logic: quote it exactly.

## Citations

- A statement of fact ends with the marker of the printout line it came from. Copy the marker from the printout, character for character, brackets included. Never type one from memory and never build one from a name.
- **A fact on a line with no marker of its own** is cited with the marker of the item it belongs to: the nearest line above it, less indented, that carries a marker. If no line above carries a marker, the fact has none: say where it came from in words, "(counted)" or "(listed in the unit without a row identifier)".
- In a unit's section, cite only markers of that unit's printout. What needs a marker from another unit is an observation across sections (`questions.md`). To send the reader to another unit's facts, name its section: "see the section Database table EMPLOYEE".
- In a table, the last column is `Evidence` and holds the markers for that row.
- A line or block the printout marks "no row identifier" (counts, the manifest, errors, unread content, a variable name the repository does not define, the pointers of a database table to its sources and joins) is stated without a marker.
- A statement that rests on a user's answer ends with `[answer:Q<n>]` and no Knowledge Base marker, so nobody takes it for something OBIEE recorded. One that rests on the resolution of a closed finding ends with `[finding:F<n>]` in the same way.
- Outside a citation, never write the four characters that open a Knowledge Base marker. When you explain the document to its reader, say "the markers in square brackets".

## What you may and may not say

- You may restate logic in plain words when the restatement is mechanical: a column multiplied by 0.76 is "the database column REVENUE multiplied by 0.76". Keep the exact text beside it. Do not say what a formula, query or condition does when it runs ("returns one row", "is always true, so every row is paired"): the printout gives the text, not its effect.
- You may not supply a business meaning, a purpose, a reason or what a user sees. A name is only a name. If the meaning matters, ask an open question.
- A level of detail names levels of drill paths ("Dim Time Detail"). Quote it and name the levels; do not turn a level's name into "day" or "month".
- Copy the printout's totals; do not add amounts up yourself. Counting the rows of a list you have just written is fine.
- A sentence about how OBIEE behaves in general is not a fact about this system. Use one only where the reader cannot follow without it, start it with "In OBIEE generally," and give it no marker.
- Say nothing about Power BI, the new platform or how something should be rebuilt.
- Do not repeat a fact in two sections. Point to the other section by its heading.

## Sections by kind of unit

Each section starts with a `## ` heading in plain words, with no number. Never use the headings `Open questions`, `Answered questions`, `Not described`, `Findings` or `Closed findings` for a section of your own.

**A unit printed in several parts.** One unit is one section and one part file. Only a unit whose printout is longer than 400 lines comes in parts (the list of units shows `parts` greater than 1, and the printout's second line says so). Then each printed part gets its own part file, `<nnn>-<unit-id>-p<n>.md`, written from that part of the printout alone. In the document they read as one section: part 1 starts with the `## ` heading and the opening sentences; a later part has no `## ` heading and no introduction, and starts directly with the `### ` heading of the block it holds. If it continues a block the part before it ended in (the printout says "continued from the part before", and your notes say where that part stopped), the heading is the same with "(continued)". There is one `### Points to note`, in the last part: an earlier part puts its points into the notes as `- Point to note: …` with their markers, and the last part gathers them with its own.

### overview — `## What report authors see`

The subject area and the business model behind it; other names it has; the measure OBIEE uses when a query names none; a table of the tables report authors see (Table | Fields | Business table behind it | Evidence); any displayed name that is a formula, quoted exactly; the counts, copied, including the database tables, their columns and their keys; the estate-wide items that are not in this subject area.

Then `### What was examined`, from the printout's last block: which halves of the estate were extracted, when, and what the printout says was therefore not examined. Say only what the printout says: if it says reports and dashboards were not examined, say that of reports and dashboards, and do not extend it to saved filters or anything else. Beside a count of 0, repeat the printout's statement about that thing if it makes one.

### logical_table — `## <table name>`

Follow the printout's blocks, in order. A column the printout calls "MEASURE" is a measure; one it calls "not a measure" is a field.

- **Opening**, from the block "The logical table": what the table is, how many columns, measures and sources, as its line counts them.
- **`### Keys`**: Key | Primary key (as recorded) | Fields | Evidence.
- **`### Measures`**: Measure | How it is summarised (the rule, exactly) | Can be typed into (yes when the line says writeable: true; no when it does not, because the printout leaves writeable out only when the repository says false) | In sources (n of m, and their names) | Evidence. A measure calculated from other fields gets its formula, exactly, under the table. Where the name report authors see differs from the business table's name, give both.
- **`### Fields`**: Field | In sources (n of m, and their names) | Evidence. A field with a formula gets it, exactly, under the table.
- **`### Measures and fields report authors do not see`**: the columns whose line says "shown to report authors: NO", in the same two layouts.
- **`### Where the data comes from`**, and for each source a `#### Source "<name>"` holding, in this order:
  - active or not; priority group as recorded; level of detail (grain), exactly; what the printout says about a parent-child hierarchy, if anything;
  - the content filter, exactly, or the sentence that none is recorded;
  - the database tables it reads: Database table | Schema | Type | Evidence, each with "see the section Database table <name>";
  - the joins between them, one row per line of the printout that starts "joins:" (a join is listed once under each of its two tables; keep both rows): Listed under | From | To | Join type | Cardinality | On | Evidence. Join type and cardinality are copied as printed;
  - the mapping: Field | Database column (as TABLE.COLUMN, or the exact text when it is logic) | Type, precision, nullable (the words in the printout's round brackets, copied) | Evidence.
- **`### Points to note`**: what a reader must not miss, each with its marker, for example a measure mapped with a multiplication in one source and without in another.

Left out for every table: the lineage lines. Writeable is stated for every measure, and for a field only when true. "Name set by hand" is stated only when the printout prints it.

### physical_table — `## Database table <NAME>`

This is the section the person who builds the new tables works from. Every column is a required row. Keep it a clean reference:

- **Opening**: where the table is (the containers, as printed) and its type in the printout's words; whether it is an alias, and of what; its description if the printout gives one; its object name in the database, or its query, exactly, or the sentence that none is recorded; any special role the printout states (for example the relationship table of a parent-child hierarchy, with the member, parent, distance and leaf columns it names); the printout's counts of columns, mapped and not mapped, and keys.
- **`### Columns`**, one row per column, in the printout's order, every value as the printout prints it; for a precision, scale or external name the line does not print, write "not recorded":

  | # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |

  Under Nullable write "true" or "not stated", exactly as the printout has it. Under the table add once: "Nullable: the export records this only when it is true. "Not stated" means the export does not carry it; it is not a statement that the column must be filled." Under Mapped by, the business table and field, or "not mapped".
- **`### Keys`**: Key | Columns | Evidence, and what the printout says about primary keys, in its words. If the printout says no key is recorded, repeat that.
- **`### Foreign keys and joins`**: one line per line of the printout, saying from which table and column to which, and "stated in full in the section How the tables relate". These lines only point; they carry no marker.
- **`### Read by`**: the sources that read the table, each with its business table, or the printout's sentence that none does.

### joins — `## How the tables relate`

Business-model joins: From | Rows (as printed) | To | Rows (as printed) | Join type | Evidence. Database joins: Kind | Name | From table (column; type, precision, nullable as printed) | To table (column; type, precision, nullable as printed) | Cardinality (as printed, or not recorded) | Evidence, with any join condition quoted exactly. Do not sum up or classify the cardinalities.

### hierarchies — `## Drill paths`

Per drill path: its kind in the printout's words (levels, or parent-child); the path in one line (the level names in the printout's order); then Level | Level above | Level(s) below | Key column | Keys (name; fields; primary and drill-down as recorded) | Member count as recorded | Shown to report authors as | Evidence; and whether report authors are offered it. For a parent-child drill path, state the relationship table and its member, parent, distance and leaf columns as the printout gives them, cite the drill path's own marker, and send the reader to that database table's section.

### variables — `## Values set per user or for the whole system`

Per variable the repository defines: which of the two kinds it is, its default exactly, the query that sets it exactly, and where the subject area uses it. Then Name | Used in, for the names that are used and not defined in the repository, saying exactly that. What a value holds at run time is not recorded: ask.

### security — `## Security`

Row filters first, each with the filter exactly and the source it restricts; or the sentence that none is recorded. Then Permission | On | Privilege package | Held by | Evidence. Then the roles, one per line as the printout gives them: display name, name in the repository, guid, the privilege package and query privilege each holds.

### reports — `## Reports built on this subject area`

Add the dashboard or folder name when there are several units. Per report: where it is, its calculated columns with formulas exactly, its filters and prompts. If the printout says reports were not examined, say so in its words.

### saved_filters — `## Saved filters`

Each saved filter with its conditions exactly.

### gaps — `## What the export did not capture`

Errors first, each one, naming the object, or the printout's sentence that there is none. Then the printout's totals, copied. Then one row per line of the last block: the kind of gap, the kind of object, and what was not read, named exactly as the printout names it (ComplexJoin@mdsid, Description#text), with the counts the printout gives. Say only that each was not read; never explain what an attribute or element might hold. No markers and no backticks are needed. To tie a gap to an earlier section you have only your notes: do it only where a note says so, name the section, and quote nothing from it.

## Worked example: a database table

````
## Database table EMP_PARENT_CHILD

EMP_PARENT_CHILD is a database table in xe.SAMPLESALES, type "none"; it is not an alias of another table. The repository lists 4 columns for it, 1 of them mapped by a field of this subject area, and 1 key [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD]. Its object in the database, for the database type DefaultMulDB, is `EMP_PARENT_CHILD` [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD.def.DefaultMulDB].

### Columns

| # | Column | Type | Precision | Scale | Nullable | External name | Mapped by | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | MEMBER_KEY | DOUBLE | 15 | not recorded | not stated | not recorded | not mapped | [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD.MEMBER_KEY] |
| 3 | DISTANCE | INT | not recorded | not recorded | not stated | not recorded | Dim Sales Rep, Distance | [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD.DISTANCE] |

### Keys

| Key | Columns | Evidence |
|---|---|---|
| EMP_PARENT_CHILD_Key | MEMBER_KEY | [kb:sampleapp::phys::xe.SAMPLESALES.EMP_PARENT_CHILD.key.EMP_PARENT_CHILD_Key] |

### Read by

The source "LTS Employee" of the business table Dim Sales Rep (listed in the unit without a row identifier).
````

Every row ends with markers copied from this unit's printout; only text the printout shows between back quotes stands between backticks; "not stated" and "not recorded" are kept as printed.

## The opening and the closing parts

**Opening (`000-summary.md`, written last from the notes file):**

```
Status: draft, not reviewed

# <Subject area> — the semantic model as it exists today

**What this is.** A plain-language description of the <Subject area> subject area in OBIEE: what report authors see, what each number is, how the tables relate, where the data comes from and what the database tables hold. It describes the existing system only.

**How to read it.** Statements of fact end with a marker in square brackets. The marker names the row of the Knowledge Base the statement came from, so any statement can be checked. A marker that starts with "answer" means the statement rests on an answer a person gave, not on OBIEE. Text shown as code is copied from OBIEE exactly. Where the export does not settle something, the text points to a numbered open question near the end; each says how to find the answer and has an empty answer line for you. The section Findings, before the questions, lists what the export shows and that possibly needs a decision before migrating; each says how to check and has an empty closing line for you.

| | |
|---|---|
| Subject area | <name> |
| Estate | <the estate the overview's note names> |
| Knowledge Base extracted | <the time the overview's note gives> |
| Reports and dashboards | <what the overview note says was examined> |

## The model in one page
```

Under "The model in one page", from the notes only: what the subject area holds (its tables and measures, in counts and names); a table of the database tables (Database table | Columns | Key | Read by), from the notes of the database-table units, so that it shows at a glance which tables have a key and which have none recorded; the three to five things a reader must know before relying on a number; what was not examined; how many findings and how many questions are open. Each statement of fact keeps the marker its note carries. Where the notes hold a `- Correction` line, the corrected statement counts and the note it supersedes does not.

**Closing parts**: `985-findings.md`, written after the last unit, and `986-closed-findings.md`; then, created at the start and filled as you go: `990-open-questions.md`, `991-answered-questions.md`, `992-not-described.md`, `993-questions-the-export-answered.md`. A line in Not described is `- ` + the row's marker + ` — ` + the reason, one row per line.

You need not put empty lines at the start or end of a part: the tool puts one empty line between two parts when it joins them.
