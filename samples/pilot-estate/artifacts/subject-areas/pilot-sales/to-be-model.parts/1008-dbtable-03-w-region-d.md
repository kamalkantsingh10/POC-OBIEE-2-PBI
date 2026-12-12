### T03. vw_w_region_d
Used by a tab: yes

Proposal (not from OBIEE; to be signed): a reporting view vw_w_region_d over the gold table "gold name: missing", replacing the database table W_REGION_D in Pilot Warehouse.PILOT_DW, type none, not an alias [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D]. Its object in the old database is `W_REGION_D` [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.def.DefaultMulDB]. As-is: section "Database table W_REGION_D".

| Item | Column | Type | Empty allowed | Comes from | Reads from gold |
|---|---|---|---|---|---|
| T03.C01 | region_key | whole number | yes, as recorded | REGION_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.REGION_KEY] | gold name: missing |
| T03.C02 | region_name | text, length: missing | yes, as recorded | REGION_NAME [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.REGION_NAME] | gold name: missing |
| T03.C03 | country_name | text, length: missing | yes, as recorded | COUNTRY_NAME [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.COUNTRY_NAME] | gold name: missing |

Key: W_REGION_D_PK, made of REGION_KEY (T03.C01) [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_REGION_D.key.W_REGION_D_PK]. Proposal (not from OBIEE; to be signed): the view's key is region_key. Whether this key is the primary key: missing (the repository does not say).
Links: W_SALES_F_FK_REGION, from the view of W_SALES_F to this view (see Relationships).
Read by: the source "W_REGION_D" of the business table Dim Region; the business table Fact Sales joins this table (see the Dim Region and Fact Sales designs).
Missing for this table: indexes, partitioning, volumes, how and when it is loaded. Precision and external name of each column: not recorded in the export. Gold names: missing for the table and all three columns (open question, "Gold names to fill in").
