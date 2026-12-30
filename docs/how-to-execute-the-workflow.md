# How to execute the workflow

The steps for taking one OBIEE estate through the migration, in order, with the commands to run. Run every command from the project folder.

It covers every step, 0 to 12, each with what a dry run on a sample estate printed ("From the dry run"). The dry run's findings that are not fixed yet are kept with the project's source (`documents\implementation-artifacts\dry-run-2026-12-13.md`, not part of a release); where a step is affected, its "From the dry run" says so.

## The migration plan

Each part of OBIEE becomes one part of Power BI, built in this order, from the bottom up:

| OBIEE | Becomes in Power BI | Built by |
|---|---|---|
| **Physical layer** (the database tables OBIEE reads, their aliases, views defined by SQL in the repository) | **Gold**: tables (and, where needed, views) in the lakehouse | Data Engineering |
| **Logical tables** (the tables of the business model: facts and dimensions) | **Reporting views**: one per logical table, SQL over gold | The reporting team ("Write the views of a subject area") |
| **Business model** (how the logical tables join, measures and how they add up, hierarchies, security) | **Semantic model**: relationships, DAX measures, hierarchies, roles | The reporting team |
| **Presentation layer** (subject areas: the folders and field names users pick from) | **Also the semantic model**: field names as report authors see them, display folders | The reporting team |
| **Web catalog** (analyses and dashboards) | **Power BI reports and dashboards** | Report developers, after the semantic model is compared with OBIEE and signed off |

```
physical layer      -> gold (Data Engineering)
logical tables      -> reporting views
business model      -> semantic model (relationships, measures, hierarchies, security)
presentation layer  -> semantic model (field names, display folders)
web catalog         -> Power BI reports and dashboards
```

The first three layers are the OBIEE repository (the RPD); the web catalog is the other half of the export. Each step below builds on the one before: the Knowledge Base (steps 2 to 3a) describes OBIEE, the gold names (step 4) connect it to gold, and only then are the views, the semantic model and the dashboards written.

## Before you start

The steps are run on Windows, in a Command Prompt opened in the project folder.

| You need | Version | Check with |
|---|---|---|
| Java (a runtime is enough) | **11 or later** | `java -version` |
| Python | 3.8 or later, with nothing added to it | `python --version` |

Nothing else is installed: no library, no package manager.

The jars are already built and are in the project's `build\` folder (`build\obi2pbi.jar`). You do not build anything.

The commands in this guide are for the Windows Command Prompt.

## The team's rules: custom_instructions

The AI agents follow the team's own rules, written once in `custom_instructions\`. People write these files; an agent changes one only when asked. They are where the team decides **how** the new world is built, so that the agents do not decide it view by view or design by design.

| File | Read by | Holds |
|---|---|---|
| `create-logical-layer.md` | "Write the views" (step 5) and the review of a view | Every rule of the reporting views: what a view is, where it is created, the names of views and their columns, and any section the team adds (a schema to create them in, say) |
| `to-be-design.md` | "Design a subject area", "Design a tab", their reviews | Scope, old and new names, **what goes to Data Engineering** (the heavy-logic rules), types, target platform |
| `semantic-layer.md` | The design, the build, their reviews | Build settings (SQL of the views, schemas, storage mode, server), the names in the semantic model, the team's modelling conventions, deployment |

- A rule that says `Not set yet` is not applied: the default written after it holds, and the agent says so once.
- **A question that comes back again and again is best answered once, as a rule here:** the next views and designs then apply it instead of asking it.
- A changed rule applies to what is written, or written again, after the change.
- The as-is document (step 6) does not read them: it describes OBIEE as it is, not as it will be.

## Step 0. Get the export out of OBIEE

This is done once, by someone with access to the OBIEE server or its BI client tools (usually the OBIEE administrator). Both parts must come from the **same OBIEE system**, and at about the same time.

Note down the **OBIEE version** the export comes from. A different version shows up as extra entries in the "not read" list, so it helps to know what to expect.

### 0a. The repository (RPD) as MDS XML

OBIEE keeps the repository in one binary `.rpd` file, which the jar cannot read. It must be saved as **MDS XML**: one XML file per object. Use either of these two ways.

**Option 1: Administration Tool**

1. Open the Oracle BI Administration Tool.
2. Open the repository **offline**: File → Open → Offline, and choose the `.rpd` file. Save As MDS XML is not offered while the repository is open online.
3. Enter the repository password.
4. File → Save As → **MDS XML Documents**.
5. Choose an empty output folder, for example `C:\obiee-export\rpd`.

**Option 2: command line (`biserverxmlgen`)**

The tool ships with the OBIEE server and the BI client tools, usually under `ORACLE_HOME\bi\bifoundation\server\bin`.

```
biserverxmlgen -R <repository>.rpd -D C:\obiee-export\rpd -M -8
```

| Flag | Meaning |
|---|---|
| `-R` | The source `.rpd` file |
| `-D` | The output **folder**. This is what gives one file per object |
| `-M` | MDS XML format |
| `-8` | UTF-8 output |

- **Use `-M` and `-D` together.** Either one alone gives a single large file in a format the jar does not read.
- **Never add `-Q`.** It leaves out every security object without warning, so the roles and row-level filters are lost.
- **Leave out `-P`.** Let the tool ask for the password, so that it does not end up in the command history.

**Check the result:** the output folder holds `oracle\bi\server\base\`, with one subfolder per object type (`PhysicalTable`, `LogicalTable`, `PresentationCatalog` and so on), each full of `.xml` files.

### 0b. The Web Catalog

The catalog needs no conversion. Use any of these three ways:

- **Copy the catalog folder from the server as it is.** It is under the BI domain, in the catalog's root folder, which holds `shared\` and `users\`.
- **Archive it with `runcat`** (`runcat.cmd` on Windows, `runcat.sh` on Linux, under `DOMAIN_HOME\bitools\bin`), copy the archive across and **unpack it**.
- **Download it with `tools\get_catalog.py`**, when you have a BI login but no access to the server's files. See below.

Copy everything: catalog objects are files with no extension, mixed in with images and templates, and the jar sorts out which files are catalog objects.

**Check the result:** the folder holds `shared\` (and `users\`), with subfolders of reports and dashboards.

**The folder names look odd, and that is right.** OBIEE encodes names on disk: `%2e` is a dot, `+` is a space, and other characters are written as `%` with their code (`co%6dponents` is "components"). So `01%2e+quickstart` is the folder "01. quickstart". Do not rename anything: the jar decodes the names, and the Knowledge Base holds the real ones.

### If you have no access to the server: download the catalog

`tools\get_catalog.py` downloads the catalog through OBIEE's own web service. It needs a BI login that can read the reports and dashboards, Python 3.8 or later, and nothing else. It only reads: nothing in OBIEE is changed.

```
python tools\get_catalog.py --url http://host:port --user NAME --out knowledge\input\catalog
```

- `--url` is the address you open OBIEE with, up to the port (`https://bi.company.com:9502`). Use `https` if the server has it: with `http` the password travels unencrypted.
- `--user` is your BI user name. The password is asked for when the script runs, and is not shown or stored.
- `--out` is a new or empty folder. Give `knowledge\input\catalog` and step 1.2 is already done; or give `C:\obiee-export\catalog` and copy it in step 1.

It prints its progress every 25 folders and ends with a line such as `212 folders read, 1840 objects saved in ...`.

| Option | When to use it |
|---|---|
| `--path "/shared/Sales"` | To download one folder only. It keeps its place in the tree |
| `--wsdl v6` | When the script cannot start on an older OBIEE (the default is `v7`) |
| `--ca-file company.pem` | When `https` uses your company's own certificate authority |
| `--timeout 300` | When a slow server does not answer within 120 seconds |

Things to know:

- **It reads `/shared` only**, not `users\`: the personal folders are not downloaded.
- **The output holds what is inside `shared`, without a `shared` folder.** The jar reads either form.
- **What could not be read is listed in `<out>-problems.csv`**, next to the output folder (`knowledge\input\catalog-problems.csv`). Images and other binary files are always in it ("no text came back"), and so is anything your login has no permission to read. Look through it once: an object missing here is missing from the Knowledge Base.
- **Single sign-on:** if OBIEE sends the script to a sign-on page, it stops and says so. Ask the administrator for the address that goes to OBIEE directly.
- **The names are encoded the same way as on the server** (see above).

### If all you can get is a BAR file

A BAR (BI archive) is a zip that holds both parts from one system, so they are sure to match. Unzip it, then:

| Inside the BAR | What to do |
|---|---|
| `content\catalog\` | Use it as it is: this is the Web Catalog |
| `datamodel\rpd\default.rpd` | Still binary. Save it as MDS XML as in 0a |

### What you have at the end of step 0

```
C:\obiee-export\
    rpd\
        oracle\bi\server\base\<ObjectType>\*.xml
    catalog\
        shared\...
        users\...
```

## Starting again with another export

The project holds one estate at a time. To load a new or newer export, first empty the project of the old one, so that no file of the old export is read with the new:

```
python tools\kb.py reset
python tools\kb.py reset --yes
```

The first only lists what would be deleted; the second deletes it: the export in `knowledge\input\rpd\` and `knowledge\input\catalog\` (the two notes stay), the Knowledge Base in `knowledge\full\` and the subject areas' databases in `knowledge\areas\`. It keeps `knowledge\schema.md`, `custom_instructions\` and `artifacts\`.

`artifacts\` holds people's work on the old estate: answers to questions, reviews, gold names from Data Engineering. Delete it only when starting a different estate, after keeping a copy: add `--artifacts` (`reset --artifacts`, then `reset --yes --artifacts`).

Then go on with step 1. For a first export into a new project, skip this.

## Step 1. Copy the export into the input folder

The project already has the input folder, with two empty subfolders (each holds only a note, `PUT-THE-EXPORT-HERE.md`):

```
knowledge\input\rpd\
knowledge\input\catalog\
```

Copy each part of step 0 into its own subfolder, **as it is**: do not rearrange anything inside it.

1. **Repository:** copy the `oracle` folder from `C:\obiee-export\rpd\` into `knowledge\input\rpd\`.
   ```
   xcopy /E /I C:\obiee-export\rpd\oracle knowledge\input\rpd\oracle
   ```
2. **Web Catalog:** copy everything in `C:\obiee-export\catalog\` (`shared`, `users` …) into `knowledge\input\catalog\`. Skip this if `get_catalog.py` already downloaded it there (step 0b).
   ```
   xcopy /E /I C:\obiee-export\catalog knowledge\input\catalog
   ```
3. **Check:**
   ```
   knowledge\input\
       rpd\
           oracle\bi\server\base\<ObjectType>\*.xml
       catalog\
           shared\...
           users\...
   ```

**No export yet?** A release holds a tiny hand-made one, both parts, in `samples\example-export\` (its `README.md` says what it is):

```
xcopy /E /I samples\example-export\rpd knowledge\input\rpd
xcopy /E /I samples\example-export\catalog knowledge\input\catalog
```

If your release also has a `sample-export\` folder, that is a full-size sample: copy its `rpd` and `catalog` the same way instead.

For the dry run on the sample estate `bi-analytics-2013` (a repository, no catalog), only step 1.1 applies, from the project's own copy:

```
xcopy /E /I estates\bi-analytics-2013\rpd\oracle knowledge\input\rpd\oracle
```

What the input folder looks like when it is filled (the dry run: the `bi-analytics-2013` repository and the sample Web Catalog):

![The filled input folder: catalog folders with encoded names, and rpd/oracle/bi/server/base with one folder per object type](images/input-folder-filled.png)

The sample catalog holds the contents of `shared\` directly (`01%2e+quickstart`, `custom` …), without the `shared` folder itself. The jar reads either.

### Why the folders matter

- **Repository: the layout must be exactly `rpd\oracle\bi\server\base\<ObjectType>\*.xml`.** That is how Oracle writes it, and the XML files point at each other by that path. The name of the folder is taken as the object type, and only `.xml` files one level below `base\` are read. A file in a deeper folder, or without the `.xml` ending, is not read. It is not lost silently either: it is listed in `knowledge\full\csv\unparsed.csv` as `undiscovered_file`.
- **Catalog: every file under `catalog\` is tried, at any depth.** Catalog objects have no file extension. A file that is not a catalog object (an image, a template) is listed in `unparsed.csv` as `not_a_catalog_object`, never as an error.

### Things to know

- **Either part may be missing, but not both.** Without a catalog there are no dashboards, tabs or reports to migrate, only the subject areas. Without a repository there are no subject areas.
- **Put the two parts together only if they come from the same OBIEE system.** Being in the same input folder is the only thing that links a catalog to a repository.
- Leave the two `PUT-THE-EXPORT-HERE.md` notes where they are. The extractor ignores them.
- Nothing you copy into `knowledge\input\` is committed to git.

## Step 2. Generate the Knowledge Base

```
java -jar build\obi2pbi.jar extract knowledge\input --out knowledge\full\csv
python tools\kb.py load
```

No name is asked for: a project holds one estate, so the jar names it `estate`. That name begins every row identifier the documents cite.

### What this means

The **Knowledge Base** is everything the OBIEE export holds, turned into plain tables that the tools and agents can read. No later step reads the XML or the catalog again: they all work from the Knowledge Base.

1. **`extract` (Java)** reads every file of the export and writes one CSV file per kind of thing to `knowledge/full/csv/`. Examples are physical tables and columns, logical tables, columns and their formulas, joins, hierarchies, subject areas, variables, security rules, dashboards, reports, and the link from each report column back to the repository (`report_lineage.csv`). Every row gets an identifier starting with the estate name, so that any statement in a document can point to the row it came from. It also writes files that say how complete the read was:

   | File | Says |
   |---|---|
   | `manifest.csv` | The estate name, when it was extracted, and which parts (repository, catalog) were present |
   | `coverage.csv` | How many objects of each type were read or skipped |
   | `unparsed.csv` | What was found but not modelled (a gap, not an error) |
   | `errors.csv` | What could not be read. Read it before relying on the Knowledge Base |

2. **`load` (Python)** puts those CSV files into one SQLite database, `knowledge/full/kb.sqlite`, which every later command queries. `knowledge/schema.md` describes its tables, their columns and the links between them.

You never edit anything under `knowledge/full/`. To change it, fix the export and run step 2 again: the output is replaced each time.

### What it prints

From the dry run (the `bi-analytics-2013` repository and the sample Web Catalog):

```
estate:   estate (rpd + catalog)
parsed:   20379 objects
skipped:  2778 objects
gaps:     1398 not modelled  -> knowledge/full/csv/unparsed.csv
errors:   1186                 -> knowledge/full/csv/errors.csv
written:  knowledge/full/csv
loaded:   knowledge/full/kb.sqlite
size:     131547136 bytes
tables:   51, with 79357 rows
lists:    22 list columns, each also as a table <table>__<column>
schema:   knowledge/schema.md
next:     python tools/kb.py sql "SELECT [table], rows FROM kb_tables WHERE kind = 'table' AND rows > 0"
```

The first six lines are from `extract`, the rest from `load`.

| Line | Means |
|---|---|
| `estate:` | The estate's name and the parts that were read: `(rpd)`, `(catalog)` or `(rpd + catalog)` |
| `parsed:` | Objects read into the Knowledge Base. A part of an object (a column, a level) counts as one of its own, so this is more than the number of files |
| `skipped:` | Objects seen but deliberately not taken (for a catalog, also each reference that did not resolve) |
| `gaps:` | Things found but not modelled, listed in `unparsed.csv`: files that are not catalog objects (images, templates), and XML parts the jar does not read yet. BI Publisher reports and data models are out of scope: each is one gap, kind `out_of_scope` (79 reports and 118 data models in the dry run), and `stocktake` counts them. Gaps are not errors |
| `errors:` | Things that could not be read, listed in `errors.csv`. In the dry run 1185 are `unresolved_reference` (a dashboard page points to a catalog object that is not in the copy) and 1 is `duplicate_identifier` (two roles with the same name in the repository). They are recorded, not repaired |
| `loaded:`, `tables:` | The database every later step reads, and how much it holds |
| `schema:` | The description of every table and column, for people and for the agents |

| Exit code | Meaning | What to do |
|---|---|---|
| 0 | Written, no errors | Go on |
| 3 | Written, and problems recorded in `errors.csv` | Note how many and go on. The documents state the ones that matter |
| 2 | Nothing written: a wrong path or name | Read the message, fix that one thing, and run again |

In the agent: this is Kattappa's menu item "OBIEE migration: Create the Knowledge Base". It runs the same two commands.

## Step 3. Prepare the subject areas

```
python tools\kb.py slice --all
```

To cut one subject area only, name it exactly as `areas` lists it:

```
python tools\kb.py slice --area "SH - SALES"
```

### What it prints

From the dry run: one pair of lines per subject area, 18 in all. `slice:` gives the subject area's exact name and its database; `rows:` how many rows of the Knowledge Base it holds.

```
slice: "Anton_Tserakhau" -> knowledge/areas/anton-tserakhau.sqlite
rows:  951
slice: "DW_STAR" -> knowledge/areas/dw-star.sqlite
rows:  609
slice: "SH - SALES" -> knowledge/areas/sh-sales.sqlite
rows:  703
slice: "VY-Actual" -> knowledge/areas/vy-actual.sqlite
rows:  344
...
```

### What this means

A **subject area** is what OBIEE users pick from when they build a report: a named set of tables and columns, for example "SH - SALES". Each one draws on only part of the repository. Every later step works on one subject area at a time, so the Knowledge Base is cut into one piece per subject area.

1. **`slice --all`** writes, for each subject area, a small database `knowledge\areas\<name>.sqlite` holding only what that subject area uses: its presentation tables and columns, the logical tables, columns and formulas behind them, their sources and joins, the database tables and columns those read, the hierarchies, variables and security rules that apply, and the dashboards and reports that use it. It prints each subject area with its rows. You never run it again yourself: a slice is cut again by itself whenever the Knowledge Base changes.
2. **`areas`** (optional) shows the list again at any time, and writes nothing: each subject area's exact name, its folder name (`sh-sales`, used under `artifacts\subject-areas\`), how many columns and measures it has, and whether its slice is current. Use it when you need a subject area's exact name, or to compare their sizes:
   ```
   python tools\kb.py areas
   ```

Every later step names a subject area by its exact name, as `slice` printed it. Choose the subject area to migrate first. In the agent, this is Kattappa's "OBIEE migration: Prepare the subject areas".

## Step 3a. Write the table-lineage sheets

```
python tools\kb.py table-lineage --all
```

To write one subject area's sheet only:

```
python tools\kb.py table-lineage --area "SH - SALES"
```

### What this means

The **table-lineage sheet** shows, table by table, how what users see reaches the database: one row per chain

> subject area → presentation table → logical table → logical table source → physical table (alias) → physical table (original) → intermediate view → final table

| Column | Means |
|---|---|
| `subject_area`, `presentation_table` | What users pick from in OBIEE |
| `logical_table`, `logical_table_source` | The business model table behind it, and the source that maps it to the database |
| `physical_table_alias` | When the source reads an alias (another name for a table), the alias; otherwise empty |
| `physical_table_original` | The database table as the repository knows it, as `<database>.<schema>.<table>` |
| `intermediate_view` | When that table is defined in the repository by SQL (an opaque view), its name; otherwise empty |
| `final_table` | The table's name in the database, or, for an opaque view, its SQL as written |
| `comment` | Always empty: for your own notes |

It writes, in folders of their own beside the Knowledge Base's CSV files and databases:

- `knowledge\full\derived\table-lineage.csv`: the whole estate.
- `knowledge\areas\derived\<folder>.table-lineage.csv`: one per subject area, with that subject area's rows only.

The sheet is worked out from the Knowledge Base each time, so it is a file, not part of the database: run the command again after the Knowledge Base changes. Open it in a spreadsheet as text: some cells hold SQL over several lines.

### What it prints

From the dry run:

```
estate:  knowledge/full/derived/table-lineage.csv (140 rows)
area:    knowledge/areas/derived/anton-tserakhau.table-lineage.csv (7 rows)
area:    knowledge/areas/derived/anton-tserakhau-sh.table-lineage.csv (8 rows)
...
area:    knowledge/areas/derived/sh-sales.table-lineage.csv (7 rows)
...
```

### What you have now

| Folder or file | What it is | Written by |
|---|---|---|
| `knowledge\input\` | The OBIEE export, as you copied it | You (step 1) |
| `knowledge\full\csv\` | The full Knowledge Base, one CSV file per table, plus `errors.csv` and `unparsed.csv` | `extract` (step 2) |
| `knowledge\full\kb.sqlite` | The full Knowledge Base as one database: every table of the estate | `load` (step 2) |
| `knowledge\areas\<subject area>.sqlite` | One database per subject area: **the same tables** as the full one, with only the rows that subject area needs | `slice` (step 3) |
| `knowledge\full\derived\`, `knowledge\areas\derived\` | Sheets worked out from the Knowledge Base (the table-lineage sheets), kept apart from its own files | `table-lineage` (step 3a) |
| `knowledge\schema.md` | The description of the tables: what each table and column means, how the tables link, and the watch-outs | `load` (step 2) |

The `knowledge` folder after step 3 in the dry run: one database per subject area under `areas`, the full Knowledge Base under `full`, and `schema.md`:

![The knowledge folder after step 3: areas with 18 subject-area databases, full with csv and kb.sqlite, input, and schema.md](images/knowledge-folder-after-step-3.png)

Never edit anything under `knowledge\full\` or `knowledge\areas\`: run the step again instead.

**To see the structure, read `knowledge\schema.md`.** It is the same for the full database and for every subject area's database, because they have the same tables. It groups the tables by layer (the database layer, the business model, what users see, variables, security, the Web Catalog, the extraction), with a diagram of how they link.

**To look at the contents**, query either database with the tool. Every table has a row in `kb_tables` with its row count:

```
python tools\kb.py sql "SELECT [table], rows FROM kb_tables WHERE kind = 'table' AND rows > 0"
python tools\kb.py sql --area "SH - SALES" "SELECT [table], rows FROM kb_tables WHERE kind = 'table' AND rows > 0"
```

The first reads the full database, the second one subject area's. Any SQLite viewer (for example DB Browser for SQLite) also opens the `.sqlite` files, read-only.

## Step 4. The list of gold names, for Data Engineering

```
python tools\kb.py gold-names --all
```

To write one subject area's list only:

```
python tools\kb.py gold-names --area "SH - SALES"
```

### What this means

In Power BI, the reports read a semantic model, the model reads **reporting views**, and the views read the **gold layer**: copies of the database tables OBIEE reads today, loaded by Data Engineering under names of their own. Before any view can be written, we need to know the gold name of every table and column.

`gold-names` writes, for each subject area, `artifacts\subject-areas\<folder>\gold-names.csv`: every database table and column the subject area reads, for Data Engineering to fill in.

| Column | Filled by | Means |
|---|---|---|
| `obiee_schema`, `obiee_table`, `obiee_column` | the tool | The database table and column as OBIEE reads them today. A table's own row has an empty `obiee_column` |
| `used_by_tab` | the tool | Whether a dashboard tab (a page of an OBIEE dashboard) uses it, through a report placed on it: `yes`; `no` (in the subject area, so users can pick it in their own reports, but no dashboard shows it); `gone` (no longer in the subject area; kept so a gold name already filled in is not lost). The whole subject area is migrated, but `yes` rows come first: they hold up a dashboard |
| `gold_table` | **Data Engineering** | The gold table's name, on the table's own row |
| `gold_column` | **Data Engineering** | The gold column's name, on each column's row |

**Each table has a row of its own, with `obiee_column` empty**, followed by one row per column. The empty cell is not missing data: it marks the table's row. Data Engineering fills in `gold_table` there, once per table, and `gold_column` on each column's row (`gold_table` may stay empty on a column's row: it is taken from the table's row). From the dry run:

```
obiee_schema                          obiee_table   obiee_column    used_by_tab  gold_table              gold_column
Uladzislau_Dodu_star_schema.DW_STAR   DIM_AR_PORTS                  no           <the gold table's name>
Uladzislau_Dodu_star_schema.DW_STAR   DIM_AR_PORTS  CONTACT_PERSON  no                                   <its gold name>
Uladzislau_Dodu_star_schema.DW_STAR   DIM_AR_PORTS  CONTACT_TEL     no                                   <its gold name>
```

So `gold names missing` counts the table rows and the column rows still empty: for `DW_STAR`, 9 tables and 81 columns, 90.

- **Running it again is safe:** every name already filled in is kept, new rows are added. A gold name given in one subject area's file is copied into the others that read the same table.
- **Send the files to Data Engineering.** A view whose gold names are missing is not written: it waits (it is "blocked") until they are filled in.

### What it prints

From the dry run: one line per subject area, with its tables and columns and how many gold names are still to be filled in. A `note:` line says a subject area's database was cut again first because the Knowledge Base had changed; that happens by itself.

```
artifacts/subject-areas/anton-tserakhau/gold-names.csv: 14 tables, 176 columns (0 of them used by a tab); gold names missing: 190; copied from other subject areas: 0; gone: 0
note: the Slice of "Anton_Tserakhau_SH" was older than the Knowledge Base or the scope queries; cut it again (738 rows) into knowledge/areas/anton-tserakhau-sh.sqlite.
artifacts/subject-areas/anton-tserakhau-sh/gold-names.csv: 8 tables, 123 columns (0 of them used by a tab); gold names missing: 131; copied from other subject areas: 0; gone: 0
...
artifacts/subject-areas/sh-sales/gold-names.csv: 7 tables, 117 columns (0 of them used by a tab); gold names missing: 124; copied from other subject areas: 0; gone: 0
...
```

`gold names missing` is the table rows plus the column rows still empty. `note:` lines are information, not errors: a subject area's database was cut again first. The command reports a real problem only as `conflicts: <n>` (two files give different gold names for the same table or column; exit code 3) or `error: ...` (exit code 2). `used by a tab` counts what the dashboards use; it is 0 in the dry run because its catalog comes from another OBIEE system. `copied from other subject areas` counts names filled in by Data Engineering in another subject area's file for the same table or column.

### When Data Engineering has filled in a file

Run the command again. It checks the file and copies every name into the other subject areas that read the same tables. In the dry run, `SH - SALES` was filled in with stand-in names (table `SALES` as `gold_sh.sales`, column `AMOUNT_SOLD` as `amount_sold`), and `SH - COSTS`, which reads four of the same tables, got them by itself:

```
artifacts/subject-areas/sh-sales/gold-names.csv: 7 tables, 117 columns (0 of them used by a tab); gold names missing: 0; copied from other subject areas: 0; gone: 0
artifacts/subject-areas/sh-costs/gold-names.csv: 5 tables, 83 columns (0 of them used by a tab); gold names missing: 7; copied from other subject areas: 81; gone: 0
```

Only `SH - COSTS`'s own table, `COSTS`, is left for Data Engineering. A subject area whose `gold names missing` is 0 is ready for its views to be written.

### What to tell Data Engineering

Three kinds of row need a word of explanation, because OBIEE lists them as tables though they are not all tables in the database. The table-lineage sheet (step 3a) tells them apart:

- **An alias** (another name OBIEE gives a table, for example `Dishes` for `DIM_DISHES`): the table-lineage sheet shows it in `physical_table_alias`, with the table it stands for in `physical_table_original`. Its gold name is the original's.
- **An opaque view** (a table OBIEE defines by SQL of its own; it does not exist in the database): the table-lineage sheet shows its name in `intermediate_view` and its SQL in `final_table`. It needs no gold name of its own: fill in the gold names of the tables its SQL reads. Whether its logic is rewritten in the reporting view or built into gold by Data Engineering is decided when the views are written, by the team's rules in `custom_instructions\to-be-design.md` ("What goes to Data Engineering").
- **A view in your database**: to OBIEE it is an ordinary table, so only Data Engineering can tell. Ask them: "Is any of these tables a view in your database?" For each, they either load its result as a gold table or build it again in gold, and fill in its gold name.

### No AI so far

Everything up to here is done by programs, not by AI: the jar, `load`, `slice`, `table-lineage`, `gold-names` (and `stocktake`, `reset`). The same export always gives the same files, and every row can be traced back to the export. The agents can run these steps for you (Kattappa's "Create the Knowledge Base" and "Prepare the subject areas"); they then only type the commands and report what they printed.

The first step where AI writes something is **"Write the views of a subject area"**, after Data Engineering has filled in the gold names. From there on, everything the AI writes starts as a draft: it is checked by the tools, reviewed by a second agent in a fresh context, and, for the views, proven by comparing their data with OBIEE's.

## Step 5. Write the views of a subject area: the AI agents come in

Up to here, programs did everything. From this step on, **AI agents** do the writing, and people answer their questions and review what they wrote. The views are written by **Sivagami**, the architect.

Who the agents are, and what each one's menu offers: [The agents](agents.md).

Start her in the AI tool of the project: in Claude Code type `/sivagami`; in GitHub Copilot choose the agent **Sivagami**. From her menu choose **"Write the views of a subject area"**, and give the subject area:

```
Write the views for SH - SALES
```

### What this means

Each OBIEE logical table becomes one reporting view, SQL over gold (see "The migration plan" above). A view is written once and shared: two subject areas that use the same logical table read the same view. What if a subject area uses only a few of its columns? See [the FAQ](#faq-a-subject-area-uses-only-a-few-columns-of-a-shared-view).

**Sivagami does not write the views herself: she coordinates.** Each view is written by a helper of its own, in a fresh context, so that one view's work never mixes with another's. She runs **at most three helpers at once**, starts the next as one ends, checks each result on disk (never on the helper's word), and records progress. Then each written view is **reviewed by another helper**, one that did not write it.

### What she checks first

Everything she checks is for **the subject area you named** (here `SH - SALES`); other subject areas are not touched. Before any helper starts, she:

1. **lists the subject area's views:** `python tools\kb.py shared-views` lists every view of the estate, and she takes those whose subject areas include `SH - SALES` (one per logical table it uses), and says how many;
2. **checks the subject area's gold names:** `python tools\kb.py gold-names --area "SH - SALES"`; a view of it whose gold names are missing is not written, it is recorded as **blocked**, with the names Data Engineering must fill in;
3. **checks the rules its views will follow:** `custom_instructions\create-logical-layer.md` (the team's, the same for every subject area): if every rule says `Not set yet`, she says once that the defaults apply;
4. **reads what is already done for those views:** `artifacts\shared-views\views.progress.csv`, so a stopped run goes on where it was, and a view another subject area already wrote is not written again (it is shared).

### What she writes

Each view gets a folder of its own; nothing of a view is left at the top:

```
artifacts\shared-views\
  shared-views.csv, views.progress.csv
  vw_<name>\
    vw_<name>.md, vw_<name>.sql, vw_<name>.test.sql
    open-questions.md
    vw_<name>.md.review.csv, vw_<name>.md.check.csv
```

| File (in `vw_<name>\`) | Holds |
|---|---|
| `vw_<name>.md` | The description: the OBIEE logical table it replaces, each view column with the logical column and the gold column it comes from, the joins and the filter in words. Its first line is its status (`draft, not reviewed`, then `reviewed`) |
| `vw_<name>.sql` | The `CREATE VIEW` over gold, with comments saying where each part comes from in OBIEE |
| `vw_<name>.test.sql` | The data test: a query on OBIEE and the same question on the view, each counting the rows of every combination of columns, to compare their results |
| `open-questions.md` | The questions a person must answer, each under `Answer:` |
| `vw_<name>.md.review.csv` | The review's log: what the reviewer checked and found |
| `vw_<name>.md.check.csv` | The findings of the last `check-doc` |

Every view is also checked by a program (`python tools\kb.py check-doc artifacts\shared-views\vw_<name>\vw_<name>.md`) before it counts as written. Views written before this layout (files at the top, questions in `open-questions\`) are moved into their folders by `python tools\kb.py shared-views`, which says what it moved and changes no content. A view whose test still says `SELECT DISTINCT` (written before Story 10.9) fails `check-doc`: its two queries are written again with `COUNT(*)`, as step 5a says.

### When she is done

She reports how many views were written, reviewed, blocked and failed, and the open questions. Then, for people:

- **Answer the questions** in `vw_<name>\open-questions.md`, under `Answer:`. A question that comes back in view after view is best answered once, as a rule in `custom_instructions\create-logical-layer.md`.
- **Verify each view's data:** step 5a below.

## Step 5a. Verify each view's data

A view is proven by its data, not by a signature: what it returns must be exactly what OBIEE returns for the same question. Do this for each view, on a real system (the dry run's sample has no OBIEE server or database behind it, so this step was not run there).

1. **Load gold** so that it holds the same data as OBIEE's database (the same load, the same day).
2. **Create the view** on the platform of the reporting views, from `artifacts\shared-views\vw_<name>\vw_<name>.sql`.
3. **Run the two queries** of `vw_<name>.test.sql` and export each result as CSV (below: where each one runs).
4. **Compare** them:

   ```
   python tools\kb.py compare obiee.csv view.csv --keys <n>
   ```

   `<n>` is the number on the test's `-- Keys:` line.
5. **Equal:** add `Data confirmed: <date> (equal, load of <date>)` under the status line of `vw_<name>.md`. A semantic model is built only on confirmed views. **Not equal:** the rows on one side only show what differs (a wrong join or filter usually); correct the view (ask Sivagami to take it in as an answer), and test again.

### Where each query runs

Each `vw_<name>.test.sql` holds two queries that ask the same question, one of OBIEE and one of the new view. They run in different places:

| Query | Written in | Run in |
|---|---|---|
| **OBIEE query** (`FROM "SH - SALES"`) | OBIEE's **logical SQL**: it names the subject area and its presentation tables and columns, not database tables | **OBIEE itself** (the BI Server), never the database: OBIEE applies its own mapping, joins and filters, which is what is being tested |
| **View query** (`FROM "vw_countries"`) | Ordinary SQL | **The platform that holds the reporting views** (the SQL endpoint of the warehouse or lakehouse), after creating the view from `vw_<name>.sql` |

**Ways to run the OBIEE query** (any one):

- **In OBIEE's web pages:** New, Analysis, choose the subject area, then **"Create Analysis from Simple Logical SQL"**; paste the query, show the results, and export them as **CSV** (Export, Data, CSV).
- **Administration, Issue SQL** (OBIEE's web pages, for an administrator): paste and run it; good for a quick look, less so for exporting.
- **`nqcmd`**, OBIEE's command-line client on the OBIEE server, which writes a file directly, for example: `nqcmd -d AnalyticsWeb -u <user> -p <password> -s vw_countries.obiee.sql -o obiee.csv`.

**Then compare:** both results are exported as CSV, after the **same load of gold** (OBIEE's database and gold must hold the same data), and compared:

```
python tools\kb.py compare obiee.csv view.csv --keys 10
```

`--keys` is the number on the test's `-- Keys:` line. The result is either exactly equal, or every row found on one side only (what a wrong join or filter causes) and every count that differs (a row repeated or lost). When they are equal, the view's description gets `Data confirmed: <date>`.

Both queries count rows: each selects the view's columns and `COUNT(*)`, the number of rows of each combination (the view query with `GROUP BY` the columns). OBIEE, asked for columns and no measure, returns each combination once, so the count is what shows a row lost or repeated: a combination on one side only is a row a join or a filter keeps or drops differently, and a count that is not equal is a row repeated or lost (a fact with no key, such as SALES, may hold the same row twice). The `-- Keys:` number is the number of columns before the count.

## Step 6. Describe the subject area as it is today

Kattappa, the analyst, writes the **as-is document**: the subject area described in plain language. Start him (`/kattappa` in Claude Code, or the agent **Kattappa** in GitHub Copilot), choose **"Describe a subject area"** (OD), and name it:

```
Describe SH - SALES
```

This step does not need the views or the gold names: in a real migration it can be written while Data Engineering is still filling in gold names (step 4) and the views are written (step 5). It must be done, reviewed (step 6a) and its questions answered (step 6b) before the subject area is designed: the design stops without a reviewed as-is document, and while it has an open question.

### What this means

The as-is document is where people confirm that OBIEE has been understood, and where they settle what the export cannot tell, before anything is designed. It describes every table, field, measure, source, join, drill path, variable and security rule of the subject area, each statement cited from the Knowledge Base. It ends with:

- **Findings** (F1, F2 …): what **looks wrong** in OBIEE today, such as a measure that adds up what should be averaged, a join that loses rows, a filter that looks like a mistake. A person decides each: migrate it as it is, or correct it.
- **Open questions** (Q1, Q2 …): what the export cannot tell, each saying where the answer can be found, with an empty `Answer:` line.

A problem settled here costs one answer; found only when the data is compared, it costs a redesign, a rebuild and a test again.

The document is written one unit at a time (a table, a join, a variable …), by helpers when the agent can start them, and is assembled and checked by programs (`assemble-doc`, `check-doc`): every citation must point to a real row of the Knowledge Base.

### What he writes

In `artifacts\subject-areas\sh-sales\`:

| File | Holds |
|---|---|
| `as-is.md` | The document. Line 1 is its status: `Status: draft, not reviewed` until step 6a. Never edit it by hand: it is assembled from its parts, and it keeps the answers and closings people gave |
| `as-is.parts\` | One file per section, and the findings and questions; the document is built from them |
| `as-is.notes.md` | The agent's notes between units: what each unit found, for the findings and questions at the end |

### How he works: one helper per section

When the AI tool can start helpers (subagents), Kattappa does not write the sections himself: he gives **each unit** (a table, the joins, the variables …) to a helper of its own, and coordinates. The `overview` goes first, alone; then batches of **at most four** helpers at once (the business tables together, the database tables together, then the other units in order); `gaps` last, alone. A helper only writes and returns its section; Kattappa checks it, writes the part file, numbers the questions and records progress, so two helpers never clash. Without helpers he writes at most 8 sections in one session and says to go on in a new one, which resumes where he stopped.

### From the dry run

`Describe SH - SALES`: 21 units, written by 16 helpers and Kattappa himself, in about 15 minutes. The program's check:

```
required 290, covered 290
634 citations checked
questions:  7 open, 0 answered
raised:     2 findings open, 0 closed
findings:   0
```

The 2 findings: two joins of SALES to PRODUCTS and PROMOTIONS compare a `DOUBLE` column with an `INT` one. The 7 questions are of the kind only people can answer: what the validity and effective-date columns of CUSTOMERS and PRODUCTS hold, how `AMOUNT_SOLD` and `QUANTITY_SOLD` are summarised (the subject area has no measure), what identifies one row of SALES, how the fiscal calendar is defined.

### When he is done

He says the document is a **draft**, not to be shared yet, and that its review should be started in a new session (step 6a).

## Step 6a. Review the as-is document, in a new session

Start Kattappa again **in a new session** and choose **"Review a document"** (OR):

```
Review artifacts/subject-areas/sh-sales/as-is.md
```

### What this means

The review is done by AI, not by a person: an agent that did not write the document checks it, one section at a time, against the Knowledge Base itself. A new session is used because a review is worth most when the reviewer has not just written the text. It:

- logs every finding of its own in `as-is.md.review.csv`;
- corrects what is clearly wrong;
- turns a doubt into an open question;
- then sets line 1 of `as-is.md` to `Status: reviewed`.

Like the writing, the review gives **each unit to a helper of its own** (at most four at once), and Kattappa applies what they find; a stopped review goes on where it was.

From the dry run: 21 helpers, about 6 minutes, 14 corrections (10 statements without a citation, 3 wrong, 1 question badly worded), none turned into a question. Line 1 became:

```
Status: reviewed 2026-12-13 (14 findings corrected, 0 turned into questions, 7 questions open)
```

## Step 6b. Answer the open questions and close the findings

This is the people's step: the as-is document ends with **open questions** (Q1, Q2 …) and **findings** (F1, F2 …), and only a person can settle them. Open `artifacts\subject-areas\sh-sales\as-is.md` and go through both sections.

### To find an answer: ask Kattappa

Many answers are in the Knowledge Base, only not where the question was raised. Ask Kattappa, **"Ask a question about the estate"** (OQ), in plain words, for example:

```
Where else is CUSTOMERS.CUST_VALID used, and is it ever filtered on?
What is the measure Amount Sold calculated from, in every subject area that has it?
```

He researches it in the Knowledge Base, confirms the answer by a second route, and writes a report (`artifacts\research\<date>\<name>.md`) with every fact cited and every query he ran. The report helps a person decide; it does not answer the question in the document by itself. What the export cannot tell (what the business means by a figure, whether a filter is intended) is asked of the people who know: the report owners, the business, the OBIEE administrator.

### To record the answers and closings

- **A question:** type the answer after its `Answer:` line in `as-is.md`, or tell Kattappa.
- **A finding:** type what was decided after its `Closing:` line (migrate it as it is, or correct it, and why), or tell Kattappa.
- Then ask Kattappa for **"Take in answers to open questions, and closings of findings"** (OA). He records each one with the tool (`python tools\kb.py answer`), never by hand: the question moves to "Answered questions" with the date and the answer, the finding to "Closed findings", and both are kept in the document for good, through every regeneration. He updates the sections an answer bears on (each statement that rests on it cites it, `[answer:Q4]`, so nobody takes it for something OBIEE recorded) and offers a review of what changed (step 6a again, for those sections).

**An answer that is really a rule for the new world** (for example "an empty customer key always means an unknown customer", or "every amount is shown with two decimals") belongs in the team's rules too: write it in the matching file of `custom_instructions\` (see "The team's rules" above), so that the views and the design apply it everywhere instead of asking again. The answer in the as-is document records what is true of OBIEE; the rule says what to do about it.

**From the dry run:** the 7 questions were given stand-in answers and the 2 findings closed as "migrate as it is". Kattappa recorded each with the tool, changed the 12 sections the answers bore on, and had them reviewed again (3 more corrections). Line 1 then read:

```
Status: reviewed 2026-12-13 (17 findings corrected, 0 turned into questions, 0 questions open; ...)
```

and `check-doc` gave `questions: 0 open, 7 answered` and `0 findings open, 2 closed`: ready for the design.

"I don't know" or "to be checked" is not an answer: the question stays open. An answer found to be wrong later is never changed: it is asked again under a new number.

**Every open question must be answered before the design (step 7):** the design stops while the as-is document still has one, and lists them. A design is not built on what is still unknown about OBIEE.

## Step 7. Design the subject area: an important step

> **This is the most important step of the migration.** The design decides what the Power BI semantic model will be: its tables, relationships, every measure in DAX, hierarchies and security. Everything after it is built from it, tested against it, and shown to users through it. **Its outcome must be reviewed thoroughly by the senior leads and the architects** (step 7b), not only by the AI review. A mistake found here costs a conversation; found after the build, it costs a rebuild and a test again.

Sivagami, the architect, writes it. Start her (`/sivagami` in Claude Code, or the agent **Sivagami** in GitHub Copilot), choose **"Design a subject area"** (OM), and name it:

```
Design SH - SALES
```

### What she needs first

She checks before she writes, and stops, saying what is missing, if:

- the as-is document is not **reviewed** (step 6a), or still has an **open question** (step 6b);
- a view the subject area reads is not written and reviewed (step 5).

She also reads the team's rules in `custom_instructions\` ("The team's rules" above) and the gold names of the subject area (step 4).

### What this means

The design is **like for like**: it moves what OBIEE does into Power BI without redesigning it. It covers the **whole subject area**, not only what today's dashboards use, because users will build their own reports on it; each item says `Used by a tab: yes` or `no`.

It holds, each item numbered so that the test plan, the build and the dashboards can point to it:

| Item | What it is | Ties to OBIEE |
|---|---|---|
| `T01` … | A **view** the subject area reads (from step 5; the design only points to it) and the **model table** over it | The OBIEE logical table it replaces |
| `T01.C01` … | A column of the view, and its field row in the model table: the name OBIEE shows (or "not shown"), its name in the model, whether it is hidden, its sort-by column, display folder and summarise | The OBIEE column it comes from |
| `R01` … | A **relationship** between two model tables | The OBIEE join it replaces |
| `M01` … | A **measure**, with its **DAX**, format, display folder and description | The OBIEE formula it replaces, quoted exactly |
| `H01` … | A **hierarchy** (a drill path) and its levels | The OBIEE dimension hierarchy |
| `S01` … | A **security rule** (a role of the model) with its DAX row filter | The OBIEE security filter or role |

Three kinds of sentence are kept apart, so nobody mistakes one for another:

- **Facts from OBIEE**, each cited from the Knowledge Base;
- **Proposals**, each starting `Proposal (not from OBIEE; to be signed):`: everything new (a DAX expression, a relationship's direction, a name) is a proposal until people agree it;
- **Missing**: what the export does not hold (a key, decimal places) is said to be missing, never guessed.

Where OBIEE does something Power BI does not do the same way (a level-based measure, a time-series function, a fragmented source), she sets out the options and asks: an **open question**, never a silent choice. Logic the team's rules call heavy is listed as **proposed for Data Engineering**, to be settled with the architects.

The design is written one unit at a time, can be stopped and picked up, and is assembled and checked by programs (`assemble-doc`, `check-doc`): every citation must point to a real row, every measure and security rule must have its DAX, every item its "used by a tab" mark.

### What she writes

In `artifacts\subject-areas\sh-sales\`:

| File | Holds |
|---|---|
| `to-be-model.md` | The design. Line 1 is its status, `Status: draft, not reviewed`. Never edit it by hand: it is assembled from its parts and keeps the answers people gave |
| `to-be-model.parts\` | One file per section; the document is built from them |
| `to-be-model.notes.md`, `to-be-model.progress.csv` | Her notes and progress between units, so a stopped run goes on where it was |

### From the dry run

`Design SH - SALES`: 16 helpers (one per unit, four at once), about 11 minutes. `check-doc`: 290 of 290 rows covered, 608 citations, 0 findings, 5 open questions. The model:

- **7 model tables**, each over its view: SALES the fact (no key), TIMES the date table, CHANNELS, COUNTRIES, CUSTOMERS, PRODUCTS, PROMOTIONS;
- **6 relationships**, all many to one, single direction (SALES to its five dimensions, CUSTOMERS to COUNTRIES);
- **2 measures**: OBIEE has none in this subject area, so from the as-is answer "both are summed": `AMOUNT_SOLD = SUM ( 'SALES'[amount_sold_value] )`, `QUANTITY_SOLD = SUM ( 'SALES'[quantity_sold_value] )`;
- no hierarchy, no security rule (OBIEE records none), nothing for Data Engineering;
- **5 questions**, for step 7b: show or hide the identifier fields OBIEE shows; whether TIMES has every day; one type for PROD_ID and PROMO_ID on both sides of their joins; whether the model carries COSTS (joined in OBIEE's business model, outside this subject area); the storage mode.

When she is done she reports the items of each kind and how many a tab uses, the gold names still missing, the proposals for Data Engineering, and the open questions, and says it is a **draft**.

## Step 7a. Review the design, in a new session

Start Sivagami again **in a new session** and choose **"Review a document"** (OR):

```
Review artifacts/subject-areas/sh-sales/to-be-model.md
```

An agent that did not write the design checks it one unit at a time against the Knowledge Base: every new column tied to the right old column, every measure quoting the formula OBIEE holds, every proposal marked as one, no choice made that a person should have been asked about, no identifier given twice. It logs what it finds (`to-be-model.md.review.csv`), corrects clear errors, turns doubts into questions, and sets `Status: reviewed`.

From the dry run: 16 helpers, about 8 minutes, **26 corrections** (mostly the writer's own conclusions stated as facts), one new question (whether PROMO_COST, which OBIEE does not add up, should also be a measure). Line 1 became `Status: reviewed 2026-12-14 (26 findings corrected, 1 turned into questions, 6 questions open)`.

**The AI review checks that the design is faithful to OBIEE; it does not judge whether a proposal is good design.** That is the people's review, next.

## Step 7b. Review with the senior leads and the architects

This is the review that matters most. Hold it as a working session: the design (`to-be-model.md`, reviewed), the as-is document beside it, and the people who will own the result: the **architects**, the **senior Power BI lead** and the **lead of Data Engineering**. It is a technical review: the design is like for like, so what OBIEE does today is the reference, not a new business requirement.

Go through, at least:

1. **The model's shape:** the model tables, which are facts and which dimensions, and the relationships (`R`): their direction and cardinality, and any relationship that is inactive or both-directional, and why.
2. **Every measure (`M`):** that the DAX does what the quoted OBIEE formula does, including how it adds up across dimensions; its format, folder and description. Pay most attention to measures that OBIEE calculates at a level, over time, or with a filter.
3. **Security (`S`):** that each role filters the same rows OBIEE's filter does, and which groups will hold it.
4. **Hierarchies (`H`):** the drill paths users know.
5. **The proposals for Data Engineering:** each one agreed with the lead of Data Engineering: built into gold, or kept in the view or the model.
6. **The open questions:** answered, or given an owner and a date.
7. **The team's rules:** anything decided in the session that will hold for other subject areas too goes into `custom_instructions\` (a naming rule, a modelling convention), so the next designs follow it.

**Record what is decided in the design itself, never by editing it:** as answers to its open questions (type after `Answer:`, then ask Sivagami for **"Take in answers to open questions, and closings of findings"**). **Today the design changes only through answers to its open questions:** a change the leads want that no question covers has no step of its own yet (dry-run finding 13). She changes only what the answer bears on, marks the statement with the answer's number, and the changed sections are reviewed again (step 7a).

When the senior leads and architects agree, the design is what the test plan, the build and the dashboards are made from.

## Step 8. Write the test plan

Before anything is built, say how it will be proven. Start Sivagami, choose **"Write a test plan for a subject area or a tab"** (OT), and name the subject area:

```
Write the test plan for SH - SALES
```

She needs the design **reviewed** (step 7a); its open questions may still be open.

### What this means

The test plan says, test by test, how the new semantic model will be proven equal to OBIEE: what is compared, at which level of detail, with which filters, and what counts as equal (always **exactly** equal: nothing is equal "within a tolerance"). Each test names the design item it tests, so every table, relationship, measure, hierarchy and security rule is covered. Where an expected result cannot be stated from the design and the Knowledge Base, she writes an open question; she never guesses a figure.

| Tests of | How |
|---|---|
| **Views** | Each points to the view's own data test (step 5a): it passes when the view says `Data confirmed:` |
| **Relationships** | On the model: every row of the many side finds its row on the one side. Can be tried on dummy data |
| **Measures** | An **OBIEE query** (logical SQL, run in OBIEE) and a **DAX query** (run on the model) that ask the same question, at the total and at a level below (by year, by channel …), compared with `kb.py compare` |
| **Hierarchies, security** | The drill paths users know; each role sees the same rows as in OBIEE |

### What she writes

`artifacts\subject-areas\sh-sales\test-plan.md` (with its parts and progress file), line 1 `Status: draft, not reviewed`.

### From the dry run

19 tests, every one of the 15 design items tested, about 3 minutes (10 items: no helpers needed):

- 7 view tests, each pointing to its view's data test;
- 6 relationship tests, which can be tried on dummy data;
- 6 measure tests: AMOUNT_SOLD and QUANTITY_SOLD, each in total, by calendar year and by channel. For example, AMOUNT_SOLD by calendar year:

  ```
  OBIEE query:  SELECT "TIMES"."CALENDAR_YEAR" s_1, SUM("SALES"."AMOUNT_SOLD") s_2 FROM "SH - SALES" ORDER BY 1
  DAX query:    EVALUATE SUMMARIZECOLUMNS ( 'TIMES'[CALENDAR_YEAR], "AMOUNT_SOLD", [AMOUNT_SOLD] )
  Keys: 1       Equal when: exactly equal, at each year
  ```

- 1 open question: how many rows of SALES have no matching row in a dimension. OBIEE's joins drop such rows, while Power BI keeps them under an empty member, so the totals could differ.

## Step 8a. Review the test plan, in a new session

As for the design: Sivagami, **"Review a document"** (OR), in a new session, on `artifacts/subject-areas/sh-sales/test-plan.md`. A fresh agent checks every test against the design and the Knowledge Base, corrects what is wrong, and sets `Status: reviewed`. From the dry run: 1 correction (the SALES test compares distinct rows, so repeated sales are compared once), then `Status: reviewed 2026-12-14 (1 findings corrected, 0 turned into questions, 1 questions open)`. The senior leads should read the plan with the design (step 7b): what is tested, and what counts as equal, is what sign-off will rest on.

## Step 9. Plan the development of the semantic layer: the MEPIC

Bhallaladeva, the product manager, breaks the building of the subject area's semantic layer into a **MEPIC** (a development epic) with its **stories**. Start him (`/bhallaladeva`, or the agent **Bhallaladeva** in GitHub Copilot), choose **"Write a MEPIC with its stories"** (OE):

```
Write the MEPIC for SH - SALES
```

He needs the design and the test plan **reviewed**, and the views **data-confirmed** (step 5a); if one is missing he says what and stops.

### What this means

The MEPIC is the development plan: what is built, in which order, and how each piece is accepted. It is written with BMad's method for epics and stories, reading the reviewed design where BMad reads requirements and the test plan where BMad reads the test design:

- **every item of the design** (tables, relationships, measures, hierarchies, security) is in exactly one story;
- each story's **acceptance criteria** name the tests of the plan it must pass ("TEST-015 is exactly equal to OBIEE");
- the stories are **slices users can see** ("sales by channel"), facts and measures first, not technical layers;
- the open questions of the design and the plan are not decided: each is named in the stories it can hold up.

He decides the stories **with you**: at each choice (which documents to include, how to split the stories) he proposes and waits for your answer. Only development is in it: the views, the as-is, the design and the plan come before; deploying and signing off are not stories.

He writes `artifacts\subject-areas\sh-sales\mepic.md`. The story files come later, one by one, when Baahubali does each story.

### From the dry run

The views were not data-confirmed (no OBIEE server or database); the owner allowed the MEPIC as a one-time exception, and its opening says so. About 5 minutes; 7 stories, all 15 design items and all 19 tests covered:

| Story | Builds | Tests |
|---|---|---|
| S1 Total sales amount and quantity | SALES and its two measures | TEST-006, 014, 017 |
| S2 Sales by calendar and fiscal time | TIMES, the date table | TEST-007, 013, 015, 018 |
| S3 Sales by channel | CHANNELS | TEST-001, 009, 016, 019 |
| S4 Sales by customer | CUSTOMERS | TEST-003, 010 |
| S5 Sales by country and region | COUNTRIES, through CUSTOMERS | TEST-002, 008 |
| S6 Sales by product | PRODUCTS | TEST-004, 011 |
| S7 Sales by promotion, and the whole model built | PROMOTIONS, then the full build, and the measure tests again on the whole model | TEST-005, 012, 014 to 019 |

It also showed what must be settled before the build: the build settings of `custom_instructions\semantic-layer.md` (SQL, schemas, storage mode, server) are all `Not set yet`, and the full build cannot finish cleanly until they are set.

## Step 10. Build the semantic layer, story by story

Baahubali, the developer, does the MEPIC's stories one at a time. Start him (`/baahubali`, or the agent **Baahubali** in GitHub Copilot), choose **"Do a MEPIC story"** (OS), and name the story:

```
Do story S1 of the MEPIC of SH - SALES
```

### What this means

For each story he writes the **build spec** (`to-be-model.spec.json`: what the design says, item by item, read by the AI), has it checked word for word against the reviewed design (`python tools\kb.py check-spec`), and only then builds with the program:

| Command | Writes |
|---|---|
| `kb.py check-spec --area "SH - SALES" --partial` | Refuses a spec that adds, drops or changes anything the design says. `--partial`: only the story's items so far |
| `kb.py build-model --area "SH - SALES" --partial` | The Power BI project (`build\model\SH - SALES.pbip`, its semantic model as TMDL files), `DEPLOY.md`, the placeholders and the model check |
| `kb.py build-compare --area "SH - SALES"` | For each test of the plan, its OBIEE query and DAX query in `build\compare\`, ready to run |

The AI writes only the spec; the programs write the model, the same spec always giving the same files. The build decides nothing: the date table's key, each column's name in the model, whether it is hidden, its sort-by column, display folder and summarise come from the design's lines and field rows, and where the design says nothing Power BI's default holds. A value not known yet (a build setting, a storage mode or a visibility the design leaves open) is a marked **placeholder**, listed, never guessed. A break of the Power BI practices (a key shown, a numeric column of a fact that adds up, a relationship between two types) is a **finding** of the model check, corrected in the design; so is a shared view whose script does not follow the build settings (`view-settings`: its schema or SQL), whose script is then written again. He ticks the story's acceptance criteria the checks show and writes its story file in `mepic\`; a person marks it done.

**A story is finished only when its tests are exactly equal to OBIEE** (step 11). The next story starts when the one before is in review.

### From the dry run

With the owner's exception (stand-in build settings, the views marked as an exception), S1 "Total sales amount and quantity" was built in about 4 minutes:

```
check-spec --partial     exit 0   0 findings
build-model --partial    exit 3   1 placeholder (storage mode open in the design), 0 model-check findings
build-compare            exit 0   6 tests with queries, 13 by hand
```

It wrote `build\model\SH - SALES.pbip` with the table SALES (its 7 columns hidden, the measures `AMOUNT_SOLD` and `QUANTITY_SOLD`), `DEPLOY.md` and the comparison kit. Its comparison with OBIEE could not be run, so it stayed `in progress`; under a further exception of the owner, S2 to S7 were done all the same, about a minute each. S7 ends with the whole model, built without `--partial`:

```
check-spec      exit 0   0 findings
build-model     exit 3   7 tables, 117 columns, 6 relationships, 2 measures; 7 placeholders; model check 0
```

The 7 placeholders are values the design leaves open: the cardinality of the six relationships (the export records none) and the storage mode (design question Q5). The build cannot finish with exit 0 until the senior leads settle them (step 7b). Since Story 10.10 the design writes the proposed cardinality in the relationship row itself (`missing in the export; many to one (proposal, to be signed)`), so these six are no longer placeholders; and the build no longer hides `_id` columns by its own rule, nor chooses the date table's key: the design gives both. `build\compare\` now also holds, for each of the 7 gold tables, a profile query for gold and one for OBIEE's database (layer 1 of the comparison).

## Step 11. Deploy, compare with OBIEE, sign off

The build is files on disk. They become a working semantic model only when deployed, and a signed-off one only when it gives OBIEE's figures exactly. This step is done by people, with Baahubali's help:

1. **Follow the deployment checklist:** Baahubali, **"Show the deployment checklist (semantic layer)"** (OL), walks through `build\DEPLOY.md`: create the views (each shared view by its own script), open the model in Power BI Desktop and set its Server and Database, refresh, publish to the test workspace, set the credentials and the refresh, then Build permission and endorsement. He points out every step that waits on a placeholder.
2. **Compare, layer by layer**, each only when the one below matches:
   - **Gold:** for each gold table, `build\compare\gold\<TABLE>\` holds a profile query for OBIEE's database and one for gold (rows, empty values, distinct values, smallest, largest, sum per column);
   - **Views:** each view's data test (step 5a);
   - **The model:** Baahubali, **"Prepare the comparison with legacy (semantic layer)"** (OC) collects each test's OBIEE query and DAX query in `build\compare\`; run both on the same load of data, export each as CSV, and **"Compare the results (semantic layer)"** (OV) runs `python tools\kb.py compare <obiee.csv> <model.csv> --keys <n>`: exactly equal, or every difference.
3. **Sign off:** when every test of the plan is exactly equal, the semantic layer is signed off, each story is marked done, and the dashboards of the subject area can be designed. Nothing is equal "within a tolerance".

**From the dry run:** this step could not be run (no OBIEE server, no gold, no Power BI service). The checklist was written with 7 open points (the 6 relationships' cardinality and the storage mode), and the kit holds 6 query pairs and 7 gold profiles, ready for a real system.

## Step 12. The dashboards

After sign-off, the dashboards that read the subject area are moved, tab by tab, by Bhallaladeva: **"Trace a tab"** (OF) matches each field of a tab to the OBIEE column behind it (from its specification, or from its reports when it moves as it is), people confirm the matches (**"Record decisions on a tab's matches"**, OH), then **"Design a tab"** (OB) over the signed-off model, its test plan, and a MEPIC for the dashboard's screens.

**From the dry run:** not run. No dashboard reads `SH - SALES` here: the sample's web catalog comes from another OBIEE system, so no report links to its repository.

## FAQ

### FAQ: a subject area uses only a few columns of a shared view

**The view always carries every column of the logical table; a subject area that uses fewer hides the rest in its own semantic model.**

1. **The view is the whole logical table.** It is written once, from the OBIEE logical table, with one column per column the table maps. Which subject areas use it does not change it. That is what makes sharing safe: one subject area needs 5 columns, another 20, the view has them all.
2. **Each subject area's design decides what its users see.** Its semantic model has one model table per view and lists every field of the view, each with "Shown to report authors as": a column its presentation layer shows gets its OBIEE presentation name (`Amount Sold`); a column it does not show is marked **"not shown"**, and its row's `Hidden` cell says `yes`. It is still there for relationships, measures and sorting, but report authors do not see it.
3. **Narrowing is done in the model, never in the view.** A subject area's design never changes a shared view: where its printout differs, that is an open question of its own design. A column no subject area needs is left out of the view, not hidden in every model (`power-bi-practices.md`, rule 18).

Example, one `vw_customers` with 20 columns:

| Subject area | Shows | Hides ("not shown") |
|---|---|---|
| SH - SALES | 20 | 0 |
| SH - COSTS | 6 | 14 |

Both read the same view and the same gold table; only the field list of each semantic model differs.

**The cost:** a subject area's model holds columns it never shows. In Direct Lake this is cheap: Power BI reads only the columns a query uses. If a subject area must not hold some columns at all (for security, say), that is a decision for its design, asked as an open question, not a different view.
