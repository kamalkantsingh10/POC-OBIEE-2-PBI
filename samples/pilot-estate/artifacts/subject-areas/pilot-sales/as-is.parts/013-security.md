## Security

### Row filters

One row filter restricts the source "W_SALES_F" of the business table Fact Sales. Its filter, exactly, is:

```
Position(';Pilot Regional Viewer;' in ';' || VALUEOF(NQ_SESSION.ROLES) || ';') = 0 OR "Pilot Warehouse"."PILOT_DW"."W_REGION_D"."REGION_NAME" = VALUEOF(NQ_SESSION."PILOT_VIEWER_REGION")
```

[kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#filter] The filter names the names ROLES and PILOT_VIEWER_REGION inside VALUEOF(...); see the section Values set per user or for the whole system and open question Q3.

### Permissions on objects

| Permission | On | Privilege package | Held by | Evidence |
|---|---|---|---|---|
| read | subject area "Pilot Sales" | Pilot Viewer Package | Pilot Regional Viewer | [kb:pilot-estate::sec::obj.Pilot Viewer Read.o0] |

### Roles that hold a privilege package

| Role (display name) | Role name in the repository | Role guid | Query privilege | Privilege package | Kind | Evidence |
|---|---|---|---|---|---|---|
| Pilot Regional Viewer | Pilot Regional Viewer | not recorded in the repository | Pilot Viewer Query Limits | Pilot Viewer Package | query_privilege | [kb:pilot-estate::sec::pkg.Pilot Viewer Package.q0] |
