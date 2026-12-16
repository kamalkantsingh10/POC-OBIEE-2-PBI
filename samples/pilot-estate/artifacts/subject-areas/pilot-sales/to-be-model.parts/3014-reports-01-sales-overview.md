#### M05. Margin %
Used by a tab: yes
Replaces: the column 4 of the report "margin by month", heading "Margin %" [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.4]; the report sits on the tab "monthly" of the dashboard "sales overview" [kb:pilot-estate::cat::pilot sales/_portal/sales overview/monthly#item0].
OBIEE formula, exactly as extracted [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.4]:
```
("Sales Facts"."Revenue" - "Sales Facts"."Cost") / "Sales Facts"."Revenue" * 100
```
Aggregation: not recorded in the export (a report calculation over the columns of the report).
Read from: M03 and M01 (its formula is built on those measures; the division is made with DIVIDE).
As-is: section "Reports on dashboard 'sales overview'".
Home table: Fact Sales
Format: #,0.0
Display folder: Sales Facts
Description: The margin as a percentage of revenue, as the report "margin by month" shows it; replaces the report column "Margin %".
Proposal (not from OBIEE; to be signed): the revenue less the cost, divided by the revenue, multiplied by 100 as OBIEE does, so the format is a number with one decimal place and not a percentage. What OBIEE gives when the revenue is zero is missing: the export does not record it.

DAX (proposal, to be signed):

    Margin % = DIVIDE ( [Gross Margin], [Revenue] ) * 100
