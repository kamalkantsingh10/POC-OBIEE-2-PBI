package obi2pbi.core;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;

/**
 * Looks things up in a Knowledge Base for a question nobody planned for: which tables there are and what
 * their columns mean, which rows hold a text, what one row says and which rows point at it, and the rows of
 * one table that pass a filter. Plain comparison of text, no AI; it reads and never writes.
 *
 * <p>What a column means and which table it points at come from the Knowledge Base's own {@code schema} and
 * {@code schema_tables} tables, so the answers describe the Knowledge Base as it was written.
 */
public final class KbLookup {

    /** The column that holds a row's identifier in every table that has one. */
    public static final String ROW_ID = "row_id";

    /** Tables that describe the Knowledge Base itself; a text search and a search for references skip them. */
    private static final Set<String> ABOUT_THE_KB = Set.of("manifest", "schema", "schema_tables");

    /** One table as the list of tables shows it. */
    public static final class TableInfo {
        public final String name;
        public final String description;
        public final String rowMeaning;
        public final int rows;
        public final boolean hasRowId;

        TableInfo(String name, String description, String rowMeaning, int rows, boolean hasRowId) {
            this.name = name;
            this.description = description;
            this.rowMeaning = rowMeaning;
            this.rows = rows;
            this.hasRowId = hasRowId;
        }
    }

    /** One column of a table: what it means and, when it points at another table, which. */
    public static final class ColumnInfo {
        public final String name;
        public final String meaning;
        public final String referencesTable;
        public final String referencesColumn;
        public final String note;

        ColumnInfo(String name, String meaning, String referencesTable, String referencesColumn, String note) {
            this.name = name;
            this.meaning = meaning;
            this.referencesTable = referencesTable;
            this.referencesColumn = referencesColumn;
            this.note = note;
        }

        public boolean isReference() {
            return !referencesTable.isEmpty();
        }
    }

    /** A row found: its table, its position in the file counted from 1, and its cells. */
    public static final class Hit {
        public final KbRows table;
        public final int number;
        public final String[] row;

        Hit(KbRows table, int number, String[] row) {
            this.table = table;
            this.number = number;
            this.row = row;
        }

        /** The Row identifier; empty when the table has none. */
        public String rowId() {
            return table.get(row, ROW_ID);
        }
    }

    /** A row whose cell holds the text searched for. */
    public static final class TextHit {
        public final Hit hit;
        public final String column;
        /** True when the cell is the text and nothing else. */
        public final boolean whole;

        TextHit(Hit hit, String column, boolean whole) {
            this.hit = hit;
            this.column = column;
            this.whole = whole;
        }
    }

    /** The rows of one table column that point at a given row. */
    public static final class Referrers {
        public final String table;
        public final String column;
        public final List<Hit> hits;

        Referrers(String table, String column, List<Hit> hits) {
            this.table = table;
            this.column = column;
            this.hits = hits;
        }
    }

    /** One condition on a column: the cell is the value, or the cell contains the text (letter case ignored). */
    public static final class Condition {
        public final String column;
        public final String value;
        public final boolean contains;

        public Condition(String column, String value, boolean contains) {
            this.column = column;
            this.value = value;
            this.contains = contains;
        }

        boolean holds(String cell) {
            return contains ? lower(cell).contains(lower(value)) : cell.equals(value);
        }
    }

    /**
     * What depends on one row, followed downwards as far as the Knowledge Base links it: from a database table
     * or column through the business model and the presentation layer to the reports and the dashboard pages
     * that show them. Each set holds Row identifiers in the order they were found. The numbers at the end say
     * how much of the catalog could be linked at all, so that an empty set can be read correctly.
     */
    public static final class Impact {
        /** The table of the row the walk started at. */
        public String startTable = "";
        /** False when the walk does not know how to start from a row of that table. */
        public boolean supported = true;
        public final Set<String> physicalTables = new LinkedHashSet<>();
        /** The members of {@link #physicalTables} that are aliases of another member. */
        public final Set<String> aliases = new LinkedHashSet<>();
        public final Set<String> physicalColumns = new LinkedHashSet<>();
        /** Repository views (tables of type select) whose SQL names a starting table. A match of text, not followed. */
        public final Set<String> viewsNamingIt = new LinkedHashSet<>();
        public final Set<String> tableSources = new LinkedHashSet<>();
        public final Set<String> logicalColumns = new LinkedHashSet<>();
        /** The members of {@link #logicalColumns} that were reached through another column's formula. */
        public final Set<String> derivedLogicalColumns = new LinkedHashSet<>();
        /** The members of {@link #logicalColumns} that no presentation column shows. */
        public final Set<String> logicalColumnsNotShown = new LinkedHashSet<>();
        public final Set<String> presentationColumns = new LinkedHashSet<>();
        public final Set<String> subjectAreas = new LinkedHashSet<>();
        public final Set<String> reportColumns = new LinkedHashSet<>();
        public final Set<String> reports = new LinkedHashSet<>();
        public final Set<String> pages = new LinkedHashSet<>();
        public final Set<String> dashboards = new LinkedHashSet<>();
        /** Report columns in the Knowledge Base; how many are linked to a presentation column; how many are not, by reason. */
        public int reportColumnsInKb;
        public int reportColumnsLinked;
        public int reportColumnsUnresolved;
        public int reportColumnsCalculated;
        /** References to reports on dashboard pages; how many did not resolve to a report. */
        public int reportReferencesOnPages;
        public int reportReferencesUnresolved;
    }

    /**
     * What one row is built from, followed upwards as far as the Knowledge Base links it: from a dashboard to
     * its pages and reports, the presentation columns the reports use, the logical columns behind those and
     * the ones they are calculated from, their logical tables, and the database tables and columns they read.
     * The numbers at the end are about the reports found here, so that a short list can be read correctly.
     */
    public static final class Sources {
        public String startTable = "";
        public boolean supported = true;
        public final Set<String> pages = new LinkedHashSet<>();
        public final Set<String> reports = new LinkedHashSet<>();
        public final Set<String> presentationColumns = new LinkedHashSet<>();
        public final Set<String> subjectAreas = new LinkedHashSet<>();
        /** Subject areas as the reports name them, for the report columns that did not link. */
        public final Set<String> subjectAreasNamedOnly = new LinkedHashSet<>();
        public final Set<String> logicalColumns = new LinkedHashSet<>();
        /** The members of {@link #logicalColumns} reached only because another one is calculated from them. */
        public final Set<String> logicalColumnsBehindFormulas = new LinkedHashSet<>();
        public final Set<String> logicalTables = new LinkedHashSet<>();
        public final Set<String> tableSources = new LinkedHashSet<>();
        public final Set<String> physicalColumns = new LinkedHashSet<>();
        public final Set<String> physicalTables = new LinkedHashSet<>();
        /** For the members of {@link #physicalTables} that are aliases: the tables they stand for. */
        public final Set<String> aliasedTables = new LinkedHashSet<>();
        /** Report columns of the reports found; how many linked; how many did not, by reason. */
        public int reportColumns;
        public int reportColumnsLinked;
        public int reportColumnsUnresolved;
        public int reportColumnsCalculated;
        public int reportColumnsOutsideModel;
        /** The reports found that have at least one column that is not linked. */
        public final Set<String> reportsNotFullyLinked = new LinkedHashSet<>();
        /** References to reports on the pages found; how many did not resolve to a report. */
        public int reportReferences;
        public int reportReferencesUnresolved;
    }

    private final KbData kb;
    private final Map<String, String[]> tableInfo = new LinkedHashMap<>();
    private final Map<String, Map<String, ColumnInfo>> columnInfo = new LinkedHashMap<>();

    public KbLookup(KbData kb) {
        this.kb = kb;
        KbRows tables = kb.table("schema_tables");
        for (String[] row : tables.rows) {
            tableInfo.put(tables.get(row, "table"), new String[] {tables.get(row, "description"), tables.get(row, "row_meaning")});
        }
        KbRows columns = kb.table("schema");
        for (String[] row : columns.rows) {
            columnInfo.computeIfAbsent(columns.get(row, "table"), t -> new LinkedHashMap<>()).put(columns.get(row, "column"),
                    new ColumnInfo(columns.get(row, "column"), columns.get(row, "meaning"), columns.get(row, "references_table"),
                            columns.get(row, "references_column"), columns.get(row, "note")));
        }
    }

    /** True when the Knowledge Base says what its columns mean. */
    public boolean hasSchema() {
        return !columnInfo.isEmpty();
    }

    /** Every table, in the manifest's order, with its description and its number of rows. */
    public List<TableInfo> tables() {
        List<TableInfo> list = new ArrayList<>();
        for (String name : kb.tableNames()) {
            KbRows table = kb.table(name);
            String[] info = tableInfo.getOrDefault(name, new String[] {"", ""});
            list.add(new TableInfo(name, info[0], info[1], table.rows.size(), table.has(ROW_ID)));
        }
        return list;
    }

    /** The table's columns in file order; a column the schema does not describe has an empty meaning. */
    public List<ColumnInfo> columns(String tableName) {
        List<ColumnInfo> list = new ArrayList<>();
        for (String column : kb.table(tableName).header) {
            list.add(column(tableName, column));
        }
        return list;
    }

    public ColumnInfo column(String tableName, String column) {
        ColumnInfo info = columnInfo.getOrDefault(tableName, Map.of()).get(column);
        return info != null ? info : new ColumnInfo(column, "", "", "", "");
    }

    /**
     * The rows that hold the text in one of their own cells, letter case ignored: per table, cells that are
     * the text and nothing else first, then file order. Row identifiers and columns that point at another
     * table are not searched, because an identifier repeats the names of everything above the row and would
     * match everywhere; for the same reason a cell that begins like the row's own identifier (the estate name
     * and two colons) is taken for a list of identifiers and skipped. One row is listed once, under the first
     * of its columns that matches best.
     */
    public Map<String, List<TextHit>> find(String text, String onlyTable) {
        String wanted = lower(text);
        Map<String, List<TextHit>> found = new LinkedHashMap<>();
        for (String name : kb.tableNames()) {
            if (ABOUT_THE_KB.contains(name) || (onlyTable != null && !onlyTable.equals(name))) {
                continue;
            }
            KbRows table = kb.table(name);
            List<Integer> searched = new ArrayList<>();
            for (int c = 0; c < table.header.size(); c++) {
                String column = table.header.get(c);
                if (!isIdentifierColumn(name, column)) {
                    searched.add(c);
                }
            }
            List<TextHit> hits = new ArrayList<>();
            int number = 0;
            int idAt = table.column(ROW_ID);
            for (String[] row : table.rows) {
                number++;
                int best = -1;
                boolean whole = false;
                int estateEnd = idAt < 0 ? -1 : row[idAt].indexOf("::");
                String estatePrefix = estateEnd < 1 ? null : row[idAt].substring(0, estateEnd + 2);
                for (int c : searched) {
                    if (estatePrefix != null && row[c].startsWith(estatePrefix)) {
                        continue;
                    }
                    String cell = lower(row[c]);
                    if (cell.equals(wanted)) {
                        best = c;
                        whole = true;
                        break;
                    }
                    if (best < 0 && cell.contains(wanted)) {
                        best = c;
                    }
                }
                if (best >= 0) {
                    hits.add(new TextHit(new Hit(table, number, row), table.header.get(best), whole));
                }
            }
            if (!hits.isEmpty()) {
                hits.sort(Comparator.comparing((TextHit h) -> !h.whole));
                found.put(name, hits);
            }
        }
        return found;
    }

    /**
     * One step along a link the caller chose: the rows of {@link #table} whose {@link #match} column holds a
     * value of the set held so far, and from those rows the values of the {@link #out} column. With
     * {@link #repeat} the step is taken again from what it found until nothing new turns up, and what was held
     * before stays in the set (an alias of an alias, a column calculated from a calculated column). With
     * {@link #keep} what was held before stays in the set after one step.
     */
    public static final class Hop {
        public final String table;
        public final String match;
        public final String out;
        public final boolean repeat;
        public final boolean keep;

        public Hop(String table, String match, String out, boolean repeat, boolean keep) {
            this.table = table;
            this.match = match;
            this.out = out;
            this.repeat = repeat;
            this.keep = keep;
        }
    }

    /** What one step found. */
    public static final class HopResult {
        public final Hop hop;
        /** The size of the set the step started from. */
        public final int valuesIn;
        /** The rows whose match column held one of them. */
        public final int rowsMatched;
        /** Of those rows, the ones whose out column is empty: a link that leads nowhere. */
        public final int rowsWithEmptyOut;
        /** The values of the set that no row's match column held: for them the step found nothing. */
        public final int valuesWithoutARow;
        public final Set<String> values;

        HopResult(Hop hop, int valuesIn, int rowsMatched, int rowsWithEmptyOut, int valuesWithoutARow, Set<String> values) {
            this.hop = hop;
            this.valuesIn = valuesIn;
            this.rowsMatched = rowsMatched;
            this.rowsWithEmptyOut = rowsWithEmptyOut;
            this.valuesWithoutARow = valuesWithoutARow;
            this.values = values;
        }
    }

    /**
     * Takes the steps one after the other, each from the set the one before it found. A cell that lists
     * several values, one to a line, counts for each of them, on the way in and on the way out. The steps are
     * the caller's choice: this method knows no table and no column by name.
     */
    public List<HopResult> follow(Set<String> start, List<Hop> hops) {
        List<HopResult> results = new ArrayList<>();
        Set<String> held = new LinkedHashSet<>(start);
        for (Hop hop : hops) {
            KbRows table = kb.table(hop.table);
            int valuesIn = held.size();
            int rowsMatched = 0;
            int emptyOut = 0;
            Set<String> seenIn = new LinkedHashSet<>();
            Set<String> found = new LinkedHashSet<>();
            Set<String> frontier = held;
            Set<Integer> counted = new java.util.HashSet<>();
            while (true) {
                Set<String> fresh = new LinkedHashSet<>();
                for (int r = 0; r < table.rows.size(); r++) {
                    String[] row = table.rows.get(r);
                    String cell = table.get(row, hop.match);
                    boolean matches = false;
                    for (String line : lines(cell)) {
                        if (frontier.contains(line)) {
                            matches = true;
                            seenIn.add(line);
                        }
                    }
                    if (!matches) {
                        continue;
                    }
                    if (counted.add(r)) {
                        rowsMatched++;
                        if (table.get(row, hop.out).isEmpty()) {
                            emptyOut++;
                        }
                    }
                    for (String line : lines(table.get(row, hop.out))) {
                        if (!line.isEmpty() && found.add(line) && !held.contains(line)) {
                            fresh.add(line);
                        }
                    }
                }
                if (!hop.repeat || fresh.isEmpty()) {
                    break;
                }
                frontier = fresh;
            }
            int without = 0;
            for (String value : held) {
                if (!seenIn.contains(value)) {
                    without++;
                }
            }
            Set<String> next = new LinkedHashSet<>();
            if (hop.repeat || hop.keep) {
                next.addAll(held);
            }
            next.addAll(found);
            results.add(new HopResult(hop, valuesIn, rowsMatched, emptyOut, without, next));
            held = next;
        }
        return results;
    }

    private static String[] lines(String cell) {
        return cell.indexOf('\n') < 0 ? new String[] {cell} : cell.split("\n", -1);
    }

    /** For every Row identifier, the table that holds it. */
    public Map<String, String> rowTables() {
        Map<String, String> tables = new java.util.HashMap<>();
        for (String name : kb.tableNames()) {
            KbRows table = kb.table(name);
            int at = table.column(ROW_ID);
            if (at < 0 || ABOUT_THE_KB.contains(name)) {
                continue;
            }
            for (String[] row : table.rows) {
                tables.putIfAbsent(row[at], name);
            }
        }
        return tables;
    }

    /** The tables the two walks read that this Knowledge Base does not have, so that an empty stage can be explained. */
    public List<String> walkTablesMissing() {
        List<String> missing = new ArrayList<>();
        for (String name : new String[] {"physical_tables", "physical_columns", "physical_table_definitions", "lts_tables",
                "lts_column_map", "lineage", "logical_columns", "presentation_tables", "presentation_columns", "report_lineage",
                "analyses", "dashboard_pages", "dashboard_contents", "dashboards"}) {
            if (!kb.has(name)) {
                missing.add(name);
            }
        }
        return missing;
    }

    /** Every Row identifier of the Knowledge Base: what a citation may name. */
    public Set<String> rowIds() {
        Set<String> ids = new java.util.HashSet<>();
        for (String name : kb.tableNames()) {
            KbRows table = kb.table(name);
            int at = table.column(ROW_ID);
            if (at < 0 || ABOUT_THE_KB.contains(name)) {
                continue;
            }
            for (String[] row : table.rows) {
                ids.add(row[at]);
            }
        }
        return ids;
    }

    /** The rows with this Row identifier: one, unless two tables use the same identifier. */
    public List<Hit> row(String rowId) {
        List<Hit> found = new ArrayList<>();
        for (String name : kb.tableNames()) {
            KbRows table = kb.table(name);
            int at = table.column(ROW_ID);
            if (at < 0 || ABOUT_THE_KB.contains(name)) {
                continue;
            }
            int number = 0;
            for (String[] row : table.rows) {
                number++;
                if (row[at].equals(rowId)) {
                    found.add(new Hit(table, number, row));
                }
            }
        }
        return found;
    }

    /**
     * The rows that point at this Row identifier, grouped by the table and column that holds it. Every cell
     * of every table is compared, so a column the schema does not declare as a reference is found too. A cell
     * that lists several identifiers, one to a line, counts when one of its lines is the identifier.
     */
    public List<Referrers> referrers(String rowId) {
        List<Referrers> found = new ArrayList<>();
        for (String name : kb.tableNames()) {
            if (ABOUT_THE_KB.contains(name)) {
                continue;
            }
            KbRows table = kb.table(name);
            for (int c = 0; c < table.header.size(); c++) {
                if (table.header.get(c).equals(ROW_ID)) {
                    continue;
                }
                List<Hit> hits = new ArrayList<>();
                int number = 0;
                for (String[] row : table.rows) {
                    number++;
                    if (holdsIdentifier(row[c], rowId)) {
                        hits.add(new Hit(table, number, row));
                    }
                }
                if (!hits.isEmpty()) {
                    found.add(new Referrers(name, table.header.get(c), hits));
                }
            }
        }
        return found;
    }

    /** The rows of one table that pass every condition, in file order. */
    public List<Hit> select(String tableName, List<Condition> conditions) {
        KbRows table = kb.table(tableName);
        List<Hit> found = new ArrayList<>();
        int number = 0;
        for (String[] row : table.rows) {
            number++;
            boolean passes = true;
            for (Condition condition : conditions) {
                if (!condition.holds(table.get(row, condition.column))) {
                    passes = false;
                    break;
                }
            }
            if (passes) {
                found.add(new Hit(table, number, row));
            }
        }
        return found;
    }

    /**
     * Follows one row downwards to everything that depends on it. Starts from a row of the physical, logical
     * or presentation layer, or from a report; for a row of any other table {@link Impact#supported} is false.
     *
     * <p>The steps, each a comparison of identifiers and nothing else: a database table brings its aliases
     * (any depth) and its columns; a database column brings the logical columns whose mapping reads it, first
     * or not; a logical column brings the logical columns whose formula refers to it, to any depth, and the
     * presentation columns that show it; a presentation column brings the report columns linked to it; a
     * report brings the dashboard pages that place it, and a page its dashboard.
     */
    public Impact impact(Hit start) {
        Impact impact = new Impact();
        impact.startTable = start.table.name;
        String id = start.rowId();
        switch (start.table.name) {
            case "physical_tables":
                impact.physicalTables.add(id);
                boolean grown = true;
                while (grown) {
                    grown = false;
                    for (String alias : idsWhere("physical_tables", "source_table_id", impact.physicalTables)) {
                        if (impact.physicalTables.add(alias)) {
                            impact.aliases.add(alias);
                            grown = true;
                        }
                    }
                }
                impact.physicalColumns.addAll(idsWhere("physical_columns", "table_id", impact.physicalTables));
                viewsNaming(impact);
                break;
            case "physical_columns":
                impact.physicalColumns.add(id);
                break;
            case "logical_tables":
                impact.logicalColumns.addAll(idsWhere("logical_columns", "table_id", Set.of(id)));
                break;
            case "logical_table_sources":
                impact.tableSources.add(id);
                impact.logicalColumns.addAll(valuesWhere("lts_column_map", "source_id", Set.of(id), "logical_column_id"));
                break;
            case "logical_columns":
                impact.logicalColumns.add(id);
                break;
            case "presentation_subject_areas":
                impact.presentationColumns.addAll(idsWhere("presentation_columns", "table_id",
                        new LinkedHashSet<>(idsWhere("presentation_tables", "subject_area_id", Set.of(id)))));
                break;
            case "presentation_tables":
                impact.presentationColumns.addAll(idsWhere("presentation_columns", "table_id", Set.of(id)));
                break;
            case "presentation_columns":
                impact.presentationColumns.add(id);
                break;
            case "analyses":
                impact.reports.add(id);
                break;
            default:
                impact.supported = false;
                return impact;
        }

        // Database to business model: every mapping that reads one of the columns, and every source that uses a table.
        impact.tableSources.addAll(valuesWhere("lts_tables", "physical_table_id", impact.physicalTables, "source_id"));
        KbRows map = kb.table("lts_column_map");
        for (String[] row : map.rows) {
            if (impact.physicalColumns.contains(map.get(row, "physical_column_id"))
                    || anyLineIn(map.get(row, "physical_expr_refs"), impact.physicalColumns)) {
                add(impact.logicalColumns, map.get(row, "logical_column_id"));
                add(impact.tableSources, map.get(row, "source_id"));
            }
        }
        KbRows lineage = kb.table("lineage");
        for (String[] row : lineage.rows) {
            if (impact.physicalColumns.contains(lineage.get(row, "physical_column_id"))
                    || impact.physicalTables.contains(lineage.get(row, "physical_table_id"))) {
                add(impact.logicalColumns, lineage.get(row, "logical_column_id"));
                add(impact.presentationColumns, lineage.get(row, "presentation_column_id"));
            }
        }
        // Inside the business model: columns calculated from the ones found, to any depth.
        KbRows logical = kb.table("logical_columns");
        boolean more = !impact.logicalColumns.isEmpty();
        while (more) {
            more = false;
            for (String[] row : logical.rows) {
                String column = logical.get(row, ROW_ID);
                if (!impact.logicalColumns.contains(column)
                        && anyLineIn(logical.get(row, "derived_expr_refs"), impact.logicalColumns)) {
                    impact.logicalColumns.add(column);
                    impact.derivedLogicalColumns.add(column);
                    more = true;
                }
            }
        }
        // Business model to presentation layer.
        impact.presentationColumns.addAll(idsWhere("presentation_columns", "logical_column_id", impact.logicalColumns));
        Set<String> shown = new LinkedHashSet<>(valuesWhere("presentation_columns", ROW_ID, impact.presentationColumns,
                "logical_column_id"));
        for (String column : impact.logicalColumns) {
            if (!shown.contains(column)) {
                impact.logicalColumnsNotShown.add(column);
            }
        }
        impact.subjectAreas.addAll(valuesWhere("presentation_tables", ROW_ID,
                new LinkedHashSet<>(valuesWhere("presentation_columns", ROW_ID, impact.presentationColumns, "table_id")),
                "subject_area_id"));
        // Presentation layer to reports.
        KbRows reports = kb.table("report_lineage");
        for (String[] row : reports.rows) {
            impact.reportColumnsInKb++;
            String resolution = reports.get(row, "resolution");
            if (!reports.get(row, "presentation_column_id").isEmpty()) {
                impact.reportColumnsLinked++;
            } else if (resolution.equals("unresolved")) {
                impact.reportColumnsUnresolved++;
            } else if (resolution.equals("not_a_column_reference")) {
                impact.reportColumnsCalculated++;
            }
            if (impact.presentationColumns.contains(reports.get(row, "presentation_column_id"))
                    || impact.logicalColumns.contains(reports.get(row, "logical_column_id"))) {
                add(impact.reportColumns, reports.get(row, "analysis_column_id"));
                add(impact.reports, reports.get(row, "analysis_id"));
            }
        }
        // Reports to dashboard pages and dashboards.
        Set<String> allReports = new LinkedHashSet<>(idsWhere("analyses", null, null));
        Set<String> allPages = new LinkedHashSet<>(idsWhere("dashboard_pages", null, null));
        KbRows contents = kb.table("dashboard_contents");
        for (String[] row : contents.rows) {
            if (!allPages.contains(contents.get(row, "container_id")) || !contents.get(row, "element").endsWith("reportRef")) {
                continue;
            }
            impact.reportReferencesOnPages++;
            String target = contents.get(row, "target_id");
            if (target.isEmpty() || !allReports.contains(target)) {
                impact.reportReferencesUnresolved++;
            } else if (impact.reports.contains(target)) {
                impact.pages.add(contents.get(row, "container_id"));
            }
        }
        impact.dashboards.addAll(valuesWhere("dashboard_pages", ROW_ID, impact.pages, "dashboard_id"));
        return impact;
    }

    /**
     * Follows one row upwards to everything it is built from. Starts from a dashboard, a dashboard page, a
     * report, or a row of the presentation or logical layer; for a row of any other table
     * {@link Sources#supported} is false.
     *
     * <p>Identifiers only: a dashboard brings its pages; a page the reports placed on it; a report the
     * presentation columns its columns are linked to; a presentation column its logical column; a logical
     * column the logical columns its formula refers to, to any depth, its logical table, and the database
     * columns its mappings read; a database column its table, and an alias the table it stands for.
     */
    public Sources sources(Hit start) {
        Sources found = new Sources();
        found.startTable = start.table.name;
        String id = start.rowId();
        switch (start.table.name) {
            case "dashboards":
                found.pages.addAll(idsWhere("dashboard_pages", "dashboard_id", Set.of(id)));
                break;
            case "dashboard_pages":
                found.pages.add(id);
                break;
            case "analyses":
                found.reports.add(id);
                break;
            case "presentation_subject_areas":
                found.presentationColumns.addAll(idsWhere("presentation_columns", "table_id",
                        new LinkedHashSet<>(idsWhere("presentation_tables", "subject_area_id", Set.of(id)))));
                break;
            case "presentation_tables":
                found.presentationColumns.addAll(idsWhere("presentation_columns", "table_id", Set.of(id)));
                break;
            case "presentation_columns":
                found.presentationColumns.add(id);
                break;
            case "logical_tables":
                found.logicalColumns.addAll(idsWhere("logical_columns", "table_id", Set.of(id)));
                break;
            case "logical_columns":
                found.logicalColumns.add(id);
                break;
            default:
                found.supported = false;
                return found;
        }
        // Pages to reports.
        Set<String> allReports = new LinkedHashSet<>(idsWhere("analyses", null, null));
        KbRows contents = kb.table("dashboard_contents");
        for (String[] row : contents.rows) {
            if (!found.pages.contains(contents.get(row, "container_id")) || !contents.get(row, "element").endsWith("reportRef")) {
                continue;
            }
            found.reportReferences++;
            String target = contents.get(row, "target_id");
            if (target.isEmpty() || !allReports.contains(target)) {
                found.reportReferencesUnresolved++;
            } else {
                found.reports.add(target);
            }
        }
        // Reports to the presentation layer.
        KbRows reports = kb.table("report_lineage");
        for (String[] row : reports.rows) {
            String report = reports.get(row, "analysis_id");
            if (!found.reports.contains(report)) {
                continue;
            }
            found.reportColumns++;
            String column = reports.get(row, "presentation_column_id");
            String resolution = reports.get(row, "resolution");
            if (!column.isEmpty()) {
                found.reportColumnsLinked++;
                found.presentationColumns.add(column);
                add(found.subjectAreas, reports.get(row, "subject_area_id"));
                continue;
            }
            found.reportsNotFullyLinked.add(report);
            add(found.subjectAreasNamedOnly, reports.get(row, "subject_area"));
            if (resolution.equals("unresolved")) {
                found.reportColumnsUnresolved++;
            } else if (resolution.equals("not_a_column_reference")) {
                found.reportColumnsCalculated++;
            } else if (resolution.equals("outside_semantic_model")) {
                found.reportColumnsOutsideModel++;
            }
        }
        // Presentation layer to the business model.
        found.logicalColumns.addAll(valuesWhere("presentation_columns", ROW_ID, found.presentationColumns, "logical_column_id"));
        found.subjectAreas.addAll(valuesWhere("presentation_tables", ROW_ID,
                new LinkedHashSet<>(valuesWhere("presentation_columns", ROW_ID, found.presentationColumns, "table_id")),
                "subject_area_id"));
        KbRows logical = kb.table("logical_columns");
        Set<String> allLogical = new LinkedHashSet<>(idsWhere("logical_columns", null, null));
        boolean more = !found.logicalColumns.isEmpty();
        while (more) {
            more = false;
            for (String[] row : logical.rows) {
                if (!found.logicalColumns.contains(logical.get(row, ROW_ID)) || logical.get(row, "derived_expr_refs").isEmpty()) {
                    continue;
                }
                for (String referred : logical.get(row, "derived_expr_refs").split("\n", -1)) {
                    if (allLogical.contains(referred) && found.logicalColumns.add(referred)) {
                        found.logicalColumnsBehindFormulas.add(referred);
                        more = true;
                    }
                }
            }
        }
        found.logicalTables.addAll(valuesWhere("logical_columns", ROW_ID, found.logicalColumns, "table_id"));
        // Business model to the database.
        Set<String> allPhysicalColumns = new LinkedHashSet<>(idsWhere("physical_columns", null, null));
        KbRows map = kb.table("lts_column_map");
        for (String[] row : map.rows) {
            if (!found.logicalColumns.contains(map.get(row, "logical_column_id"))) {
                continue;
            }
            add(found.tableSources, map.get(row, "source_id"));
            add(found.physicalColumns, map.get(row, "physical_column_id"));
            for (String referred : map.get(row, "physical_expr_refs").split("\n", -1)) {
                if (allPhysicalColumns.contains(referred)) {
                    found.physicalColumns.add(referred);
                }
            }
        }
        found.physicalTables.addAll(valuesWhere("physical_columns", ROW_ID, found.physicalColumns, "table_id"));
        found.aliasedTables.addAll(valuesWhere("physical_tables", ROW_ID, found.physicalTables, "source_table_id"));
        return found;
    }

    /** Repository views whose SQL contains the name of a starting table as a word of its own. */
    private void viewsNaming(Impact impact) {
        KbRows tables = kb.table("physical_tables");
        List<String> names = new ArrayList<>();
        for (String[] row : tables.rows) {
            if (impact.physicalTables.contains(tables.get(row, ROW_ID)) && !impact.aliases.contains(tables.get(row, ROW_ID))
                    && !tables.get(row, "name").isEmpty()) {
                names.add(lower(tables.get(row, "name")));
            }
        }
        Set<String> views = new LinkedHashSet<>();
        for (String[] row : tables.rows) {
            if (tables.get(row, "table_type").equals("select")) {
                views.add(tables.get(row, ROW_ID));
            }
        }
        KbRows definitions = kb.table("physical_table_definitions");
        for (String[] row : definitions.rows) {
            String owner = definitions.get(row, "table_id");
            if (!views.contains(owner) || impact.physicalTables.contains(owner)) {
                continue;
            }
            String sql = lower(definitions.get(row, "text"));
            for (String name : names) {
                if (containsWord(sql, name)) {
                    impact.viewsNamingIt.add(owner);
                }
            }
        }
    }

    /** True when the text holds the word with no letter, digit, underscore, dollar or hash sign on either side of it. */
    static boolean containsWord(String text, String word) {
        int at = text.indexOf(word);
        while (at >= 0) {
            boolean before = at == 0 || !isNameCharacter(text.charAt(at - 1));
            int end = at + word.length();
            boolean after = end == text.length() || !isNameCharacter(text.charAt(end));
            if (before && after) {
                return true;
            }
            at = text.indexOf(word, at + 1);
        }
        return false;
    }

    private static boolean isNameCharacter(char c) {
        return Character.isLetterOrDigit(c) || c == '_' || c == '$' || c == '#';
    }

    /** The Row identifiers of the rows whose column holds one of the values; of every row when the column is null. */
    private List<String> idsWhere(String tableName, String column, Set<String> values) {
        return valuesWhere(tableName, column, values, ROW_ID);
    }

    /** The non-empty values of one column over the rows whose other column holds one of the values. */
    private List<String> valuesWhere(String tableName, String column, Set<String> values, String wanted) {
        KbRows table = kb.table(tableName);
        List<String> found = new ArrayList<>();
        if (column != null && values.isEmpty()) {
            return found;
        }
        for (String[] row : table.rows) {
            if (column == null || values.contains(table.get(row, column))) {
                String value = table.get(row, wanted);
                if (!value.isEmpty()) {
                    found.add(value);
                }
            }
        }
        return found;
    }

    private static boolean anyLineIn(String cell, Set<String> ids) {
        if (cell.isEmpty() || ids.isEmpty()) {
            return false;
        }
        if (cell.indexOf('\n') < 0) {
            return ids.contains(cell);
        }
        for (String line : cell.split("\n", -1)) {
            if (ids.contains(line)) {
                return true;
            }
        }
        return false;
    }

    private static void add(Set<String> set, String value) {
        if (!value.isEmpty()) {
            set.add(value);
        }
    }

    /** How often each value of a column occurs among the rows: the most frequent first, then by value. */
    public static List<Map.Entry<String, Integer>> countBy(List<Hit> hits, String column) {
        Map<String, Integer> counts = new LinkedHashMap<>();
        for (Hit hit : hits) {
            counts.merge(hit.table.get(hit.row, column), 1, Integer::sum);
        }
        List<Map.Entry<String, Integer>> sorted = new ArrayList<>(counts.entrySet());
        sorted.sort(Map.Entry.<String, Integer>comparingByValue().reversed().thenComparing(Map.Entry.comparingByKey()));
        return sorted;
    }

    /**
     * True for a column that holds an identifier and not content of its own: the Row identifier, a column the
     * schema declares as pointing at another table, and, where the schema says nothing, a column named like one.
     */
    public boolean isIdentifierColumn(String tableName, String column) {
        if (column.equals(ROW_ID)) {
            return true;
        }
        ColumnInfo info = columnInfo.getOrDefault(tableName, Map.of()).get(column);
        if (info != null) {
            return info.isReference();
        }
        return column.endsWith("_id") || column.endsWith("_ids");
    }

    private static boolean holdsIdentifier(String cell, String rowId) {
        if (cell.equals(rowId)) {
            return true;
        }
        if (cell.indexOf('\n') < 0) {
            return false;
        }
        for (String line : cell.split("\n", -1)) {
            if (line.equals(rowId)) {
                return true;
            }
        }
        return false;
    }

    private static String lower(String text) {
        return text.toLowerCase(Locale.ROOT);
    }
}
