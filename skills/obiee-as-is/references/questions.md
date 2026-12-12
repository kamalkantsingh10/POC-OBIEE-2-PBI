# Open questions, findings, and observations across sections

Read this with `document-structure.md` before you write the first section.

## What a good open question is

A good open question is one that a named piece of the export leaves open, that changes what someone would build or how they would read a number, and that a person can settle in one sitting by looking at something specific. Raise one whenever:

- the unit's printout does not answer something a reader needs;
- two readings are possible (two measures with the same rule and column; several sources and no recorded priority; one measure mapped differently in two sources);
- more information is wanted to describe the thing properly: the business meaning of a measure or table where it matters, what a variable holds at run time, what a database function or a query-defined table does, why a fixed number is written into a formula;
- the gaps unit shows something unread that affects what a section says.

Before you raise one:

- Do not ask what the printout already answers.
- Read the question list in your notes. If an earlier question already covers the doubt, do not ask again: point to it from your section. If yours adds an angle, you may add one line to the earlier question, directly above its `Answer:` line: `See also: <unit_id>, <what this unit adds, in a few words>`. Never change the earlier question's own wording.
- If a later part of the same unit is likely to hold the answer (only a unit printed in several parts has one), do not ask yet. Write `- To check in a later part: …` in the notes and decide when you write that part.
- Do not ask one question per field: one question may cover several fields that share the same doubt.

In the section, point to the question where the doubt arises: "(open question Q7)".

## The form

The form is fixed, because a program reads it. Two examples from a real run:

```
### Q3. What do "Revenue (EUR)", "Revenue (GBP)" and "Revenue (INR)" hold, and why are they multiplied in one source only?
Raised in: table-01-fact-revenue
Why it matters: in the source "SAMP_REVENUE_F" the three measures are the database column REVENUE multiplied by 0.76, 0.62 and 54.68; in the source "Aggregate Revenue" they are the column REVENUE of SAMP_REVENUE_A with no multiplication. As recorded, the same measure gives different numbers depending on the source OBIEE picks. Where the three fixed numbers come from is not recorded.
Assumed meanwhile: nothing. Both mappings are described exactly as recorded, and no currency meaning is stated.
How to get the answer: in the OBIEE Administration Tool, open the source "Aggregate Revenue" of the business table "Fact Revenue" and bring back the expression its column mapping shows for each of the three measures. Then run these two queries against the schema SAMPLESALES and bring back both totals: select sum(REVENUE) from SAMP_REVENUE_A, and select sum(REVENUE) from SAMP_REVENUE_F. For the numbers 0.76, 0.62 and 54.68, bring back the rate table or document they were taken from, if there is one, and the date they applied.
Answer:

### Q16. What value does PREFERRED_CURRENCY hold for a user at run time, and how is it changed?
Raised in: variables
Why it matters: the field "Preferred Currency" shows a different measure depending on this value. Its default is 'gc1'. The query recorded as setting it reads no table of user settings and names PREFERED_CURRENCY, with one R, which the repository does not define. As recorded it cannot be said whether any user ever gets another value than the default.
Assumed meanwhile: nothing. The default and the query are quoted exactly in the section; no run-time value is stated.
How to get the answer: log in to OBIEE as a report author, run this statement where OBIEE lets you issue logical SQL, and bring back the value: select VALUEOF(NQ_SESSION.PREFERRED_CURRENCY) from "Sample Sales". Then change the currency in the user's own preferences, if a currency choice is offered there, log out and in, run the statement again, and bring back the new value and the list of choices offered.
Answer:
```

- The heading is three hashes, a space, `Q`, the number, a full stop, a space, the question. A number is used once, ever.
- The five lines start exactly with `Raised in:` (the unit id), `Why it matters:`, `Assumed meanwhile:`, `How to get the answer:`, `Answer:`. `Answer:` is always the last line of a question: whatever follows it, up to the next heading, is read as the answer. Leave it empty; it is the user's.
- **Why it matters** and **Assumed meanwhile** state facts, and the same rules hold for them as for a section: only what the printout says, nothing sharpened.
- **How to get the answer** is a step someone can take without asking you anything more: what to look at or run, where, and what to bring back. It may name any table, column, variable, source, object or file that appears in a printout. It may describe an action in general terms ("in the OBIEE Administration Tool, open the physical table X and look at its foreign keys"). It may give a query, written as ordinary text with no backticks. It does not give menu paths, tab names or screen names as if they had been verified: you have not seen the screens. It does not name a person, a team or a role, and it is never "ask the developer" or "check with the business".

## When the export answers a question later

A question can go stale: asked in one unit, answered by a later unit (or by a later part of the same unit). While writing, you only record it: a line `- Settles Q<n>: <the fact, with its marker>` in the notes of the unit whose printout answers it. After the last unit (step 5 of the skill), each such question is taken out of `990-open-questions.md` and appended to `993-questions-the-export-answered.md` as its heading, its `Raised in:` line, and one line `Settled by: <the fact, as the note states it, with the note's marker>. See the section "<that unit's heading>".` It is not deleted and its number is not used again.

## Findings: what the export shows and that looks wrong

**A question asks for what the export does not hold. A finding points at what the export does hold and that looks wrong, or needs a decision before migrating.** One thing is never both: if you can show both sides from printouts, it is a finding; if a side is missing from the export, it is a question.

What to look for while you write a unit, in its printout alone or beside your notes:

- a name one letter away from another name (a variable, a column, a table);
- a variable that is used and not defined in the repository;
- a join or a mapping between columns of different types;
- two measures with the same name that are defined differently;
- a database column that foreign keys point at and that nothing maps;
- a privilege on something that is not shown to report authors;
- a key that is empty or missing where a join needs one.

The list is not complete. A small number of solid findings is worth more than many weak ones: raise one only when both sides are in front of you with their markers.

While writing a unit you only note it: a line `- Finding: <kind>: <what the printout shows on each side, each with its marker>` in the unit's notes. When the other side is in another unit, give your side with its marker and say what to set it beside, as for an observation. After the last unit (step 5 of the skill) the part `985-findings.md` is written from these lines, and from the pairs of observations that look wrong:

```
## Findings

### F1. The query that sets PREFERRED_CURRENCY names PREFERED_CURRENCY: a possible misspelling
Kind: possible misspelling
Found in: variables
What the export shows: the repository defines the variable PREFERRED_CURRENCY [kb:sampleapp::var::PREFERRED_CURRENCY]; the query of the init block that sets it reads `select 'VALUEOF(NQ_SESSION.PREFERED_CURRENCY)' from dual` [kb:sampleapp::var::init.initBlockPrefCurrency], and PREFERED_CURRENCY, with one R, is listed as used by name and not defined in the repository (section Values set per user or for the whole system; no row identifier)
Why it may matter: the field "Preferred Currency" chooses its measure by the value of PREFERRED_CURRENCY. If the query was meant to read that variable, the value a user gets may not be the one intended, and the same would be carried into the new platform.
How to check: in the OBIEE Administration Tool, open the init block initBlockPrefCurrency and bring back its query and its variable target. Then log in as a report author, run select VALUEOF(NQ_SESSION.PREFERRED_CURRENCY) from "Sample Sales" where OBIEE lets you issue logical SQL, and bring back the value.
Closing:
```

- The heading is three hashes, a space, `F`, the number, a full stop, a space, and one sentence that says what the export shows, with the word "possible". The six lines start exactly with `Kind:`, `Found in:` (the unit identifiers, separated by commas), `What the export shows:`, `Why it may matter:`, `How to check:`, `Closing:`. `Closing:` is the last line and is left empty; it is the user's.
- **What the export shows** puts the sides next to each other, each with its marker, and states only what the printouts say. A side the printout marks "no row identifier" names its section instead.
- A finding says "possible". It never says that something is a fault, an error or a bug, and it proposes no fix and nothing for the new platform. The user decides and closes it.
- **How to check** follows the rules of a question's "How to get the answer".
- Numbers: F1, F2 and so on in the order of the notes. A finding the document already holds under Closed findings is not raised again, and its number is not given to another. If there is no finding, the part is the heading and the line `None.`
- A section does not point to a finding: the numbers exist only after the last unit.

## Observations across sections

Some things show only when two units are put side by side: one fact table's source names a level that the other's does not; a business table shows none of its columns while the overview counts it among the tables behind the subject area. (Where the two sides should agree and do not, it is a finding, above.) A unit's section cannot say them, because it may cite only its own printout. While you write a unit, put such a thing in the notes as a line starting `- Observation:`, saying what this printout says, with its marker, and naming the thing it should be set beside ("to set beside the sources of Fact Revenue").

After the last unit, the part `980-observations.md` is written from the notes:

```
## Observations across sections

- The source "SAMP_REVENUE_F" of Fact Revenue is recorded at a level of the drill path "Sales Rep Hierarchy" [kb:…Fact Revenue.src.SAMP_REVENUE_F]; the level of detail of the source of Fact Target names no level of that drill path [kb:…Fact Target.src.SAMP_TARGETS_F].
- The business table "Dim Products (Translated)" is marked as a lookup table and shows none of its columns to report authors [kb:…Dim Products (Translated)]; the overview counts 7 business tables behind the 6 tables report authors see (section What report authors see; no row identifier).
```

- **Pairing.** Two sides belong together when they name the same thing (a table, a field, a drill path, a variable). The other side of an `- Observation:` line may be another such line or an ordinary note line of another unit that carries a marker. An observation that finds no second side is dropped.
- **One marker per side**, and that marker's row must carry the whole of that side's claim. If a side needs two rows, or there are three sides, write two observations.
- **A side with no marker.** When the printout says the fact has no row identifier (a count, a name used and not defined in the repository), the side is cited by naming its section and adding "no row identifier", as in the second example.
- **An observation is neutral.** A pair that looks wrong (the two sides should agree and do not) is written as a finding in `985-findings.md` and not here.
- Each observation states only what the cited lines say, side by side, and draws no conclusion from them. If the reader needs a conclusion, it is an open question. If there is none, the part says: "None."
