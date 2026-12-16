### Security

#### S01. Row filter on the source W_SALES_F of Fact Sales
Used by a tab: yes
Role: the filter names the role "Pilot Regional Viewer" [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#filter]. The export does not say which users hold it.
Filters: the condition, exactly as recorded:

```
Position(';Pilot Regional Viewer;' in ';' || VALUEOF(NQ_SESSION.ROLES) || ';') = 0 OR "Pilot Warehouse"."PILOT_DW"."W_REGION_D"."REGION_NAME" = VALUEOF(NQ_SESSION."PILOT_VIEWER_REGION")
```

[kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#filter]
Replaces: the row filter on the source W_SALES_F of Fact Sales [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#filter].
As-is: section "Security".
Proposal: none until Q2 is answered.
DAX: none until Q2 is answered.

#### S02. Read on the subject area Pilot Sales, held by Pilot Regional Viewer
Used by a tab: yes
Role: "Pilot Regional Viewer" (role name in the repository: Pilot Regional Viewer).
Filters: the permission "read" on the subject area "Pilot Sales", held through the privilege package "Pilot Viewer Package" [kb:pilot-estate::sec::obj.Pilot Viewer Read.o0].
Replaces: the permission [kb:pilot-estate::sec::obj.Pilot Viewer Read.o0].
As-is: section "Security".
The permission restricts who may read the subject area; it is not a row filter. How it is carried is a decision (Q6).
DAX row filter: none; the permission is carried as Q6 decides (its options are in the question).

#### Also in this unit
- The role "Pilot Regional Viewer" holds the query privilege "Pilot Viewer Query Limits" through the package "Pilot Viewer Package" [kb:pilot-estate::sec::pkg.Pilot Viewer Package.q0]. It is neither a row filter nor an object permission, so it has no S item; its members are not in the export (question Q6).
