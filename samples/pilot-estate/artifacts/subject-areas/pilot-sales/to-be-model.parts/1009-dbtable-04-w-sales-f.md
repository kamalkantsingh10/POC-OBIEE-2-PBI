### T04. vw_w_sales_f
Used by a tab: yes

Proposal (not from OBIEE; to be signed): a reporting view vw_w_sales_f over the gold table fact_sales, replacing the database table W_SALES_F in Pilot Warehouse.PILOT_DW, type none, not an alias [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F]. Its object in the old database is `W_SALES_F` [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.def.DefaultMulDB]. As-is: section "Database table W_SALES_F".

| Item | Column | Type | Empty allowed | Comes from | Reads from gold |
|---|---|---|---|---|---|
| T04.C01 | date_key | whole number | yes, as recorded | DATE_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.DATE_KEY] | date_key |
| T04.C02 | product_key | whole number | yes, as recorded | PRODUCT_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.PRODUCT_KEY] | product_key |
| T04.C03 | region_key | whole number | yes, as recorded | REGION_KEY [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.REGION_KEY] | region_key |
| T04.C04 | sales_amt | number, precision: not recorded, decimal places: missing | yes, as recorded | SALES_AMT [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.SALES_AMT] | sales_amount |
| T04.C05 | units_sold | number, precision: not recorded, decimal places: missing | yes, as recorded | UNITS_SOLD [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.UNITS_SOLD] | quantity_sold |
| T04.C06 | cost_amt | number, precision: not recorded, decimal places: missing | yes, as recorded | COST_AMT [kb:pilot-estate::phys::Pilot Warehouse.PILOT_DW.W_SALES_F.COST_AMT] | cost_amount |

Key: missing. The export records no key for this table (open question Q1).
Links: W_SALES_F_FK_DATE, W_SALES_F_FK_PRODUCT and W_SALES_F_FK_REGION, from this view to the views of W_DATE_D, W_PRODUCT_D and W_REGION_D (see Relationships).
Read by: the source "W_SALES_F" of the business table Fact Sales (see the Fact Sales design).
Missing for this table: indexes, partitioning, volumes, how and when it is loaded. Precision of each amount column: not recorded in the export.
