package obi2pbi;

import java.io.ByteArrayOutputStream;
import java.io.DataInputStream;
import java.io.InputStream;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Enumeration;
import java.util.List;
import java.util.jar.JarEntry;
import java.util.jar.JarFile;
import obi2pbi.cli.TableLineageMain;
import obi2pbi.core.KbData;
import obi2pbi.core.KbRows;
import obi2pbi.core.TableLineage;

/**
 * The table-lineage sheet and its own jar (port guide 03, section 7): one row per chain from presentation table to
 * database table, with aliases and opaque views resolved, nothing dropped for lack of lineage, and the same bytes as
 * the Python handout on the sample estates.
 */
public final class TableLineageTest {

    private static final int JAVA_11_CLASS_VERSION = 55;

    /** A small Knowledge Base, held in memory, that every case below starts from and adds to. */
    private static final class Kb {
        final List<String[]> subjectAreas = new ArrayList<>();
        final List<String[]> presentationTables = new ArrayList<>();
        final List<String[]> presentationColumns = new ArrayList<>();
        final List<String[]> logicalTables = new ArrayList<>();
        final List<String[]> logicalColumns = new ArrayList<>();
        final List<String[]> sources = new ArrayList<>();
        final List<String[]> lineage = new ArrayList<>();
        final List<String[]> physicalTables = new ArrayList<>();
        final List<String[]> definitions = new ArrayList<>();

        Kb() {
            subjectAreas.add(row("sa", "Sales"));
            logicalTables.add(row("lt", "Orders"));
            logicalColumns.add(row("lc", "lt"));
            sources.add(row("lts", "LTS Orders"));
        }

        /** A presentation table "name" with one column on logical column lc, reaching physical table ptId. */
        Kb presented(String id, String name, String ptId) {
            presentationTables.add(row(id, "r", "sa", name));
            presentationColumns.add(row(id + "-col", id, "lc"));
            if (ptId != null) {
                lineage.add(row(id + "-col", "lc", "lts", ptId));
            }
            return this;
        }

        Kb physical(String id, String container, String name, String type, String sourceTableId) {
            physicalTables.add(row(id, container, name, type, sourceTableId));
            return this;
        }

        Kb definition(String tableId, String database, String text) {
            definitions.add(row(tableId, database, text));
            return this;
        }

        KbData data() {
            KbData data = new KbData();
            data.put(table("presentation_subject_areas", "row_id,name", subjectAreas));
            data.put(table("presentation_tables", "row_id,rpd_id,subject_area_id,name", presentationTables));
            data.put(table("presentation_columns", "row_id,table_id,logical_column_id", presentationColumns));
            data.put(table("logical_tables", "row_id,name", logicalTables));
            data.put(table("logical_columns", "row_id,table_id", logicalColumns));
            data.put(table("logical_table_sources", "row_id,name", sources));
            data.put(table("lineage", "presentation_column_id,logical_column_id,source_id,physical_table_id", lineage));
            data.put(table("physical_tables", "row_id,container,name,table_type,source_table_id", physicalTables));
            data.put(table("physical_table_definitions", "table_id,database,text", definitions));
            return data;
        }

        List<String> sheet() {
            List<String> lines = new ArrayList<>();
            for (String[] row : TableLineage.build(data())) {
                lines.add(String.join("|", row));
            }
            return lines;
        }
    }

    private static String[] row(String... cells) {
        return cells;
    }

    private static KbRows table(String name, String header, List<String[]> rows) {
        return new KbRows(name, Arrays.asList(header.split(",")), rows);
    }

    public void testAnOrdinaryTableShowsItsRecordedDatabaseName() {
        Kb kb = new Kb().presented("pt", "Orders", "p1").physical("p1", "db.SH", "Orders", "table", "")
                .definition("p1", "db", "SH.ORDERS_F");
        Check.equal(List.of("r|Sales|Orders|Orders|LTS Orders||db.SH.Orders||SH.ORDERS_F|"), kb.sheet(),
                "no alias, no view, the database name as recorded");
        Kb unrecorded = new Kb().presented("pt", "Orders", "p1").physical("p1", "db.SH", "ORDERS", "table", "");
        Check.equal(List.of("r|Sales|Orders|Orders|LTS Orders||db.SH.ORDERS||ORDERS|"), unrecorded.sheet(),
                "with no recorded name, the table's own");
    }

    public void testAnAliasNamesItselfAndTheTableItStandsFor() {
        Kb kb = new Kb().presented("pt", "Orders", "alias").physical("alias", "db.SH", "Orders", "alias", "orig")
                .physical("orig", "db.SH", "ORDERS_F", "table", "");
        Check.equal(List.of("r|Sales|Orders|Orders|LTS Orders|db.SH.Orders|db.SH.ORDERS_F||ORDERS_F|"), kb.sheet(),
                "alias and original");
    }

    public void testOneRowPerChainNotPerColumn() {
        Kb kb = new Kb().presented("pt", "Facts", "p1").physical("p1", "", "F", "table", "");
        kb.sources.add(row("lts-agg", "SRC_AGG"));
        kb.presentationColumns.add(row("pt-col2", "pt", "lc"));
        kb.lineage.add(row("pt-col2", "lc", "lts", "p1"));
        kb.lineage.add(row("pt-col2", "lc", "lts-agg", "p1"));
        Check.equal(List.of("r|Sales|Facts|Orders|LTS Orders||F||F|", "r|Sales|Facts|Orders|SRC_AGG||F||F|"),
                kb.sheet(), "two columns on one chain are one row; a second source is a second row");
    }

    public void testAnAliasIsFollowedToTheViewBehindIt() {
        String sql = " select *\nfrom F where 1=1 ";
        Kb kb = new Kb().presented("pt", "Facts", "alias").physical("alias", "S", "F", "alias", "view")
                .physical("view", "S", "V_F", "select", "").definition("view", "db", sql);
        Check.equal(List.of("r|Sales|Facts|Orders|LTS Orders|S.F|S.V_F|S.V_F|" + sql + "|"), kb.sheet(),
                "alias, the view it stands for, and the view's SQL verbatim");
    }

    public void testAnOpaqueViewGivesItsNameAndItsSqlVerbatim() {
        String sql = "select a,\n  b from t where x = 'y'";
        Kb kb = new Kb().presented("pt", "Orders", "v").physical("v", "db", "V_ORDERS", "select", "")
                .definition("v", "db", sql);
        Check.equal(List.of("r|Sales|Orders|Orders|LTS Orders||db.V_ORDERS|db.V_ORDERS|" + sql + "|"), kb.sheet(),
                "view name in intermediate_view, SQL in final_table");
    }

    public void testDefinitionsThatDisagreeAreAllShownUnderTheirDatabase() {
        Kb kb = new Kb().presented("pt", "Orders", "alias").physical("alias", "c", "Orders", "alias", "orig")
                .physical("orig", "c", "ORDERS", "table", "").definition("orig", "prod", "SH.ORDERS")
                .definition("alias", "dev", "DEV.ORDERS").definition("orig", "prod", "SH.ORDERS");
        Check.equal(List.of("r|Sales|Orders|Orders|LTS Orders|c.Orders|c.ORDERS||[dev] DEV.ORDERS\n[prod] SH.ORDERS|"),
                kb.sheet(), "one line per distinct database and text, sorted");
        Kb agree = new Kb().presented("pt", "Orders", "orig").physical("orig", "c", "ORDERS", "table", "")
                .definition("orig", "prod", "SH.ORDERS").definition("orig", "dev", "SH.ORDERS");
        Check.equal(List.of("r|Sales|Orders|Orders|LTS Orders||c.ORDERS||SH.ORDERS|"), agree.sheet(),
                "the same text under two databases is that text once");
    }

    public void testNothingDropsOutForLackOfLineage() {
        Kb kb = new Kb().presented("pt1", "Computed", null).physical("p1", "", "T", "table", "");
        kb.presentationTables.add(row("pt2", "r", "sa", "Empty"));
        kb.presentationTables.add(row("pt3", "r", "sa", "Lost"));
        kb.presentationColumns.add(row("pt3-col", "pt3", "lc"));
        kb.lineage.add(row("pt3-col", "lc", "lts", "missing-table"));
        Check.equal(List.of(
                "r|Sales|Computed|Orders||||||",
                "r|Sales|Empty|||||||",
                "r|Sales|Lost|Orders|LTS Orders||missing-table|||"), kb.sheet(),
                "no lineage: through logical_table; no column: three cells; an unknown table: its identifier");
    }

    public void testUnresolvedNamesShowTheIdentifierAndTheRowsAreSorted() {
        Kb kb = new Kb().presented("pt2", "Zeta", "p1").presented("pt1", "Alpha", "p1")
                .physical("p1", "", "T", "table", "");
        kb.presentationTables.add(row("pt3", "r", "sa-gone", "Beta"));
        List<String> sheet = kb.sheet();
        Check.equal(List.of("r|Sales|Alpha|Orders|LTS Orders||T||T|", "r|Sales|Zeta|Orders|LTS Orders||T||T|",
                "r|sa-gone|Beta|||||||"), sheet, "sorted as whole rows; an unknown subject area is its identifier");
        Check.equal(sheet, kb.sheet(), "the same Knowledge Base gives the same sheet");
    }

    public void testAKnowledgeBaseWithoutWhatTheSheetNeedsIsRefused() {
        KbData data = new Kb().data();
        Check.equal("", TableLineage.unusable(data), "the full one is usable");
        KbData noLineage = new KbData();
        for (String name : TableLineage.NEEDED) {
            if (!name.equals("lineage")) {
                noLineage.put(data.table(name));
            }
        }
        Check.contains(TableLineage.unusable(noLineage), "does not list lineage", "a table the manifest lacks");
        KbData noAliasColumn = new KbData();
        for (String name : TableLineage.NEEDED) {
            noAliasColumn.put(name.equals("physical_tables")
                    ? table(name, "row_id,container,name,table_type", List.of()) : data.table(name));
        }
        Check.contains(TableLineage.unusable(noAliasColumn), "no source_table_id", "aliases cannot be told");
    }

    public void testValuesASpreadsheetWouldAlterAreCounted() {
        List<String[]> rows = List.of(row("=SUM(A1)", "-- a comment", "00123", "1E5", "1234567890123456", "+x", "@x"),
                row("plain", " leading space", "123", "1.5", "", "a-b", "SH.T"));
        Check.equal(7, TableLineage.atRisk(rows), "the first row only");
    }

    public void testTheJarRunsOnTheConstructedEstateAndRefusesWrongUsage() throws Exception {
        Path work = TestSupport.work("table-lineage");
        Path kb = work.resolve("kb");
        Check.equal(0, TestSupport.extract(TestSupport.estateFrom(work, "cp", TestSupport.constructed()), kb).exit,
                "extract");
        Path out = work.resolve("out/table-lineage.csv");
        Run run = run(kb.toString(), "--out", out.toString());
        Check.equal(0, run.exit, "exit; " + run.err);
        Check.contains(run.out, "rows:", "prints its counts");
        String sheet = new String(Files.readAllBytes(out), StandardCharsets.UTF_8);
        Check.that(sheet.startsWith("\"rpd_id\",\"subject_area\",\"presentation_table\",\"logical_table\","),
                "the header: " + sheet);
        Check.that(sheet.contains("\"cp\",\"Constructed SA\","), "a row of the constructed subject area: " + sheet);

        Files.delete(out);
        Check.equal(2, run(kb.toString()).exit, "no --out");
        Check.equal(2, run("--out", out.toString()).exit, "no Knowledge Base");
        Check.equal(2, run(work.toString(), "--out", out.toString()).exit, "not a Knowledge Base");
        Check.equal(2, run(kb.toString(), "--out", out.toString(), "--guarded").exit, "an unknown option");
        Path manifest = kb.resolve("manifest.csv");
        String listed = new String(Files.readAllBytes(manifest), StandardCharsets.UTF_8);
        Files.write(manifest, listed.replace("physical_table_definitions ", "").getBytes(StandardCharsets.UTF_8));
        Run older = run(kb.toString(), "--out", out.toString());
        Check.equal(2, older.exit, "a Knowledge Base whose manifest lacks a needed table");
        Check.contains(older.err, "physical_table_definitions", "names the table");
        Check.that(!Files.exists(out), "nothing written on wrong usage");
        Check.equal(0, run("--help").exit, "help");
    }

    /** The Python handout, reference/analysis/table-lineage.csv, built from the same two sample repositories. */
    public void testTheSheetMatchesThePythonHandoutByteForByte() throws Exception {
        Path root = TestSupport.root();
        Path reference = root.resolve("reference/analysis/table-lineage.csv");
        Path bi = root.resolve("samples/bi-analytics-2013/knowledge/full/csv");
        Path sampleapp = root.resolve("samples/sampleapp/knowledge/full/csv");
        if (!Files.isRegularFile(reference) || !Files.isDirectory(bi) || !Files.isDirectory(sampleapp)) {
            throw new SkipException("needs reference/analysis/table-lineage.csv and the Knowledge Bases of samples/bi-analytics-2013 and samples/sampleapp");
        }
        Path out = TestSupport.work("table-lineage-reference").resolve("table-lineage.csv");
        Run run = run(bi.toString(), sampleapp.toString(), "--out", out.toString());
        Check.equal(0, run.exit, "exit; " + run.err);
        Check.sameBytes(Files.readAllBytes(reference), Files.readAllBytes(out), "the Python handout");
    }

    public void testItsJarHoldsJava11ClassFilesAndOnlyWhatItUses() throws Exception {
        Path jarFile = TestSupport.root().resolve("build/table-lineage.jar");
        if (!Files.isRegularFile(jarFile)) {
            throw new SkipException("build/table-lineage.jar is not built");
        }
        List<String> classes = new ArrayList<>();
        try (JarFile jar = new JarFile(jarFile.toFile())) {
            Check.equal("obi2pbi.cli.TableLineageMain", jar.getManifest().getMainAttributes().getValue("Main-Class"),
                    "Main-Class");
            for (Enumeration<JarEntry> entries = jar.entries(); entries.hasMoreElements();) {
                JarEntry entry = entries.nextElement();
                if (!entry.getName().endsWith(".class")) {
                    continue;
                }
                classes.add(entry.getName());
                try (InputStream in = jar.getInputStream(entry); DataInputStream data = new DataInputStream(in)) {
                    Check.equal(0xCAFEBABE, data.readInt(), entry.getName() + ": class file");
                    data.readUnsignedShort();
                    Check.equal(JAVA_11_CLASS_VERSION, data.readUnsignedShort(), entry.getName() + ": version");
                }
            }
        }
        Check.that(classes.contains("obi2pbi/core/TableLineage.class"), "the sheet's class: " + classes);
        Check.that(!classes.contains("obi2pbi/cli/Main.class") && !classes.contains("obi2pbi/core/Quiz.class"),
                "not the main jar's other commands: " + classes);
    }

    private static final class Run {
        int exit;
        String out;
        String err;
    }

    private static Run run(String... args) {
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        ByteArrayOutputStream err = new ByteArrayOutputStream();
        Run run = new Run();
        try (PrintStream o = new PrintStream(out, true, StandardCharsets.UTF_8);
                PrintStream e = new PrintStream(err, true, StandardCharsets.UTF_8)) {
            run.exit = TableLineageMain.run(args, o, e);
        }
        run.out = out.toString(StandardCharsets.UTF_8);
        run.err = err.toString(StandardCharsets.UTF_8);
        return run;
    }
}
