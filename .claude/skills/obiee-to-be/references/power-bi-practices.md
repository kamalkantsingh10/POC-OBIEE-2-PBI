# Power BI modelling practices

One list, read by three steps: the shared design follows it, the review checks the design against it, and `python tools/kb.py build-model` checks the model it writes against the rules marked **(checked)**. The build applies none of them by itself: it writes what the design states (a field's name, hidden, sort-by column, folder, summarise, the date table's key), and a break of a rule is a finding of its model check, corrected in the design. The team's own rules come first: `custom_instructions/semantic-layer.md` ("Modelling conventions") and `custom_instructions/to-be-design.md`. Where a rule there is set and says otherwise, follow the team and say so in the opening. A practice the design cannot follow for one item (OBIEE does something else and like for like needs it) is an open question, never a silent exception.

Look and feel (theme, colours, page layout, visuals) is not here: it belongs to the dashboards.

## Shape

1. **A star.** Each fact table in the middle, its dimension tables around it, each related to the fact directly. A dimension that reaches the fact only through another dimension (a snowflake) is flattened into one model table where OBIEE's business table already does so; otherwise it is kept, and the design says why.
2. **One model table per OBIEE business table.** It reads the reporting views of the database tables its sources read. A business table with several sources is a decision (`obiee-features.md`).
3. **One date table, marked as the date table** (checked: more than one, or a key that is not a date, is a finding), on the date column its line names: `Date table: yes, key T<nn>.C<nn>`. It holds one row per day with no gap. Power BI's automatic date tables are switched off. A second date role (order date, ship date) is a second relationship that is inactive, used by a measure with `USERELATIONSHIP`, or a second copy of the date table: a decision.

## Relationships

4. **One to many, single direction**, from the dimension to the fact (checked: both directions is a finding unless the R item's row says why).
5. **Many to many only with a reason** written in the R item, and only where OBIEE's join is many to many.
6. **Keys are whole numbers or short text**; the two columns of a relationship have the same type (checked: two types are a finding).

## Measures

7. **Every figure is an explicit measure** (an `M` item). Numeric columns of a fact do not add up by themselves: each is hidden or set to not summarise, in its field row (`Hidden`, `Summarise`) (checked: a visible numeric column of a fact that summarises is a finding).
8. **Every measure has a format and a description** (checked). The format from OBIEE's where the export holds one, otherwise a proposal: `#,0` for counts, `#,0.00` for amounts, `0.0%` for ratios. The description says what the measure is in plain words and names the OBIEE measure it replaces.
9. **Division with `DIVIDE`**, never `/` (checked), so that a zero gives an empty value, as OBIEE gives.
10. **Variables (`VAR … RETURN`)** in an expression that uses the same part twice or is longer than one line.
11. **A measure is built on measures**: `[Revenue] - [Cost]`, not the sums again.
12. **Measures in display folders** named as OBIEE's presentation tables, so report authors find them where they found them.
13. **Time intelligence** (year to date, same period last year) uses the marked date table: `TOTALYTD`, `SAMEPERIODLASTYEAR`, `DATEADD`. An OBIEE `AGO` or `TODATE` is a decision (`obiee-features.md`) until the date table is settled.

## Columns

14. **Key and technical columns hidden**, in their field row (checked: a column that a relationship uses on the many side, or whose name ends in `_key`, `_id` or `_wid`, and is not hidden, is a finding). Where OBIEE shows such a column and hiding it changes what report authors see, `Hidden` is `open: Q<n>` until the question is answered.
15. **A sort-by column** where a text must sort another way: month names by month number, day names by day number, in the field row's `Sort by`.
16. **No calculated column where the view can give the value.** A column computed row by row goes into the reporting view (light logic) or to Data Engineering (heavy logic), not into the model.
17. **Names in the model are OBIEE's presentation names**, which report authors know, unless the team's rules say otherwise (a key column may keep the view's name). The field row's `Name in the model` gives it; the view's own name stays underneath.
18. **Only the columns the design carries.** Every column of a view is in the model; a column no one needs is left out of the view, not hidden in the model.

## Security

19. **Row-level security on dimension tables**, not on facts: the filter on the dimension reaches the fact through the relationship.
20. **One role per OBIEE security group** whose filter the design carries; its DAX filter reads `USERPRINCIPALNAME()` against a mapping table, or a constant, as OBIEE's filter does. Who is in the role is given in the Power BI service (Entra ID groups), not in the model.
21. **Each role is tested** with a user of that role (the test plan).

## Views (the data layer the model reads)

22. **An explicit column list**, never `SELECT *` (checked).
23. **Light logic only**: rename, a filter on a constant, a join to a small lookup. Heavier logic goes to Data Engineering (`custom_instructions/to-be-design.md`).
24. **One view per OBIEE database table**, named by the team's rules, every column named in lower case unless the rules say otherwise.

## Size and refresh

25. **The storage mode is stated** in the opening of the design: Import, DirectQuery or Direct Lake, from the team's rules, or an open question.
26. **A large fact in Import mode** gets incremental refresh, by its date column: a proposal with the date column named.
27. **No two-way traffic** between Import and DirectQuery tables in one model (a composite model) without a reason.

Names: a measure never has the name of another measure, nor of a column of its home table, with letter case ignored (Power BI refuses both). When a view column and its measure would share a name (`revenue` and Revenue), the measure keeps the name report authors know; the column is hidden and keeps its view name with a suffix the team's rules give, else `_amount` or `_value` is proposed in the field table. `build-model` reports a clash as `name-clash`.

## DAX in the design

- Written under the measure's proposal as `DAX (proposal, to be signed):`, an empty line, then the expression as an indented block (four spaces), one measure per block: `Revenue = SUM ( 'Fact Sales'[revenue] )`. A security rule: `DAX row filter (proposal, to be signed):` and the filter of its table, `'Dim Region'[region_code] = "EAST"`.
- Tables by their model name in single quotes, columns by their name in the model in square brackets: the field row's `Name in the model`, otherwise the view column name. The build tool checks that every table, column and measure the DAX names exists in the model.
- Every measure has `Home table: <model table>`; a measure from a report calculation lives in the model table of the fact it reads.
- No DAX where no definition is proposed: `DAX: none until Q<n> is answered.`
