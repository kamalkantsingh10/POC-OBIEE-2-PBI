package obi2pbi.core;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;

/**
 * The presentation columns and subject areas of an Estate by name, for linking what the catalog writes to
 * the repository. The one place that knows how a name is matched, shared by {@link ReportLineage} and
 * {@link ReportColumnUses}: within one estate (Architecture AD-7), by subject area name, presentation table
 * name and column name, exactly as written and, failing that, without regard to letter case.
 *
 * <p>Failing both, by alias (Story 10.3, deliberate difference 41): each of the three names may be the
 * object's name or one of its aliases, at least one of them an alias; exactly as written and, failing that,
 * without regard to letter case. A match by name always wins over a match by alias, and of matches by
 * alias those needing the fewest aliases win. A display name is never used.
 */
final class PresentationIndex {

    private static final char SEP = '\u0000';

    // Estate, subject area, table, column -> presentation column. Where two entries have the same key the
    // later one in reading order replaces the earlier, as in the reference.
    private final Map<String, String> columns = new HashMap<>();
    private final Map<String, String> columnsFolded = new HashMap<>();
    /** The keys of the two maps above that more than one presentation column has. */
    private final Set<String> severalColumns = new HashSet<>();
    private final Set<String> severalColumnsFolded = new HashSet<>();
    private final Map<String, String> areas = new HashMap<>();
    private final Map<String, String> areasFolded = new HashMap<>();
    /**
     * The same keys built from names and aliases, where at least one part is an alias, to every
     * presentation column they fit, in reading order, each with the fewest of the three parts that had to
     * be an alias; and the same for subject areas.
     */
    private final Map<String, Map<String, Integer>> columnsByAlias = new HashMap<>();
    private final Map<String, Map<String, Integer>> columnsByAliasFolded = new HashMap<>();
    private final Map<String, Set<String>> areasByAlias = new HashMap<>();
    private final Map<String, Set<String>> areasByAliasFolded = new HashMap<>();

    PresentationIndex(Estate estate) {
        Map<String, SubjectArea> areaOf = new HashMap<>();
        for (SubjectArea area : estate.subjectAreas) {
            areaOf.put(area.rowId, area);
        }
        Map<String, PresentationTable> tableOf = new HashMap<>();
        for (PresentationTable table : estate.presentationTables) {
            tableOf.put(table.rowId, table);
        }
        for (PresentationColumn column : estate.presentationColumns) {
            PresentationTable table = tableOf.get(column.tableId);
            SubjectArea area = table == null ? null : areaOf.get(table.subjectAreaId);
            if (table == null || area == null || area.name.isEmpty()) {
                continue;
            }
            String exact = key(column.rpdId, area.name, table.name, column.name);
            String held = columns.put(exact, column.rowId);
            if (held != null && !held.equals(column.rowId)) {
                severalColumns.add(exact);
            }
            String folded = key(column.rpdId, fold(area.name), fold(table.name), fold(column.name));
            held = columnsFolded.put(folded, column.rowId);
            if (held != null && !held.equals(column.rowId)) {
                severalColumnsFolded.add(folded);
            }
            List<String> areaNames = names(area.name, area.aliases);
            List<String> tableNames = names(table.name, table.aliases);
            List<String> columnNames = names(column.name, column.aliases);
            for (int a = 0; a < areaNames.size(); a++) {
                for (int t = 0; t < tableNames.size(); t++) {
                    for (int c = 0; c < columnNames.size(); c++) {
                        int aliasParts = (a > 0 ? 1 : 0) + (t > 0 ? 1 : 0) + (c > 0 ? 1 : 0);
                        if (aliasParts == 0) {
                            continue;
                        }
                        String an = areaNames.get(a);
                        String tn = tableNames.get(t);
                        String cn = columnNames.get(c);
                        columnsByAlias.computeIfAbsent(key(column.rpdId, an, tn, cn), k -> new LinkedHashMap<>())
                                .merge(column.rowId, aliasParts, Math::min);
                        columnsByAliasFolded.computeIfAbsent(key(column.rpdId, fold(an), fold(tn), fold(cn)),
                                k -> new LinkedHashMap<>()).merge(column.rowId, aliasParts, Math::min);
                    }
                }
            }
        }
        for (SubjectArea area : estate.subjectAreas) {
            areas.put(key(area.rpdId, area.name), area.rowId);
            areasFolded.put(key(area.rpdId, fold(area.name)), area.rowId);
            for (String alias : area.aliases) {
                areasByAlias.computeIfAbsent(key(area.rpdId, alias), k -> new LinkedHashSet<>()).add(area.rowId);
                areasByAliasFolded.computeIfAbsent(key(area.rpdId, fold(alias)), k -> new LinkedHashSet<>())
                        .add(area.rowId);
            }
        }
    }

    /** The name first, then each alias that is not empty, in source order. */
    private static List<String> names(String name, List<String> aliases) {
        List<String> all = new ArrayList<>();
        all.add(name);
        for (String alias : aliases) {
            if (!alias.isEmpty() && !all.contains(alias)) {
                all.add(alias);
            }
        }
        return all;
    }

    /**
     * The subject area of that name: exactly, else without regard to letter case; else the one subject area
     * with that alias, exactly, else without regard to letter case; else empty. An alias two subject areas
     * share names neither.
     */
    String areaId(String rpdId, String areaName) {
        String areaId = areas.get(key(rpdId, areaName));
        if (areaId == null || areaId.isEmpty()) {
            areaId = areasFolded.getOrDefault(key(rpdId, fold(areaName)), "");
        }
        if (areaId.isEmpty()) {
            Set<String> byAlias = areasByAlias.get(key(rpdId, areaName));
            if (byAlias == null) {
                byAlias = areasByAliasFolded.getOrDefault(key(rpdId, fold(areaName)), Set.of());
            }
            areaId = byAlias.size() == 1 ? byAlias.iterator().next() : "";
        }
        return areaId;
    }

    /** The presentation column with exactly these names; the last one read when several have them; else empty. */
    String exact(String rpdId, String area, String table, String column) {
        return columns.getOrDefault(key(rpdId, area, table, column), "");
    }

    /** The presentation column with these names in any letter case; the last one read when several; else empty. */
    String folded(String rpdId, String area, String table, String column) {
        return columnsFolded.getOrDefault(key(rpdId, fold(area), fold(table), fold(column)), "");
    }

    /** True when more than one presentation column has exactly these names. */
    boolean severalExact(String rpdId, String area, String table, String column) {
        return severalColumns.contains(key(rpdId, area, table, column));
    }

    /** True when more than one presentation column has these names once letter case is ignored. */
    boolean severalFolded(String rpdId, String area, String table, String column) {
        return severalColumnsFolded.contains(key(rpdId, fold(area), fold(table), fold(column)));
    }

    /**
     * The presentation columns these names fit when aliases count, at least one of the three being an alias:
     * those that fit exactly as written, or, when none does, those that fit without regard to letter case.
     * Of those, only the ones that need the fewest aliases: a part matched by its name wins over a part
     * matched by an alias, so a subject area named by its alias still finds the column named "Amount"
     * before a column whose alias is "Amount". Empty when none fits. More than one means the names are
     * ambiguous; the caller then links none. Ask only after {@link #exact} and {@link #folded} found
     * nothing: a match by name alone wins.
     */
    Set<String> byAlias(String rpdId, String area, String table, String column) {
        Map<String, Integer> found = columnsByAlias.get(key(rpdId, area, table, column));
        if (found == null) {
            found = columnsByAliasFolded.getOrDefault(key(rpdId, fold(area), fold(table), fold(column)), Map.of());
        }
        int fewest = Integer.MAX_VALUE;
        for (int parts : found.values()) {
            fewest = Math.min(fewest, parts);
        }
        Set<String> best = new LinkedHashSet<>();
        for (Map.Entry<String, Integer> entry : found.entrySet()) {
            if (entry.getValue() == fewest) {
                best.add(entry.getKey());
            }
        }
        return best;
    }

    private static String fold(String name) {
        return name.toLowerCase(Locale.ROOT);
    }

    private static String key(String... parts) {
        return String.join(String.valueOf(SEP), parts);
    }
}
