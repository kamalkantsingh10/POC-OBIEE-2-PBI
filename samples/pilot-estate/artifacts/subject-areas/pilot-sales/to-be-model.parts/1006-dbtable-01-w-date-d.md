### T01. vw_w_date_d
Used by a tab: yes

Proposal (not from OBIEE; to be signed): a reporting view vw_w_date_d over the gold table dim_calendar, replacing the database table W_DATE_D in Pilot Warehouse.PILOT_DW, type none, not an alias [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D]. Its object in the old database is `W_DATE_D` [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.def.DefaultMulDB]. As-is: section "Database table W_DATE_D".

| Item | Column | Type | Empty allowed | Comes from | Reads from gold |
|---|---|---|---|---|---|
| T01.C01 | date_key | whole number | yes, as recorded | DATE_KEY, the old column [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.DATE_KEY] | date_key |
| T01.C02 | cal_year | whole number | yes, as recorded | CAL_YEAR [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.CAL_YEAR] | calendar_year |
| T01.C03 | cal_quarter | text, length: missing | yes, as recorded | CAL_QUARTER [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.CAL_QUARTER] | calendar_quarter |
| T01.C04 | cal_month | text, length: missing | yes, as recorded | CAL_MONTH [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.CAL_MONTH] | calendar_month |

Key: W_DATE_D_PK, made of DATE_KEY (T01.C01) [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_DATE_D.key.W_DATE_D_PK]. Proposal (not from OBIEE; to be signed): the view's key is date_key. Whether this key is the primary key: missing (the repository does not say).
Links: W_SALES_F_FK_DATE, from the view of W_SALES_F to this view (see Relationships).
Read by: the source "W_DATE_D" of the business table Dim Date (see the Dim Date design).
Missing for this table: indexes, partitioning, volumes, how and when it is loaded. Precision and external name of each column: not recorded in the export.
