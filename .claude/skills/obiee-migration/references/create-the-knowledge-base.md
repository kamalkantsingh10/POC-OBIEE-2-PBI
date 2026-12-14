# Create the Knowledge Base

Menu step 1. The jar reads the OBIEE export and writes the Knowledge Base to `knowledge/full/csv/`; the tool loads it into one database. Nothing is copied: the export is read where it is.

## Step 1. What is there already

- If `build/obi2pbi.jar` is missing, the jar is not built: give the user `./build.sh` (Linux, macOS) or `build.cmd` (Windows), and stop.
- If `knowledge/full/csv/manifest.csv` exists, a Knowledge Base is already there. Read its `rpd_ids` row (the estate's name) and its `extracted_at` row, tell the user, and say that building again replaces it. Go on only when they say yes. Its `halves_present:<estate>` row says which halves it was built from: if the new build leaves out one of them, say what goes with it (no catalog: the dashboards, tabs and reports; no repository: the subject areas) before asking.

## Step 2. The estate's name: never asked

The name begins every identifier the documents cite, so it must stay the same from one build to the next; a project holds one estate, so it need not say which. The jar names it `estate` when no name is given, so the commands below leave `--estate` out. Add `--estate <name>` only when a Knowledge Base is there already and its `rpd_ids` row names it otherwise (keep that name), or when the user gives one.

## Step 3. Ask, in one message

1. **Where the repository export is.** A folder of MDS XML: the one that holds `oracle/bi/server/base/`, or that `base` folder itself.
2. **Where the Web Catalog is.** The folder the catalog's folders were copied to (their names are encoded, with `+` and `%2e`).

Either export may be missing, not both: without a catalog there are no dashboards or tabs to migrate; without the repository there are no subject areas. If the user has already put the export into `knowledge/input/rpd/` and `knowledge/input/catalog/`, that is the answer to 1 and 2.

Before running anything:

- A repository given as one `.rpd` file cannot be read: it must first be saved as MDS XML documents with the Oracle BI Administration Tool. Say so, and wait.
- A catalog given as one archive file must be unpacked into folders first. Say so, and wait.

## Step 4. Build it

Put each path in double quotes (they may hold spaces). Leave out the option of a half the user does not have.

```
java -jar build/obi2pbi.jar extract --rpd "<repository folder>" --catalog "<catalog folder>" --out knowledge/full/csv
```

When the export is in `knowledge/input/`: `java -jar build/obi2pbi.jar extract knowledge/input --out knowledge/full/csv`. Either way, add `--estate <name>` only in the cases of step 2.

- **Exit 0**: go on.
- **Exit 3**: written, and problems were recorded in `knowledge/full/csv/errors.csv`. Say how many (the `errors:` line); the documents will state the ones that matter. Go on.
- **Exit 2**: nothing written. Show the message: it says which path or name is wrong and why. Ask again for that one only.

Then:

```
python tools/kb.py load
```

## Step 5. Report

Give the user the `estate:` line (which halves were read), the `parsed:` and `errors:` lines of `extract`, and from `load` the database file with its tables and rows. Then offer step 2, "Prepare the subject areas".
