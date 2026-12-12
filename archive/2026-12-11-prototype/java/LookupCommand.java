package obi2pbi.cli;

import java.io.IOException;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.InvalidPathException;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.Collection;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import obi2pbi.core.Citation;
import obi2pbi.core.KbData;
import obi2pbi.core.KbLookup;
import obi2pbi.core.KbRows;
import obi2pbi.in.kb.KbFolderReader;
import obi2pbi.in.kb.KbFormatException;

/**
 * {@code lookup <kb-folder> ...}: answers a question nobody planned for, one small step at a time. It lists
 * the tables, describes one table's columns, finds the rows that hold a text, shows one row with the rows it
 * points at and the rows that point at it, and lists the rows of one table that pass a filter. Plain text
 * comparison, no AI; writes nothing. Every row is printed with its Row identifier as a document cites it.
 */
public final class LookupCommand implements Command {

    private static final int SHOWN_CHARACTERS = 300;

    @Override
    public String name() {
        return "lookup";
    }

    @Override
    public String summary() {
        return "look a name, a row or a filter up in a Knowledge Base: what it is, and where it is used";
    }

    @Override
    public String usage() {
        return "usage: java -jar obi2pbi.jar lookup <kb-folder>\n"
                + "       java -jar obi2pbi.jar lookup <kb-folder> --describe <table>\n"
                + "       java -jar obi2pbi.jar lookup <kb-folder> --find \"<text>\" [--table <table>] [--limit <n>]\n"
                + "       java -jar obi2pbi.jar lookup <kb-folder> --row \"<row identifier>\" [--limit <n>] [--full]\n"
                + "       java -jar obi2pbi.jar lookup <kb-folder> --impact \"<row identifier>\" [--limit <n>]\n"
                + "       java -jar obi2pbi.jar lookup <kb-folder> --sources \"<row identifier>\" [--limit <n>]\n"
                + "       java -jar obi2pbi.jar lookup <kb-folder> --verify <report.md>\n"
                + "       java -jar obi2pbi.jar lookup <kb-folder> --table <table> [--where <column>=<value>]...\n"
                + "                                [--contains <column>=<text>]... [--columns <a,b,...>]\n"
                + "                                [--count-by <column>] [--limit <n>] [--full]\n"
                + "\n"
                + "  <kb-folder>                a Knowledge Base written by extract, or a Slice folder\n"
                + "  (nothing more)             list the tables: what each holds and how many rows it has\n"
                + "  --describe <table>         the table's columns: what each means and which table it points at\n"
                + "  --find \"<text>\"            the rows that hold the text in a name, a description, a formula or\n"
                + "                             any other cell of their own; letter case is ignored. Row\n"
                + "                             identifiers and columns that point at another table are not\n"
                + "                             searched. With --table, that table only\n"
                + "  --row \"<row identifier>\"   one row in full, the rows it points at, and the rows that point at\n"
                + "                             it, grouped by the table and column that holds its identifier.\n"
                + "                             The identifier may be given bare, with kb: before it, or as it\n"
                + "                             is cited, in brackets\n"
                + "  --impact \"<row identifier>\" everything that depends on the row, followed through the links\n"
                + "                             of the Knowledge Base: a database table or column to the logical\n"
                + "                             columns that read it and those calculated from them, the\n"
                + "                             presentation columns, the reports linked to those, and the\n"
                + "                             dashboard pages and dashboards that show the reports. It also says\n"
                + "                             how much of the catalog could be linked at all\n"
                + "  --sources \"<row identifier>\" everything the row is built from, the other way round: a dashboard\n"
                + "                             to its pages and reports, the presentation columns they use, the\n"
                + "                             logical columns behind those and the ones they are calculated\n"
                + "                             from, their logical tables, and the database tables and columns\n"
                + "                             read. It also says how many of those reports' columns linked\n"
                + "  --verify <report.md>       check a written answer: every citation in the file must name a row\n"
                + "                             of this Knowledge Base. Lists each one that does not, with its\n"
                + "                             line. Fenced blocks are not read. Exit code 3 when one is wrong\n"
                + "                             or the file cites nothing\n"
                + "  --table <table>            the rows of one table; with --where and --contains, those that pass\n"
                + "  --where <column>=<value>   only rows whose cell is exactly the value; <column>= means empty\n"
                + "  --contains <column>=<text> only rows whose cell contains the text; letter case is ignored\n"
                + "  --columns <a,b,...>        print these columns only (the Row identifier is always printed)\n"
                + "  --count-by <column>        instead of the rows, each value of the column and how many of the\n"
                + "                             rows have it\n"
                + "  --limit <n>                show at most n rows, values, or rows per group (default "
                + FindColumnsCommand.DEFAULT_LIMIT + ")\n"
                + "  --full                     print long values whole; otherwise the first " + SHOWN_CHARACTERS
                + " characters\n"
                + "\n"
                + "Several --where and --contains must all hold. The counts printed are always of everything that\n"
                + "matched, also when --limit shows fewer. A line break inside a value is printed as \\n.\n"
                + "\n"
                + "Exit codes: 0 looked up (also when nothing was found); 2 wrong usage, or no such Knowledge Base,\n"
                + "table, column or file; 3 --verify found a citation that names no row.\n";
    }

    @Override
    public int run(List<String> arguments, PrintStream out, PrintStream err) throws UsageException {
        String kbArgument = null;
        String describe = null;
        String find = null;
        String rowId = null;
        String impactOf = null;
        String verify = null;
        String sourcesOf = null;
        String table = null;
        String countBy = null;
        List<String> columns = null;
        List<KbLookup.Condition> conditions = new ArrayList<>();
        int limit = FindColumnsCommand.DEFAULT_LIMIT;
        boolean full = false;
        for (int i = 0; i < arguments.size(); i++) {
            String argument = arguments.get(i);
            if (argument.equals("--full")) {
                full = true;
            } else if (argument.startsWith("--")) {
                if (i + 1 >= arguments.size()) {
                    throw new UsageException(argument + " needs a value", true);
                }
                String value = arguments.get(++i);
                switch (argument) {
                    case "--describe":
                        describe = value;
                        break;
                    case "--find":
                        find = value;
                        break;
                    case "--row":
                        rowId = value;
                        break;
                    case "--impact":
                        impactOf = value;
                        break;
                    case "--verify":
                        verify = value;
                        break;
                    case "--sources":
                        sourcesOf = value;
                        break;
                    case "--table":
                        table = value;
                        break;
                    case "--count-by":
                        countBy = value;
                        break;
                    case "--columns":
                        columns = new ArrayList<>();
                        for (String column : value.split(",")) {
                            if (!column.trim().isEmpty()) {
                                columns.add(column.trim());
                            }
                        }
                        break;
                    case "--where":
                    case "--contains":
                        int equals = value.indexOf('=');
                        if (equals < 1) {
                            throw new UsageException(argument + " needs <column>=<value>, not '" + value + "'", true);
                        }
                        conditions.add(new KbLookup.Condition(value.substring(0, equals).trim(), value.substring(equals + 1),
                                argument.equals("--contains")));
                        break;
                    case "--limit":
                        try {
                            limit = Integer.parseInt(value);
                        } catch (NumberFormatException e) {
                            limit = 0;
                        }
                        if (limit < 1) {
                            throw new UsageException("--limit needs a whole number of at least 1, not '" + value + "'", true);
                        }
                        break;
                    default:
                        throw new UsageException("unknown option '" + argument + "'", true);
                }
            } else if (kbArgument == null) {
                kbArgument = argument;
            } else {
                throw new UsageException("unexpected argument '" + argument + "'. Put a value of several words in quotes.",
                        true);
            }
        }
        if (kbArgument == null) {
            throw new UsageException("no Knowledge Base folder given", true);
        }
        int modes = (describe != null ? 1 : 0) + (find != null ? 1 : 0) + (rowId != null ? 1 : 0) + (impactOf != null ? 1 : 0)
                + (verify != null ? 1 : 0) + (sourcesOf != null ? 1 : 0);
        if (modes > 1) {
            throw new UsageException("give one of --describe, --find, --row, --impact, --sources and --verify, not several",
                    true);
        }
        boolean filtering = !conditions.isEmpty() || columns != null || countBy != null;
        if (filtering && (modes > 0 || table == null)) {
            throw new UsageException("--where, --contains, --columns and --count-by go with --table <table> alone", true);
        }
        if (table != null && (describe != null || rowId != null || impactOf != null || verify != null || sourcesOf != null)) {
            throw new UsageException("--table goes with --find or stands alone; --describe names its table itself", true);
        }
        if (find != null && find.trim().isEmpty()) {
            throw new UsageException("--find needs some text", true);
        }

        List<String> report = null;
        if (verify != null) {
            try {
                Path file = Paths.get(verify);
                if (!Files.isRegularFile(file)) {
                    throw new UsageException("the file " + verify + " was not found.", false);
                }
                report = Files.readAllLines(file, StandardCharsets.UTF_8);
            } catch (InvalidPathException e) {
                throw new UsageException("not a usable path: " + e.getMessage(), true);
            } catch (IOException e) {
                throw new UsageException("cannot read " + verify + " as UTF-8 text: " + e, false);
            }
        }
        KbData kb;
        try {
            Path folder = Paths.get(kbArgument);
            if (!Files.isDirectory(folder)) {
                throw new UsageException("the Knowledge Base folder " + kbArgument + " was not found.", false);
            }
            kb = KbFolderReader.read(folder);
        } catch (InvalidPathException e) {
            throw new UsageException("not a usable path: " + e.getMessage(), true);
        } catch (KbFormatException e) {
            throw new UsageException(e.getMessage(), false);
        } catch (IOException e) {
            throw new UsageException("cannot read " + kbArgument + ": " + e, false);
        }
        KbLookup lookup = new KbLookup(kb);
        for (String named : new String[] {describe, table}) {
            if (named != null && !kb.has(named)) {
                throw new UsageException("no table '" + named + "' in " + kbArgument + ". Its tables: "
                        + String.join(", ", kb.tableNames()), false);
            }
        }

        if (report != null) {
            return verify(lookup, report, verify, kbArgument, out);
        }
        if (describe != null) {
            describe(lookup, kb, describe, kbArgument, out);
        } else if (find != null) {
            find(lookup, find, table, limit, full, kbArgument, out);
        } else if (rowId != null) {
            row(lookup, bare(rowId), limit, full, kbArgument, out);
        } else if (impactOf != null) {
            impact(lookup, bare(impactOf), limit, kbArgument, out);
        } else if (sourcesOf != null) {
            sources(lookup, bare(sourcesOf), limit, kbArgument, out);
        } else if (table != null) {
            select(lookup, kb.table(table), conditions, columns, countBy, limit, full, kbArgument, out);
        } else {
            tables(lookup, kb, kbArgument, out);
        }
        return OK;
    }

    private static void tables(KbLookup lookup, KbData kb, String kbArgument, PrintStream out) {
        List<KbLookup.TableInfo> tables = lookup.tables();
        out.println("lookup in " + kbArgument + " (estate " + (kb.estate().isEmpty() ? "not stated" : kb.estate()) + ")");
        out.println("tables: " + tables.size() + ", rows: " + kb.rowCount());
        if (!lookup.hasSchema()) {
            out.println("This folder does not say what its tables hold (it has no schema table).");
        }
        out.println();
        for (KbLookup.TableInfo table : tables) {
            out.println(table.name + ": " + table.rows + (table.rows == 1 ? " row" : " rows")
                    + (table.hasRowId ? "" : ", no Row identifier"));
            if (!table.description.isEmpty()) {
                out.println("   " + table.description + (table.rowMeaning.isEmpty() ? "" : " One row: " + table.rowMeaning));
            }
        }
        out.println();
        out.println("Next: --describe <table> for a table's columns, --find \"<text>\" to search by name.");
    }

    private static void describe(KbLookup lookup, KbData kb, String name, String kbArgument, PrintStream out) {
        KbRows table = kb.table(name);
        out.println("lookup --describe " + name + " in " + kbArgument);
        for (KbLookup.TableInfo info : lookup.tables()) {
            if (info.name.equals(name)) {
                out.println("rows: " + info.rows + (info.hasRowId ? "" : " (no Row identifier: state its rows without a citation)"));
                if (!info.description.isEmpty()) {
                    out.println(info.description + (info.rowMeaning.isEmpty() ? "" : " One row: " + info.rowMeaning));
                }
            }
        }
        out.println();
        out.println("columns: " + table.header.size());
        for (KbLookup.ColumnInfo column : lookup.columns(name)) {
            out.println("  " + column.name + (column.isReference() ? "  -> " + column.referencesTable + "."
                    + column.referencesColumn : ""));
            if (!column.meaning.isEmpty()) {
                out.println("     " + column.meaning);
            }
            if (!column.note.isEmpty()) {
                out.println("     note: " + column.note);
            }
        }
    }

    private static void find(KbLookup lookup, String text, String onlyTable, int limit, boolean full, String kbArgument,
            PrintStream out) {
        Map<String, List<KbLookup.TextHit>> found = lookup.find(text, onlyTable);
        int rows = 0;
        for (List<KbLookup.TextHit> hits : found.values()) {
            rows += hits.size();
        }
        out.println("lookup --find \"" + text + "\"" + (onlyTable == null ? "" : " --table " + onlyTable) + " in " + kbArgument);
        out.println("found: " + rows + (rows == 1 ? " row" : " rows") + " in " + found.size()
                + (found.size() == 1 ? " table" : " tables"));
        if (found.isEmpty()) {
            out.println();
            out.println("No row holds this text in a cell of its own. Try fewer characters or another spelling. "
                    + "Nothing found here is not proof that it does not exist: say what was searched.");
            return;
        }
        for (Map.Entry<String, List<KbLookup.TextHit>> entry : found.entrySet()) {
            List<KbLookup.TextHit> hits = entry.getValue();
            long whole = hits.stream().filter(h -> h.whole).count();
            out.println();
            out.println(entry.getKey() + ": " + hits.size() + (hits.size() == 1 ? " row" : " rows")
                    + (whole > 0 ? ", " + whole + " where the whole value is the text" : ""));
            for (KbLookup.TextHit hit : hits.subList(0, Math.min(limit, hits.size()))) {
                out.println("  " + label(hit.hit) + "  " + hit.column + ": "
                        + shown(hit.hit.table.get(hit.hit.row, hit.column), full));
            }
            if (hits.size() > limit) {
                out.println("  ... and " + (hits.size() - limit) + " more (--find \"" + text + "\" --table " + entry.getKey()
                        + " --limit " + hits.size() + ")");
            }
        }
        out.println();
        out.println("Next: --row \"<row identifier>\" shows a row in full and what points at it.");
    }

    private static void row(KbLookup lookup, String rowId, int limit, boolean full, String kbArgument, PrintStream out) {
        List<KbLookup.Hit> hits = lookup.row(rowId);
        out.println("lookup --row " + rowId + " in " + kbArgument);
        if (hits.isEmpty()) {
            out.println("found: 0 rows");
            out.println();
            out.println("No row has this Row identifier. Copy it character for character from an earlier lookup, "
                    + "or search by name with --find.");
            return;
        }
        for (KbLookup.Hit hit : hits) {
            out.println();
            out.println("row " + label(hit) + " of table " + hit.table.name);
            printCells(lookup, hit, null, full, out);
            List<String> points = new ArrayList<>();
            for (KbLookup.ColumnInfo column : lookup.columns(hit.table.name)) {
                String value = hit.table.get(hit.row, column.name);
                if (column.isReference() && !value.isEmpty()) {
                    points.add("   " + column.name + " -> " + column.referencesTable + " " + cited(value));
                }
            }
            out.println();
            if (points.isEmpty()) {
                out.println("it points at: no other row");
            } else {
                out.println("it points at:");
                points.forEach(out::println);
            }
        }
        List<KbLookup.Referrers> referrers = lookup.referrers(rowId);
        int total = 0;
        for (KbLookup.Referrers group : referrers) {
            total += group.hits.size();
        }
        out.println();
        if (referrers.isEmpty()) {
            out.println("rows that point at it: none");
            return;
        }
        out.println("rows that point at it: " + total + ", in " + referrers.size()
                + (referrers.size() == 1 ? " table column" : " table columns"));
        for (KbLookup.Referrers group : referrers) {
            String meaning = lookup.column(group.table, group.column).meaning;
            out.println("  " + group.table + "." + group.column + ": " + group.hits.size()
                    + (group.hits.size() == 1 ? " row" : " rows") + (meaning.isEmpty() ? "" : "  (" + meaning + ")"));
            for (KbLookup.Hit hit : group.hits.subList(0, Math.min(limit, group.hits.size()))) {
                out.println("     " + label(hit));
            }
            if (group.hits.size() > limit) {
                out.println("     ... and " + (group.hits.size() - limit) + " more (--table " + group.table + " --where \""
                        + group.column + "=" + rowId + "\")");
            }
        }
    }

    private static int verify(KbLookup lookup, List<String> report, String file, String kbArgument, PrintStream out) {
        Set<String> known = lookup.rowIds();
        Set<String> cited = new LinkedHashSet<>();
        List<String> wrong = new ArrayList<>();
        int citations = 0;
        boolean fenced = false;
        for (int i = 0; i < report.size(); i++) {
            // A fenced block holds copied text or commands, never a statement with its citation.
            if (report.get(i).trim().startsWith("```")) {
                fenced = !fenced;
                continue;
            }
            if (fenced) {
                continue;
            }
            for (Citation citation : Citation.find(report.get(i), i + 1)) {
                citations++;
                if (citation.rowId == null) {
                    wrong.add("  line " + citation.line + ", column " + citation.column + ": a citation that is not closed on its line");
                } else if (!known.contains(citation.rowId)) {
                    wrong.add("  line " + citation.line + ": " + Citation.of(citation.rowId));
                } else {
                    cited.add(citation.rowId);
                }
            }
        }
        out.println("lookup --verify " + file + " in " + kbArgument);
        out.println("citations: " + citations + ", naming " + cited.size() + " different rows of this Knowledge Base"
                + " (fenced blocks are not read)");
        out.println("not in this Knowledge Base: " + wrong.size());
        wrong.forEach(out::println);
        if (citations == 0) {
            out.println();
            out.println("The file cites no row, so nothing in it is tied to the Knowledge Base.");
            return PROBLEMS_FOUND;
        }
        if (!wrong.isEmpty()) {
            out.println();
            out.println("Correct each one: copy the citation again from the lookup that printed it, or remove the "
                    + "statement it was meant to support.");
            return PROBLEMS_FOUND;
        }
        out.println();
        out.println("Every citation names a row that exists. This does not show that a statement says what its row "
                + "says; that is for a reader to check.");
        return OK;
    }

    private static void impact(KbLookup lookup, String rowId, int limit, String kbArgument, PrintStream out) {
        List<KbLookup.Hit> hits = lookup.row(rowId);
        out.println("lookup --impact " + rowId + " in " + kbArgument);
        if (hits.isEmpty()) {
            out.println("found: 0 rows");
            out.println();
            out.println("No row has this Row identifier. Copy it character for character from an earlier lookup, "
                    + "or search by name with --find.");
            return;
        }
        KbLookup.Hit start = hits.get(0);
        KbLookup.Impact impact = lookup.impact(start);
        out.println("starting from: " + label(start) + " of table " + start.table.name);
        if (!impact.supported) {
            out.println();
            out.println("Impact is followed from a row of physical_tables, physical_columns, logical_tables, "
                    + "logical_table_sources, logical_columns, presentation_subject_areas, presentation_tables, "
                    + "presentation_columns or analyses. For this row, use --row to see what points at it.");
            return;
        }
        out.println();
        out.println("Followed through the links of the Knowledge Base. Each line is a count of everything found.");
        out.println();
        stage(out, "database tables (the table and its aliases)", impact.physicalTables, limit,
                impact.aliases.isEmpty() ? "" : impact.aliases.size() + " of them aliases");
        stage(out, "database columns", impact.physicalColumns, limit, "");
        stage(out, "table sources of the business model that read them", impact.tableSources, limit, "");
        stage(out, "logical columns", impact.logicalColumns, limit, "");
        if (!impact.derivedLogicalColumns.isEmpty()) {
            stage(out, "   of them, calculated from another logical column found here", impact.derivedLogicalColumns, limit, "");
        }
        if (!impact.logicalColumnsNotShown.isEmpty() && !impact.logicalColumns.isEmpty()) {
            stage(out, "   of them, shown by no presentation column", impact.logicalColumnsNotShown, limit, "");
        }
        stage(out, "presentation columns", impact.presentationColumns, limit, "");
        stage(out, "subject areas", impact.subjectAreas, limit, "");
        stage(out, "report columns", impact.reportColumns, limit, "");
        stage(out, "reports", impact.reports, limit, "");
        stage(out, "dashboard pages", impact.pages, limit, "");
        stage(out, "dashboards", impact.dashboards, limit, "");
        out.println();
        out.println("How far this can be trusted:");
        if (impact.reportColumnsInKb == 0) {
            out.println("  - This Knowledge Base has no report columns: no report catalog was exported, so nothing can be "
                    + "said about reports and dashboards. Not: no report is affected.");
        } else {
            out.println("  - Report columns in this Knowledge Base: " + impact.reportColumnsInKb + ". Linked to a "
                    + "presentation column: " + impact.reportColumnsLinked + ". Not linked: " + impact.reportColumnsUnresolved
                    + " whose names matched nothing, and " + impact.reportColumnsCalculated + " that are calculations, "
                    + "inside which columns are not looked for. A report that uses the row only through those is not "
                    + "listed above.");
            if (impact.reportColumnsLinked == 0) {
                out.println("  - No report column is linked at all, so reports and repository did not link in this "
                        + "estate. Reports and dashboards: not known. Not: none.");
            }
            if (impact.reportReferencesOnPages == 0) {
                out.println("  - No dashboard page in this Knowledge Base places a report, so nothing can be said about "
                        + "dashboards. Not: no dashboard is affected.");
            } else {
                out.println("  - References to reports on dashboard pages: " + impact.reportReferencesOnPages
                        + (impact.reportReferencesUnresolved == 0 ? ", all resolved." : ", of which "
                        + impact.reportReferencesUnresolved + " did not resolve to a report in this Knowledge Base; a page "
                        + "that shows an affected report through one of those is not listed above."));
            }
        }
        if (impact.startTable.equals("physical_tables") && impact.viewsNamingIt.isEmpty()) {
            out.println("  - SQL views defined in the repository that name the table in their SQL: 0.");
        }
        if (!impact.viewsNamingIt.isEmpty()) {
            out.println("  - " + impact.viewsNamingIt.size() + " SQL view(s) defined in the repository name the table in "
                    + "their SQL (a match of text; not followed). Run --impact on each:");
            for (String view : first(impact.viewsNamingIt, limit)) {
                out.println("       " + cited(view));
            }
            more(out, "       ", impact.viewsNamingIt.size(), limit);
        }
        out.println("  - Filters of reports, prompts, and SQL written outside OBIEE are not followed.");
    }

    private static void sources(KbLookup lookup, String rowId, int limit, String kbArgument, PrintStream out) {
        List<KbLookup.Hit> hits = lookup.row(rowId);
        out.println("lookup --sources " + rowId + " in " + kbArgument);
        if (hits.isEmpty()) {
            out.println("found: 0 rows");
            out.println();
            out.println("No row has this Row identifier. Copy it character for character from an earlier lookup, "
                    + "or search by name with --find or find-pages.");
            return;
        }
        KbLookup.Hit start = hits.get(0);
        KbLookup.Sources found = lookup.sources(start);
        out.println("starting from: " + label(start) + " of table " + start.table.name);
        if (!found.supported) {
            out.println();
            out.println("Sources are followed from a row of dashboards, dashboard_pages, analyses, "
                    + "presentation_subject_areas, presentation_tables, presentation_columns, logical_tables or "
                    + "logical_columns. For this row, use --row to see what it points at.");
            return;
        }
        boolean fromCatalog = start.table.name.equals("dashboards") || start.table.name.equals("dashboard_pages")
                || start.table.name.equals("analyses");
        out.println();
        out.println("Followed through the links of the Knowledge Base. Each line is a count of everything found.");
        out.println();
        if (fromCatalog) {
            stage(out, "dashboard pages", found.pages, limit, "");
            stage(out, "reports", found.reports, limit, "");
        }
        stage(out, "presentation columns", found.presentationColumns, limit, "");
        stage(out, "subject areas", found.subjectAreas, limit, "");
        stage(out, "logical columns", found.logicalColumns, limit, "");
        if (!found.logicalColumnsBehindFormulas.isEmpty()) {
            stage(out, "   of them, reached only through the formula of another", found.logicalColumnsBehindFormulas, limit, "");
        }
        stage(out, "logical tables", found.logicalTables, limit, "");
        stage(out, "table sources that map those logical columns", found.tableSources, limit, "");
        stage(out, "database tables", found.physicalTables, limit, "");
        if (!found.aliasedTables.isEmpty()) {
            stage(out, "   the tables that the aliases among them stand for", found.aliasedTables, limit, "");
        }
        stage(out, "database columns", found.physicalColumns, limit, "");
        out.println();
        out.println("How far this can be trusted:");
        if (fromCatalog) {
            if (start.table.name.equals("analyses")) {
                out.println("  - Started from one report.");
            } else if (found.reportReferences == 0) {
                out.println("  - No report is placed on " + (found.pages.isEmpty() ? "this dashboard: it has no page in this "
                        + "Knowledge Base." : "these pages."));
            } else {
                out.println("  - References to reports on these pages: " + found.reportReferences
                        + (found.reportReferencesUnresolved == 0 ? ", all resolved." : ", of which "
                        + found.reportReferencesUnresolved + " did not resolve to a report in this Knowledge Base; what "
                        + "those reports use is not listed above."));
            }
            out.println("  - Columns of these reports: " + found.reportColumns + ". Linked to a presentation column: "
                    + found.reportColumnsLinked + ". Not linked: " + found.reportColumnsUnresolved + " whose names matched "
                    + "nothing, " + found.reportColumnsCalculated + " that are calculations, inside which columns are not "
                    + "looked for, and " + found.reportColumnsOutsideModel + " from an uploaded dataset. What the columns "
                    + "that are not linked use is not listed above.");
            if (found.reportColumns > 0 && found.reportColumnsLinked == 0) {
                out.println("  - None of these reports' columns is linked, so the lists from presentation columns down are "
                        + "empty because nothing linked. Not: the reports use nothing.");
            }
            if (!found.reportsNotFullyLinked.isEmpty()) {
                out.println("  - Reports with at least one column that is not linked: " + found.reportsNotFullyLinked.size()
                        + ". Read their formulas with --table analysis_columns --where \"analysis_id=<id>\":");
                for (String report : first(found.reportsNotFullyLinked, limit)) {
                    out.println("       " + cited(report));
                }
                more(out, "       ", found.reportsNotFullyLinked.size(), limit);
            }
            if (!found.subjectAreasNamedOnly.isEmpty()) {
                out.println("  - Subject areas those columns name, as the reports write them: "
                        + String.join("; ", found.subjectAreasNamedOnly));
            }
        }
        out.println("  - A table source joins every database table it lists, also one none of these columns reads; see "
                + "lts_tables for a source.");
        out.println("  - Filters of reports, prompts, and SQL written outside OBIEE are not followed.");
    }

    private static void stage(PrintStream out, String what, Collection<String> ids, int limit, String remark) {
        out.println(what + ": " + ids.size() + (remark.isEmpty() ? "" : " (" + remark + ")"));
        for (String id : first(ids, limit)) {
            out.println("   " + cited(id));
        }
        more(out, "   ", ids.size(), limit);
    }

    private static List<String> first(Collection<String> ids, int limit) {
        return new ArrayList<>(ids).subList(0, Math.min(limit, ids.size()));
    }

    private static void more(PrintStream out, String indent, int size, int limit) {
        if (size > limit) {
            out.println(indent + "... and " + (size - limit) + " more (--limit " + size + ")");
        }
    }

    private static void select(KbLookup lookup, KbRows table, List<KbLookup.Condition> conditions, List<String> columns,
            String countBy, int limit, boolean full, String kbArgument, PrintStream out) throws UsageException {
        List<String> named = new ArrayList<>();
        conditions.forEach(c -> named.add(c.column));
        if (columns != null) {
            named.addAll(columns);
        }
        if (countBy != null) {
            named.add(countBy);
        }
        for (String column : named) {
            if (!table.has(column)) {
                throw new UsageException("no column '" + column + "' in table " + table.name + ". Its columns: "
                        + String.join(", ", table.header), false);
            }
        }
        List<KbLookup.Hit> hits = lookup.select(table.name, conditions);
        StringBuilder asked = new StringBuilder("lookup --table " + table.name);
        for (KbLookup.Condition condition : conditions) {
            asked.append(condition.contains ? " --contains " : " --where ").append(condition.column).append('=')
                    .append(condition.value);
        }
        out.println(asked + " in " + kbArgument);
        out.println("rows: " + hits.size() + " of " + table.rows.size() + (conditions.isEmpty() ? "" : " match"));
        if (hits.isEmpty()) {
            return;
        }
        if (countBy != null) {
            List<Map.Entry<String, Integer>> counts = KbLookup.countBy(hits, countBy);
            boolean cite = lookup.isIdentifierColumn(table.name, countBy);
            out.println("values of " + countBy + ": " + counts.size() + " different"
                    + (counts.size() > limit ? ", the " + limit + " most frequent shown (--limit " + counts.size()
                    + " shows all)" : ""));
            out.println();
            for (Map.Entry<String, Integer> entry : counts.subList(0, Math.min(limit, counts.size()))) {
                String value = entry.getKey();
                out.println("  " + entry.getValue() + "  " + (value.isEmpty() ? "(empty)" : cite ? cited(value) : shown(value, full)));
            }
            return;
        }
        if (hits.size() > limit) {
            out.println("the first " + limit + " shown (--limit " + limit + ")");
        }
        int position = 0;
        for (KbLookup.Hit hit : hits.subList(0, Math.min(limit, hits.size()))) {
            out.println();
            out.println(++position + ". " + label(hit));
            printCells(lookup, hit, columns, full, out);
        }
    }

    /** The row's cells, one to a line; empty ones are named together on a last line. */
    private static void printCells(KbLookup lookup, KbLookup.Hit hit, List<String> only, boolean full, PrintStream out) {
        List<String> empty = new ArrayList<>();
        for (String column : hit.table.header) {
            if (column.equals(KbLookup.ROW_ID) || (only != null && !only.contains(column))) {
                continue;
            }
            String value = hit.table.get(hit.row, column);
            if (value.isEmpty()) {
                empty.add(column);
            } else if (lookup.isIdentifierColumn(hit.table.name, column) && value.indexOf('\n') < 0) {
                out.println("   " + column + ": " + cited(value));
            } else {
                out.println("   " + column + ": " + shown(value, full));
            }
        }
        if (!empty.isEmpty()) {
            out.println("   empty: " + String.join(", ", empty));
        }
    }

    /** How a row is named: its citation, or its position when the table has no Row identifier. */
    private static String label(KbLookup.Hit hit) {
        String id = hit.rowId();
        return id.isEmpty() ? "row " + hit.number + " of " + hit.table.name + " (no Row identifier)" : Citation.of(id);
    }

    private static String cited(String rowId) {
        return Citation.of(rowId);
    }

    private static String shown(String value, boolean full) {
        String oneLine = value.replace("\\", "\\\\").replace("\r", "\\r").replace("\n", "\\n");
        if (full || oneLine.length() <= SHOWN_CHARACTERS) {
            return oneLine;
        }
        return oneLine.substring(0, SHOWN_CHARACTERS) + " ... (" + oneLine.length() + " characters; --full prints all)";
    }

    /** The identifier as typed, or taken out of a citation when it was given in brackets. */
    private static String bare(String given) {
        String text = given.trim();
        if (text.startsWith("kb:")) {
            return text.substring(3);
        }
        if (text.startsWith(Citation.OPEN)) {
            List<Citation> found = Citation.find(text, 1);
            if (found.size() == 1 && found.get(0).rowId != null && found.get(0).column == 1 && found.get(0).rest.isEmpty()) {
                return found.get(0).rowId;
            }
        }
        return given;
    }
}
