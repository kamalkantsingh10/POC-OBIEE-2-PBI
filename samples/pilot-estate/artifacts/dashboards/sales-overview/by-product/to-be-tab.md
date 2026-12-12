Status: reviewed 2026-12-11 (2 findings corrected, 0 turned into questions, 1 questions open; reviewed in the same session as the writing)

# sales overview / by product — the tab's design

**What this is.** The fields of the tab, each tied to its confirmed match and to the items of the shared designs that supply it. Tables and measures are defined in the shared designs, not here. Nothing here has been agreed.

| | |
|---|---|
| Tab | sales-overview/by-product |
| Matches | from the reports placed on the tab |
| Subject areas | Pilot Sales |
| Shared designs | pilot-sales: Status: reviewed 2026-12-11 (19 findings corrected, 0 turned into questions, 10 questions open; reviewed in the same session as the writing) |

## The tab in one page

- Fields: 8 designed, 0 unresolved. Every field draws on the shared design of Pilot Sales; no item was added to it for this tab.
- Filters and prompts: 2 rows (P01 and P02), both the one Product Line prompt of "revenue by product"; the page holds no dashboard prompt.
- Open questions: 1 (Q1, whether the Product Line choice restricts the region table as well). The shared design's open question Q6 (the key of Dim Product) affects the Product fields.

## Fields

Each field of the tab: the confirmed match behind it, and the items of the shared designs that supply it.

### revenue-by-product-c0-0. Product Line
Match: [kb:pilot-estate::pres::Pilot Sales.Product.Product Line]
From: [model:pilot-sales#T02.C02]

### revenue-by-product-c0-1. Brand
Match: [kb:pilot-estate::pres::Pilot Sales.Product.Brand]
From: [model:pilot-sales#T02.C03]

### revenue-by-product-c0-2. Product
Match: [kb:pilot-estate::pres::Pilot Sales.Product.Product]
From: [model:pilot-sales#T02.C04]
Note: the shared design makes Product the key of Dim Product, and that key is an open question of the shared design (its question Q6).

### revenue-by-product-c0-3. Revenue
Match: [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Revenue]
From: [model:pilot-sales#M03]

### revenue-by-product-c0-4. Units Sold
Match: [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Units Sold]
From: [model:pilot-sales#M04]

### units-by-region-c0-0. Region
Match: [kb:pilot-estate::pres::Pilot Sales.Region.Region]
From: [model:pilot-sales#T03.C02]

### units-by-region-c0-1. Product Line
Match: [kb:pilot-estate::pres::Pilot Sales.Product.Product Line]
From: [model:pilot-sales#T02.C02]

### units-by-region-c0-2. Units Sold
Match: [kb:pilot-estate::pres::Pilot Sales.Sales Facts.Units Sold]
From: [model:pilot-sales#M04]

## Filters and prompts

| Item | What | Condition or prompt, as the report holds it | Evidence |
|---|---|---|---|
| P01 | Product Line, asked of the user when "revenue by product" runs; the choice restricts that report only (open question Q1) | prompted, on `"Product"."Product Line"` | [kb:pilot-estate::cat::pilot sales/reports/revenue by product#f0.1] |
| P02 | The prompt of "revenue by product": a choice of several Product Line values | `"Product"."Product Line"`, operator `in`, control multi-select | [kb:pilot-estate::cat::pilot sales/reports/revenue by product#p0] |

The report "units by region" holds no filter and no prompt.

## Unresolved fields

Fields of the tab that cannot be designed yet, each with the reason.

Every field of the tab is designed.

## Open questions

Each says how to find the answer and ends with an empty answer line. Write the answer there, or tell the agent.

### Q1. Should the Product Line choice of "revenue by product" also restrict "units by region" on the tab, or only the report it belongs to?
Raised in: P01
Why it matters: in the export, the prompt on "revenue by product" restricts that report only. The page "by product" holds no dashboard prompt [kb:pilot-estate::cat::pilot sales/_portal/sales overview/by product], so "units by region", on the same page, is not restricted by it. A new tab that gives one Product Line choice for the whole page would show different figures from OBIEE.
Options: (a) a Product Line choice that restricts the revenue table only, as the prompt does now; (b) a Product Line choice for the whole tab, so the region table is restricted too; (c) no Product Line choice on the tab.
Assumed meanwhile: nothing. P01 and P02 are written as the report holds them, and the tab adds no page-level choice.
How to get the answer: open the page "by product" of the dashboard, and the two reports it places. Bring back whether a Product Line choice is meant to change the figures of "units by region" as well, and which option applies.
Answer:

## Answered questions
