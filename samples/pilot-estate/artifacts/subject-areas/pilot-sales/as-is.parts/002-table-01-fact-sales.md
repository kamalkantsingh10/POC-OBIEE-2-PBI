## Business table Fact Sales

Fact Sales is a business table of the business model "Pilot Sales BM" [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales]. It has 4 columns, 3 of them measures, and one table source [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales]. Its keys are not recorded: the repository declares no key for this business table.

### Keys

Keys: not recorded.

### Measures

| Measure | How it is summarised | Can be typed into | In sources | Evidence |
|---|---|---|---|---|
| Cost | `SUM("Pilot Sales BM"."Fact Sales"."Cost")`, the default rule | no | 1 of 1: W_SALES_F | [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Cost] [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Cost#aggr0] |
| Revenue | `SUM("Pilot Sales BM"."Fact Sales"."Revenue")`, the default rule | no | 1 of 1: W_SALES_F | [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Revenue] [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Revenue#aggr0] |
| Units Sold | `SUM("Pilot Sales BM"."Fact Sales"."Units Sold")`, the default rule | no | 1 of 1: W_SALES_F | [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Units Sold] [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Units Sold#aggr0] |

The three measures are shown to report authors in the presentation table Sales Facts under the same names [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Cost] [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Revenue] [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Units Sold].

### Fields

| Field | In sources | Evidence |
|---|---|---|
| Gross Margin | 0 of 1: none | [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Gross Margin] |

Gross Margin is not a measure. Its formula, exactly, is `"Pilot Sales BM"."Fact Sales"."Revenue" - "Pilot Sales BM"."Fact Sales"."Cost"` [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.Gross Margin]. It is shown to report authors in the presentation table Sales Facts [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Gross Margin].

### Measures and fields report authors do not see

No column of this business table is hidden from report authors (not shown to report authors in this subject area: 0).

### Where the data comes from

#### Source "W_SALES_F"

The source is active: true [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F]. Its priority group is not recorded (empty; it does not mean lowest) [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F]. The repository gives this source no level of detail. Its content filter (where) is:

```
Position(';Pilot Regional Viewer;' in ';' || VALUEOF(NQ_SESSION.ROLES) || ';') = 0 OR "Pilot Warehouse"."PILOT_DW"."W_REGION_D"."REGION_NAME" = VALUEOF(NQ_SESSION."PILOT_VIEWER_REGION")
```

[kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F] A row filter restricts this source; it is stated in the section Security.

The source reads these database tables (each has its own section):

| Database table | Schema | Type | Evidence |
|---|---|---|---|
| W_SALES_F | Pilot Warehouse.PILOT_DW | none | [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table0] |
| W_REGION_D | Pilot Warehouse.PILOT_DW | none | [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table1] |

See the sections Database table W_SALES_F and Database table W_REGION_D. For W_REGION_D the export says that no column of this source is mapped from it, and that the source still joins it.

The join the source makes between them:

| Listed under | From | To | Join type | Cardinality | On | Evidence |
|---|---|---|---|---|---|---|
| W_SALES_F | W_SALES_F | W_REGION_D | Inner | MANY TO ONE | foreign key "W_SALES_F_FK_REGION": "W_SALES_F" ("REGION_KEY") = "W_REGION_D" ("REGION_KEY") | [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#table0.join0] |

The mapping of the source:

| Field | Database column | Type, nullable | Evidence |
|---|---|---|---|
| Revenue | W_SALES_F.SALES_AMT | DOUBLE, nullable true | [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#map0] |
| Units Sold | W_SALES_F.UNITS_SOLD | DOUBLE, nullable true | [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#map1] |
| Cost | W_SALES_F.COST_AMT | DOUBLE, nullable true | [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F#map2] |

### Points to note

- The content filter of the source names the role "Pilot Regional Viewer" and the name PILOT_VIEWER_REGION inside VALUEOF(...) (see the sections Security and Values set per user or for the whole system) [kb:pilot-estate::bmm::Pilot Sales BM.Fact Sales.src.W_SALES_F].
