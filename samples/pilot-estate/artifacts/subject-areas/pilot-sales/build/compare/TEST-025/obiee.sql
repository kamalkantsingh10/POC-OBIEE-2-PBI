SELECT "Date"."Year" s_1, "Date"."Month" s_2, ("Sales Facts"."Revenue" - "Sales Facts"."Cost") / "Sales Facts"."Revenue" * 100 s_3 FROM "Pilot Sales" ORDER BY 1, 2
