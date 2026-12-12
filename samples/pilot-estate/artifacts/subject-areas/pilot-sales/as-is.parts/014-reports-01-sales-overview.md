## Reports on dashboard "sales overview"

The dashboard "sales overview" has the catalog path `pilot sales/_portal/sales overview/dashboard layout` and lists 2 pages, both of which place a report built on this subject area [kb:pilot-estate::cat::pilot sales/_portal/sales overview/dashboard layout].

### Pages of the dashboard

| Page | Name | Catalog path | Listed by the dashboard as | Places | Evidence |
|---|---|---|---|---|---|
| 0 | monthly | `pilot sales/_portal/sales overview/monthly` | `Monthly` | the reports revenue by month and margin by month, and the dashboard prompt `/shared/Pilot Sales/Prompts/Year Prompt` | [kb:pilot-estate::cat::pilot sales/_portal/sales overview/monthly] [kb:pilot-estate::cat::pilot sales/_portal/sales overview/dashboard layout#page0] |
| 1 | by product | `pilot sales/_portal/sales overview/by product` | `By Product` | the reports revenue by product and units by region | [kb:pilot-estate::cat::pilot sales/_portal/sales overview/by product] [kb:pilot-estate::cat::pilot sales/_portal/sales overview/dashboard layout#page1] |

The dashboard prompt on page 0 is placed with the reference case_normalised, and its prompt target is pilot-estate::cat::pilot sales/prompts/year prompt [kb:pilot-estate::cat::pilot sales/_portal/sales overview/monthly#item2]. The condition it sets has no operator (none) and refers to `/shared/Pilot Sales/Prompts/Year Prompt` [kb:pilot-estate::cat::pilot sales/_portal/sales overview/monthly#gfilter0].

### Report "margin by month"

Catalog path `pilot sales/reports/margin by month`. One criteria block, on the subject area `"Pilot Sales"` [kb:pilot-estate::cat::pilot sales/reports/margin by month]. Five columns:

| # | Id | Is | Formula | Shows as | Matched to a presentation column | Source state | Evidence |
|---|---|---|---|---|---|---|---|
| 0 | c0 | plain column | `"Date"."Year"` | "Date"."Year" | exact | sourced | [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.0] |
| 1 | c1 | plain column | `"Date"."Month"` | "Date"."Month" | exact | sourced | [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.1] |
| 2 | c2 | plain column | `"Sales Facts"."Revenue"` | "Sales Facts"."Revenue" | exact | sourced | [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.2] |
| 3 | c3 | plain column | `"Sales Facts"."Gross Margin"` | "Sales Facts"."Gross Margin" | exact | computed, not sourced | [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.3] |
| 4 | c4 | CALCULATION, heading `Margin %` | `("Sales Facts"."Revenue" - "Sales Facts"."Cost") / "Sales Facts"."Revenue" * 100` | no presentation column recorded (the formula names "Sales Facts"."Revenue" and "Sales Facts"."Cost") | no match recorded | no source state recorded | [kb:pilot-estate::cat::pilot sales/reports/margin by month#c0.4] |

The report's filter is prompted (operator prompted; expression type sawx:special) and contains one expression, `"Date"."Year"`, with no operator [kb:pilot-estate::cat::pilot sales/reports/margin by month#f0.0] [kb:pilot-estate::cat::pilot sales/reports/margin by month#f0.1]. The report has two views: a compound view that arranges one other view and is bound to no column, and a table view bound to 5 columns [kb:pilot-estate::cat::pilot sales/reports/margin by month#view0] [kb:pilot-estate::cat::pilot sales/reports/margin by month#view1].

Column 4 is the calculation. Its formula names "Sales Facts"."Revenue" and "Sales Facts"."Cost", and the export records no link of it to a presentation column.

### Report "revenue by month"

Catalog path `pilot sales/reports/revenue by month`. One criteria block, on the subject area `"Pilot Sales"` [kb:pilot-estate::cat::pilot sales/reports/revenue by month]. Four columns, all plain columns, all matched exactly to a presentation column and sourced:

| # | Id | Formula | Evidence |
|---|---|---|---|
| 0 | c0 | `"Date"."Year"` | [kb:pilot-estate::cat::pilot sales/reports/revenue by month#c0.0] |
| 1 | c1 | `"Date"."Month"` | [kb:pilot-estate::cat::pilot sales/reports/revenue by month#c0.1] |
| 2 | c2 | `"Sales Facts"."Revenue"` | [kb:pilot-estate::cat::pilot sales/reports/revenue by month#c0.2] |
| 3 | c3 | `"Sales Facts"."Units Sold"` | [kb:pilot-estate::cat::pilot sales/reports/revenue by month#c0.3] |

Its filter is an and of two parts [kb:pilot-estate::cat::pilot sales/reports/revenue by month#f0.0]: a prompted filter on `"Date"."Year"` [kb:pilot-estate::cat::pilot sales/reports/revenue by month#f0.2]; and an equal comparison of the expression `"Region"."Country"` with the string `Freedonia` [kb:pilot-estate::cat::pilot sales/reports/revenue by month#f0.3] [kb:pilot-estate::cat::pilot sales/reports/revenue by month#f0.4] [kb:pilot-estate::cat::pilot sales/reports/revenue by month#f0.5]. The report has a compound view and a table view bound to 4 columns [kb:pilot-estate::cat::pilot sales/reports/revenue by month#view1].

### Report "revenue by product"

Catalog path `pilot sales/reports/revenue by product`. One criteria block, on the subject area `"Pilot Sales"` [kb:pilot-estate::cat::pilot sales/reports/revenue by product]. Five columns, all plain columns, all matched exactly and sourced:

| # | Id | Formula | Evidence |
|---|---|---|---|
| 0 | c0 | `"Product"."Product Line"` | [kb:pilot-estate::cat::pilot sales/reports/revenue by product#c0.0] |
| 1 | c1 | `"Product"."Brand"` | [kb:pilot-estate::cat::pilot sales/reports/revenue by product#c0.1] |
| 2 | c2 | `"Product"."Product"` | [kb:pilot-estate::cat::pilot sales/reports/revenue by product#c0.2] |
| 3 | c3 | `"Sales Facts"."Revenue"` | [kb:pilot-estate::cat::pilot sales/reports/revenue by product#c0.3] |
| 4 | c4 | `"Sales Facts"."Units Sold"` | [kb:pilot-estate::cat::pilot sales/reports/revenue by product#c0.4] |

Its filter is prompted (operator prompted; expression type sawx:special), on `"Product"."Product Line"` [kb:pilot-estate::cat::pilot sales/reports/revenue by product#f0.0] [kb:pilot-estate::cat::pilot sales/reports/revenue by product#f0.1]. Its prompt is a multi-select column prompt, with the operator `in`, asking about `"Product"."Product Line"` [kb:pilot-estate::cat::pilot sales/reports/revenue by product#p0]. The report has a compound view and a table view bound to 5 columns [kb:pilot-estate::cat::pilot sales/reports/revenue by product#view1].

### Report "units by region"

Catalog path `pilot sales/reports/units by region`. One criteria block, on the subject area `"Pilot Sales"` [kb:pilot-estate::cat::pilot sales/reports/units by region]. Three columns, all plain columns, all matched exactly and sourced:

| # | Id | Formula | Evidence |
|---|---|---|---|
| 0 | c0 | `"Region"."Region"` | [kb:pilot-estate::cat::pilot sales/reports/units by region#c0.0] |
| 1 | c1 | `"Product"."Product Line"` | [kb:pilot-estate::cat::pilot sales/reports/units by region#c0.1] |
| 2 | c2 | `"Sales Facts"."Units Sold"` | [kb:pilot-estate::cat::pilot sales/reports/units by region#c0.2] |

The report has no filter and no prompt. It has a compound view and a table view bound to 3 columns [kb:pilot-estate::cat::pilot sales/reports/units by region#view1].
