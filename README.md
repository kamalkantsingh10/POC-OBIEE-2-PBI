# POC-OBIEE-2-PBI

Two parts, and no third-party library in either.

| Part | Does |
|---|---|
| The jar, `build/obi2pbi.jar` (Java 11) | Reads an OBIEE estate (a repository export, a Web Catalog, or both) and writes a Knowledge Base of CSV tables (`extract`). It also turns an FSD (a Word document describing a new report tab) into text (`fsd-text`). It is a port of the first attempt's Python extractor, kept in `reference/python-extractor/` |
| The tool, `tools/kb.py` (Python 3.8 or later, standard library only) | Everything after extraction: loads the Knowledge Base into one SQLite database, cuts out one subject area, hands it over in units of work, finds the columns a term may mean, joins and checks the documents a skill writes, records answers, and checks the matches of an FSD |

This file covers the stages of the migration and how to run them, building, fetching the sample data, laying out the input, running `extract`, reading what it writes, the commands of `tools/kb.py`, and checking the jar against the first attempt's output. `extract` is complete: it writes every table of the Knowledge Base, from the repository, from the Web Catalog (dashboards, their pages and what is placed on them, reports with their columns, views, filters and prompts, saved filters), and the link between the two (`report_lineage`).

The jar has two commands: `extract`, which builds the Knowledge Base, and `fsd-text`, which reads an FSD. Everything after that is `python tools/kb.py`. Its earlier commands (`slice`, `assemble-doc`, `check-doc`, `find-columns`, `find-pages`, `check-matches`) were removed in Story 7.11 once the tools gave the same results; the developer test of a document (`quiz`, `quiz-score`) was dropped.

**Note on `reference/`.** The first attempt's Knowledge Base, sample files and Python source, which `compare` and `compare-all` use to check the port, are kept on the development machine only and are not in this repository: they contain values from public sample data that look like credentials. Everything else builds and all tests pass without them.

## The stages, and how to run them

One project holds one estate. The work goes in **stages**; stages 1 to 3 are done once for the estate, stages 4 to 7 once per subject area, one subject area at a time, and stages 8 and 9 per dashboard once its subject areas are signed off.

### How to run a step

- **Agent steps:** open the project folder in VS Code with GitHub Copilot Chat (or in Claude), start the agent who owns the step (**Kattappa** the analyst, **Sivagami** the architect, **Bhallaladeva** the product manager, **Baahubali** the developer; the stage table says who) and choose the step from its menu, for example Kattappa's "OBIEE migration: Describe a subject area". The four, one line each:
  - ⚔️ **Kattappa** (analyst): Kattappa has guarded the kingdom's records for generations, never guesses, and says plainly what the estate holds and where it does not hold together.
  - 👑 **Sivagami** (architect): Sivagami weighs every option, then rules once and clearly, and holds every design to the team's rules.
  - 🛡️ **Bhallaladeva** (product manager): wants the finest kingdom, never settles for less than what the users need, and holds every screen to that standard, openly and honestly.
  - 💪 **Baahubali** (developer): Baahubali takes on the hardest climb, does the work himself, and shows the proof that it holds.

  They are our copies of BMad's Mary, Winston, John and Amelia (who stay as BMad ships them); the steps' instructions are the skill `obiee-migration`. The agent asks for what it is missing, does the work, checks it with the tools, and says what it wrote.
- **Turn on sub-agents (helpers).** In Copilot Chat, open the tools picker and turn on `runSubagent` (in Claude they are on). The agent then hands each unit or view to a helper with a context of its own, so the last piece gets the same care as the first; without helpers it works in batches and you repeat the request in a new chat (it resumes from its progress file).
- **Tool steps** are commands run in the project folder: `java -jar build/obi2pbi.jar ...` or `python tools/kb.py ...`. The agent runs them for you in its steps; you can also run them yourself.
- **Everything the AI writes starts as a draft.** It is reviewed by a second agent or helper in a fresh context ("Review a document", or the review step built into the item) before it is shared. Open questions are answered by people, in the document under `Answer:`, or by telling the agent ("Take in answers ...").
- **Where everything stands:** "Show where everything stands" (`python tools/kb.py status`) lists every subject area and tab, the state of each document, the next step and whom to ask.

### The stages

| Stage | What | Who | How | Output | Done when |
|---|---|---|---|---|---|
| **1. Knowledge Base** (once) | Read the OBIEE estate | Kattappa (analyst) | *agent* "Create the Knowledge Base" (*jar* `extract`, *tool* `load`), then "Prepare the subject areas" (*tool* `slice --all`, `gold-names --all`) and "Take stock of the estate" (*tool* `stocktake`) | `knowledge/`; `artifacts/stocktake.md` (what depends on what, what nothing uses, an order of work); per subject area `gold-names.csv` | `errors.csv` and `unparsed.csv` read; stocktake shared |
| **2. Gold** (once, Data Engineering) | Gold tables loaded like for like through lakehouse shortcuts, and their names given | Data Engineering | Fill in `gold_table` and `gold_column` in `artifacts/subject-areas/<area>/gold-names.csv` (a name given in one subject area's file is copied to the others by the next `gold-names` run) | Gold loaded; gold names filled in | The names the views need are filled in (stage 3 says which are missing) |
| **3. Views** (once, before any design) | One reporting view per OBIEE business table | Sivagami (architect); Data Engineering for blocked views | *agent* "Write the views of a subject area" (menu 21): one helper per view, three at once, then one reviewer per view. Each view is a folder of its own, `artifacts/shared-views/vw_<name>/`, with four files: `vw_<name>.md` (description and mapping of view columns to logical columns), `vw_<name>.sql` (CREATE VIEW over gold, commented), `vw_<name>.test.sql` (OBIEE's query and the view's, each counting the rows of every combination, so that a row lost or repeated shows), `open-questions.md`; the review log and the check file are there too. A view whose gold names are missing is **blocked**, not written. Then deploy each view and run its test: the two queries exported as CSV and compared with *tool* `compare <obiee.csv> <view.csv> --keys <n>` | The reporting views, their questions, `shared-views.csv` (which subject areas read each view) | Every view in scope reviewed, its questions answered, and its data **exactly equal** to OBIEE's: the description says `Data confirmed: <date>`. Nobody signs a view's design: its data is the gate |
| **4. As-is** (per subject area) | Describe the subject area as OBIEE has it | Kattappa (analyst) | *agent* "Write a MEPIC with its stories" (the subject area and its tabs as a MEPIC), then "Describe a subject area"; answers with "Take in answers ..." | `artifacts/subject-areas/<area>/as-is.md`: every table, field, measure, join, drill path, variable and security rule, cited; numbered findings and open questions | Reviewed; findings closed or accepted; questions answered |
| **5. To-be** (per subject area) | Design the semantic model on the views | Sivagami (architect) | *agent* "Design a subject area": points to the area's views (stops if one is missing or not reviewed) and designs the model tables, relationships (from OBIEE's joins between business tables), measures with their DAX, hierarchies and security, by `custom_instructions/` and the Power BI practices | `to-be-model.md` beside the as-is | Reviewed; questions answered; signed |
| **6. Test plan** (per subject area) | How each measure, relationship and rule is proven against OBIEE | Sivagami (architect) | *agent* "Write a test plan for a subject area or a tab" (and, if wanted, "Create dummy data for a subject area" to try the model before real data) | `test-plan.md` | Reviewed |
| **7. Build, compare, sign off** (per subject area) | Generate, deploy and prove the semantic layer | Baahubali (developer) | *agent* Baahubali, "Do a MEPIC story", one story of the subject area's MEPIC at a time (the model grows with `--partial`); or "Build the semantic layer" (the agent writes a build spec from the design; *tool* `check-spec` checks it; *tool* `build-model` generates the Power BI model, a PBIP project with TMDL files, and `DEPLOY.md`); deploy by "Show the deployment checklist"; "Prepare the comparison with legacy" (*tool* `build-compare`) and "Compare the results" (*tool* `compare`) | `build/model/<Area>.pbip`, `DEPLOY.md`, the comparison kit | Every test exactly equal; the model endorsed for self-service; the subject area signed off |
| **8. Dashboard design** (per dashboard) | What each screen shows | Bhallaladeva (product manager) and business | One FSD per screen (`artifacts/dashboards/<dashboard>/<tab>/fsd.docx`; without one, the screen moves as it is from its reports). *agent* "Trace a tab", then decide the matches ("Record decisions on a tab's matches"), "Design a tab", "Write a test plan for a subject area or a tab". One user story per screen, one acceptance criterion per visual | `matches.csv`, `decisions.csv`, `to-be-tab.md`, its test plan | Reviewed; matches decided |
| **9. Dashboard build** (per screen) | Build the report pages, one visual at a time, on the signed-off model | Report developers | By hand in Power BI, from the screen's design; each visual compared with OBIEE by its test | The Power BI report | Every visual's test equal; the story accepted |

**Development in chunks (MEPICs).** A MEPIC is development only, split into stories so a big build is done in smaller chunks: one MEPIC per subject area (building its semantic layer) and one per dashboard (building its screens). Views, documents, deploying and sign-off are not MEPICs or stories. Bhallaladeva writes a MEPIC ("Write a MEPIC with its stories") with the skill `obiee-mepic`, this project's copy of BMad's create-epics-and-stories: BMad's method, reading the reviewed design and test plan where BMad reads the PRD and architecture; the stories are decided with you, not fixed in advance. The MEPIC sits with what it builds: `artifacts/subject-areas/<area>/mepic.md` (beside the design, the test plan and `build/`, the code), or `artifacts/dashboards/<dashboard>/mepic.md`; its story files go in `mepic/` beside it, and `status` shows each one's "stories done". **Baahubali does each story** ("Do a MEPIC story", for example `VY-Actual S3`): as BMad's developer does, he writes the story's own file when he starts it, builds, ticks what the checks show, fills in the file and sets it to review. A person marks it done.

At any stage, *agent* "Ask a question about the estate" researches a question from the Knowledge Base (where a table or column is used, what is affected if it changes, what a figure is calculated from) and writes a report to `artifacts/research/<date>/`, every fact cited and checked.

### The rules your team owns

`custom_instructions/`: `to-be-design.md` (scope, the views, what goes to Data Engineering, types, platform), `create-logical-layer.md` (every rule for the reporting views: what a view is, where it is created, the names of views and columns, and sections the team adds) and `semantic-layer.md` (build settings: SQL dialect, schemas, storage mode, roles to groups; the names in the semantic model). A rule that says `Not set yet` is not applied and its default holds. A question that keeps coming back is best answered once here, as a rule.

### Open decisions for the architects

- Direct Lake reads a SQL view in DirectQuery: keep the views as views, or have Data Engineering materialise them?
- One semantic model per subject area (today), or one per business model with subject areas as perspectives?
- Two business tables of one name in two business models (copied models): one view, or two (`create-logical-layer.md`)?

Where the system can start helpers (sub-agents), a skill hands single units of the work to them; the result must be the same without. The rule is in `docs/skill-conventions.md`, section 13.

Worked examples, all on public sample data or invented data, under `samples/`: `samples/pilot-estate/` (a hand-made estate with a dashboard, taken through the stages: the pilot of Epic 7), `samples/sampleapp/artifacts/subject-areas/sample-sales/as-is.md` (an as-is document, reviewed), `samples/sampleapp/artifacts/dashboards/sales-overview/monthly/` (a tab traced from a test FSD), `samples/sampleapp/artifacts/dashboards/test/trace-planted/` (a trace after its review, which corrected 15 matches) and `samples/answers-test/artifacts/subject-areas/sample-sales/as-is.md` (a document with answered questions).

## Build

You need a JDK, version 11 or later, and Python 3.8 or later with nothing added to it. Nothing is downloaded and no library is installed.

```
./build.sh            # Linux, macOS
build.cmd             # Windows
```

This compiles with `javac --release 11`, builds `build/obi2pbi.jar`, `build/kb-extract.jar` and `build/table-lineage.jar`, and runs every test: the Java tests with the project's own test runner (each printed as `PASS`, `FAIL` or `SKIP`), then the tests of `tools/kb.py` with Python's `unittest`. The build fails if any test fails, or if Python is not found.

| Command | Does |
|---|---|
| `./build.sh` | Compile, build the jars, run all tests |
| `./build.sh test <text>` | The same, running only tests whose `Class.method` name contains the text |
| `./build.sh compare <estate> [table ...]` | Compare `samples/<estate>/knowledge/full/csv` with `reference/knowledge-base/` (see below) |
| `./build.sh skills` | Copy each folder of `skills/` unchanged to `.agents/skills/` and `.claude/skills/`. The agent and its skills are edited only under `skills/`; `SkillCopiesTest` fails the build when a copy differs |
| `./build.sh compare-all` | Extract the three sample estates, compare every table with the reference, and write `documents/implementation-artifacts/kb-comparison-report.md` (see below) |

### Make a release

```
./build.sh
python3 release/make-release.py
```

It writes `build/release/obiee-to-pbi-<date>-<commit>.zip`: everything a team needs to run the workflow and nothing to build it. In it: the three jars in `build/`, the agents and skills (`.claude/`, `.agents/`, `.github/agents/`, `_bmad/`, `skills/`), `tools/` (without its tests and fixtures), `custom_instructions/`, `docs/`, the empty `knowledge/` folders, `samples/` (the outputs of earlier runs), a sample export in `sample-export/` (Oracle's SampleApp: the repository as MDS XML and the Web Catalog, read from `estates/`, passwords blanked; `--no-oracle-sample` leaves it out), a small hand-made one in `samples/example-export/`, and `START-HERE.md`. Oracle's content has no licence to pass it on, so a release with it is for a private repository only. Not in it: the source, the planning documents, the tests, `artifacts/`, any Knowledge Base, and any client's export (a repository export carries connection pools with passwords). The developer's name in `_bmad/config.user.toml` is replaced by `Team`. Unzip it, then follow `START-HERE.md`: Java 11 and Python 3.8 are all it needs.

## Fetch the sample repositories

Two public OBIEE repositories are used to check the jar. They are not kept in this project (they are other people's work, with no licence). To fetch them, at the commits the reference Knowledge Base was made from:

```
mkdir -p ~/obiee-corpus && cd ~/obiee-corpus
git clone https://github.com/VasiliKorzun/BI-Analytics-2013.git
git -C BI-Analytics-2013 checkout 19bef42a9574a039a90a40d986c10194aa3376f5
git clone https://github.com/rvijay17/obiee.git
git -C obiee checkout 9a1c0a28211d981f320e38247b416c754c334398
```

Then, from this project's folder, make one estate folder for each, holding only the repository files (the clones carry other material that is not repository metadata):

```
for pair in "bi-analytics-2013:BI-Analytics-2013" "sampleapp:obiee"; do
  estate="${pair%%:*}"; clone="${pair##*:}"
  mkdir -p "estates/$estate/rpd/oracle/bi/server"
  cp -r ~/obiee-corpus/"$clone"/oracle/bi/server/base "estates/$estate/rpd/oracle/bi/server/base"
done
```

`estates/<estate>/rpd` may instead be a link to a folder that holds `oracle/bi/server/base/`. Only `<ObjectType>/*.xml` below that is read; any other file below `rpd` is listed in `unparsed.csv` as `undiscovered_file`. Expect 1252 XML files for `bi-analytics-2013` and 131 for `sampleapp`. The estate names must be exactly these: they are the first part of every Row identifier, and the comparison pairs rows by identifier. `reference/test-corpus/corpus.md` has more on where the samples come from.

The sample Knowledge Bases are not in the repository either (`samples/*/knowledge/` is git-ignored). Make each from its estate folder; the worked examples under `samples/<estate>/artifacts/`, `compare` and some tests read it there:

```
java -jar build/obi2pbi.jar extract estates/<estate> --estate <estate> --out samples/<estate>/knowledge/full/csv
```

## Lay out an estate folder

An estate is one OBIEE system: its repository, its Web Catalog, or both. A project holds one estate, and its input goes in `knowledge/input/`, laid out as below (`knowledge/input/rpd/`, `knowledge/input/catalog/`). That folder is not named for the estate, and a project holds one estate, so `extract` names it `estate` unless `--estate` gives another name.

The sample estates are kept one folder per estate under `estates/`, and there the folder's name is the estate name. An estate name is lower-case letters and digits, with single hyphens between groups (`finance-prod`). It becomes the first part of every Row identifier, so choose it once and keep it.

```
estates/
  <estate>/
    rpd/                                    the repository export (MDS XML)
      oracle/bi/server/base/
        PhysicalTable/*.xml
        LogicalTable/*.xml
        PresentationTable/*.xml
        ...                                 one folder per object type
    catalog/                                the Web Catalog, as the folder tree OBIEE keeps on disk
      shared/...
      users/...
```

| Rule | Detail |
|---|---|
| Either half may be absent | `rpd/` alone, `catalog/` alone, or both. `manifest.csv` says which were present (`halves_present:<estate>`) |
| Both halves in one folder means they belong together | That is the only thing that pairs a repository with a catalog. Nothing is inferred from names. Put a repository and a catalog in one estate folder only when they come from the same OBIEE system |
| One estate per run | `extract` takes one estate folder. Two systems are two folders and two Knowledge Bases |
| Links are allowed | `rpd` and `catalog` may be links to folders elsewhere |
| The folders must have these names | `rpd` and `catalog`, lower case. A bare repository tree given as the estate folder is refused with a hint |
| A BAR archive must be unpacked first | The catalog is read as a folder tree |

When both halves are there, `report_lineage.csv` links each report column to the repository by name: subject area, presentation table, presentation column. With one half only, the table is still written; with a catalog alone every report column is `unresolved` or marked as not a column reference.

## Extract a Knowledge Base

Put the input in `knowledge/input/`, or in an estate folder, as above.

Every file under `catalog/` is tried, because catalog objects have no file extension; only folders and files named `.git` are left out. A file that is not XML (an image, a template, a `.gitignore`) is counted in `unparsed.csv` as `not_a_catalog_object`; it is never an error.

Then, in a project:

```
java -jar build/obi2pbi.jar extract knowledge/input --out knowledge/full/csv
```

Or with the two halves read where they are, nothing copied (the agent's "Create the Knowledge Base" does this). The repository may be named by the folder holding `oracle/bi/server/base/` or by that `base` folder; either half may be left out, not both; without `--estate` the estate is named `estate`:

```
java -jar build/obi2pbi.jar extract --rpd "<repository folder>" --catalog "<catalog folder>" --out knowledge/full/csv
```

For an estate folder named for its estate, the name may be left out, and without `--out` the Knowledge Base goes to `knowledge/full/csv` under the current folder (the project's own place for it):

```
java -jar build/obi2pbi.jar extract estates/<estate>
```

The extractor is also a jar of its own, `build/kb-extract.jar`, with the same arguments, output and exit codes, for handing over without the other commands: `java -jar build/kb-extract.jar knowledge/input --out knowledge/full/csv`.

| Argument | Meaning |
|---|---|
| `<estate-folder>` | The folder to read. Its name is the estate name unless `--estate` is given; `knowledge/input` is named `estate` |
| `--estate <name>` | Optional: another estate name. Default: `estate` for `knowledge/input` and for `--rpd`/`--catalog`; the folder's name for an estate folder |
| `--rpd <folder>`, `--catalog <folder>` | Instead of an estate folder: each half where it is. A binary `.rpd` file is refused: it must first be saved as MDS XML |
| `--out <folder>` | Where to write. Default: `knowledge/full/csv` under the current folder |
| `--timestamp <text>` | The time stamp for `manifest.csv`, for repeatable output. Default: the current time |

The command prints the counts and the output folder:

```
estate:   sampleapp (rpd)
parsed:   625 objects
skipped:  15 objects
gaps:     110 not modelled  -> knowledge/full/csv/unparsed.csv
errors:   0                 -> knowledge/full/csv/errors.csv
written:  knowledge/full/csv
```

`parsed` and `skipped` are the totals of `coverage.csv`. A part of an object (a column, a level) is counted under its own type, so `parsed` is larger than the number of files. The first line names the halves that were read: `(rpd)`, `(catalog)` or `(rpd + catalog)`. For a catalog, `skipped` also counts each reference that did not resolve. `gaps` is the number of rows in `unparsed.csv` and `errors` the number of rows in `errors.csv`.

| Exit code | Meaning |
|---|---|
| 0 | Written; `errors.csv` has no rows |
| 3 | Written; `errors.csv` has rows. Read them before using the Knowledge Base |
| 2 | Wrong usage; nothing was written |

The output folder is rewritten on every run: its top-level `.csv` files are removed first, and anything else in it is left alone. A folder that is not empty and has no `manifest.csv` was not written by this program and is refused.

A bad source file or object does not stop the run. It becomes a row in `errors.csv`.

## Read `errors.csv` and `unparsed.csv` first

These two files say how far the Knowledge Base can be trusted. They are kept apart on purpose: one is "this went wrong", the other is "this was never read".

**`errors.csv`: something that should have been captured was not.** Exit code 3 means it has rows. Columns: `rpd_id`, `kind`, `source_id`, `object_type`, `reason`.

| `kind` | Means | What to do |
|---|---|---|
| `malformed_xml`, `unreadable` | A source file could not be parsed or read. `source_id` is the file name. (A catalog file that does not parse is not an error: see `not_a_catalog_object` below) | Nothing from that file is in the Knowledge Base. Fix or re-export the file |
| `missing_name`, `invalid_name` | An object has no name, or a name that cannot be part of a Row identifier (only spaces, or containing `::`). `source_id` is the source's own id for the object | That object, and its parts, are left out |
| `unresolved_reference` | A link points at something that was not found. `source_id` is the Row identifier of the row that holds the link, where it has one; for a catalog, the catalog path of the dashboard, page, report or saved filter that holds it, and `object_type` is the referring element (`...expression/v1.1}expr` for a filter that names a saved filter) | The row is still written, with the link empty (in a `..._refs` cell, an empty line). Do not read an empty link as "no link" without looking here. In a catalog export most of these point at `/company_shared/` or another root that was not exported |
| `ambiguous_reference` | A catalog path matches several objects once letter case is ignored | The link is left empty; the reason names the candidates |
| `duplicate_identifier` | Two rows of one table have the same Row identifier, because the source has two objects with the same names | Both rows are written. A join on that identifier matches both |

**`unparsed.csv`: known gaps. Nothing here is a failure.** Columns: `rpd_id`, `kind`, `object_type`, `detail`, `occurrences`.

| `kind` | Means |
|---|---|
| `unmodelled_type` | A whole object type has no reader. One row per file. In the samples: `QueryPrivilege`, `Project`, `LogicalSourceFolder`, `User` |
| `unread_attribute`, `unread_element`, `unread_text` | A part of an object that was read, which no table carries. `detail` is `Tag@attribute`, `Tag` or `Tag#text`; `occurrences` is how many times it occurs. Example: `PhysicalKey@name` is the name of a physical key; no table carries it. For keys and roles the count is of the ones nothing points at: a key a foreign key points at, and a role that holds a privilege package, are read through that link |
| `undiscovered_file` | A file under the repository folder that is not where repository files are expected |
| `unmodelled_type` (catalog) | One row per object type, not per file: `detail` gives the number of objects and the path of one. In the sample: standalone views (which hold the dashboard prompts), scorecards, KPIs, actions, agents and Mobile App Designer objects; BI Publisher reports and data models are `out_of_scope` rows instead |
| `not_a_catalog_object` | Files in the catalog that are not XML, one row per kind of file (PNG image, RTF template, ...), with a count |
| `excluded_by_scope` | Styling attributes of catalog objects (colour, width, font, ...). Left out on purpose and still counted |
| `undecoded_name` | A catalog file whose name on disk holds an escape that cannot be decoded. The name is kept as far as it decodes |
| `redacted_value` | A variable's value was withheld as a credential (see below). `detail` names the variable and the reason |
| `out_of_scope` | A BI Publisher report (`.xdo` folder) or data model (`.xdm` folder) of the catalog: one row per folder, `object_type` `BI Publisher report` or `BI Publisher data model`, `detail` its catalog path, `occurrences` its files. Nothing in it is read and its files make no other row; it moves to Power BI paginated reports as a separate piece of work (deliberate difference 44) |

These rows are found by observation, not from a list: every read of the source is recorded, and whatever was present and never read is reported. If a question needs something that is listed here, the Knowledge Base cannot answer it; go to the source.

`coverage.csv` gives the counts behind both: for each object type, how many were read and how many were skipped. Each `errors.csv` row adds one to `skipped`. For a catalog, `coverage_summary.csv` says what share of the files was read (files seen, XML, not catalog objects, of a type that is read, of a type that is not), and `catalog_versions.csv` counts the objects of each type by the format version they declare.

**Credentials.** A variable's value is withheld when the variable's name suggests a credential (it contains `password`, `passwd`, `pwd`, `secret`, `token`, `credential`, `apikey` or `api key`, in any letter case), and also when its value is the same as such a variable's value. The row stays in `variables.csv` with `redacted` = `true` and its three value cells empty. This is a rule about names: a credential under an innocent name, with a value found nowhere else, is written out, and so is one inside an init block's query (`init_blocks.init_string` is never withheld). Check before sharing a Knowledge Base outside the team.

**What the repository reader deliberately leaves unread.** These stay in `unparsed.csv` on purpose: they do not change what a table or a number is. Occurrences in `sampleapp` / `bi-analytics-2013`:

| Left unread | `sampleapp` | `bi-analytics-2013` |
|---|---:|---:|
| Row counts (`rowCount`) and update times (`lastUpdated`) of tables and columns | 6 / 6 | 10 / 10 |
| Cache settings (`isCacheable`, `cacheExpiry`, `pollFreq`) | 5 | 14 |
| A level's constant and flag (`levelConst`, `isFDUC`) | 22 / 22 | 84 / 84 |
| Flags that say a display name or description is set (`hasDispName`, `hasDispDescription`) | 97 / 97 | 1,899 / 1,899 |
| `iconIndex` | 4 | 3 |
| Internal ids (`mdsid`, `refId`, `objectTypeId`) of parts that nothing refers to | 371 / 411 / 233 | 4,859 / 4,398 / 2,973 |
| `MeasureDefn@isCommutative`, `LogicalColumn@isDerived` | 13 / 2 | 22 / 13 |

Since Story 10.3 (deliberate differences 38 to 43) these are read too: the columns a level lists and its preferred drill path, a column's custom sort order, the descriptions of variables, init blocks and roles, an init block's per-database queries and predecessors, roles and the roles nested in them, and the aliases of presentation columns and hierarchies. Still unread: an init block's connection pool, row-wise cache flag and base time, and the guid of a role no privilege package points at.

## Reading a Knowledge Base

**Start with the two schema files.** Every Knowledge Base folder describes itself:

| File | Holds |
|---|---|
| `schema_tables.csv` | One row per table: what it holds, what one row stands for, its key column, and its layer (`phys`, `bmm`, `pres`, `cat`, or `run` for tables about the extraction itself) |
| `schema.csv` | One row per column: what it means, whether it is the key, which table and column it refers to, `holds_list` (`true` where a cell holds several Row identifiers, one to a line), and a note where there is something to know before joining |
| `schema_watch_outs.csv` | The known traps in reading the Knowledge Base, one to a row, each for one table or for `*` (all tables). An agent reads them before its first query on a table |

To join two tables, find the column in `schema.csv` and use its `references_table` and `references_column`. An empty value in a referring column means the source had no link, or the link did not resolve (then `errors.csv` has a row).

The tables, all 50, in the order of `schema_tables.csv`. Every one is written on every run; a table the estate has nothing for has a header and no rows.

| Table | Holds |
|---|---|
| `physical_tables` | The database tables the repository knows about, with the repository's `description` and, on the relationship table of a parent-child hierarchy, its member, parent, distance and leaf columns |
| `physical_table_definitions` | The SQL of a table that is a query, or the database object's name |
| `physical_columns` | Their columns: data type, precision, `scale`, nullable, external name, and `position` (the column's place in its table in the repository; sort by it, the rows are in identifier order), and `source_column_id` for a column of an alias |
| `physical_joins` | Foreign keys and complex joins between physical tables. Read `kind` first |
| `physical_keys` | The keys declared on physical tables: each key's table, name and columns in order. The repository has no flag that says which key is the primary key |
| `logical_tables` | The tables of the business models |
| `logical_columns` | Their columns, with each formula exactly as written, and `sort_column_id` (the column a custom sort order uses). This is where a measure is defined |
| `logical_keys` | The keys declared on logical tables: each key's table, name, primary flag as written, and columns in order |
| `aggregation_rules` | How each measure is aggregated: the default rule and any rule that replaces it |
| `logical_table_sources` | The ways each logical table is answered from physical tables, with filter, fragment and grain |
| `lts_column_map` | Which physical expression supplies each logical column through each source |
| `lts_tables` | The physical tables each table source is built on, in the source's order |
| `lts_joins` | The joins a table source makes between its tables: join type (`Inner`, `LeftOuter`, ...) and cardinality as written, and the physical join that gives the condition. One join is normally two rows, one under each table |
| `bmm_joins` | The joins between logical tables: inner or outer, and how many rows each side may have |
| `logical_dimensions` | The drill structure behind each hierarchy, with flags for ragged, skip-level and parent-child, and `is_time` for a time dimension |
| `logical_levels` | The levels of each logical dimension, with the column a drill follows, the levels directly below (`child_level_ids`) and directly above (`parent_level_ids`), every column the level holds (`column_ids`) and its preferred drill path (`preferred_drill_level_ids`) |
| `logical_level_keys` | Every key of every level: its name, whether it is the level's primary key, a chronological key, the key shown on drill-down (each as written), and its columns in order |
| `presentation_subject_areas` | The subject areas report authors choose from |
| `presentation_tables` | Their tables |
| `presentation_columns` | Their columns, each tied to its logical column, with the `aliases` an old report may still use |
| `presentation_hierarchies` | The hierarchies a report author sees, each tied to its logical dimension |
| `presentation_levels` | Their levels, in drill order |
| `presentation_level_columns` | The columns shown at each level |
| `lineage` | One row per path: presentation column, logical column, table source, physical table and column |
| `variables` | Repository and session variables with their default values and `description`. Read `redacted` first |
| `init_blocks` | The queries that fill variables, with the blocks that must run first (`predecessor_ids`), `description`, and `is_row_wise` (a block that sets variables named in its query's rows, which have no row in `variables`) |
| `init_block_queries` | The query an init block keeps for each type of database, exactly as written; often not the same as `init_blocks.init_string` |
| `variable_uses` | One row per place a variable is named inside `VALUEOF(...)` in a formula, a filter or an SQL text: the table and row that hold the text, the column, the name as written, and the variable's row, or empty when the name is used and not defined |
| `security_rls` | Which role holds which query privilege, which permission applies to which object, and the row filters. Read `kind` first |
| `roles` | The application roles: name, display name, description, and the roles nested in each (`child_role_ids`) |
| `dashboards` | The dashboards in the Web Catalog. The name is the folder's name |
| `dashboard_pages` | Their pages, each with its dashboard and its place in it |
| `dashboard_contents` | What each dashboard and page holds: page references, reports, dashboard prompts, scorecard views, folders, each with how the reference resolved. Read `resolution` first |
| `analyses` | The reports in the Web Catalog (OBIEE calls a report an analysis) |
| `analysis_criteria` | Their criteria blocks: one query definition each, with the subject area as the catalog wrote it, quotes included |
| `analysis_columns` | Their columns, each with its formula exactly as written. This is where a calculation that exists only in a report is defined |
| `analysis_views` | Their views: what each report is shown as, with the view type in the source's own words |
| `analysis_filters` | Filters: every expression of the filters inside reports and of the saved filters, with parent and depth, and the dashboard prompts placed on pages. Read `scope` first |
| `analysis_prompts` | The prompts defined **inside reports only**. Dashboard prompts are separate objects that are not read, so this table is small (4 rows on the sample, where 991 prompts live in objects of their own) |
| `saved_filters` | The saved filter objects, one row each. Their conditions are in `analysis_filters` |
| `report_lineage` | One row per report column: the presentation column its formula names and, through `lineage`, the logical and physical column, or why there is no link. The only table that joins the catalog to the repository. Read `resolution` first |
| `unparsed` | Known gaps: content in the source that no table carries |
| `errors` | Things that went wrong |
| `coverage` | Objects read and skipped, by object type |
| `catalog_versions` | Catalog objects by type and declared format version |
| `coverage_summary` | What share of the catalog's files was read |
| `schema_tables` | One row per table: what it holds and what one row stands for |
| `schema` | One row per column of every table: its meaning, what it refers to, and what to know before using it |
| `schema_watch_outs` | The known traps in reading the Knowledge Base, one to a row |
| `manifest` | What produced the folder, and the list of its tables. Take the table list from here, not from the folder |

Things to know:

- Row identifiers look like `<estate>::phys::<database>.<schema>.<table>`. They are built from names. Do not split them on `.`: names can contain dots. Use the `*_id` columns to move between tables.
- A formula is held in three columns: `..._text` is the template (`SUM("%1")`), `..._text_desc` is the same with names filled in, and `..._refs` lists what `%1`, `%2` ... stand for. A `..._refs` cell holds **one Row identifier per line**; line 1 is `%1`. Split it on the line feed only, never on spaces. An empty line is a reference that did not resolve.
- "Where does this presentation column come from" is one lookup in `lineage`. A presentation column with no row there is computed from other logical columns: read `logical_columns.derived_expr_refs`. A row that ends at an alias names the alias; `physical_tables.source_table_id` gives the table behind it.
- Some content changes a number without changing its formula. Look for it in `bmm_joins` (an inner join drops rows that have no partner), in `logical_table_sources.where_*` and `security_rls` rows of kind `row_filter` (a filter on a source), and in `variables` (a value used inside a formula or filter).
- A `..._refs` cell can name rows of several tables: a logical column, a logical level (the second argument of `AGO`), a variable, a physical column. The layer part of the identifier (`bmm`, `var`, `phys`) and its shape say which.
- **Where a variable is used** takes two places. A formula that refers to a variable as an object lists it in its `..._refs` cell. A formula, filter or SQL text that names it inside `VALUEOF(...)` does not, and then no list holds it: `variable_uses` has one row for each such name (`owner_table`, `owner_id`, `column`, `name`, `variable_id`). Only a parser can find these, so the extractor writes the table. A row with an empty `variable_id` is a name that is used and not defined in the estate (in `sampleapp`, `WEBLANGUAGE`).
- A hierarchy is never flattened. `logical_dimensions` keeps the three flags `is_ragged`, `is_skipped` and `is_value_based`. A parent-child hierarchy (`is_value_based` = `true`) has no presentation levels; its one column is in `presentation_hierarchies.display_column_id`. For drill order use `presentation_levels.position`, not `logical_levels.position`, which is source order.
- `security_rls` holds three kinds of row, and `kind` decides what the other columns mean. `subject_id` is a name on a `query_privilege` row, a Row identifier of any table on an `object_privilege` row, and a logical table on a `row_filter` row. A row filter's role is not known: the source keeps it only inside the filter text. On a `query_privilege` row, `role` is the role's name in the repository, which can be an opaque text (the sample has one that is two 64-character hexadecimal strings with a space between them: one name, one role); `role_display_name` and `role_guid` are what the role's own object calls it (`BI Author Role`, `BIAuthor`; deliberate difference 27). `schema.csv` has the details.
- **How two database tables join** is in `physical_joins`. A foreign key row gives the table it is declared on (`table1_id`) with its own columns (`columns`), and the table it points at (`table2_id`) with the columns of the key it refers to (`referenced_columns`). Both lists hold Row identifiers, one per line; line *n* of one pairs with line *n* of the other. `table2_id` is empty only when the source names no key or the key was not found. A complex join gives its two tables and a condition. (The first attempt left a foreign key's far side empty; this is deliberate difference 26.)
- **What identifies a row of a table** is in three tables the first attempt did not have (deliberate differences 28 to 30). `physical_keys` has the keys declared on database tables; a foreign key points at one of them, and its `referenced_columns` equals that key's `columns`. The repository does not say which physical key is the primary key: a table with one key has one candidate, a table with none has nothing recorded (in `sampleapp`, 9 of 22 tables, among them every fact table behind Sample Sales). `logical_keys` has the keys of logical tables, with `is_primary` as the repository writes it. `logical_level_keys` has the keys of hierarchy levels; a level usually has one key that identifies a member (`is_primary`) and one that a user sees when drilling (`is_for_drill_down`), and the levels of a time dimension have a chronological key. In all three, `columns` holds Row identifiers one per line, in the repository's order.
- **The joins inside a table source** are in `lts_joins` (deliberate difference 34). A source built on more than one physical table (`lts_tables`) joins them, and `join_type` says how. An `Inner` join drops every row that has no partner in the other table and an outer join keeps them, so the join type decides what a measure counts although no formula mentions it. `LeftOuter` keeps every row of `table1_id`. The columns of the condition are on the `physical_joins` row that `physical_join_id` names. In `bi-analytics-2013`, 16 of the 36 join rows are outer joins.
- **Drill order** is `logical_levels.parent_level_ids` and `child_level_ids` (difference 35), not `position`, which is the order of the file.
- **A parent-child hierarchy** (`logical_dimensions.is_value_based` = `true`) is defined by a relationship table: the table source names it in `logical_table_sources.closure_table_id`, and that table's `physical_tables` row names the member, parent (ancestor), distance and leaf columns (difference 36).
- **`nullable`** is `true` or empty. The export writes the attribute only when it is true (635 columns in the two sample repositories; never `false`), so empty most likely means "not nullable in the repository"; the files do not say so, and the units print `nullable: not stated`.
- **A column's place and decimal digits** are `physical_columns.position` and `scale` (deliberate difference 31). Empty `scale`, `precision` or `nullable` means the repository says nothing; it does not mean 0 or false.
- A catalog Row identifier is `<estate>::cat::<path>`, the path being the folder and object names joined with `/`, decoded from the names on disk and in the letter case the disk has (usually lower case). A part of an object adds `#...` (`#page0`, `#item3`). Names contain dots, commas and spaces: never split the path.
- A catalog reference (`dashboard_contents.reference`) is kept as written. `resolution` says how it was matched to a path: `exact`, `case_normalised` (only after ignoring letter case; the usual outcome, because the export is lower case), `ambiguous` or `unresolved`. `target_id` can name something that has no table: a folder, or an object of a type that is not read.
- `dashboard_contents.position` on a page is not layout order: reports come first, then dashboard prompts, then scorecard views, then folder views. `dashboard_pages.position` is page order.
- A report's formula (`analysis_columns.formula`, `analysis_prompts.column_formula`) is the **whole text** of the source's expression element: its own text and the text of everything nested in it, in source order, with nothing trimmed. A filter text (`analysis_filters.expr_text`, `saved_filters.expr_text`) is the expression's **own text**: what is written directly in it, before, between and after its parts, without the text of nested expressions, because each of those is a row of its own. The catalog holds an expression once; there is no template form and no `..._refs` list for it.
- `analysis_columns.is_computation` says only that the source types the column as something other than a regular column. `false` does not mean the formula is a bare column reference: read the formula.
- A filter is a tree. `analysis_filters` has one row per expression, parent first, then its children in order; `parent_id` and `depth` rebuild the tree (`A and (B or C)` and `A and (B) and C` have the same rows in the same order and differ only there). The row of an and/or group or a comparison holds no condition itself (its `expr_text` is usually white space or empty); the columns, formulas and values are in the leaf rows below it. An operator `prompted` means the value comes from a dashboard prompt at run time and is not in the report.
- `analysis_filters.scope` decides what `owner_id` is: a report (`analysis`), a saved filter (`saved_filter`) or a dashboard page (`dashboard`: a dashboard prompt placed on the page, with a reference and no expression). A filter expression of type `sawx:savedFilter` names a saved filter by path; `resolution` and `target_id` say how it resolved, and the saved filter's own conditions are the `saved_filter` rows whose `owner_id` is that target.
- **From a report column to the database** is `report_lineage`. Read `resolution` first. `exact` and `case_normalised` mean the formula is nothing but `"Table"."Column"` and that presentation column exists in the estate's repository (matched by subject area, table and column name; `case_normalised` when only after ignoring letter case). `alias` means no name matches and exactly one presentation column fits when the aliases the repository keeps for the subject area, table and column count (an old report naming a renamed object); `ambiguous` means several fit that way and none is named. `unresolved` means it is such a reference and nothing in the estate has those names. `not_a_column_reference` means the formula is empty or a calculation: the columns inside a calculation are **not** looked for, so read `reference_text`. `outside_semantic_model` means the formula starts with `XSA(`, an uploaded dataset that was never in the repository.
- `report_lineage.source_state` says whether the presentation column reaches a database column: `sourced` (repository lineage has a row for it), `computed_not_sourced` (found, and calculated in the business model, so there is no physical column: read `logical_columns.derived_expr_refs`), or empty (no presentation column was found).
- **`report_lineage` names one physical column where there may be several.** When `lineage` has more than one row for the presentation column (one for each table source that maps it), `report_lineage` uses the first of them in `lineage.csv` order: the row with the smallest `row_id`. This is a fixed rule, not the source the BI Server would choose for a query. For every path, read `lineage` where `presentation_column_id` is the same. (The first attempt took whichever row it had read last; this is deliberate difference 22.)
- **Linking has only ever succeeded on hand-made data.** The public sample repositories and the sample catalog come from different systems, so on them not one of 11,143 report columns links. The link is tested on two small estates written by hand so that the halves match (`src/test/fixtures/constructed-cases/` and `src/test/fixtures/linked-estate/`). It stays unproven on real data until an estate with both halves from one OBIEE system is available.
- `analysis_prompts` covers prompts inside reports only. Prompts saved as separate view objects, Visual Analyzer project formulas, scorecards, KPIs, actions and agents are not read; `unparsed.csv` counts them.
- Every table is written for every estate. An estate with no catalog has the catalog tables with a header and no rows; `manifest.csv` tells "no dashboards" from "no catalog".
- The column `rpd_id` holds the estate name. It keeps its name from the first Knowledge Base.
- The files are plain CSV: UTF-8, every field quoted, line feeds, rows sorted. Text is exactly as the source wrote it. **Do not open a table in a spreadsheet and save it:** a spreadsheet can alter values that start with `=`, `-`, `+` or `@`, or that look like numbers.
- The same input always gives the same bytes, apart from the time stamp in `manifest.csv`.

## The table-lineage sheet, a jar of its own

A handout for people planning the migration: one flat CSV with one row per chain from a presentation table to the database, for one or more Knowledge Bases. It is its own small jar (`build/table-lineage.jar`, about 20 KB, Java 11 or later), so it can be handed over without the rest.

```
java -jar build/table-lineage.jar samples/bi-analytics-2013/knowledge/full/csv samples/sampleapp/knowledge/full/csv --out table-lineage.csv
```

Columns: `rpd_id`, `subject_area`, `presentation_table`, `logical_table`, `logical_table_source`, `physical_table_alias` (when the mapped table is an alias), `physical_table_original` (the table it stands for; names are `<container>.<name>`), `intermediate_view` (when that table is an opaque view defined by SQL in the repository), `final_table` (the view's SQL verbatim, otherwise the table's name in the database), and `comment`, always empty, for the reader. A presentation table with no lineage still gets a row; an empty cell means not recorded. Rows are sorted, so a re-run is identical. It prints the number of rows, aliases, opaque views and rows with no physical table, and warns when some values would be altered by a spreadsheet (a leading `=`, `+`, `-` or `@`, or numbers such as `00123`): import the file as text to keep them. Exit 0 on success; 2 for wrong usage or a folder that is not a usable Knowledge Base, nothing written.

On the sample estates `bi-analytics-2013` and `sampleapp` it gives the same bytes as the Python handout, `reference/analysis/table-lineage.csv` (157 rows; `TableLineageTest` checks this when both are present).

## The Python tool, `tools/kb.py`

The jar builds the Knowledge Base. Everything after that is `python tools/kb.py <command>`: Python 3.8 or later, standard library only. No program answers a question or writes a document: the tool fetches, joins and checks, and the agent reasons from what it prints.

On Windows write `python tools\kb.py`; where `python` is not found, `py`. `python tools/kb.py` alone lists the commands; each has `--help`.

| Command | Does |
|---|---|
| `load` | Loads `knowledge/full/csv/` into `knowledge/full/kb.sqlite` and writes `knowledge/schema.md` |
| `sql "<one SELECT>" [--area "<name>"]` | Runs one query and prints the rows, each Row identifier as a citation |
| `check-citations <document.md>` | Checks that every citation in a document names a row of the Knowledge Base |
| `areas` | Lists the subject areas, each with its folder name, and whether its own database is current |
| `slice --area "<name>"`, `slice --all` | Cuts the database of one subject area (its Slice). Rarely run by hand: every command that takes `--area` does it when needed |
| `units --area "<name>"` | Lists the units of work of a subject area, in the order to write them |
| `unit <unit-id> --area "<name>" [--part <n>]` | Prints one unit: everything about it, joined, each row with its citation |
| `assemble-doc <document.md>` | Joins the parts a skill wrote into the document, keeping its answers |
| `check-doc <document.md> [--area "<name>"] [--unit <unit-id>] [--required <csv>]` | Checks a document a skill wrote: every required row covered, every citation, quote and answer real |
| `answer <document.md> Q<n> ["<answer>"] [--date <yyyy-mm-dd>]` | Records the answer to an open question in the document itself |
| `fold-answers <document.md>` | Once: moves an old `<name>.answers.md` into its document and deletes the file |
| `check-matches --tab <dashboard>/<tab>` | Checks a tab's matches, and the decisions, against `fsd.md` and the Knowledge Base |
| `find "<term>" [--area "<name>"] [--limit <n>] [--formula "<text>"]`, `find "<term>" --pages` | Lists the columns, or the dashboard pages and reports, that a term may mean, ranked |

Exit codes, for every command: 0 done; 2 wrong usage, a missing input, or a query that could not be run; 3 done, and problems were found.

### The folders

One project holds one estate. Everything is in two folders.

| Path | Holds | Written by |
|---|---|---|
| `knowledge/input/rpd/`, `knowledge/input/catalog/` | The OBIEE export | You |
| `knowledge/full/csv/` | The Knowledge Base, one CSV file per table | The jar's `extract` |
| `knowledge/full/kb.sqlite` | The same, as one database | `load` |
| `knowledge/schema.md` | Every table and column, the links between them, and the watch-outs, in readable form | `load` |
| `knowledge/areas/<area-folder>.sqlite` | One subject area cut out of the database: its Slice | `slice`, or any command with `--area` |
| `artifacts/subject-areas/<area-folder>/` | The as-is document of a subject area: `as-is.md`, its parts in `as-is.parts/`, the skill's `as-is.notes.md` and `as-is.progress.csv`, the check's `as-is.md.check.csv`, the review's `as-is.md.review.csv` | The as-is and review skills, `assemble-doc`, `check-doc`, `answer` |
| `artifacts/subject-areas/<area-folder>/to-be-model.md`, `test-plan.md`, `code/dummy-data/` | The shared design, its test plan, the dummy-data specification and files (each document with its parts, notes and progress, as the as-is document) | The to-be, test-plan and dummy-data skills, `dummy-data` |
| `artifacts/dashboards/<dashboard>/<tab>/` | One tab: `fsd.docx`, `fsd.md`, `fsd.manifest.csv` (a tab with an FSD) or `source.md` (a tab without), `fsd_items.csv`, `matches.csv`, `decisions.csv`, `check.csv`, `trace-questions.md`, `trace-status.md`, `to-be-tab.md`, `test-plan.md` | You (`fsd.docx`, `decisions.csv`), the jar's `fsd-text`, the trace skill or `tab-matches`, `decide`, `check-matches`, the to-be and test-plan skills |
| `artifacts/subject-areas/<area-folder>/gold-names.csv`, `build/` | The gold names Data Engineering fills in; the generated semantic layer: `views/` (only views that are not shared), `model/` (the PBIP project), `DEPLOY.md`, `placeholders.csv`, `model-check.csv`, `compare/` | `gold-names` and Data Engineering; `build-model`, `build-compare`, `compare` |
| `artifacts/stocktake.md`, `artifacts/status.csv` | The map of the estate; where everything stands | `stocktake`, `status` |
| `artifacts/research/<date>/` | The reports the ask skill writes, one per question | The ask skill |

- Every command takes `--knowledge <folder>` (default `knowledge`). A tab's folder is found under `--artifacts <folder>` (default `artifacts`). The examples below were run on the sample with `--knowledge samples/sampleapp/knowledge --artifacts samples/sampleapp/artifacts`.
- A folder name for a subject area, a dashboard or a tab is its name in lower case, with every run of other characters as one hyphen: `Sample Sales` gives `sample-sales`. `areas` prints the folder name of each subject area.
- A subject area is named with `--area`: its name exactly as `areas` lists it, or its Row identifier.
- **Every command first compares the database with the CSV files** (the manifest's content and the size of every table file) and loads it again when they differ or it is missing, saying so in one line. A command with `--area` cuts the Slice the same way: when it is missing, or when the full database, the scope queries or the tool's version changed since it was cut. No command answers from a database that is out of step.
- All SQL that names tables of the Knowledge Base is in `tools/queries/*.sql`, one statement to a file: `scope-` and `scope-fact-` (what belongs to a Slice, and facts about the cut), `areas-`, `units-` (the list of units), `unit-` (what a unit prints), `find-` and `matches-`. The Python code names no table and no column of the Knowledge Base, apart from the manifest, the schema tables and the key column; a test checks that. A kind of unit is added or changed by editing query files.
- `KB_CALL_LOG=<file>` in the environment makes every call append one line (exit code and arguments) to that file; it is an aid for trials and changes nothing else.

The exact text rules a skill must follow, and the contract of every file, are in `docs/skill-conventions.md`.

### Load and query: `load`, `sql`, `check-citations`

```
python tools/kb.py load
python tools/kb.py sql "SELECT [table], rows FROM kb_tables WHERE kind = 'table' AND rows > 0" --limit 50
python tools/kb.py sql "SELECT [column], meaning, references_table, holds_list, note FROM schema WHERE [table] = 'physical_tables'" --full
python tools/kb.py sql "SELECT watch_out_id, watch_out FROM schema_watch_outs WHERE applies_to_table IN ('*', 'physical_tables')" --full
python tools/kb.py sql "SELECT row_id, name FROM physical_tables WHERE name LIKE '%REVENUE%'"
python tools/kb.py check-citations artifacts/research/2026-12-11/where-samp-revenue-f-is-used.md
```

```
loaded:   samples/sampleapp/knowledge/full/kb.sqlite
size:     2113536 bytes
tables:   48, with 1322 rows
lists:    18 list columns, each also as a table <table>__<column>
schema:   samples/sampleapp/knowledge/schema.md
```

| Command | Detail |
|---|---|
| `load` | Loads every table the manifest lists, every column as text. Nothing is written into `csv/`. The database is built beside the old one and put in its place at the end, so a load that fails leaves the old one whole. Needed only to see what it reports |
| `sql` | Prints the statement, `rows:` with the number of rows it gave, and the rows up to `--limit` (10 unless given). A value longer than 300 characters is cut unless `--full` is given; a line break inside a value is shown as `\n`; an empty cell as `(empty)`. `--file <query.sql>` reads the statement from a file. `--area "<name>"` queries the Slice of one subject area: the same tables with only its rows |
| `check-citations` | Prints how many citations it found and how many different rows they name, and each one that names no row, with its line. Text inside fenced blocks is not read. Exit code 3 when a citation names no row, is not closed on its line, or the document has none. It checks that the rows exist, not that the statements about them are true |

**What the database holds beyond the tables of the Knowledge Base.**

| Table | Holds |
|---|---|
| `<table>__<column>` | One for each column the schema marks `holds_list` (a cell with several Row identifiers, one to a line). One entry to a row: the key of the row that holds the list, `position` (from 1), `value`, and `value_table`, the table the entry is a row of. A list column cannot be joined on as it is; this table can |
| `kb_tables` | Every table of the database with its number of rows, and whether it is a table of the Knowledge Base or one added by `load` |
| `kb_ids` | Every Row identifier and the table it is a row of. It is how `sql` knows which values to print as citations, and what `check-citations` checks against |
| `kb_links` | Every resolved link between two rows, from a single cell or from a list: `from_table`, `from_id`, `from_column`, `position` (empty for a single cell), `value`, `value_table`. "What points at this row" is one query on it |
| `kb_scope` | Only in the database of a subject area: what each scope query brought into the Slice (`stage`, `query`, `purpose`, `rows`) |

**What `sql` accepts.** One `SELECT`, which may start with `WITH`. Anything else is refused with exit code 2 and the database is unchanged: a statement that writes, `ATTACH`, `PRAGMA`, two statements in one call. The database is opened read-only as well. A query that runs longer than 60 seconds is stopped. A table or column that does not exist gives the database's message and the query that lists the tables or a table's columns, with exit code 2 and no stack trace. A query that gives no rows ends with exit code 0 and says that this is not proof the thing does not exist.

**The schema is where to start.** `schema_tables` says what each table holds, `schema` what each column means, which table it points at (`references_table`), whether it holds a list (`holds_list`) and what to know before joining on it (`note`), and `schema_watch_outs` lists the known traps, each for one table or for `*`. Two of their column names are words of SQL: write them `[table]` and `[column]`. A trap found in use is added to the watch-outs in `KbSchema`, not worked around in a skill.

**The ask skill** (`skills/obiee-ask`, the agent's "Ask a question about the estate") uses `sql` and `check-citations` and nothing else. It reads the schema and the watch-outs, writes its plan as a chain of declared links, counts before it fetches, and writes a report to `artifacts/research/<date>/<name>.md`. Before the report reaches you it is confirmed twice: the answer is worked out again by another route and the counts compared, every watch-out of the tables used is answered in a line, and `check-citations` passes. The report's status line says which of the three were done. `docs/skill-conventions.md`, section 12, has the contract.

### One subject area: `areas`, `slice`

A skill never reads the whole Knowledge Base. It works on the Slice of one subject area: a database of its own with the same tables and only the rows the subject area needs.

```
python tools/kb.py areas
python tools/kb.py slice --area "Sample Sales"
```

```
subject areas: 3
...
3. Sample Sales
   folder name: sample-sales
   columns: 49, of which measures: 8
   database: current
```

```
slice: "Sample Sales" -> samples/sampleapp/knowledge/areas/sample-sales.sqlite
rows:  670
   stage 1        1  scope-1-1-subject-area
   stage 1       55  scope-1-2-presentation
   stage 1       35  scope-1-3-drill-paths
   stage 1       49  scope-1-4-logical-columns-shown
   stage 2        3  scope-2-1-named-in-formulas
   ...
   stage 8       95  scope-8-3-gaps
       (rows each scope query brought; kept in the table kb_scope of the area's database)
```

What belongs to a Slice is decided by the queries `tools/queries/scope-*.sql` and by nothing else. Each names rows as table and Row identifier and may read what the queries before it chose. The queries of one stage run in order, and the stage is repeated until a whole pass adds nothing; then the next stage runs. In short they bring: the subject area with its presentation tables, columns and drill paths; the logical columns shown and the ones their formulas name; the logical tables whole, with their sources and row filters; lineage and the physical tables behind it, each whole; the joins; the reports whose criteria name the subject area, with their pages and saved filters; permissions and role privileges; the variables used and their uses (`variable_uses`); and the errors and gaps about those rows. The purpose line at the top of each query file says exactly what it brings. An unknown subject area is refused with the list of names (exit code 2).

### Units of work: `units`, `unit`

```
python tools/kb.py units --area "Sample Sales"
python tools/kb.py unit table-02-fact-target --area "Sample Sales"
```

```
units: 27, in the order to write them; rows a document must cover: 274
each line: position. identifier (kind; parts; rows to cover) title
1. overview (overview; 1 part; 6 to cover) Overview of subject area "Sample Sales"
2. table-01-fact-revenue (logical_table; 1 part; 30 to cover) Logical table "Fact Revenue"
...
9. dbtable-01-employee (physical_table; 1 part; 6 to cover) Physical table "EMPLOYEE"
...
22. joins (joins; 1 part; 24 to cover) Joins: how the tables relate
23. hierarchies (hierarchies; 1 part; 8 to cover) Hierarchies: the drill paths
24. variables (variables; 1 part; 1 to cover) Variables: values set per user or per repository
25. security (security; 1 part; 7 to cover) Security: who may see or change what
26. reports (reports; 1 part; 0 to cover) Reports built on the subject area
27. gaps (gaps; 1 part; 0 to cover) Gaps: what was not read, and what went wrong
```

The units, in writing order: the overview; one per logical (business) table; one per physical (database) table, stated whole for the person who builds the new tables; joins; hierarchies; variables; security; reports; saved filters, when there are any; gaps. A unit is not a file: it is printed on demand from the Slice.

`unit` prints three head lines, then blocks. Each block has the purpose of the query that gave it as its heading. A line that states a row ends with the row's citation, and with `REQUIRED` when a document must cover the row. A formula or SQL text is printed exactly as extracted, between back quotes or fence lines.

```
unit table-02-fact-target (kind logical_table): Logical table "Fact Target"
part 1 of 1: this is the whole unit.
rows the document must cover: 9 in this unit, each on a line that ends with REQUIRED. To cite a row, copy the marker in square brackets at the end of its line exactly.

## The logical table.
- logical table: Fact Target; business model: SAMPLESALES; table sources the repository declares for it: 1; columns (counted): 5; of which measures: 2; not shown to report authors in this subject area: 0; table sources described below: 1 [kb:sampleapp::bmm::SAMPLESALES.Fact Target] REQUIRED

## The keys of the logical table.
- Keys: not recorded. The repository declares no key for this logical table.
...
- logical column: Revenue; is: MEASURE; writeable: true; mapped in: 1 of 1 table sources: "SAMP_TARGETS_F" [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Revenue] REQUIRED
  - shown to report authors as: Revenue; in presentation table: Fact Target [kb:sampleapp::pres::Sample Sales.Fact Target.Revenue] REQUIRED
  - aggregation rule: ` SUM("SAMPLESALES"."Fact Target"."Revenue")`; is the default rule: yes [kb:sampleapp::bmm::SAMPLESALES.Fact Target.Revenue#aggr0]
```

A unit is whole: it is listed once, however long it is. One longer than 400 lines is printed in parts (`--part <n>`; the second line says which part it is and how many there are), and no row is cut in two between parts. Where the repository records nothing (no key, no level of detail, nullable absent) the unit says so in words, so that a document does not pass silence off as a fact. What a document must cover is listed in `docs/skill-conventions.md`, section 7.

### Write and check a document: `assemble-doc`, `check-doc`

A skill writes a document as small files, one per section, in `<document without .md>.parts/`: `000-summary.md`, one `<nnn>-<unit-id>.md` per unit, and the question sections. It never rewrites the whole document; the tool builds it.

```
python tools/kb.py assemble-doc artifacts/subject-areas/sample-sales/as-is.md
python tools/kb.py check-doc artifacts/subject-areas/sample-sales/as-is.md
python tools/kb.py check-doc artifacts/subject-areas/sample-sales/as-is.md --unit table-02-fact-target
```

`assemble-doc` joins every `.md` file of the parts folder in file-name order: line feeds, UTF-8, empty lines at the start and end of a part dropped, one empty line between two parts, nothing for an empty part. The same parts always give the same bytes. It prints each part with the lines it became, the number of parts and the number of lines. Exit code 0: written. 2: no parts folder, no part, or an old answers file still beside the document; nothing written. 3: not written, because a typed answer is not yet recorded (see "Answers" below).

`check-doc` finds the subject area from the document (the row `| Subject area | <name> |` of the table at its top) and from the folder the document is in; when the two disagree it stops and asks for `--area`. It makes sure the Slice is current, takes from it the rows the document must cover and the text of every unit, and writes `<document>.check.csv`: one row per finding, only a header when the document passes. It never changes the document.

```
document:   samples/sampleapp/artifacts/subject-areas/sample-sales/as-is.md (status: reviewed)
area:       Sample Sales (named in the document)
required:   274 rows
covered:    274 rows (0 only listed as not described)
citations:  673 [kb:...] checked, 0 [answer:...] checked
questions:  14 open, 0 answered
quotes:     229 texts between backticks or fence lines compared with the units
findings:   0  -> samples/sampleapp/artifacts/subject-areas/sample-sales/as-is.md.check.csv
warnings:   0
```

| Finding | Meaning |
|---|---|
| `not_covered` | A required row is neither cited nor listed under `## Not described` |
| `unknown_citation` | A citation names a row that is not in the subject area's Slice, or one that no unit states, or is not closed on its line |
| `quote_not_in_unit` | In a unit's part, a text between backticks or between fence lines is not in what any unit prints, character for character |
| `citation_from_other_unit` | **Warning.** In a unit's part, a citation that another unit states and its own does not. A section may speak about another unit's row |
| `unknown_answer` | An `[answer:Q<n>]` names a question that has no answer under `## Answered questions` |
| `malformed_question` | A question lacks one of its lines, has a wrong heading or a reused number; an answered question has no date or no answer; or the Open questions section is missing |
| `not_described_without_reason` | An entry under `## Not described` gives no reason |
| `bad_status` | Line 1 is not a status line |
| `reviewed_with_findings` | Marked reviewed, and the check has findings |
| `reviewed_without_review_log` | Marked reviewed, and there is no `<document>.review.csv` beside it |

Each finding names the unit to correct (`unit_id`). Exit code 0: no finding (warnings do not count); 3: findings; 2: a missing input or a subject area it cannot tell. A part named `<nnn>-<unit-id>.md` (or `<nnn>-<unit-id>-p<n>.md`) is compared with that unit; the other parts have their citations checked and their quotes not. So backticks are only for text copied from a unit: a formula, a name, a value. `--required <csv>` replaces the units' list of required rows with another (columns `row_id`, `table`).

`--unit <unit-id>` checks one unit while the document is being written. It reads only that unit's part files, so the document need not be assembled; it prints the same counts for that unit and writes nothing, not even `<document>.check.csv`. Not checked then: the other units, the status line, the questions.

### Answers: `answer`, `fold-answers`

The answer to an open question is kept in the document itself. There is no answers file.

```
python tools/kb.py answer artifacts/subject-areas/sample-sales/as-is.md Q1 "Time." --date 2026-12-11
```

```
recorded:   Q1, answered 2026-12-11, in artifacts/subject-areas/sample-sales/as-is.md
answer:     Time.
The question now stands under 'Answered questions'. A statement that rests on the answer cites [answer:Q1].
```

The question is moved, under its number, from `## Open questions` to the end of `## Answered questions`, with a line `Answered: <date>` and the answer after `Answer:`, exactly as given. Nothing else is changed. Leave the answer text out to record what was typed after `Answer:` in the document. It works on any markdown file with an Open questions section, also a tab's `trace-questions.md`.

- A recorded answer is never changed or removed. Refused with exit code 2 and nothing written: a number that is not an open question, one that is already answered, an empty answer, an answer that differs from one typed in the document.
- `assemble-doc` carries the section `## Answered questions` over from the document that is there, and leaves an answered question out of Open questions. It refuses to overwrite a document that holds a typed answer not yet recorded: the questions are printed and the exit code is 3. So do not delete a document to regenerate it.
- A statement that rests on an answer cites it as `[answer:Q<n>]`.
- `fold-answers <document.md>` is for a document from before that still has `<name>.answers.md` beside it (for `trace-questions.md`: `trace.answers.md`). It puts every answer of that file under Answered questions with its date and deletes the file. Until then `assemble-doc` writes nothing.

## From an FSD to checked matches

One folder per tab, `artifacts/dashboards/<dashboard>/<tab>/`. The Operator puts the FSD there as `fsd.docx`; the trace skill proposes a column for each item; `check-matches` checks the proposal; the Operator records the verdicts. The exact columns and values of every file are in `docs/skill-conventions.md`, section 10.

### Turn the FSD into text

This is the jar's command.

```
java -jar build/obi2pbi.jar fsd-text artifacts/dashboards/sales-overview/monthly/fsd.docx
```

It reads the `.docx` with the JDK's zip and XML support and writes, beside it:

| File | Holds |
|---|---|
| `fsd.md` | The FSD's headings, paragraphs, lists and tables in document order, text as written, every paragraph anchored `[p12]` and every table cell `[t3.r2.c1]` (table, row, grid column). The same file always gives the same bytes |
| `fsd.manifest.csv` | The source file's name, size and SHA-256, so a later step can tell that the FSD changed, and the counts |
| `fsd.sections/` | Only when `fsd.md` has more than 300 lines: `index.md` and the same text in sections of at most 152 lines, cut at headings, for a skill with a short context |

```
# [p1] Functional Specification — Sales Performance Dashboard, tab "Monthly Overview"

## [p7] 3. Filters (slicers at the top of the page)

| [t1.r1.c1] # | [t1.r1.c2] Filter | [t1.r1.c3] Description | [t1.r1.c4] Default |
|---|---|---|---|
| [t1.r2.c1] F1 | [t1.r2.c2] Year | [t1.r2.c3] Calendar year of the order | [t1.r2.c4] Current year |
```

Headings are the paragraphs styled "heading 1" to "heading 6" (or "Title"); a list keeps its bullets or numbers; a merged cell's other positions are cells of their own, `(merged with t1.r2.c1)`, so rows stay aligned; an empty cell keeps its anchor. Not read: images, comments, deleted text of tracked changes, headers, footers, footnotes. An old `.doc` is refused with a request to save it as `.docx`; a file that is not a zip, or a zip with no `word/document.xml`, is refused by name (exit 2). `--out <folder>` writes elsewhere. A `fsd.sections` folder with no `index.md` is not this command's and is refused.

`samples/sampleapp/artifacts/dashboards/sales-overview/monthly/fsd.docx` is a test FSD built from `fsd-source.md` beside it by `src/test/java/obi2pbi/FsdDocxGenerator.java` (JDK only: headings as Word heading styles, the tables as Word tables, the list as a Word list): `java -cp build/classes/main:build/classes/test obi2pbi.FsdDocxGenerator <fsd-source.md> <fsd.docx>`.

### Look a business term up: `find`

```
python tools/kb.py find "net revenue" --area "Sample Sales" --limit 2
python tools/kb.py find --formula "VALUEOF("
```

A short ranked list of the columns users see, by plain text matching (no AI), for the trace skill. It compares the term's words with each presentation column's name, its logical column's name, the table names and the logical column's formulas, ignoring letter case, punctuation and plural endings, and taking a short word as an abbreviation of a longer one (`Discnt` for discount), which counts for less. Columns whose whole name is the term come first, then those with all its words, then those with some.

```
find "net revenue" in samples/sampleapp/knowledge, subject area "Sample Sales"
words looked for: net, revenue
candidates: 16, the first 2 shown (--limit 2)

1. [kb:sampleapp::pres::Sample Sales.Fact Revenue.Revenue]  (some words: revenue; not found: net; score 3)
   subject area "Sample Sales", presentation table "Fact Revenue", column "Revenue"
   logical column [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue]: measure, default aggregation SUM [kb:sampleapp::bmm::SAMPLESALES.Fact Revenue.Revenue#aggr0]
   database columns: [kb:sampleapp::phys::xe.SAMPLESALES.SAMP_REVENUE_A.REVENUE], ... (4 paths to the database)
   report columns: not known (no catalog in this Knowledge Base)
```

| Argument | Meaning |
|---|---|
| `"<term>"` | The words to look for, in quotes when several. May be left out when `--formula` is given |
| `--area "<name>"` | Only the columns of this subject area |
| `--formula "<text>"` | Only columns one of whose formulas contains the text (letter case and runs of spaces ignored). Each candidate then has a line saying which formula matched, with its text (around the match, when it is longer than 160 characters) |
| `--limit <n>` | At most n candidates (default 10); the count of all is printed |
| `--pages` | Look for a dashboard, a dashboard page or a report, not for a column |

With `--pages` the words are compared with the name and catalog path of every dashboard, dashboard page and report (a page's dashboard name counts too). For a page it prints the Row identifier to put in `fsd_items.csv` (`existing_id` of the `replaces` row), its dashboard, its position, and the reports placed on it with their subject areas; for a dashboard, its pages; for a report, its subject areas and the pages that place it.

`find` writes nothing. Exit code 0, also when nothing matches (it says so); 2 for wrong usage or no Knowledge Base. A name that matches is not proof of the same meaning, and no candidate is not proof that the thing does not exist.

### Check the matches: `check-matches`

```
python tools/kb.py check-matches --tab sales-overview/monthly
```

It reads `fsd.md`, `fsd_items.csv` and `matches.csv` (written by the trace skill), `decisions.csv` when the Operator has written it, and the Knowledge Base, and writes `check.csv`: one row per finding (`finding`, `severity`, `file`, `row`, `item_id`, `row_id`, `detail`), only a header when nothing is wrong. It never changes the other files and does not judge whether a match means the right thing.

```
tab:        samples/sampleapp/artifacts/dashboards/sales-overview/monthly (fsd.md, fsd_items.csv, matches.csv)
knowledge:  samples/sampleapp/knowledge
items:      21 that need data, and 1 naming what the tab replaces
matches:    29 rows (27 proposed, 2 unmatched)
decisions:  none yet (decisions.csv is written by the Operator)
failures:   0  -> samples/sampleapp/artifacts/dashboards/sales-overview/monthly/check.csv
warnings:   1 {derived_column=1}  (in the same file; they do not fail the check)
```

| Finding | Severity | Raised when |
|---|---|---|
| `unknown_row` | failure | A column (or a replaced page) is not in the Knowledge Base |
| `no_physical_source` | failure | The column's lineage reaches no database table |
| `item_without_match` | failure | An item of `fsd_items.csv` has no row in `matches.csv` |
| `unknown_anchor` | failure | An anchor is not in `fsd.md` |
| `unknown_item` | failure | `matches.csv` or `decisions.csv` names an item that is not in `fsd_items.csv` |
| `bad_value` | failure | A value the contract does not allow: confidence outside 0-100 or its band, an unknown status, `proposed` with no column, a decision other than `confirmed` / `rejected` |
| `derived_column` | warning | The column is computed by a formula and has no database column of its own |
| `differs_from_existing_report` | warning | The FSD names the page the tab replaces, and the column is not among that page's report columns |

Exit 0: no failure (warnings do not count); 3: failures; 2: a missing input or wrong usage. When the Knowledge Base has no catalog, or the FSD names no page it replaces, the comparison with the existing report is skipped and the run says so.

### Record the decisions

`decisions.csv` holds the Operator's verdicts. Either write it yourself, or tell the agent and it records each verdict with `python tools/kb.py decide --tab <dashboard>/<tab> <item_id> confirmed|rejected [--row <row identifier>] [--note "..."]`. The command appends a row, or replaces the verdict on the same item and column and says so. It refuses an unknown item, a missing column where the item has several proposals or none, and a rejection of a column that was not proposed. The agent records only what you said, never a verdict of its own. The later skills use the confirmed rows only.

| Column | Meaning |
|---|---|
| `item_id` | The item, as in `fsd_items.csv` |
| `decision` | `confirmed` or `rejected` |
| `row_id` | The column the verdict is about. Empty: the item's one proposed column. With `confirmed`, a column that was not proposed is a correction: the column to use instead |
| `note` | The reason; may be empty |

```
"item_id","decision","row_id","note"
"K1","confirmed","","matches the Overview page"
"K3","confirmed","sampleapp::pres::Sample Sales.Fact Target.Revenue","the target, not the actual"
"F4","rejected","","no region in Sample Sales; ask the FSD author"
```

Copy a `row_id` from `matches.csv` or from `find` (without the square brackets and the `kb:` before it), and run `check-matches` again afterwards: it checks the decisions too.

## The migration's own commands (Epic 7)

Each is `python tools/kb.py <command> --help` for the details; all take `--knowledge` and `--artifacts`.

| Command | What it does |
|---|---|
| `stocktake` | Writes `artifacts/stocktake.md`: the counts of the estate, which tabs need which subject areas, what no report uses, reports on no tab, the BI Publisher reports and data models left out of scope, and a proposed order of work (each step one subject area and the tabs it frees). Exit 3 when there is no catalog or no report column is linked to the repository: then no order can be proposed, and the document says why |
| `tab-matches --tab <dashboard>/<tab>` | For a tab without an FSD: writes `fsd_items.csv`, `matches.csv` and `source.md` from the reports placed on the page. A report column linked to the repository is proposed with confidence 100; one that is not (a calculation, an unresolved name) is unmatched with the reason. `--list` lists every tab with its folder and what has been done |
| `decide` | Records one of the Operator's verdicts in `decisions.csv` (see "Record the decisions") |
| `used --area "<name>"`, `units --used`, `unit --used` | What the tabs use of a subject area: walking out from the presentation columns that reports placed on dashboard pages use, whether as a report column or named inside a formula, a filter or a prompt. With `--used`, every row stays `REQUIRED` (the shared design covers the whole subject area) and a row no tab uses is marked `REQUIRED, not used by any tab` |
| `dummy-data --area "<name>"` | Makes invented rows for the new tables from `code/dummy-data/spec.csv`, and checks keys, references and hierarchies. Same file, same bytes. The format is `docs/dummy-data-spec.md` |
| `reset [--yes] [--artifacts]` | A clean slate for a new export: deletes the export in `knowledge/input/rpd/` and `catalog/` (keeping the notes), `knowledge/full/` and `knowledge/areas/`. Without `--yes` it only lists what it would delete. `artifacts/` (people's work) only with `--artifacts`. Keeps `knowledge/schema.md` and `custom_instructions/` |
| `table-lineage --all` or `--area "<name>"` | Writes the table-lineage sheet, one row per chain from a presentation table to the database: `knowledge/full/derived/table-lineage.csv` for the estate and `knowledge/areas/derived/<area-folder>.table-lineage.csv` for each subject area, apart from the Knowledge Base's own CSV files. One predefined query (`tools/queries/table-lineage.sql`); the same bytes as `table-lineage.jar`. Derived, so written again each run and never loaded into the database |
| `gold-names --area "<name>"` or `--all` | Writes `artifacts/subject-areas/<area-folder>/gold-names.csv`: every database table and column of the subject area, whether a tab uses it, and the gold table and column Data Engineering fills in. A rerun keeps every name filled in, adds new rows and keeps a row no longer there as `gone`; a name given in another subject area's file is copied, two different names are a conflict (exit 3) |
| `check-spec --area "<name>" [--partial]` | With `--partial` (one story of a MEPIC at a time), the design's items not in the spec yet are listed as still to do, not findings. Checks the build spec the agent wrote (`to-be-model.spec.json`) against the reviewed design: every item has its entry, every value stands word for word in its item (a field's values are those of its row, the date table's key that of its `Date table:` line), what the design leaves open stays open, the spec is not older than the design. Findings in `to-be-model.spec.check.csv`. Exit 0 passes, 3 findings |
| `build-model --area "<name>" [--partial]` | With `--partial`, builds the part of the model the spec holds so far and lists the rest in `build/to-do.csv` (`status` shows "partly built"). From the build spec that `check-spec` passes (written from the reviewed shared design), `gold-names.csv` and `custom_instructions/semantic-layer.md`: the scripts of the views that are not shared, the semantic model as a PBIP project (TMDL), the deployment checklist, under `build/`. It decides nothing: the date table's key, each column's name, visibility, sort-by column, display folder and summarise are the spec's, and Power BI's default where the design says nothing. The model check reports breaks of the practices (a key shown, a numeric column of a fact that adds up, a relationship between two types) and a shared view whose script does not follow the build settings (`view-settings`). Same inputs, same bytes. Exit 3 when a placeholder is left or the model check finds a break of the practices; 2 when the design is not reviewed |
| `build-compare --area "<name>"`, `compare <obiee.csv> <model.csv> --keys <n>` | The comparison kit (`build/compare/`), layer by layer: profiles of each gold table against OBIEE's database (`gold/<TABLE>/`, from the build spec and `gold-names.csv`), the view tests and the measure tests of the reviewed test plan; and the exact comparison of two exported results (exit 3 on any difference, written to `result.csv`) |
| `shared-views` | Every reporting view of the estate (one per OBIEE business table), the subject areas that read it, and whether it is written and reviewed (its folder `artifacts/shared-views/vw_<name>/`; the list in `artifacts/shared-views/shared-views.csv`); the subject areas in the suggested order, one at a time. Views written in the older flat layout are moved into their folders first, content unchanged |
| `status` | Writes `artifacts/status.csv`: every subject area and tab of the Knowledge Base, the state of each document (none, draft, reviewed, changed since review), open questions and findings, decisions, unresolved fields, the MEPIC, and the next step with the BMad agent and menu item to ask. Exit 3 when a status line cannot be read, a folder matches nothing in the Knowledge Base, or a name in `mepics.md` matches nothing |

`check-doc`, `assemble-doc` and `answer` work on the shared design, the tab's design and the test plan as on the as-is document; the kind of document is its file name. What each holds and what the check reports is in `docs/skill-conventions.md`, section 14.

## Compare with the reference Knowledge Base

`reference/knowledge-base/` holds the Python extractor's output for the sample estates `sampleapp` and `bi-analytics-2013` (repositories) and `sampleapp-v607` (catalog). To check the jar against it:

```
java -jar build/obi2pbi.jar extract estates/sampleapp --estate sampleapp --out samples/sampleapp/knowledge/full/csv
./build.sh compare sampleapp                               # every table in samples/sampleapp/knowledge/full/csv
./build.sh compare sampleapp physical_tables physical_columns
./build.sh compare sampleapp unparsed --where object_type=PhysicalTable
```

For each table it reports rows missing, extra rows, and differing cells. It ignores the reference's `_guarded` columns and skips `manifest`, `schema` and `schema_tables` (`compare-all`, below, compares the manifest too). Options: `--kb <folder>` (default `samples/<estate>/knowledge/full/csv`), `--ref <folder>`, `--source <estate folder>` (default `estates/<estate>`), `--where <column>=<v1>,<v2>` (keep these rows), `--where-not <column>=<value>` (leave these rows out; one value per option, repeatable), `--show <n>`, `--show-explained <n>`.

Differences that are intended are listed, with numbers, in `docs/port-guide/00-read-me-first.md`. Any other difference is a bug. The comparison knows twelve of the intended ones and checks each cell or row; it never passes a difference because of the column it is in:

| Difference | Recognised when |
|---|---|
| 6, reference lists one per line | In a `..._refs` column, the reference's space-joined list and the generated lines are the same identifiers in the same order |
| 5, references resolved whatever the reading order | The reference's list is the generated one with entries missing, and the reference's `errors.csv` reports that many unresolved references for that object. Also the `errors` rows themselves, when the generated Knowledge Base resolves the reference |
| 7, foreign-key columns as Row identifiers | Each source id in the reference's `physical_joins.columns` cell is looked up in the estate's own files (read by the comparison, not by the jar); the identifier built from the names found there must be the generated entry in the same place, and a row of the generated `physical_columns` |
| 19, a credential value withheld under an innocent name | The generated `variables` row is redacted, the reference row is not, and the value the reference wrote is, in the estate's files, the value of a variable whose name suggests a credential. Also the `unparsed` row that records it |

| 8, formula and filter text stored whole | The estate's own file is read again with the JDK's DOM parser and the element the row stands for is found. The reference value must be that element's text before its first nested element; the generated value must be its whole text content for a formula, and for a filter row its text content with nested expressions left out. Also an `unparsed` count of unread text that drops by exactly the number of nested texts counted in the files |
| 9, every expression of a saved filter written | An extra `analysis_filters` row of scope `saved_filter` that is, column for column, what the saved filter's file holds at that position, where the saved filter has exactly as many rows as it has expressions. Also the error row of such a row whose reference did not resolve, the `coverage.skipped` count that follows from those error rows, and the `unparsed` rows for content of saved filters that is now read, when the counts in the files agree |
| 10, parent and depth of each filter row | The two columns `analysis_filters` adds, when the enclosing expression and the depth worked out again from the files are what **every** row says. One wrong value and the columns are reported as unexplained |
| 11, a dashboard prompt reference resolved once | An `errors` row about a global filter view that the reference has exactly twice as often as the generated table, where the generated `dashboard_contents` has one unresolved placement for each generated error of that page. Also the `coverage.skipped` count of that element, when it is exactly halved and the error rows account for it |
| 21, a file name that cannot be decoded is reported | An extra `unparsed` row of kind `undecoded_name`, when the file is in the estate's catalog and the JDK's own decoder also finds its name malformed |
| 26, a foreign key says what it points at | `physical_joins.table2_id`: the reference cell is empty on a foreign key row and the generated value is the table that, in the estate's own files, holds the key the foreign key's link names. The added column `referenced_columns` is checked on every row against the same files: that key's columns, in its own order. Also the `unparsed` counts for the link, the keys and their column lists, when they fall by exactly what the files hold |
| 28, 29, 30, the three key tables | A table the reference does not have is reported as **new table (difference N)**, and only when every row of it is what the estate's own files hold: the comparison reads the files itself (`KeySource`), builds each key's Row identifier from the names there, and requires the same rows, cell for cell, no more and no fewer. Also the `coverage` rows `PhysicalKey` and `LogicalKey`, when they count exactly the keys in the files, and the `unparsed` counts for keys, their names, flags and columns, when the generated count is exactly what the files leave outside what the jar now reads |
| 31, a column's scale and place; 32, a dimension's time flag | The added columns `physical_columns.scale` and `position`, and `logical_dimensions.is_time`, when every value is what the estate's own files say. Also the `unparsed` rows for the two attributes, when they are gone |
| 27, a role's display name and guid | The two columns `security_rls` adds, when on every query privilege row they are what the file of the role says that the row's privilege package points at, and empty on every other row. Also the `unparsed` counts of those two attributes, when they fall by exactly the number of roles so pointed at |
| 22, which lineage row a report column is linked through | In `report_lineage.logical_column_id` and `physical_column_id`: both sides name the same presentation column, the generated value is that of the `lineage` row with the smallest Row identifier, and the reference value is that of another `lineage` row of the same presentation column |
| 38 to 43, what Story 10.3 reads | The new tables `init_block_queries` and `roles` and every added column (`init_blocks`, `logical_levels`, `logical_columns`, `presentation_columns`, `presentation_hierarchies`, `variables`), when every row and value is what the estate's own files say (`KeySource`); rows of one identifier are checked as a group. A `report_lineage` row linked through an alias (`alias`, `ambiguous`) where the reference says `unresolved`, when the link worked out again from the generated names and aliases agrees. Also the `unparsed` rows that are gone, the `coverage` row `DBMapItem`, and a `duplicate_identifier` error the files cause |
| 44, BI Publisher out of scope | An extra `out_of_scope` row, when the estate's catalog has a `.xdo` or `.xdm` folder at that path holding exactly that many files; a `not_a_catalog_object` or `unmodelled_type` count that fell or went, when over the estate it fell by exactly the files under such folders that are not XML, or whose root element is that type (each parsed again with the JDK's parser) |

Difference 8 is also recognised in `report_lineage.reference_text`, which is a copy of the report column's formula: the cell must equal `analysis_columns.formula` on each side, and that difference must itself pass the check for 8.

Differences 7, 8, 9, 10, 19, 21, 26 and 27 need the estate folder, so without it they are listed as unexplained. These are counted per difference number and shown apart, for example `explained cells 9 (difference 5: 2, difference 6: 7)`. Everything else is listed as before. The exit code is 0 when no difference is left unexplained, and the last line says whether anything differed at all.

On the two sample repositories the comparison of every repository table, `errors`, `unparsed` and `coverage` leaves nothing unexplained.

On the sample catalog (`sampleapp-v607`, 5,371 files, about three seconds, in a 96 MB heap) the comparison of every table, unfiltered, leaves nothing unexplained:

```
java -jar build/obi2pbi.jar extract estates/sampleapp-v607 --estate sampleapp-v607 --out samples/sampleapp-v607/knowledge/full/csv
./build.sh compare sampleapp-v607
```

`analyses` (1,607 rows), `analysis_criteria` (1,789), `analysis_views` (10,879), `analysis_prompts` (4), `dashboards`, `dashboard_pages`, `dashboard_contents`, `catalog_versions` and `coverage_summary` are equal to the reference. `analysis_columns` (11,143) differs in 15 formulas (difference 8), and `report_lineage` (11,143) in the same 15, which it copies. `analysis_filters` has 440 texts that gain the white space after a nested expression (8), 1,360 more rows for saved filters (9) and the two added columns (10). `saved_filters` (96) differs in 3 texts, the same way (8). `errors`, `coverage` and `unparsed` differ only as differences 8, 9, 11 and 21 make them.

The sample catalog is a checkout of a public git repository, `github.com/gittestbyat/obiee_sample_git` (`docs/formats/web-catalog-findings.md`, section 2, gives the commit). Link the checkout itself to `estates/sampleapp-v607/catalog`; its `.git` folder is left out by the reader and its `.gitignore` is counted as one of the 5,371 files.

### The whole comparison, and its report

```
./build.sh compare-all          # Linux, macOS
build.cmd compare-all           # Windows
```

This is the evidence that the port matches the first attempt. It needs the three sample estates under `estates/` (above) and takes about fifteen seconds. It:

1. builds the jar;
2. runs `extract` on `estates/sampleapp`, `estates/bi-analytics-2013` and `estates/sampleapp-v607`, writing `samples/<estate>/knowledge/full/csv`;
3. compares all 39 reference tables for each estate, row by row and cell by cell, and `manifest.csv` key by key;
4. builds two small estates with both halves under `build/compare-all/` (`src/test/fixtures/constructed-cases` and `src/test/fixtures/linked-estate`), runs the jar and, if Python 3 is installed, the first attempt's Python program on each, and compares the two outputs. This is the only place where a report column links to a repository;
5. writes `documents/implementation-artifacts/kb-comparison-report.md` and prints the totals.

```
report:   documents/implementation-artifacts/kb-comparison-report.md
estates:  3 compared
tables:   117 table comparisons
rows:     60,138 reference rows compared
unexplained differences: 0
```

The exit code is 0 only when all three estates were compared and nothing is unexplained. The report is written for a reader who has not seen the code: what was compared and how, a line for every table of every estate, each deliberate difference that occurred with its counts and three real examples, anything unexplained, and what the comparison does not prove. It never shows the value of a variable. A sample estate whose folder is missing is reported as not confirmed. `--no-extract` compares what is already in `samples/<estate>/knowledge/full/csv` and `build/compare-all/`; `--out <file>` writes the report elsewhere.

## Where things are

| Path | Holds |
|---|---|
| `src/main/java/obi2pbi/cli` | `Main` and one class per command |
| `src/main/java/obi2pbi/core` | The model, identifiers, `ReportLineage` (the link from report columns to the repository), `VariableUses` (the names inside `VALUEOF(...)`), and `KbSchema`, the one place every table, column and watch-out is declared; the FSD document model (`FsdDocument`, with the anchors). |
| `src/main/java/obi2pbi/in/xml` | The recording XML layer and the audit that finds unread content |
| `src/main/java/obi2pbi/in/mds` | The repository reader |
| `src/main/java/obi2pbi/in/catalog` | The Web Catalog reader: discovery, name decoding, the path index and resolver, and one reader per object type |
| `src/main/java/obi2pbi/in/kb` | Reading a CSV table back, and a whole Knowledge Base through its manifest (the table-lineage sheet and the Java tests read with it) |
| `src/main/java/obi2pbi/in/docx` | The FSD reader: a `.docx` opened as a zip, its document, styles and numbering read into the document model |
| `src/main/java/obi2pbi/out` | The CSV writer, the Knowledge Base writer and `FsdMarkdownWriter` (`fsd.md` and its sections) |
| `src/test/java/obi2pbi` | The test runner, the Java tests, `KbCompare`, and `KbCompareReport`, which writes the comparison report |
| `src/test/fixtures` | Small hand-made input: a repository (`testrpd`), two estates with both halves (`linked-estate`, `constructed-cases`), an FSD as the XML parts of a `.docx` with the `fsd.md` it must give (`fsd`), and a tab's match files with one fault of each kind (`matches`) |
| `tools/kb.py` | The entry point of the Python tool: it lists the commands and hands each to its module |
| `tools/kb_store.py` | Where the folders are, loading the CSV files into the database, opening it (`load`) |
| `tools/kb_sql.py`, `tools/kb_citations.py` | `sql`; the citation form and `check-citations` |
| `tools/kb_queries.py` | Reads the predefined queries of `tools/queries/` and runs them |
| `tools/kb_areas.py` | `areas`, `slice`: runs the scope queries in stages |
| `tools/kb_units.py` | `units`, `unit`: prints what the unit queries give |
| `tools/kb_assemble.py` | `assemble-doc`, `answer`, `fold-answers` |
| `tools/kb_doccheck.py` | `check-doc` |
| `tools/kb_find.py`, `tools/kb_matches.py` | `find`; `check-matches` |
| `tools/queries/` | Every SQL statement that names tables of the Knowledge Base, one to a file: `scope-`, `scope-fact-`, `areas-`, `units-`, `unit-`, `find-`, `matches-` |
| `tools/test_*.py`, `tools/fixtures/` | The tool's tests (Python's `unittest`, run by the build) and what they compare with: a small estate with a catalog and its expected units (`catalog-estate`), and the expected tables of the sample Slices as row counts and checksums (`slice-rows.csv`) |
| `skills/` | The steps of the migration (`obiee-migration`, offered on our agents' menus) and the skills they use (`obiee-as-is`, `obiee-trace`, `obiee-to-be`, `obiee-review`, `obiee-ask`): plain markdown, copied to `.agents/skills/` (GitHub Copilot, started from `.github/agents/obiee-migration.agent.md`) and `.claude/skills/` (Claude) by `./build.sh skills` |
| `docs/skill-conventions.md` | The folders and commands, the text rules for skill-written documents that `check-doc` relies on (sections 1 to 9), the contract of the FSD, items, matches, decisions and check files (10), the ask skill (12), helpers (13), and the designs and test plans (14) |
| `custom_instructions/` | The team's own rules for the agent's skills: `to-be-design.md` (scope, reporting views and their names, what goes to Data Engineering, types), followed by every design where a rule is set; `semantic-layer.md` (the build settings, the team's modelling conventions, deployment), read by `build-model` and the design |
| `knowledge/` | The estate of the project: `input/` for the export, `full/csv/` as `extract` wrote it, `full/kb.sqlite` loaded from it, `areas/` with one database per subject area, `schema.md`. Git-ignored, except `README.md`, `schema.md` and the two notes in `input/` |
| `artifacts/` | Everything written from the Knowledge Base: `subject-areas/<area-folder>/`, `dashboards/<dashboard>/<tab>/`, `research/<date>/` |
| `samples/<name>/` | A sample estate with its own `knowledge/` (git-ignored; made with `extract`) and `artifacts/` (in git: the worked examples) |
| `estates/` | Git-ignored. `estates/<estate>` may hold the input of a sample estate. The earlier top-level `kb/`, `slices/`, `as-is/`, `work/` and `research/` are gone (Story 7.11): everything is under `knowledge/`, `artifacts/` and `samples/` |
| `archive/` | What was built and then replaced, kept so nothing is lost; each folder has a README that says by what |
| `documents/implementation-artifacts/kb-comparison-report.md` | The last full comparison with the reference Knowledge Base |
| `docs/port-guide/` | What the Python program does, and the list of deliberate differences |
