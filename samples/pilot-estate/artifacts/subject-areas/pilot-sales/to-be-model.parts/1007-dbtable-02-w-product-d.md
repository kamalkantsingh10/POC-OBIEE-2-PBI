### T02. vw_w_product_d
Used by a tab: yes

Proposal (not from OBIEE; to be signed): a reporting view vw_w_product_d over the gold table dim_product, replacing the database table W_PRODUCT_D in Pilot Warehouse.PILOT_DW, type none, not an alias [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D]. Its object in the old database is `W_PRODUCT_D` [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.def.DefaultMulDB]. As-is: section "Database table W_PRODUCT_D".

| Item | Column | Type | Empty allowed | Comes from | Reads from gold |
|---|---|---|---|---|---|
| T02.C01 | product_key | whole number | yes, as recorded | PRODUCT_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.PRODUCT_KEY] | product_key |
| T02.C02 | product_line | text, length: missing | yes, as recorded | PRODUCT_LINE [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.PRODUCT_LINE] | product_line |
| T02.C03 | brand_name | text, length: missing | yes, as recorded | BRAND_NAME [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.BRAND_NAME] | brand_name |
| T02.C04 | product_name | text, length: missing | yes, as recorded | PRODUCT_NAME [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.PRODUCT_NAME] | product_name |
| T02.C05 | pack_size | text, length: missing | yes, as recorded | PACK_SIZE [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.PACK_SIZE] | pack_size |

Key: W_PRODUCT_D_PK, made of PRODUCT_KEY (T02.C01) [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_PRODUCT_D.key.W_PRODUCT_D_PK]. Proposal (not from OBIEE; to be signed): the view's key is product_key. Whether this key is the primary key: missing (the repository does not say).
Links: W_SALES_F_FK_PRODUCT, from the view of W_SALES_F to this view (see Relationships).
Read by: the source "W_PRODUCT_D" of the business table Dim Product (see the Dim Product design).
Missing for this table: indexes, partitioning, volumes, how and when it is loaded. Precision and external name of each column: not recorded in the export.
