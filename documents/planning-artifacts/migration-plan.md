---
title: Migration plan — OBIEE to Power BI (reboot)
date: 2026-12-11
status: draft
---

# Migration plan — OBIEE to Power BI (reboot)

**What this covers:** how a whole OBIEE estate, in the order of 55 subject areas, 51 dashboards and 400 tabs, is moved to Power BI: the stages, what each hands to the next, and what stops a stage being called done.
**Who it is for:** anyone who needs the whole picture without reading the PRD or the code.
**What it is not:** a schedule. It carries no dates or effort figures.

This version replaces the plan of 23 November 2026, which took one tab at a time and started each from an FSD. Three things changed on 11 December 2026. The work is a migration, most of it like for like, so the existing report is the specification of a tab and an FSD is needed only where a tab is to change. What is shared is designed and built once per subject area, and a tab holds only what is particular to it. And the order of work comes from a stocktake of the estate, in waves.

## 1. The plan in one paragraph

We export the OBIEE repository and report catalog once. A jar reads them into the **Knowledge Base** with no AI involved, and the Knowledge Base is loaded into one database that everything afterwards reads. A **stocktake** then shows which tabs use which subject areas, and what nothing uses; it sets the order of work. The work goes in waves, one **subject area** at a time, the one most tabs depend on first. For each, a skill describes **today's semantic model**, and then writes the **shared design**: the new tables and views and one Power BI semantic model for every report on that subject area. Then come the **tabs** on it. Each tab's fields are read from the reports it shows today, confirmed by a person, and tied to the shared design; a tab that is to change brings an FSD. That is the end of phase 1. Later stages build the tables, the semantic models and the reports, and compare every number with OBIEE. **Nothing counts as migrated until its numbers match.**

## 2. The stages

```mermaid
flowchart TD
    A["1 · Export<br/>repository + report catalog"] --> B["2 · Extract and load<br/>the Knowledge Base"]
    B --> C["3 · Take stock<br/>what uses what; order of waves"]
    C --> D["4 · Describe today's model<br/>one subject area"]
    D --> E["5 · Design the shared model<br/>tables, views, semantic model"]
    E --> F["6 · Trace the tab<br/>from its reports, or from an FSD"]
    F --> G["7 · Check and confirm<br/>the matches"]
    G -->|"matches wrong"| F
    G --> H["8 · Design the tab<br/>its fields, tied to the shared model"]
    H -->|"needs something new"| E
    H -->|"next tab"| F
    H -->|"next subject area"| D
    H --> P1(["End of phase 1"])
    P1 --> I["9 · Build tables and views<br/>per subject area"]
    I --> J["10 · Generate<br/>semantic model per subject area, report per tab"]
    J --> K["11 · Prove the numbers match"]
    K -->|"mismatch"| E
    K --> L["12 · Sign off"]
```

| # | Stage | How often | Done by | What comes out | Done when |
|---|---|---|---|---|---|
| 1 | **Export** | Once | OBIEE owner | The repository as MDS XML files and the report catalog as a folder | Both come from the **same** OBIEE instance |
| 2 | **Extract and load** | Once | The jar, then the tools | The Knowledge Base as one database, plus a list of errors and a list of content not read | The error list is empty or every entry is explained; the not-read list has been looked at |
| 3 | **Take stock** | Once, and again whenever wanted | The tools | The stocktake: every tab with its reports and subject areas; what nothing uses; a proposed order | The operator has chosen the order and what is left behind |
| 4 | **Describe today's model** | Per subject area | A skill | The as-is document: today's semantic model in plain language, with numbered open questions | Every statement cites a Knowledge Base row; every gap is an open question; reviewed |
| 5 | **Design the shared model** | Per subject area | Skills | The shared design: new tables and views, and one Power BI semantic model, sized to what the tabs use. With it, a **test plan** for the tables and the model | Someone who knows OBIEE finds it correct enough to build from; every measure has a test |
| 6 | **Trace the tab** | Per tab | The tools, from the tab's reports. For a tab that is to change: the jar reads the FSD and a skill traces it | A match table: each field, the OBIEE column behind it | Every field has a row, matched or unmatched |
| 7 | **Check and confirm** | Per tab | The tools, then the operator | The match table with each row confirmed or rejected | The check reports no failures and the operator has decided every row |
| 8 | **Design the tab** | Per tab | Skills | The tab's design: each field and the item of the shared design that supplies it. With it, a **test plan** for the report | Every field is tied to the shared design, or listed as unresolved; every field has a test |
| 9 | **Build tables and views** | Per subject area | Data Engineering | Table and view scripts, and a signed list of *this old column is that new column* | Data Engineering has signed every table and every row of the list |
| 10 | **Generate** | Semantic model per subject area; report per tab | Skill | Power BI project files, as text | They open in Power BI Desktop without repair |
| 11 | **Prove** | Per subject area, then per tab | Testers, with database access, running the test plans | Each test of the plans: passed, failed, could not run | Zero failures, or a recorded override with a reason |
| 12 | **Sign off** | Per tab | Report owner | Old and new side by side, with the number checks | The report owner accepts it |

Stages 1 to 8 are phase 1 and are specified in the PRD. Stages 9 to 12 are carried over from the first attempt's plan and will be planned in detail after phase 1 has run on a real subject area.

**At any time after stage 2**, the operator can ask a question about the estate ("where is this table used?", "which dashboards are affected if it changes?") and get a research report with its evidence.

### Stage notes

**1 · Export.** One-time, and nothing afterwards needs a running OBIEE server. Section 3 gives the commands.

**2 · Extract and load.** Programs, not an assistant. The jar keeps formulas character for character and never guesses; anything it cannot read is listed. The tools then load what it wrote into one database. After this point nothing is Java.

**3 · Take stock.** A set of saved queries. It also says how many report columns could be linked to the repository, because the whole like-for-like route rests on that link.

**4 · Describe today's model.** Done once per subject area. It records everything the subject area holds, whether or not a dashboard uses it, so nothing is lost when the design leaves something out.

**5 · Design the shared model.** One semantic model per subject area, which every report on it connects to. A measure is defined here once. The design covers what the tabs use today and lists the rest as left out. It marks what OBIEE cannot tell us (keys, decimal places, whether a column may be empty) as missing; Data Engineering fills those in at stage 9.

**6 · Trace.** For a tab migrated as it is, the reports on the tab say exactly which columns it uses, so the match table is read from the catalog and there is no FSD. For a tab that is to change, this is the step with the most judgement in it: a matching name does not prove the same meaning, so the skill only proposes.

**7 · Check and confirm.** The check is mechanical: the cited row exists, lineage reaches a database table, no field is missing. It cannot tell whether a match means the right thing. The operator decides that.

**The test plans.** Written at design time, as documents of their own, so that how a thing will be proven is settled before it is built. The model's plan compares every measure with OBIEE and checks the data underneath; a tab's plan opens the old and the new report with the same choices and compares what they show. They are run at stage 11.

**Dummy data.** On request, made-up rows are generated for a subject area's new tables, from a written specification, so that the semantic model can be built and tried before real data has been loaded. It shows that the model holds together: keys join, hierarchies roll up, security rules filter. It cannot show that a number matches OBIEE.

**8 · Design the tab.** Short. It defines no table and no measure. A tab that needs something the shared design lacks adds it there, in the one place.

**11 · Prove.** Because the tables are new as well as the reports, a matching number has to show two things at once: the new tables hold the same data, and the new model calculates the same result. The shared model is proven once; each tab then only has to show that it reads the right items.

## 3. How we get the files out of OBIEE

Stage 1 needs two things from the same OBIEE instance: the repository and the report catalog. Both are one-time exports. The commands below were worked out and checked during the first attempt.

### The repository

OBIEE keeps the repository in one binary `.rpd` file, which the jar cannot read. It has to be exported as **MDS XML**, which is one XML file per object. There are two ways.

**Command line**, with `biserverxmlgen`. It ships with the OBIEE server and with the BI client tools, usually under `ORACLE_HOME/bi/bifoundation/server/bin`.

```sh
biserverxmlgen -R <repository>.rpd -D <output-folder> -M -8
```

| Flag | Meaning |
|---|---|
| `-R` | The source `.rpd` file |
| `-D` | The output **folder**; this is what gives one file per object |
| `-M` | MDS XML format |
| `-8` | UTF-8 output |

- **Use `-M` and `-D` together.** Either one alone gives a single large file in a format the jar does not read.
- **Never add `-Q`.** It leaves out every security object, with no warning, so roles and row-level filters are lost.
- **Leave out `-P`.** Let the tool ask for the repository password, so it does not end up in the command history.

**Administration Tool**: open the repository **offline**, then **File → Save As → MDS XML Documents** and choose a folder. The option is not offered when the repository is open online.

The result is right when the output folder contains `oracle/bi/server/base/` with one sub-folder per object type (`PhysicalTable`, `LogicalTable`, `PresentationCatalog`, and so on).

### The report catalog

The catalog needs no conversion. Either of these works:

- Copy the catalog folder from the server as it is.
- Archive it with `runcat.sh`, found under `DOMAIN_HOME/bitools/bin`, and unpack the archive.

Catalog objects are files with no extension, mixed in with images and templates. Copy everything; the jar sorts out which files are catalog objects.

### If all you can get is a BAR file

A BAR (BI archive) is a zip holding both halves from one instance, which guarantees they match. It still needs one step:

| Inside the BAR | What to do |
|---|---|
| `content/catalog/` | Use as it is |
| `datamodel/rpd/default.rpd` | Still binary; run `biserverxmlgen` on it as above |

### How to hand the files over

Put both halves into the project's `knowledge/input/` folder:

```
knowledge/input/
  rpd/       oracle/bi/server/base/...
  catalog/   ...
```

Then: `java -jar build/obi2pbi.jar extract knowledge/input --out knowledge/full/csv`. A project holds one estate, so no name is given: the jar names it `estate`.

Putting them in one folder is how we state that they belong together. The jar never works that out by itself.

Also note down the **OBIEE version** the export came from. A different version shows up as extra entries in the not-read list, so it helps to know what to expect.

### Who does what

The skills are started from the menus of the BMad agents, alongside BMad's own skills.

| Agent | Does |
|---|---|
| Analyst | Takes stock of the estate; describes a subject area; answers questions about the estate |
| Architect | Designs a subject area's shared model; writes the test plans; creates dummy data for the new tables |
| Product manager | Traces and designs a tab; writes each wave as a MEPIC with stories; shows where everything stands |
| Developer | After phase 1: builds the tables, the model and the reports from the stories, with tests and review |

## 4. What is done once, and what repeats

| How often | Work |
|---|---|
| **Once per estate** | Export · extract and load · take stock |
| **Once per subject area** | Describe today's model · design the shared model · build its tables and views · generate and prove its semantic model |
| **Once per tab** | Trace · check and confirm · design the tab · generate the report · prove · sign off |

### How the waves go

A **wave** is one subject area and the tabs that can be done once it is. **Each wave is one MEPIC** (migration epic, so named to keep it apart from the epics that build the assistant), with stories in a fixed order (describe, design, test plan, build tables, build the model, test the model; then per tab: trace, design, test plan, build, test, sign off), written for the people who build and test. MEPICs are kept with the planning documents, in `mepics.md`.

1. **A pilot.** One subject area and one or two of its tabs are taken to the end before the second subject area is started, so that the method is corrected once and not fifty-five times.
2. **Then one subject area per wave**, the one most tabs depend on first, followed by every tab that needs only subject areas already done.
3. **A tab that draws on several subject areas** waits for the last of them. The stocktake shows which these are, so the order can be chosen to free them early.
4. **What nothing uses is left behind.** A subject area no dashboard uses is not designed; a column no report uses is not in the shared design. Both stay described in the as-is documents.

A status table, worked out from the files, shows where every subject area and every tab stands.

### Where the files are

```text
knowledge/
  input/                        the OBIEE export, as it was handed over
    rpd/                        the repository export (MDS XML)
    catalog/                    the Web Catalog
  full/
    csv/                        what the jar writes
    kb.sqlite                   everything
  areas/
    sample-sales.sqlite         one file per subject area
  schema.md                     what the tables and columns mean, for people
artifacts/
  stocktake.md  status.csv
  subject-areas/
    sample-sales/
      as-is.md                  today's model
      to-be-model.md            the shared design
      test-plan.md              how the tables and the model will be tested
      code/                     table and view scripts, the semantic model
        dummy-data/             made-up rows for the new tables
  dashboards/
    sales-overview/
      monthly/                  one folder per tab
        fsd.docx  fsd.md        only where the tab is to change
        matches.csv  decisions.csv
        to-be-tab.md            the tab's fields
        test-plan.md            how the report will be tested
        code/                   the report
  research/
    2026-12-11/                 one folder per day
```

## 5. What we need from others

| Ask | From | Unlocks | Without it |
|---|---|---|---|
| Repository export and report catalog, **same instance** | OBIEE owner | The stocktake, the like-for-like trace, and a real test of everything in phase 1 | Phase 1 is only proven on public sample data, where the two halves do not link |
| Python with `sqlite3` on the working machine | Whoever provides the machine | Everything after extraction | Nothing after extraction runs |
| Which tabs are to change, with an FSD for each | Report owners | Tracing those tabs | They are migrated as they are |
| Target platform and naming rules | Data Engineering | A shared design specific enough to build from | The design stays generic |
| Read-only database access, old and new | Database owner | Stage 11 | **Nothing can be proven** |
| Power BI Desktop | Power BI owner | Stages 10 and 11 | No way to open or query what was generated |

## 6. Where we are today

*Updated 11 December 2026.*

| Stage | State |
|---|---|
| 1 Export | Not done for our own OBIEE. Development used public sample data: two repositories and one catalog, from different systems |
| 2 Extract and load | **Extract built**: a Java 11 jar with no added libraries, compared with the first attempt's Knowledge Base on the same input with 0 unexplained differences. Loading into a database: planned (Epic 5) |
| 3 Take stock | Planned (Epic 7) |
| 4 Describe today's model | **Built and run** in the earlier form: Sample Sales described, independently reviewed, every required row covered. To be moved onto the database (Epic 6) |
| 5 Design the shared model | Planned (Epic 7). The earlier to-be skill wrote tables and model per tab; it was run on test decisions only |
| 6 Trace | From an FSD: **built and run** on an invented FSD; its review caught 3 of 3 planted wrong matches. From existing reports: planned (Epic 7) |
| 7 Check and confirm | **Built** in the earlier form. No real decisions yet |
| 8 Design the tab | Planned (Epic 7) |
| Ask a question | A first version exists, uncommitted. Planned in its final form (Epic 5) |
| 9 to 12 | Not started |

The central claim, that migrated numbers match, is **unproven**. No migrated number has been compared with a legacy one, and nothing has yet been run in GitHub Copilot.

## 7. Order of work

1. **Epic 5.** Load the Knowledge Base into one database, query it with SQL, and answer questions about the estate. This touches nothing that works today.
2. **Epic 6.** Move slicing, the units of work, the checks and the four skills onto the database, and cut the jar back to building the Knowledge Base. The earlier Java versions are the yardstick until the new ones give the same results.
3. **Epic 7.** Migrate at scale: the stocktake, tracing a tab from its reports, the shared design and the tab's design, the status table, and a pilot on one subject area with two tabs.
4. Repeat the pilot on a real export as soon as one is available.
5. Then plan stages 9 to 12.

## 8. Risks

| Risk | Why it matters | What limits it |
|---|---|---|
| Report columns do not link to the repository on the real export | The stocktake and the like-for-like trace rest on that link | The stocktake states the count up front; a tab whose columns do not link falls back to tracing by a person or an FSD |
| A wrong match is confirmed | The design for that field is built on the wrong column | The check, the confidence score with its reason, and the operator's decision |
| A gap in extraction goes unnoticed | A missing filter gives a plausible, wrong number | Everything not read is listed; the number check at stage 11 is the final net |
| A mistake in a shared model reaches every tab on it | One wrong measure, forty wrong reports | The pilot; and the shared model is proven on its own before its tabs are built |
| A confident wrong answer to a question | An impact assessment that misses a dashboard | Every answer is derived twice by different routes and its citations are checked |
| The sample models are clean and the real estate is not | Works in rehearsal, fails on arrival | Test on a real export as early as possible |
| Scope grows again | The first attempt never finished | Phase 1 ends at the designs, proven on one subject area and two tabs |
| "Same as the old report" is heard as pixel-identical | A correct migration is rejected over a font | Sign-off claims the same structure and data, not the same look |

## 9. Open decisions

1. **Which subject area is the pilot?** The stocktake will propose one; it needs tabs whose owners can confirm matches.
2. **Which platform are the new tables and views built on?** The first attempt's plan said Azure; confirm that still holds, and whose naming rules apply.
3. **Do the new tables keep today's shape, or is the model redesigned on the way?** A like-for-like copy is mechanical; a redesign needs its own rules.
4. **Which tabs are to change**, and so need an FSD?
5. **Who reviews the as-is documents and the designs** when the operator wrote them with the skills?
6. **How will the old numbers be obtained for stage 11**, and for how long will OBIEE stay available to compare against?
7. **Is GitHub Copilot with a short-context model still the client, and can it start helpers?**
