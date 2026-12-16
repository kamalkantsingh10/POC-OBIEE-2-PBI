# Put the repository export here

The repository (RPD) as MDS XML, so that this folder holds:

```
knowledge/input/rpd/
  oracle/bi/server/base/
    PhysicalTable/*.xml
    LogicalTable/*.xml
    PresentationCatalog/*.xml
    ... one folder per object type
```

How to produce it: `documents/planning-artifacts/migration-plan.md`, section 3. A binary `.rpd` file is not read; run `biserverxmlgen` on it first.

Leave this note where it is. The extractor ignores it.
