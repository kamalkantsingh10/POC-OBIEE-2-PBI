package obi2pbi.core;

/**
 * One column of a Knowledge Base table: its name, what it means, and what it points at.
 *
 * <p>Immutable. Start with {@link #of} or {@link #key} and add to it:
 * {@code KbColumn.of("table_id", "The table this column belongs to.").references("physical_tables", "row_id")}.
 */
public final class KbColumn {

    public final String name;
    /** One plain sentence. Never empty. */
    public final String meaning;
    public final boolean isKey;
    /** The table this column's values are found in, or empty. */
    public final String referencesTable;
    public final String referencesColumn;
    /** What a reader must know before joining or parsing this column, or empty. */
    public final String note;
    /** True when a cell holds several Row identifiers, one to a line, and so cannot be joined on as it is. */
    public final boolean holdsList;

    private KbColumn(String name, String meaning, boolean isKey, String referencesTable,
            String referencesColumn, String note, boolean holdsList) {
        this.name = name;
        this.meaning = meaning;
        this.isKey = isKey;
        this.referencesTable = referencesTable;
        this.referencesColumn = referencesColumn;
        this.note = note;
        this.holdsList = holdsList;
    }

    public static KbColumn of(String name, String meaning) {
        return new KbColumn(name, meaning, false, "", "", "", false);
    }

    /** The column that identifies a row of its table. */
    public static KbColumn key(String name, String meaning) {
        return new KbColumn(name, meaning, true, "", "", "", false);
    }

    /** Every non-empty value of this column (for a list: every non-empty line of it) is a value of {@code table.column}. */
    public KbColumn references(String table, String column) {
        return new KbColumn(name, meaning, isKey, table, column, note, holdsList);
    }

    public KbColumn note(String text) {
        return new KbColumn(name, meaning, isKey, referencesTable, referencesColumn, text, holdsList);
    }

    /**
     * A cell of this column holds several Row identifiers, one to a line. Add {@link #references} when every
     * entry belongs to the same table; leave it out when the entries can belong to different tables.
     */
    public KbColumn list() {
        return new KbColumn(name, meaning, isKey, referencesTable, referencesColumn, note, true);
    }
}
