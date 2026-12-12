package obi2pbi;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import obi2pbi.core.KbData;
import obi2pbi.core.KbLookup;
import obi2pbi.core.KbRows;

/**
 * {@code lookup}: what the ask skill uses to answer a question nobody planned for (docs/skill-conventions.md,
 * section 12). On the constructed pair: two physical tables in CC_SCHEMA, one presentation column "Amount"
 * that reads FCT_SALES_DETAIL, and the report "revenue by month".
 */
public final class LookupTest {

    private static final String DETAIL = "cp::phys::CC_SCHEMA.FCT_SALES_DETAIL";

    private static Path kb;

    private static Path kb() throws Exception {
        if (kb == null) {
            Path work = TestSupport.work("lookup-kb");
            Path estate = TestSupport.estateFrom(work, "cp", TestSupport.constructed());
            TestSupport.copyTree(TestSupport.constructedCatalog(), estate.resolve("catalog"));
            kb = work.resolve("kb");
            Check.equal(0, TestSupport.extract(estate, kb).exit, "extract");
        }
        return kb;
    }

    private static TestSupport.Run lookup(String... arguments) throws Exception {
        List<String> all = new ArrayList<>(List.of("lookup", kb().toString()));
        all.addAll(List.of(arguments));
        return TestSupport.run(all.toArray(new String[0]));
    }

    public void testWithNothingMoreItListsTheTablesWithWhatTheyHold() throws Exception {
        TestSupport.Run run = lookup();
        Check.equal(0, run.exit, "exit; " + run.err);
        Check.contains(run.out, "(estate cp)", "the estate");
        Check.contains(run.out, "physical_tables: 2 rows\n   The database tables the repository knows about",
                "a table with its number of rows and its description from the schema");
        Check.contains(run.out, "unparsed: 28 rows, no Row identifier", "a table whose rows cannot be cited says so");
    }

    public void testDescribeGivesEachColumnsMeaningAndTheTableItPointsAt() throws Exception {
        TestSupport.Run run = lookup("--describe", "lineage");
        Check.equal(0, run.exit, "exit; " + run.err);
        Check.contains(run.out, "rows: 2\n", "the number of rows");
        Check.contains(run.out, "  physical_table_id  -> physical_tables.row_id\n     The physical table the path ends at",
                "a column that points at another table, with its meaning");
        Check.contains(run.out, "     note: For an alias this is the alias", "and the schema's note");
    }

    public void testFindSearchesNamesAndNotIdentifiers() throws Exception {
        TestSupport.Run run = lookup("--find", "fct_sales_detail");
        Check.equal(0, run.exit, "exit; " + run.err);
        Check.that(!run.out.contains("\nphysical_columns: "), "the table's name is in the identifier of each of its "
                + "columns, and they are not found for that");
        Check.contains(run.out, "lts_column_map: 1 row\n  [kb:cp::bmm::Constructed BM.Fact Sales.src.LTS_DETAIL#map0]  "
                + "physical_expr_text_desc: \"CC_SCHEMA\".\"FCT_SALES_DETAIL\".\"AMOUNT\"", "a formula that names it is found");
        Check.contains(run.out, "physical_tables: 1 row, 1 where the whole value is the text\n"
                + "  [kb:" + DETAIL + "]  name: FCT_SALES_DETAIL", "letter case is ignored, and the row is citable");
        TestSupport.Run limited = lookup("--find", "FCT_SALES", "--table", "physical_tables", "--limit", "1");
        Check.contains(limited.out, "physical_tables: 2 rows", "the count is of everything that matched");
        Check.contains(limited.out, "  ... and 1 more (--find \"FCT_SALES\" --table physical_tables --limit 2)",
                "what the limit left out, and how to see it");
        TestSupport.Run nothing = lookup("--find", "no such thing");
        Check.equal(0, nothing.exit, "nothing found is not an error");
        Check.contains(nothing.out, "found: 0 rows in 0 tables", "nothing found");
        Check.contains(nothing.out, "is not proof that it does not exist", "and what that does not prove");
    }

    public void testRowShowsTheRowAndEveryRowThatPointsAtIt() throws Exception {
        TestSupport.Run run = lookup("--row", DETAIL, "--limit", "1");
        Check.equal(0, run.exit, "exit; " + run.err);
        Check.contains(run.out, "row [kb:" + DETAIL + "] of table physical_tables\n   rpd_id: cp\n   container: CC_SCHEMA\n"
                + "   name: FCT_SALES_DETAIL\n   table_type: Table\n   empty: max_conn, source_table_id,", "the row, empty cells named together");
        Check.contains(run.out, "it points at: no other row", "what it points at");
        Check.contains(run.out, "rows that point at it: 3, in 2 table columns", "the total");
        Check.contains(run.out, "  lineage.physical_table_id: 1 row  (The physical table the path ends at",
                "grouped by the column that holds the identifier, with that column's meaning");
        Check.contains(run.out, "     [kb:cp::pres::Constructed SA.Sales Facts.Amount#cp::bmm::Constructed BM.Fact Sales.src.LTS_DETAIL]",
                "each referring row as it is cited");
        Check.contains(run.out, "     ... and 1 more (--table physical_columns --where \"table_id=" + DETAIL + "\")",
                "and the command that lists the rest");
        Check.equal(run.out, lookup("--row", "[kb:" + DETAIL + "]", "--limit", "1").out, "the identifier may be given as it is cited");
        Check.equal(run.out, lookup("--row", "kb:" + DETAIL, "--limit", "1").out, "or with kb: and no brackets");
        TestSupport.Run column = lookup("--row", DETAIL + ".AMOUNT");
        Check.contains(column.out, "it points at:\n   table_id -> physical_tables [kb:" + DETAIL + "]", "a row that points at another");
        TestSupport.Run unknown = lookup("--row", "cp::phys::NOT_THERE");
        Check.equal(0, unknown.exit, "an unknown identifier is not an error");
        Check.contains(unknown.out, "found: 0 rows", "and says so");
    }

    public void testTableFiltersCountsAndRestrictsColumns() throws Exception {
        TestSupport.Run counted = lookup("--table", "lineage", "--where", "physical_table_id=" + DETAIL,
                "--count-by", "presentation_column_id");
        Check.equal(0, counted.exit, "exit; " + counted.err);
        Check.contains(counted.out, "rows: 1 of 2 match", "how many rows pass");
        Check.contains(counted.out, "  1  [kb:cp::pres::Constructed SA.Sales Facts.Amount]", "an identifier value is printed as a citation");
        TestSupport.Run some = lookup("--table", "physical_tables", "--contains", "name=monthly", "--columns", "name,table_type");
        Check.contains(some.out, "rows: 1 of 2 match\n\n1. [kb:cp::phys::CC_SCHEMA.FCT_SALES_MONTHLY]\n   name: FCT_SALES_MONTHLY\n"
                + "   table_type: Table\n", "contains ignores letter case; only the named columns are printed");
        Check.that(!some.out.contains("container:"), "no other column");
        TestSupport.Run empty = lookup("--table", "physical_tables", "--where", "source_table_id=", "--where", "name=FCT_SALES_DETAIL");
        Check.contains(empty.out, "rows: 1 of 2 match", "an empty value can be asked for, and conditions must all hold");
        TestSupport.Run cut = lookup("--table", "physical_columns", "--count-by", "name", "--limit", "1");
        Check.contains(cut.out, "the 1 most frequent shown (--limit ", "a cut list of values names the limit that shows all");
        Check.that(!cut.out.contains("(--limit 1 "), "and that is not the limit already in force");
        TestSupport.Run gaps = lookup("--table", "unparsed", "--limit", "1");
        Check.contains(gaps.out, "rows: 28 of 28\nthe first 1 shown (--limit 1)\n\n1. row 1 of unparsed (no Row identifier)",
                "a row that cannot be cited is named by its position");
    }

    public void testWrongUsageNamesWhatExistsAndWritesNothing() throws Exception {
        List<String> before = TestSupport.fileNames(kb());
        TestSupport.Run table = lookup("--table", "nope");
        Check.equal(2, table.exit, "an unknown table");
        Check.contains(table.err, "no table 'nope'", "says so");
        Check.contains(table.err, "physical_tables", "and lists the tables there are");
        TestSupport.Run column = lookup("--table", "lineage", "--where", "nope=1");
        Check.equal(2, column.exit, "an unknown column");
        Check.contains(column.err, "Its columns: row_id, rpd_id, presentation_column_id", "lists the columns there are");
        Check.equal(2, lookup("--where", "a=b").exit, "a filter without a table");
        Check.equal(2, lookup("--find", "x", "--row", "y").exit, "two questions at once");
        Check.equal(2, lookup("--where").exit, "an option without its value");
        Check.equal(2, lookup("--table", "lineage", "--where", "novalue").exit, "a condition without =");
        Check.equal(2, lookup("--table", "lineage", "--limit", "0").exit, "a limit below 1");
        Check.equal(2, TestSupport.run("lookup", kb().resolve("missing").toString()).exit, "no such folder");
        Check.equal(2, TestSupport.run("lookup").exit, "no folder at all");
        Check.equal(before, TestSupport.fileNames(kb()), "the Knowledge Base folder is unchanged");
        Check.that(Files.isRegularFile(kb().resolve("manifest.csv")), "read only");
    }

    public void testACellThatListsSeveralIdentifiersCountsAsPointingAtEachOfThem() {
        KbData data = new KbData();
        data.put(new KbRows("levels", List.of("row_id", "name", "child_level_ids"), List.of(
                new String[] {"e::bmm::D.Total", "Total", "e::bmm::D.Year\ne::bmm::D.Region"},
                new String[] {"e::bmm::D.Year", "Year", ""},
                new String[] {"e::bmm::D.Region", "Region", ""})));
        KbLookup lookup = new KbLookup(data);
        List<KbLookup.Referrers> found = lookup.referrers("e::bmm::D.Region");
        Check.equal(1, found.size(), "one column points at it");
        Check.equal("levels.child_level_ids", found.get(0).table + "." + found.get(0).column, "the column");
        Check.equal("e::bmm::D.Total", found.get(0).hits.get(0).rowId(), "the row that lists it");
        Check.equal(0, lookup.referrers("e::bmm::D.Reg").size(), "part of an identifier is not the identifier");
        Map<String, List<KbLookup.TextHit>> text = lookup.find("region", null);
        Check.equal(1, text.get("levels").size(), "a text search finds the row named Region and not the row that "
                + "lists its identifier, although no schema says which column holds identifiers");
        Check.equal("e::bmm::D.Region", text.get("levels").get(0).hit.rowId(), "the row found");
    }

    /** A small Knowledge Base in memory: a table with an alias and a view over it, up to a dashboard. */
    private static KbData impactKb() {
        KbData data = new KbData();
        data.put(new KbRows("physical_tables", List.of("row_id", "name", "table_type", "source_table_id"), List.of(
                new String[] {"e::phys::S.SALES", "SALES", "none", ""},
                new String[] {"e::phys::S.SALES_ALIAS", "Sales Alias", "alias", "e::phys::S.SALES"},
                new String[] {"e::phys::S.V_SALES", "V_SALES", "select", ""},
                new String[] {"e::phys::S.V_OTHER", "V_OTHER", "select", ""},
                new String[] {"e::phys::S.OTHER", "OTHER", "none", ""})));
        data.put(new KbRows("physical_table_definitions", List.of("row_id", "table_id", "text"), List.of(
                new String[] {"e::phys::S.V_SALES#def0", "e::phys::S.V_SALES", "SELECT * FROM s.sales WHERE x = 1"},
                new String[] {"e::phys::S.V_OTHER#def0", "e::phys::S.V_OTHER", "SELECT * FROM s.sales_archive"})));
        data.put(new KbRows("physical_columns", List.of("row_id", "table_id", "name"), List.of(
                new String[] {"e::phys::S.SALES.AMT", "e::phys::S.SALES", "AMT"},
                new String[] {"e::phys::S.SALES_ALIAS.QTY", "e::phys::S.SALES_ALIAS", "QTY"},
                new String[] {"e::phys::S.OTHER.X", "e::phys::S.OTHER", "X"})));
        data.put(new KbRows("lts_tables", List.of("row_id", "source_id", "physical_table_id"), List.<String[]>of(
                new String[] {"e::bmm::M.F.src.A#table0", "e::bmm::M.F.src.A", "e::phys::S.SALES_ALIAS"})));
        data.put(new KbRows("lts_column_map",
                List.of("row_id", "source_id", "logical_column_id", "physical_column_id", "physical_expr_refs"), List.of(
                        new String[] {"m0", "e::bmm::M.F.src.A", "e::bmm::M.F.Amount", "e::phys::S.SALES.AMT", "e::phys::S.SALES.AMT"},
                        new String[] {"m1", "e::bmm::M.F.src.A", "e::bmm::M.F.Ratio", "e::phys::S.OTHER.X",
                                "e::phys::S.OTHER.X\ne::phys::S.SALES_ALIAS.QTY"},
                        new String[] {"m2", "e::bmm::M.F.src.B", "e::bmm::M.F.Unrelated", "e::phys::S.OTHER.X", "e::phys::S.OTHER.X"})));
        data.put(new KbRows("lineage", List.of("row_id", "presentation_column_id", "logical_column_id", "physical_table_id",
                "physical_column_id"), List.of()));
        data.put(new KbRows("logical_columns", List.of("row_id", "table_id", "name", "derived_expr_refs"), List.of(
                new String[] {"e::bmm::M.F.Amount", "e::bmm::M.F", "Amount", ""},
                new String[] {"e::bmm::M.F.Ratio", "e::bmm::M.F", "Ratio", ""},
                new String[] {"e::bmm::M.F.Double", "e::bmm::M.F", "Double", "e::bmm::M.F.Amount"},
                new String[] {"e::bmm::M.F.Fourfold", "e::bmm::M.F", "Fourfold", "e::bmm::M.F.Unrelated\ne::bmm::M.F.Double"},
                new String[] {"e::bmm::M.F.Unrelated", "e::bmm::M.F", "Unrelated", ""})));
        data.put(new KbRows("presentation_tables", List.of("row_id", "subject_area_id"), List.<String[]>of(
                new String[] {"e::pres::SA.T", "e::pres::SA"})));
        data.put(new KbRows("presentation_columns", List.of("row_id", "table_id", "logical_column_id"), List.of(
                new String[] {"e::pres::SA.T.Fourfold", "e::pres::SA.T", "e::bmm::M.F.Fourfold"},
                new String[] {"e::pres::SA.T.Unrelated", "e::pres::SA.T", "e::bmm::M.F.Unrelated"})));
        data.put(new KbRows("analyses", List.of("row_id", "name"), List.of(
                new String[] {"e::cat::r/uses it", "uses it"},
                new String[] {"e::cat::r/does not", "does not"})));
        data.put(new KbRows("report_lineage", List.of("row_id", "analysis_id", "analysis_column_id", "presentation_column_id",
                "resolution", "logical_column_id"), List.of(
                        new String[] {"l0", "e::cat::r/uses it", "e::cat::r/uses it#c0.0", "e::pres::SA.T.Fourfold", "exact", ""},
                        new String[] {"l1", "e::cat::r/does not", "e::cat::r/does not#c0.0", "e::pres::SA.T.Unrelated", "exact", ""},
                        new String[] {"l2", "e::cat::r/does not", "e::cat::r/does not#c0.1", "", "not_a_column_reference", ""},
                        new String[] {"l3", "e::cat::r/does not", "e::cat::r/does not#c0.2", "", "unresolved", ""})));
        data.put(new KbRows("dashboards", List.of("row_id", "name"), List.<String[]>of(
                new String[] {"e::cat::d/layout", "d"})));
        data.put(new KbRows("dashboard_pages", List.of("row_id", "dashboard_id"), List.of(
                new String[] {"e::cat::d/one", "e::cat::d/layout"},
                new String[] {"e::cat::d/two", "e::cat::d/layout"})));
        data.put(new KbRows("dashboard_contents", List.of("row_id", "container_id", "element", "target_id"), List.of(
                new String[] {"c0", "e::cat::d/layout", "{ns}dashboardPageRef", "e::cat::d/one"},
                new String[] {"c1", "e::cat::d/one", "{ns}reportRef", "e::cat::r/uses it"},
                new String[] {"c2", "e::cat::d/two", "{ns}reportRef", "e::cat::r/does not"},
                new String[] {"c3", "e::cat::d/two", "{ns}reportRef", ""})));
        return data;
    }

    public void testImpactFollowsATableThroughAliasFormulaReportAndPageToTheDashboard() {
        KbLookup lookup = new KbLookup(impactKb());
        KbLookup.Impact impact = lookup.impact(lookup.row("e::phys::S.SALES").get(0));
        Check.equal(List.of("e::phys::S.SALES", "e::phys::S.SALES_ALIAS"), new ArrayList<>(impact.physicalTables), "the table and its alias");
        Check.equal(List.of("e::phys::S.SALES_ALIAS"), new ArrayList<>(impact.aliases), "which of them is the alias");
        Check.equal(List.of("e::phys::S.SALES.AMT", "e::phys::S.SALES_ALIAS.QTY"), new ArrayList<>(impact.physicalColumns), "their columns");
        Check.equal(List.of("e::phys::S.V_SALES"), new ArrayList<>(impact.viewsNamingIt),
                "the view whose SQL names the table as a word, and not the one that names sales_archive");
        Check.equal(List.of("e::bmm::M.F.src.A"), new ArrayList<>(impact.tableSources), "the table source that reads the alias");
        Check.equal(List.of("e::bmm::M.F.Amount", "e::bmm::M.F.Ratio", "e::bmm::M.F.Double", "e::bmm::M.F.Fourfold"),
                new ArrayList<>(impact.logicalColumns), "the columns mapped to it (Ratio through a second column of its "
                        + "mapping) and the columns calculated from them, two levels deep");
        Check.equal(List.of("e::bmm::M.F.Double", "e::bmm::M.F.Fourfold"), new ArrayList<>(impact.derivedLogicalColumns), "the calculated ones");
        Check.equal(List.of("e::pres::SA.T.Fourfold"), new ArrayList<>(impact.presentationColumns), "the presentation column");
        Check.equal(List.of("e::bmm::M.F.Amount", "e::bmm::M.F.Ratio", "e::bmm::M.F.Double"),
                new ArrayList<>(impact.logicalColumnsNotShown), "the logical columns no presentation column shows");
        Check.equal(List.of("e::pres::SA"), new ArrayList<>(impact.subjectAreas), "its subject area");
        Check.equal(List.of("e::cat::r/uses it"), new ArrayList<>(impact.reports), "the report linked to it, and not the other");
        Check.equal(List.of("e::cat::d/one"), new ArrayList<>(impact.pages), "the page that places the report");
        Check.equal(List.of("e::cat::d/layout"), new ArrayList<>(impact.dashboards), "its dashboard");
        Check.equal("4 2 1 1", impact.reportColumnsInKb + " " + impact.reportColumnsLinked + " " + impact.reportColumnsUnresolved
                + " " + impact.reportColumnsCalculated, "report columns: all, linked, unresolved, calculations");
        Check.equal("3 1", impact.reportReferencesOnPages + " " + impact.reportReferencesUnresolved,
                "report references on pages, and those that did not resolve; a page reference is not one");

        KbLookup.Impact other = lookup.impact(lookup.row("e::phys::S.OTHER").get(0));
        Check.equal(List.of("e::cat::r/uses it", "e::cat::r/does not"), new ArrayList<>(other.reports),
                "another table reaches both reports: one directly, one because Fourfold is also calculated from its column");
        Check.equal(List.of("e::cat::d/one", "e::cat::d/two"), new ArrayList<>(other.pages), "and both pages");
        KbLookup.Impact report = lookup.impact(lookup.row("e::cat::r/uses it").get(0));
        Check.equal(List.of("e::cat::d/layout"), new ArrayList<>(report.dashboards), "from a report, only pages and dashboards");
        Check.equal(0, report.presentationColumns.size(), "and nothing upstream");
        Check.that(!lookup.impact(lookup.row("e::cat::d/one").get(0)).supported, "a dashboard page is not a place to start");
    }

    public void testSourcesFollowsADashboardDownToItsLogicalAndDatabaseTables() throws Exception {
        KbLookup lookup = new KbLookup(impactKb());
        KbLookup.Sources found = lookup.sources(lookup.row("e::cat::d/layout").get(0));
        Check.equal(List.of("e::cat::d/one", "e::cat::d/two"), new ArrayList<>(found.pages), "the dashboard's pages");
        Check.equal(List.of("e::cat::r/uses it", "e::cat::r/does not"), new ArrayList<>(found.reports), "the reports placed on them");
        Check.equal("3 1", found.reportReferences + " " + found.reportReferencesUnresolved, "report references, and those unresolved");
        Check.equal(List.of("e::pres::SA.T.Fourfold", "e::pres::SA.T.Unrelated"), new ArrayList<>(found.presentationColumns),
                "the presentation columns the reports are linked to");
        Check.equal(List.of("e::bmm::M.F.Fourfold", "e::bmm::M.F.Unrelated", "e::bmm::M.F.Double", "e::bmm::M.F.Amount"),
                new ArrayList<>(found.logicalColumns), "their logical columns, and what Fourfold is calculated from, two levels deep");
        Check.equal(List.of("e::bmm::M.F.Double", "e::bmm::M.F.Amount"), new ArrayList<>(found.logicalColumnsBehindFormulas),
                "the ones reached only through a formula");
        Check.equal(List.of("e::bmm::M.F"), new ArrayList<>(found.logicalTables), "the logical table");
        Check.equal(List.of("e::phys::S.SALES.AMT", "e::phys::S.OTHER.X"), new ArrayList<>(found.physicalColumns), "the database columns read");
        Check.equal(List.of("e::phys::S.SALES", "e::phys::S.OTHER"), new ArrayList<>(found.physicalTables), "their tables");
        Check.equal("4 2 1 1", found.reportColumns + " " + found.reportColumnsLinked + " " + found.reportColumnsUnresolved + " "
                + found.reportColumnsCalculated, "these reports' columns: all, linked, unresolved, calculations");
        Check.equal(List.of("e::cat::r/does not"), new ArrayList<>(found.reportsNotFullyLinked), "the report with columns that did not link");

        KbLookup.Sources page = lookup.sources(lookup.row("e::cat::d/one").get(0));
        Check.equal(List.of("e::cat::r/uses it"), new ArrayList<>(page.reports), "from one page, only its report");
        Check.equal(List.of("e::phys::S.SALES", "e::phys::S.OTHER"), new ArrayList<>(page.physicalTables),
                "Fourfold reads both tables, one through each column it is calculated from");
        Check.that(!lookup.sources(lookup.row("e::phys::S.SALES").get(0)).supported, "a database table has nothing above it to follow");

        TestSupport.Run run = lookup("--sources", "[kb:cp::cat::constructed/_portal/sales overview/dashboard layout]");
        Check.equal(0, run.exit, "exit; " + run.err);
        Check.contains(run.out, "dashboard pages: 1\n   [kb:cp::cat::constructed/_portal/sales overview/page one]\nreports: 1\n"
                + "   [kb:cp::cat::constructed/revenue by month]", "on the constructed pair: the dashboard's page and report");
        Check.contains(run.out, "logical tables: 1\n   [kb:cp::bmm::Constructed BM.Fact Sales]", "the logical table the dashboard uses");
        Check.contains(run.out, "database tables: 2\n   [kb:cp::phys::CC_SCHEMA.FCT_SALES_", "and the database tables behind it");
        Check.contains(run.out, "Columns of these reports: 2. Linked to a presentation column: 2.", "how many of its columns linked");
        Check.equal(2, lookup("--sources", DETAIL, "--impact", DETAIL).exit, "one question at a time");
    }

    public void testImpactOnTheLinkedEstateSaysHowMuchOfTheCatalogCouldBeLinked() throws Exception {
        Path work = TestSupport.work("lookup-impact");
        Path estate = work.resolve("le");
        TestSupport.copyTree(TestSupport.root().resolve("src/test/fixtures/linked-estate"), estate);
        Path linked = work.resolve("kb");
        Check.equal(0, TestSupport.extract(estate, linked).exit, "extract");
        TestSupport.Run run = TestSupport.run("lookup", linked.toString(), "--impact", "le::phys::LK.F_DETAIL", "--limit", "1");
        Check.equal(0, run.exit, "exit; " + run.err);
        Check.contains(run.out, "starting from: [kb:le::phys::LK.F_DETAIL] of table physical_tables", "where it starts");
        Check.contains(run.out, "database columns: 4\n   [kb:le::phys::LK.F_DETAIL.AMOUNT]\n   ... and 3 more (--limit 4)",
                "each stage with its count, and what the limit left out");
        Check.contains(run.out, "logical columns: 5\n", "the logical columns");
        Check.contains(run.out, "   of them, calculated from another logical column found here: 1\n   [kb:le::bmm::",
                "calculated columns are followed, and named");
        Check.contains(run.out, "SQL views defined in the repository that name the table in their SQL: 0.", "no view is said as 0");
        Check.contains(run.out, "reports: 3\n   [kb:le::cat::shared/linked/area in other case]", "the reports linked to its columns");
        Check.contains(run.out, "dashboard pages: 0\ndashboards: 0", "no dashboards in this estate");
        Check.contains(run.out, "Report columns in this Knowledge Base: 20. Linked to a presentation column: 9. Not linked: "
                + "4 whose names matched nothing, and 6 that are calculations", "how much was linked at all");
        Check.contains(run.out, "No dashboard page in this Knowledge Base places a report, so nothing can be said about dashboards. "
                + "Not: no dashboard is affected.", "an empty list of dashboards is not read as none affected");

        TestSupport.Run constructed = lookup("--impact", DETAIL);
        Check.contains(constructed.out, "reports: 1\n   [kb:cp::cat::constructed/revenue by month]\ndashboard pages: 1\n"
                + "   [kb:cp::cat::constructed/_portal/sales overview/page one]\ndashboards: 1\n"
                + "   [kb:cp::cat::constructed/_portal/sales overview/dashboard layout]",
                "on the constructed pair the table is followed to its report, the page that places it, and the dashboard");
        Check.contains(constructed.out, "References to reports on dashboard pages: 1, all resolved.", "and every reference resolved");
        TestSupport.Run key = TestSupport.run("lookup", linked.toString(), "--impact", "le::pres::Linked SA.Facts.Amount#x");
        Check.contains(key.out, "found: 0 rows", "an unknown identifier");
        Check.equal(2, lookup("--impact", DETAIL, "--row", DETAIL).exit, "one question at a time");
    }

    public void testVerifyFindsEveryCitationInAReportThatNamesNoRow() throws Exception {
        Path folder = TestSupport.work("lookup-verify");
        Path good = TestSupport.write(folder.resolve("good.md"), "# Report\n\nThe table has a column [kb:" + DETAIL + ".AMOUNT] "
                + "and is a table [kb:" + DETAIL + "].\nAgain [kb:" + DETAIL + "].\n\n```\nlookup kb --row \"[kb:cp::phys::TYPED_IN_A_COMMAND]\"\n```\n");
        TestSupport.Run fine = lookup("--verify", good.toString());
        Check.equal(0, fine.exit, "every citation names a row; " + fine.err);
        Check.contains(fine.out, "citations: 3, naming 2 different rows of this Knowledge Base (fenced blocks are not read)\n"
                + "not in this Knowledge Base: 0", "the counts; a command quoted in a fenced block is not a citation");
        Check.contains(fine.out, "does not show that a statement says what its row says", "and what the check does not show");

        Path bad = TestSupport.write(folder.resolve("bad.md"), "Fine [kb:" + DETAIL + "].\n\nRetyped [kb:cp::phys::CC_SCHEMA.fct_sales_detail] "
                + "and invented [kb:cp::phys::CC_SCHEMA.NOT_THERE].\nLeft open [kb:cp::phys::CC_SCHEMA\n");
        TestSupport.Run wrong = lookup("--verify", bad.toString());
        Check.equal(3, wrong.exit, "a citation that names no row is a problem found");
        Check.contains(wrong.out, "not in this Knowledge Base: 3", "how many");
        Check.contains(wrong.out, "  line 3: [kb:cp::phys::CC_SCHEMA.fct_sales_detail]", "an identifier in another letter case is not the row");
        Check.contains(wrong.out, "  line 3: [kb:cp::phys::CC_SCHEMA.NOT_THERE]", "an invented one, with its line");
        Check.contains(wrong.out, "  line 4, column 11: a citation that is not closed on its line", "and one left open");

        Path none = TestSupport.write(folder.resolve("none.md"), "Revenue is probably the sum of amounts.\n");
        TestSupport.Run uncited = lookup("--verify", none.toString());
        Check.equal(3, uncited.exit, "a report that cites nothing is a problem found");
        Check.contains(uncited.out, "The file cites no row", "and says so");
        Check.equal(2, lookup("--verify", folder.resolve("missing.md").toString()).exit, "no such file");
        Check.equal(2, lookup("--verify", good.toString(), "--find", "x").exit, "one question at a time");
    }

    public void testLongValuesAreCutUnlessAskedForInFullAndLineBreaksStayOnOneLine() throws Exception {
        Path folder = TestSupport.work("lookup-long");
        String sql = "select 1\nfrom dual -- " + "x".repeat(400);
        TestSupport.write(folder.resolve("manifest.csv"), "\"key\",\"value\"\n\"rpd_ids\",\"e\"\n\"tables\",\"defs\"\n");
        TestSupport.write(folder.resolve("defs.csv"), "\"row_id\",\"text\"\n\"e::phys::T#def0\",\"" + sql + "\"\n");
        TestSupport.Run cut = TestSupport.run("lookup", folder.toString(), "--table", "defs");
        Check.equal(0, cut.exit, "exit; " + cut.err);
        Check.contains(cut.out, "   text: select 1\\nfrom dual -- xxx", "a line break is printed as \\n");
        Check.contains(cut.out, " ... (" + (sql.length() + 1) + " characters; --full prints all)", "a long value is cut, and says so");
        TestSupport.Run full = TestSupport.run("lookup", folder.toString(), "--table", "defs", "--full");
        Check.contains(full.out, "x".repeat(400) + "\n", "--full prints it whole");
        Check.contains(TestSupport.run("lookup", folder.toString()).out, "does not say what its tables hold",
                "a folder without a schema table still works, and says what is missing");
    }
}
