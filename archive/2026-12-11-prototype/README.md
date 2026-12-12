# Archive: prototype of 10 and 11 December 2026, and two port-guide files

Not current. Kept so nothing is lost.

| Here | What it was | Replaced by |
| --- | --- | --- |
| `java/` | The jar command `lookup` with fixed walks (`--impact`, `--sources`), its core and its tests. Never committed | `python tools/kb.py sql` and the ask skill (Epic 5). No program answers a question any more |
| `tools/` | `kbq.py`, a Python library of query functions over the CSV files, and its tests. Never committed | `tools/kb.py`: one SQLite database, queried with SQL |
| `skills/obiee-ask/` | The first ask skill, written against the two above | `skills/obiee-ask/` as rewritten in Epic 5 |
| `research/` | One sample report the first ask skill wrote | Reports under `artifacts/research/<date>/` |
| `port-guide/` | Parts 1 and 2 of the guide for porting the first attempt's Python extractor to Java: the repository reader and the catalog reader | Nothing: the port is finished and tested. Parts 0 and 3 are still in `docs/port-guide/` |
