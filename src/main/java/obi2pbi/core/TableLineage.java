package obi2pbi.core;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;
import java.util.regex.Pattern;

/**
 * The table-lineage sheet: table-level lineage, one row per chain, as one flat table (port guide 03, section 7).
 *
 * <pre>
 * Subject Area -&gt; Presentation Table -&gt; Logical Table -&gt; Logical Table Source
 *     -&gt; Physical Table (alias) -&gt; Physical Table (original) -&gt; Intermediate View -&gt; Final Table
 * </pre>
 *
 * <p>The {@code lineage} table answers this per column; a person planning a migration asks it per table, in one
 * sheet. This folds the column-level rows to that grain and adds what the physical layer says each table is. It
 * reads the Knowledge Base only. No I/O.
 *
 * <ul>
 * <li>{@code physical_table_alias} / {@code physical_table_original}: when the mapped table is an alias, the alias
 * and the table it stands for; otherwise the first is empty. Names are {@code <container>.<name>}, because bare
 * names collide.
 * <li>{@code intermediate_view}: the original's name when it is an opaque view ({@code table_type} {@code select}).
 * <li>{@code final_table}: for an opaque view, its SQL verbatim; otherwise the name recorded for it in the
 * database, or the table's own name when none is recorded. The SQL is not parsed.
 * <li>{@code comment}: always empty, for the reader.
 * </ul>
 *
 * <p>Nothing drops out for lack of lineage: a presentation table whose columns reach no physical column still
 * gets a row, so an empty cell means "not recorded" and a missing row cannot happen. Rows are sorted, so a re-run
 * is identical.
 */
public final class TableLineage {

    public static final List<String> HEADER = List.of("rpd_id", "subject_area", "presentation_table",
            "logical_table", "logical_table_source", "physical_table_alias", "physical_table_original",
            "intermediate_view", "final_table", "comment");

    /** The Knowledge Base tables the sheet is built from. */
    public static final List<String> NEEDED = List.of("presentation_subject_areas", "presentation_tables",
            "presentation_columns", "logical_tables", "logical_columns", "logical_table_sources", "lineage",
            "physical_tables", "physical_table_definitions");

    /** {@code physical_tables.table_type} of a table defined by SQL in the repository. */
    static final String OPAQUE_VIEW = "select";

    private static final Pattern LEADING_ZERO = Pattern.compile("0\\d+");
    private static final Pattern SCIENTIFIC = Pattern.compile("[+-]?\\d+(?:\\.\\d+)?[eE][+-]?\\d+");
    private static final Pattern PRECISION_LOSS = Pattern.compile("\\d{16,}");

    private TableLineage() {
    }

    /**
     * Why the Knowledge Base cannot be used, or empty when it can: a needed table the manifest does not list, or a
     * {@code physical_tables} without {@code source_table_id} (aliases could not be told from tables).
     */
    public static String unusable(KbData kb) {
        List<String> missing = new ArrayList<>();
        for (String name : NEEDED) {
            if (!kb.has(name)) {
                missing.add(name);
            }
        }
        if (!missing.isEmpty()) {
            return "the manifest does not list " + String.join(", ", missing)
                    + ". Extract the Knowledge Base again with this jar's extractor.";
        }
        if (!kb.table("physical_tables").has("source_table_id")) {
            return "physical_tables has no source_table_id column, so aliases cannot be told from ordinary tables. "
                    + "Extract the Knowledge Base again.";
        }
        return "";
    }

    /** Every chain in the Knowledge Base, as rows matching {@link #HEADER}, sorted. Check {@link #unusable} first. */
    public static List<String[]> build(KbData kb) {
        Map<String, Map<String, String>> subjectAreas = byId(kb, "presentation_subject_areas");
        Map<String, Map<String, String>> presentationColumns = byId(kb, "presentation_columns");
        Map<String, Map<String, String>> logicalTables = byId(kb, "logical_tables");
        Map<String, Map<String, String>> logicalColumns = byId(kb, "logical_columns");
        Map<String, Map<String, String>> sources = byId(kb, "logical_table_sources");
        Map<String, Map<String, String>> physical = byId(kb, "physical_tables");

        Map<String, List<String[]>> definitions = new HashMap<>();
        for (Map<String, String> row : kb.table("physical_table_definitions").records()) {
            definitions.computeIfAbsent(row.get("table_id"), k -> new ArrayList<>())
                    .add(new String[] {row.get("database"), row.get("text")});
        }

        // (presentation table, logical table) -> the (source, physical table) pairs reached from it. Keyed on
        // identifiers, never names: two chains that print alike are still two chains.
        Map<List<String>, Set<List<String>>> chains = new LinkedHashMap<>();
        for (Map<String, String> column : kb.table("presentation_columns").records()) {
            List<String> key = List.of(column.get("table_id"),
                    logicalTableOf(logicalColumns, column.get("logical_column_id")));
            chains.computeIfAbsent(key, k -> new LinkedHashSet<>());
        }
        for (Map<String, String> row : kb.table("lineage").records()) {
            Map<String, String> column = presentationColumns.get(row.get("presentation_column_id"));
            if (column == null) {
                continue;
            }
            List<String> key = List.of(column.get("table_id"),
                    logicalTableOf(logicalColumns, row.get("logical_column_id")));
            chains.computeIfAbsent(key, k -> new LinkedHashSet<>())
                    .add(List.of(row.get("source_id"), row.get("physical_table_id")));
        }

        Set<String> reached = new java.util.HashSet<>();
        for (List<String> key : chains.keySet()) {
            reached.add(key.get(0));
        }

        List<String[]> out = new ArrayList<>();
        for (Map<String, String> table : kb.table("presentation_tables").records()) {
            String rpdId = table.get("rpd_id");
            String subjectArea = nameOf(subjectAreas, table.get("subject_area_id"));
            String name = table.get("name");
            if (!reached.contains(table.get("row_id"))) {
                // No column at all: the table is still part of the subject area.
                out.add(new String[] {rpdId, subjectArea, name, "", "", "", "", "", "", ""});
                continue;
            }
            for (Map.Entry<List<String>, Set<List<String>>> chain : chains.entrySet()) {
                if (!chain.getKey().get(0).equals(table.get("row_id"))) {
                    continue;
                }
                String logical = nameOf(logicalTables, chain.getKey().get(1));
                if (chain.getValue().isEmpty()) {
                    // Presented, but nothing it shows is sourced from a physical column.
                    out.add(new String[] {rpdId, subjectArea, name, logical, "", "", "", "", "", ""});
                    continue;
                }
                for (List<String> pair : chain.getValue()) {
                    String[] cells = physicalCells(pair.get(1), physical, definitions);
                    out.add(new String[] {rpdId, subjectArea, name, logical, nameOf(sources, pair.get(0)),
                        cells[0], cells[1], cells[2], cells[3], ""});
                }
            }
        }
        out.sort(Text.ROW_ORDER);
        return out;
    }

    /** How many values a spreadsheet would alter on opening the sheet (a leading formula sign, 00123, 1E5...). */
    public static int atRisk(List<String[]> rows) {
        int count = 0;
        for (String[] row : rows) {
            for (String value : row) {
                if (alteredBySpreadsheet(value)) {
                    count++;
                }
            }
        }
        return count;
    }

    static boolean alteredBySpreadsheet(String value) {
        if (value.isEmpty()) {
            return false;
        }
        if ("=+-@\t\r\n".indexOf(value.charAt(0)) >= 0) {
            return true;
        }
        return LEADING_ZERO.matcher(value).matches() || SCIENTIFIC.matcher(value).matches()
                || PRECISION_LOSS.matcher(value).matches();
    }

    /** {@code alias, original, intermediate_view, final_table} for one mapped table. */
    private static String[] physicalCells(String tableId, Map<String, Map<String, String>> physical,
            Map<String, List<String[]>> definitions) {
        Map<String, String> table = physical.get(tableId);
        if (table == null) {
            // Lineage names a table the physical layer does not carry: shown as its identifier, not dropped.
            return new String[] {"", tableId, "", ""};
        }
        String sourceTableId = table.get("source_table_id");
        Map<String, String> original = sourceTableId.isEmpty() ? null : physical.get(sourceTableId);
        String alias;
        if (original == null) {
            alias = "";
            original = table;
        } else {
            alias = qualified(table);
        }
        // The original's definition, then the alias's own; where they disagree both are shown.
        List<String[]> texts = new ArrayList<>(definitions.getOrDefault(original.get("row_id"), List.of()));
        if (!alias.isEmpty()) {
            texts.addAll(definitions.getOrDefault(table.get("row_id"), List.of()));
        }
        String recorded = texts.isEmpty() ? "" : definition(texts);
        if (OPAQUE_VIEW.equals(original.get("table_type"))) {
            return new String[] {alias, qualified(original), qualified(original), recorded};
        }
        return new String[] {alias, qualified(original), "", recorded.isEmpty() ? original.get("name") : recorded};
    }

    /** One definition verbatim; several different ones, each on its own line as {@code [database] text}. */
    static String definition(List<String[]> texts) {
        TreeSet<String[]> distinct = new TreeSet<>(Text.ROW_ORDER);
        distinct.addAll(texts);
        Set<String> differentTexts = new java.util.HashSet<>();
        for (String[] text : distinct) {
            differentTexts.add(text[1]);
        }
        if (differentTexts.size() == 1) {
            return distinct.first()[1];
        }
        List<String> lines = new ArrayList<>();
        for (String[] text : distinct) {
            lines.add("[" + text[0] + "] " + text[1]);
        }
        return String.join("\n", lines);
    }

    /** {@code <container>.<name>}: a bare name does not identify a table (two schemas named SH both hold COSTS). */
    private static String qualified(Map<String, String> table) {
        String container = table.get("container");
        return container.isEmpty() ? table.get("name") : container + "." + table.get("name");
    }

    private static String logicalTableOf(Map<String, Map<String, String>> logicalColumns, String logicalColumnId) {
        Map<String, String> column = logicalColumns.get(logicalColumnId);
        return column == null ? "" : column.get("table_id");
    }

    /** The name of a row; an identifier that resolves to nothing is shown as itself. */
    private static String nameOf(Map<String, Map<String, String>> rows, String rowId) {
        Map<String, String> row = rows.get(rowId);
        return row == null ? rowId : row.get("name");
    }

    private static Map<String, Map<String, String>> byId(KbData kb, String table) {
        Map<String, Map<String, String>> rows = new HashMap<>();
        for (Map<String, String> row : kb.table(table).records()) {
            rows.put(row.get("row_id"), row);
        }
        return rows;
    }
}
