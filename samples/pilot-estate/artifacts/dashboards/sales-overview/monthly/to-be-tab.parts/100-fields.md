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
