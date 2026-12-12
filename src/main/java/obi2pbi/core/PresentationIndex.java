package obi2pbi.core;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Locale;
import java.util.Map;
import java.util.Set;

/**
 * The presentation columns and subject areas of an Estate by name, for linking what the catalog writes to
 * the repository. The one place that knows how a name is matched, shared by {@link ReportLineage} and
 * {@link ReportColumnUses}: within one estate (Architecture AD-7), by subject area name, presentation table
 * name and column name, exactly as written and, failing that, without regard to letter case. Only the names
 * are used, never aliases or display names.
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

    PresentationIndex(Estate estate) {
        Map<String, String> areaNameOf = new HashMap<>();
        for (SubjectArea area : estate.subjectAreas) {
            areaNameOf.put(area.rowId, area.name);
        }
        Map<String, String[]> areaAndTableOf = new HashMap<>();
        for (PresentationTable table : estate.presentationTables) {
            areaAndTableOf.put(table.rowId,
                    new String[] {areaNameOf.getOrDefault(table.subjectAreaId, ""), table.name});
        }
        for (PresentationColumn column : estate.presentationColumns) {
            String[] areaAndTable = areaAndTableOf.get(column.tableId);
            if (areaAndTable == null || areaAndTable[0].isEmpty()) {
                continue;
            }
            String exact = key(column.rpdId, areaAndTable[0], areaAndTable[1], column.name);
            String held = columns.put(exact, column.rowId);
            if (held != null && !held.equals(column.rowId)) {
                severalColumns.add(exact);
            }
            String folded = key(column.rpdId, fold(areaAndTable[0]), fold(areaAndTable[1]), fold(column.name));
            held = columnsFolded.put(folded, column.rowId);
            if (held != null && !held.equals(column.rowId)) {
                severalColumnsFolded.add(folded);
            }
        }
        for (SubjectArea area : estate.subjectAreas) {
            areas.put(key(area.rpdId, area.name), area.rowId);
            areasFolded.put(key(area.rpdId, fold(area.name)), area.rowId);
        }
    }

    /** The subject area of that name: exactly, else without regard to letter case, else empty. */
    String areaId(String rpdId, String areaName) {
        String areaId = areas.get(key(rpdId, areaName));
        if (areaId == null || areaId.isEmpty()) {
            areaId = areasFolded.getOrDefault(key(rpdId, fold(areaName)), "");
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

    private static String fold(String name) {
        return name.toLowerCase(Locale.ROOT);
    }

    private static String key(String... parts) {
        return String.join(String.valueOf(SEP), parts);
    }
}
