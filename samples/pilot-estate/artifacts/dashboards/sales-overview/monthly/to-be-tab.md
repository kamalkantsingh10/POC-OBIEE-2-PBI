Status: reviewed 2026-12-11 (2 findings corrected, 0 turned into questions, 2 questions open; reviewed in the same session as the writing)

# sales overview / monthly — the tab's design

**What this is.** The fields of the tab, each tied to its confirmed match and to the items of the shared designs that supply it. Tables and measures are defined in the shared designs, not here. Nothing here has been agreed.

| | |
|---|---|
| Tab | sales-overview/monthly |
| Matches | from the reports placed on the tab |
| Subject areas | Pilot Sales |
| Shared designs | pilot-sales: Status: reviewed 2026-12-11 (19 findings corrected, 0 turned into questions, 10 questions open; reviewed in the same session as the writing) |

## The tab in one page

- Fields: 9 designed, 0 unresolved. Every field draws on the shared design of Pilot Sales; no item was added to it for this tab.
- Filters and prompts: 4 rows (P01 to P04): 3 filters of the two reports, and 1 dashboard prompt on the page, whose column is not known.
- Open questions: 2 (Q1 the dashboard prompt's column; Q2 the fixed country condition of "revenue by month"). The shared design's open question Q5 (the key of Dim Date) affects the Month fields.

## Fields

Each field of the tab: the confirmed match behind it, and the items of the shared designs that supply it.

### revenue-by-month-c0-0. Year
Match: [kb:pilot-estate::pres::Pilot Sales.Date.Year]
From: [model:pilot-sales#T01.C02]

### revenue-by-month-c0-1. Month
Match: [kb:pilot-estate::pres::Pilot Sales.Date.Month]
From: [model:pilot-sales#T01.C04]
Note: the shared design makes Month the key of Dim Date, and that key is an open question of the shared design (its question Q5).

### revenue-by-month-c0-2. Revenue
Match: [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Revenue]
From: [model:pilot-sales#M03]

### revenue-by-month-c0-3. Units Sold
Match: [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Units Sold]
From: [model:pilot-sales#M04]

### margin-by-month-c0-0. Year
Match: [kb:pilot-estate::pres::Pilot Sales.Date.Year]
From: [model:pilot-sales#T01.C02]

### margin-by-month-c0-1. Month
Match: [kb:pilot-estate::pres::Pilot Sales.Date.Month]
From: [model:pilot-sales#T01.C04]
Note: the shared design makes Month the key of Dim Date, and that key is an open question of the shared design (its question Q5).

### margin-by-month-c0-2. Revenue
Match: [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Revenue]
From: [model:pilot-sales#M03]

### margin-by-month-c0-3. Gross Margin
Match: [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Gross Margin]
From: [model:pilot-sales#M02]
Note: Gross Margin is a calculated column of the business model, not a database column. The shared design defines it as M02, Revenue less Cost.

### margin-by-month-c0-4. Margin %
Match: [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Revenue]
Match: [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Cost]
From: [model:pilot-sales#M03]
From: [model:pilot-sales#M01]
From: [model:pilot-sales#M05]
Note: Margin % is rebuilt from these two. M05 of the shared design holds the calculation as the report has it.

## Filters and prompts

| Item | What | Condition or prompt, as the report holds it | Evidence |
|---|---|---|---|
| P01 | Year, asked of the user when "revenue by month" runs | prompted, on `"Date"."Year"` | [kb:pilot-estate::cat::pilot sales/reports/revenue by month#f0.2] |
| P02 | Country, a fixed value, combined with P01 by AND in "revenue by month" (open question Q2) | `"Region"."Country"` equal to `Freedonia` | [kb:pilot-estate::cat::pilot sales/reports/revenue by month#f0.3] |
| P03 | Year, asked of the user when "margin by month" runs | prompted, on `"Date"."Year"` | [kb:pilot-estate::cat::pilot sales/reports/margin by month#f0.1] |
| P04 | A dashboard prompt on the page "monthly", which restricts both reports on the page; its column is not known (open question Q1) | the prompt `/shared/Pilot Sales/Prompts/Year Prompt`, operator (none) | [kb:pilot-estate::cat::pilot sales/_portal/sales overview/monthly#gfilter0] |

Dashboard prompts on the page: 1. The prompt object is not read, so what they ask about is not known (open question Q1).

## Unresolved fields

Fields of the tab that cannot be designed yet, each with the reason.

Every field of the tab is designed.

## Open questions

Each says how to find the answer and ends with an empty answer line. Write the answer there, or tell the agent.

### Q1. Which column does the dashboard prompt "/shared/Pilot Sales/Prompts/Year Prompt" on the page "monthly" set, and which values does it offer?
Raised in: P04
Why it matters: the export places this prompt on the page, and it restricts both reports on the page [kb:pilot-estate::cat::pilot sales/_portal/sales overview/monthly#item2]. The prompt object is not read by the export, so the column it sets and its values are not known.
Options: (a) it sets Date Year, as the Year filters P01 and P03 do, and the new tab offers one Year choice for both reports; (b) it sets another column, which the report owners name; (c) the tab needs no page-level prompt, and the Year filters of the reports stay as they are.
Assumed meanwhile: nothing. The tab keeps P01 and P03 as the reports hold them and designs no page-level prompt.
How to get the answer: open the prompt object that the dashboard places on the page "monthly" in the catalog of the estate. Bring back the column it sets, the values it offers, and whether it is the same Year as P01 and P03. Then bring back which option applies.
Answer:

### Q2. The report "revenue by month" holds a fixed condition: Country equals Freedonia. Should the new tab keep that condition?
Raised in: P02
Why it matters: the condition is combined with the Year prompt (P01), so the table as it stands shows one country only. If the condition is not meant to be there, the figures of the table differ from what the report shows now.
Options: (a) keep it, as the report holds it; (b) drop it, so the table shows every country; (c) keep it for a reason the report owners give.
Assumed meanwhile: nothing. P02 is written as the report holds it.
How to get the answer: open the report "revenue by month" in the catalog of the estate and read the condition on Country that P02 writes out. Bring back whether the report is meant to show one country only, and which option applies.
Answer:

## Answered questions
