## Filters and prompts

| Item | What | Condition or prompt, as the report holds it | Evidence |
|---|---|---|---|
| P01 | Year, asked of the user when "revenue by month" runs | prompted, on `"Date"."Year"` | [kb:pilot-estate::cat::pilot sales/reports/revenue by month#f0.2] |
| P02 | Country, a fixed value, combined with P01 by AND in "revenue by month" (open question Q2) | `"Region"."Country"` equal to `Freedonia` | [kb:pilot-estate::cat::pilot sales/reports/revenue by month#f0.3] |
| P03 | Year, asked of the user when "margin by month" runs | prompted, on `"Date"."Year"` | [kb:pilot-estate::cat::pilot sales/reports/margin by month#f0.1] |
| P04 | A dashboard prompt on the page "monthly", which restricts both reports on the page; its column is not known (open question Q1) | the prompt `/shared/Pilot Sales/Prompts/Year Prompt`, operator (none) | [kb:pilot-estate::cat::pilot sales/_portal/sales overview/monthly#gfilter0] |

Dashboard prompts on the page: 1. The prompt object is not read, so what they ask about is not known (open question Q1).
