# knowledge/

Everything the tools know about the OBIEE estate. One project holds one estate.

| Here | What it is | Who writes it |
|---|---|---|
| `input/rpd/` | The repository export (MDS XML) | You |
| `input/catalog/` | The Web Catalog | You |
| `full/csv/` | The Knowledge Base: one CSV file per table | `extract` |
| `full/kb.sqlite` | The same, as one database | `python tools/kb.py load` |
| `areas/<subject-area>.sqlite` | One subject area cut out of it | `python tools/kb.py slice` (Epic 6) |
| `schema.md` | Every table and column, the links between them, and the watch-outs | `load`; the same for every estate |

Only `input/` is yours to fill. Either half may be left empty. Then:

```
java -jar build/obi2pbi.jar extract knowledge/input --estate <estate name> --out knowledge/full/csv
python tools/kb.py load
```

`<estate name>` is a short name of your choosing: lower-case letters and digits, with single hyphens between groups (`sales-prod`). It becomes the first part of every row identifier.

Nothing under `input/`, `full/` or `areas/` is committed to git. This page, the two notes in `input/` and `schema.md` are.
