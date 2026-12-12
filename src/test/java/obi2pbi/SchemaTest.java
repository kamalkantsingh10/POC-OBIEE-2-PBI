package obi2pbi;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import obi2pbi.core.KbSchema;
import obi2pbi.core.KbTable;
import obi2pbi.in.kb.CsvTable;

/**
 * The Knowledge Base describes itself: {@code schema_tables.csv} and {@code schema.csv} cover every table
 * and column written, say what each means, and the links they declare hold in the data.
 */
public final class SchemaTest {

    /**
     * Columns declared as referring to another table whose values need not all resolve, as
     * {@code table.column}. For a column that points at different tables depending on another column.
     * Empty so far: add an entry only with a note on the column saying how to read it.
     */
    private static final Set<String> POLYMORPHIC = Set.of();

    private static final Set<String> LAYERS = Set.of("phys", "bmm", "pres", "var", "sec", "cat", "run");

    private static Path fixtureKb(String work) {
        Path folder = TestSupport.work(work);
        Path kb = folder.resolve("kb");
        Check.equal(0, TestSupport.extract(TestSupport.estateFrom(folder, "testrpd", TestSupport.testRpd()), kb).exit, "extract");
        return kb;
    }

    public void testEveryColumnThatHoldsAListIsMarkedAndNoOtherIs() {
        // Story 5.1. A list is told from the data, not from the definitions: a cell with a line feed in which
        // every non-empty line is a Row identifier of some table.
        for (String estate : List.of("testrpd", "sampleapp", "bi-analytics-2013")) {
            Path kb = estate.equals("testrpd") ? fixtureKb("schema-lists") : TestSupport.root().resolve("samples").resolve(estate).resolve("knowledge/full/csv");
            if (!Files.isRegularFile(kb.resolve("schema.csv")) || !TestSupport.table(kb, "schema").header.contains("holds_list")) {
                continue;
            }
            CsvTable schema = TestSupport.table(kb, "schema");
            Set<String> ids = new HashSet<>();
            for (String[] row : TestSupport.table(kb, "schema_tables").rows) {
                if (row[3].equals("row_id")) {
                    ids.addAll(TestSupport.column(TestSupport.table(kb, row[0]), "row_id"));
                }
            }
            int marked = 0;
            for (String[] row : schema.rows) {
                String table = schema.value(row, "table");
                String column = schema.value(row, "column");
                boolean list = schema.value(row, "holds_list").equals("true");
                Check.that(Set.of("true", "false").contains(schema.value(row, "holds_list")), table + "." + column + ": holds_list is true or false");
                marked += list ? 1 : 0;
                boolean seen = false;
                for (String cell : TestSupport.column(TestSupport.table(kb, table), column)) {
                    if (!cell.contains("\n")) {
                        continue;
                    }
                    boolean all = true;
                    int entries = 0;
                    for (String line : cell.split("\n", -1)) {
                        if (!line.isEmpty()) {
                            entries++;
                            all &= ids.contains(line);
                        }
                    }
                    seen |= all && entries > 1;
                }
                Check.that(!seen || list, estate + ": " + table + "." + column + " holds several Row identifiers in a cell and is not marked holds_list");
                if (list) {
                    Check.that(!schema.value(row, "is_key").equals("true"), table + "." + column + ": a list is not a key");
                    Check.that(!schema.value(row, "note").isEmpty(), table + "." + column + ": a list column has a note that says how to split it");
                }
            }
            Check.that(marked >= 7, estate + ": list columns are marked: " + marked);
        }
        CsvTable schema = TestSupport.table(fixtureKb("schema-lists-2"), "schema");
        for (String name : List.of("physical_keys.columns", "logical_keys.columns", "logical_level_keys.columns", "logical_levels.child_level_ids",
                "logical_levels.parent_level_ids", "physical_joins.columns", "physical_joins.referenced_columns")) {
            String[] row = schemaRow(schema, name);
            Check.equal("true", schema.value(row, "holds_list"), name + ": holds_list");
            Check.that(!schema.value(row, "references_table").isEmpty(), name + ": every entry is of one table, which is named");
        }
        // The reference lists of expressions hold identifiers of different tables: marked, with no single table named.
        for (String name : List.of("logical_columns.derived_expr_refs", "lts_column_map.physical_expr_refs", "logical_table_sources.group_by_refs")) {
            String[] row = schemaRow(schema, name);
            Check.equal("true", schema.value(row, "holds_list"), name + ": holds_list");
            Check.equal("", schema.value(row, "references_table"), name + ": no single table");
        }
        Check.equal("false", schema.value(schemaRow(schema, "physical_columns.table_id"), "holds_list"), "an ordinary link is not a list");
    }

    private static String[] schemaRow(CsvTable schema, String tableAndColumn) {
        for (String[] row : schema.rows) {
            if ((schema.value(row, "table") + "." + schema.value(row, "column")).equals(tableAndColumn)) {
                return row;
            }
        }
        throw new AssertionError("no schema row for " + tableAndColumn);
    }

    public void testTheWatchOutsAreThereAndNameRealTables() throws Exception {
        Path kb = fixtureKb("schema-watch-outs");
        CsvTable watch = TestSupport.table(kb, "schema_watch_outs");
        Check.equal(List.of("watch_out_id", "applies_to_table", "watch_out"), watch.header, "columns");
        Set<String> tables = new HashSet<>(TestSupport.column(TestSupport.table(kb, "schema_tables"), "table"));
        Check.that(tables.contains("schema_watch_outs"), "schema_tables lists the new table");
        Check.that(List.of(TestSupport.table(kb, "manifest").value(TestSupport.row(TestSupport.table(kb, "manifest"), "key", "tables"), "value").split(" "))
                .contains("schema_watch_outs"), "the manifest lists the new table");
        Set<String> seen = new HashSet<>();
        StringBuilder all = new StringBuilder();
        int number = 1;
        for (String[] row : watch.rows) {
            String id = watch.value(row, "watch_out_id");
            Check.equal(String.format("W%02d", number++), id, "identifiers run W01, W02 ... in order");
            Check.that(seen.add(id), id + ": used once");
            String table = watch.value(row, "applies_to_table");
            Check.that(table.equals("*") || tables.contains(table), id + ": applies to a table of the Knowledge Base or to '*', not to '" + table + "'");
            String text = watch.value(row, "watch_out");
            Check.that(text.length() > 60 && text.endsWith(".") && !text.contains("\n"), id + ": plain sentences on one line");
            all.append(table).append(' ').append(text).append('\n');
        }
        // The first set, by what each must say (story 5.1).
        String text = all.toString();
        for (String needle : List.of("alias", "calculated column", "lineage is not the whole", "only the first entry", "physical_expr_refs",
                "not_a_column_reference", "never means that the link was looked for and there is none", "errors", "unparsed", "holds_list")) {
            Check.contains(text, needle, "a watch-out says");
        }
        Check.that(watch.rows.size() >= 10, "the first set is there");
        // Every column a watch-out names as table.column, and every table__column, exists.
        CsvTable schema = TestSupport.table(kb, "schema");
        Set<String> columns = new HashSet<>();
        for (String[] row : schema.rows) {
            columns.add(schema.value(row, "table") + "." + schema.value(row, "column"));
        }
        java.util.regex.Matcher m = java.util.regex.Pattern.compile("\\b([a-z_]+)\\.([a-z_0-9]+)\\b").matcher(text);
        while (m.find()) {
            if (tables.contains(m.group(1))) {
                Check.that(columns.contains(m.group()), "a watch-out names " + m.group() + ", which is a column of the Knowledge Base");
            }
        }
        // Two extracts give the same schema files.
        Path again = fixtureKb("schema-watch-outs-again");
        for (String file : List.of("schema.csv", "schema_tables.csv", "schema_watch_outs.csv")) {
            Check.that(java.util.Arrays.equals(Files.readAllBytes(kb.resolve(file)), Files.readAllBytes(again.resolve(file))), file + " is the same on a second extract");
        }
    }

    public void testEveryTableWrittenHasASchemaTablesRow() {
        Path kb = fixtureKb("schema-tables");
        CsvTable schemaTables = TestSupport.table(kb, "schema_tables");
        Check.equal(List.of("table", "description", "row_meaning", "key_column", "layer"), schemaTables.header, "columns");
        List<String> described = TestSupport.column(schemaTables, "table");
        List<String> written = new ArrayList<>();
        for (String file : TestSupport.fileNames(kb)) {
            written.add(file.substring(0, file.length() - ".csv".length()));
        }
        List<String> sorted = new ArrayList<>(described);
        sorted.sort(null);
        Check.equal(written, sorted, "one schema_tables row per file written, and no row for a file not written");
        for (String[] row : schemaTables.rows) {
            String table = schemaTables.value(row, "table");
            Check.that(schemaTables.value(row, "description").length() > 20, table + ": a real description");
            Check.that(schemaTables.value(row, "row_meaning").length() > 10, table + ": a real row meaning");
            Check.that(LAYERS.contains(schemaTables.value(row, "layer")), table + ": a known layer");
            String key = schemaTables.value(row, "key_column");
            Check.that(key.isEmpty() || TestSupport.table(kb, table).header.contains(key), table + ": key column exists");
        }
        Check.equal("row_id", schemaTables.value(TestSupport.row(schemaTables, "table", "physical_tables"), "key_column"), "key of physical_tables");
        Check.equal("phys", schemaTables.value(TestSupport.row(schemaTables, "table", "physical_columns"), "layer"), "layer of physical_columns");
        Check.equal("run", schemaTables.value(TestSupport.row(schemaTables, "table", "errors"), "layer"), "layer of errors");
    }

    public void testEveryColumnWrittenHasASchemaRowWithAMeaning() {
        Path kb = fixtureKb("schema-columns");
        CsvTable schema = TestSupport.table(kb, "schema");
        Check.equal(List.of("table", "position", "column", "meaning", "is_key", "references_table",
                "references_column", "holds_list", "note"), schema.header, "columns");
        int total = 0;
        for (String file : TestSupport.fileNames(kb)) {
            String table = file.substring(0, file.length() - ".csv".length());
            List<String[]> rows = TestSupport.rows(schema, "table", table);
            List<String> header = TestSupport.table(kb, table).header;
            Check.equal(header.size(), rows.size(), table + ": one schema row per column");
            for (int i = 0; i < header.size(); i++) {
                String[] row = rows.get(i);
                Check.equal(header.get(i), schema.value(row, "column"), table + ": column " + (i + 1) + " in file order");
                Check.equal(Integer.toString(i + 1), schema.value(row, "position"), table + "." + header.get(i) + ": position");
                Check.that(schema.value(row, "meaning").length() > 10, table + "." + header.get(i) + ": a real meaning");
                Check.that(Set.of("true", "false").contains(schema.value(row, "is_key")), table + "." + header.get(i) + ": is_key");
            }
            total += header.size();
        }
        Check.equal(total, schema.rows.size(), "no schema row for a column that is not written");
    }

    public void testEveryDeclaredReferenceNamesATableAndColumnInTheSchema() {
        Check.equal(List.of(), declaredReferenceProblems(TestSupport.table(fixtureKb("schema-declared"), "schema")), "problems");
    }

    public void testTheWriterAndTheSchemaComeFromOneDefinition() {
        Path kb = fixtureKb("schema-one-definition");
        for (KbTable table : KbSchema.TABLES) {
            Check.equal(table.header(), TestSupport.table(kb, table.name).header, table.name + ": header as declared");
            Check.that(!table.description.isEmpty() && !table.rowMeaning.isEmpty(), table.name + ": described");
            Set<String> names = new HashSet<>(table.header());
            Check.equal(table.columns.size(), names.size(), table.name + ": column names are unique");
        }
    }

    public void testEveryReferringValueResolvesInTheFixtureKnowledgeBases() {
        Check.equal(List.of(), valueProblems(fixtureKb("schema-values-testrpd")), "testrpd");

        Path work = TestSupport.work("schema-values-constructed");
        Path kb = work.resolve("kb");
        TestSupport.extract(TestSupport.estateFrom(work, "constructed", TestSupport.constructed()), kb);
        Check.equal(List.of(), valueProblems(kb), "constructed");

        // An estate with an alias, so that a referring column other than table_id holds a value.
        Path aliases = TestSupport.work("schema-values-alias");
        Path estate = aliases.resolve("alias");
        TestSupport.schema(estate, "ms", "S");
        String open = "<PhysicalTable type=\"none\" xmlns=\"" + TestSupport.XMLNS + "\" containerRef=\"" + TestSupport.schemaRef("ms") + "\" ";
        TestSupport.object(estate, "PhysicalTable", "a.xml", open + "mdsid=\"ma\" name=\"A\"><DBMapItem name=\"D\"><Value>A_T</Value></DBMapItem></PhysicalTable>");
        TestSupport.object(estate, "PhysicalTable", "b.xml", open + "mdsid=\"mb\" name=\"B\" sourceTableRef=\"/oracle/bi/server/base/PhysicalTable/a.xml#ma\"/>");
        Path aliasKb = aliases.resolve("kb");
        Check.equal(0, TestSupport.extract(estate, aliasKb).exit, "extract");
        Check.equal("alias::phys::S.A", TestSupport.table(aliasKb, "physical_tables").value(
                TestSupport.row(TestSupport.table(aliasKb, "physical_tables"), "name", "B"), "source_table_id"), "premise: a link is present");
        Check.equal(List.of(), valueProblems(aliasKb), "alias estate");
    }

    public void testABrokenLinkIsDetected() throws Exception {
        Path kb = fixtureKb("schema-planted");
        Path columns = kb.resolve("physical_columns.csv");
        String text = new String(Files.readAllBytes(columns), StandardCharsets.UTF_8);
        String broken = text.replace("\"testrpd::phys::SALES_SCHEMA.SAMP_REVENUE_F\",\"REVENUE\"", "\"testrpd::phys::NOWHERE\",\"REVENUE\"");
        Check.that(!broken.equals(text), "premise: the value was planted");
        Files.write(columns, broken.getBytes(StandardCharsets.UTF_8));
        List<String> problems = valueProblems(kb);
        Check.equal(1, problems.size(), "one problem: " + problems);
        Check.contains(problems.get(0), "physical_columns.table_id", "names the column");

        Path schema = kb.resolve("schema.csv");
        String schemaText = new String(Files.readAllBytes(schema), StandardCharsets.UTF_8);
        Files.write(schema, schemaText.replace("\"physical_tables\",\"row_id\"", "\"no_such_table\",\"row_id\"").getBytes(StandardCharsets.UTF_8));
        Check.that(!declaredReferenceProblems(TestSupport.table(kb, "schema")).isEmpty(), "a reference to a table that does not exist is detected");
    }

    /** Declared references whose target table or column is not itself in the schema. */
    static List<String> declaredReferenceProblems(CsvTable schema) {
        Set<String> known = new HashSet<>();
        for (String[] row : schema.rows) {
            known.add(schema.value(row, "table") + "." + schema.value(row, "column"));
        }
        List<String> problems = new ArrayList<>();
        for (String[] row : schema.rows) {
            String table = schema.value(row, "references_table");
            String column = schema.value(row, "references_column");
            String here = schema.value(row, "table") + "." + schema.value(row, "column");
            if (table.isEmpty() != column.isEmpty()) {
                problems.add(here + ": references_table and references_column must be given together");
            } else if (!table.isEmpty() && !known.contains(table + "." + column)) {
                problems.add(here + ": refers to " + table + "." + column + ", which is not in the schema");
            }
        }
        return problems;
    }

    /** Non-empty values of referring columns that are not found in the column they refer to. */
    static List<String> valueProblems(Path kb) {
        CsvTable schema = TestSupport.table(kb, "schema");
        List<String> problems = new ArrayList<>();
        for (String[] row : schema.rows) {
            String targetTable = schema.value(row, "references_table");
            if (targetTable.isEmpty()) {
                continue;
            }
            String table = schema.value(row, "table");
            String column = schema.value(row, "column");
            if (POLYMORPHIC.contains(table + "." + column)) {
                continue;
            }
            Set<String> targets = new HashSet<>(TestSupport.column(TestSupport.table(kb, targetTable), schema.value(row, "references_column")));
            boolean list = schema.value(row, "holds_list").equals("true");
            for (String cell : TestSupport.column(TestSupport.table(kb, table), column)) {
                // A list holds one identifier to a line; an empty line is an entry that did not resolve.
                for (String value : list ? cell.split("\n", -1) : new String[] {cell}) {
                    if (!value.isEmpty() && !targets.contains(value)) {
                        problems.add(table + "." + column + ": '" + value + "' is not in " + targetTable + "."
                                + schema.value(row, "references_column"));
                    }
                }
            }
        }
        return problems;
    }
}
