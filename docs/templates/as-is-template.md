# As-is document template

**Goal.** A developer who reads this document knows how the subject area works today, completely enough to rebuild it, **without opening the OBIEE Administration Tool, the repository files or the Knowledge Base.** If they have to go to the source, the document has failed, unless the document itself says the source does not hold the answer either.

**How the goal is enforced.**

1. **Completeness is mechanical.** Every reference section (marked *generated*) is written by the jar from the Slice, not by the AI. Whatever the repository holds about the subject area is in the document by construction. The AI writes only the explanation (marked *written*).
2. **Understanding is tested.** Before a document is called reviewed, it passes the **developer test**: questions generated from the Knowledge Base, answered from the document alone, and scored against the Knowledge Base. See the end of this file.
3. **Gaps are explicit.** Where the export does not hold something a developer needs, the document says so in that place and in section 9, with how to get it. "Not in the document" must always mean "not in the export".

**Conventions.**

- Evidence: a statement ends with a short tag such as `[E12]`. Section A1, generated, resolves each tag to its Knowledge Base row. `check-doc` verifies every tag.
- Exact text (formulas, SQL, filters) is in backticks or code blocks and is copied character for character.
- "Not recorded" means the export does not say. It never means no, none or zero.
- One template serves the as-is document and the to-be design; the to-be design fills the same numbered sections with the new design (see `to-be` notes at the end).

---

## 0. Status and how to read *(generated)*

Status line, subject area, estate, extraction time, halves present (repository, catalog), counts, the developer test score.

## 1. The subject area in one page *(written)*

- What questions it answers, in business terms.
- The shape: facts, dimensions, how they connect (a small diagram).
- **Behaviours a developer must know before rebuilding**, numbered: several sources at different grain, filters applied before the report, per-user values, write-back, inner joins that drop rows, calculations that live only in reports, anything unusual. Each points to its section.

## 2. What report authors see *(generated table, written notes)*

One row per presentation column, grouped by presentation table:

| Presentation table | Field | Business column (logical) | Measure? | Aggregation | Shown name rule | Evidence |

Notes *(written)*: renamed fields, hidden fields, translated names, the implicit fact column.

## 3. Business logic, one block per logical table *(generated, with written explanation)*

For each logical table:

**3.n.1 Columns** *(generated)*: every logical column, shown or not:

| Column | Kind (mapped / formula / measure) | Formula, exactly | Aggregation (default and per-dimension) | Level-based setting | Time-series function | Shown as | Evidence |

**3.n.2 Sources** *(generated)*, one per logical table source:

| Source | Active | Priority | Grain (levels) | Tables read and joins (type, condition) | Content filter, exactly | Fragmentation, exactly | Evidence |

**3.n.3 Column mapping** *(generated)*: one row per logical column per source:

| Logical column | Source | Expression, exactly | Database column(s) | Type | Evidence |

**3.n.4 What this means** *(written)*: how a query is answered from these sources, which source wins when, and what a developer must reproduce. Explains, never re-lists.

## 4. Model: joins and drill paths *(generated, written notes)*

**4.1 Business-model joins**: table, table, join type, cardinality on each side, evidence.
**4.2 Database joins**: from table (columns), to table (columns), kind (foreign key / complex), condition exactly, cardinality, evidence.
**4.3 Hierarchies**: dimension, kind (level-based / parent-child / ragged / skipped), levels in order with key columns, chronological keys, member counts; parent-child definition (table, member, parent, distance, leaf columns).
**4.4 Notes** *(written)*: what the joins and hierarchies mean for a rebuild.

## 5. Database tables *(generated)*

For each database table the subject area reads:

- What it is: plain table, alias of another table, or a query kept in the repository (SQL quoted in full); database object name; description.
- Columns in order: name, type, precision, scale, nullable as recorded, external name, mapped by which logical column.
- Keys and foreign keys (both directions).
- Read by which sources.

## 6. Values set per user or for the system *(generated, written notes)*

Variables used: name, session or repository, default value exactly, the init block that sets it with its SQL exactly, where each is used. Names used but not defined in the repository are listed as such.

## 7. Security *(generated, written notes)*

Roles and their display names; object permissions (read, write) per object; row filters exactly, per source or table, with the roles they name; what differs per user, in one written paragraph.

## 8. Reports built on the subject area *(generated, written notes)*

Dashboards and pages; reports with their columns, formulas exactly, filters (with nesting) and views; calculations that exist only in reports. "Not examined" when the catalog half is absent.

## 9. Open questions *(written)*

Numbered; each with why it matters, assumed meanwhile, how to get the answer, `Answer:`.

## Appendices *(generated)*

- **A1. Evidence index**: tag, Knowledge Base row, table.
- **A2. What the export did not capture**: unread content and errors that touch this subject area, each with what it means for a developer.
- **A3. Answered questions** and **A4. Not described** (each with a reason).

---

## The developer test

A gate, not a spot check.

1. `java -jar build/obi2pbi.jar quiz --slice <slice> --out <folder>` generates questions from the Slice, deterministically, covering every category a developer needs: a field's database column through a given source; a measure's aggregation; a formula; which source has a content filter and what it is; a join's type and columns; a hierarchy's level order; a variable's default and init SQL; a row filter's text; a column's type; whether a column is nullable as recorded. The answer key is written separately and is never shown to the answerer.
2. A fresh agent, given only the document (no Slice, no Knowledge Base, no code), answers each question, or answers "not in the document".
3. `java -jar build/obi2pbi.jar quiz-score` marks each answer against the key: right, wrong, or missing.
4. **Pass mark: every question answered right, except those whose answer the export does not hold** (the key marks these, and the right answer is then "not recorded"). A wrong answer is a defect of the document; a missing answer is a gap in the template or the generator.

## To-be notes

The to-be design uses the same sections: 2 becomes the tab's fields and interactivity; 3 the Power BI measures, each with the OBIEE formula it replaces and its proposal; 4 the Power BI relationships and hierarchies; 5 the new tables plus the source-to-target mapping (with a status column: proposed, signed, built, validated) and one data-contract YAML per new table; 6 variables become parameters or roles; 7 Power BI roles; 8 the report the tab replaces; and section 8a, decisions needed.
