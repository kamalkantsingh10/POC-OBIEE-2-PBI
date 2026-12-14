package obi2pbi.core;

/**
 * An initialization block: the query that fills one or more variables. Its text is kept exactly as written.
 */
public final class InitBlock implements Row {

    public final String rowId;
    public final String rpdId;
    public final String name;
    public final String refreshPeriod;
    public final String isSession;
    public final String isEnabled;
    public final String initString;
    /**
     * The blocks that must run before this one, as Row identifiers in source order; an entry that did not
     * resolve is empty (Story 10.3).
     */
    public final java.util.List<String> predecessorIds;
    /** The block's description, exactly as written; empty when it has none (Story 10.3). */
    public final String description;
    /**
     * The source's row-wise flag, as written ({@code true} or empty): the block sets variables from the rows
     * its query returns, named in the first column (Story 10.3).
     */
    public final String isRowWise;

    public InitBlock(String rowId, String rpdId, String name, String refreshPeriod, String isSession, String
            isEnabled, String initString) {
        this(rowId, rpdId, name, refreshPeriod, isSession, isEnabled, initString, java.util.List.of(), "", "");
    }

    public InitBlock(String rowId, String rpdId, String name, String refreshPeriod, String isSession, String
            isEnabled, String initString, java.util.List<String> predecessorIds, String description,
            String isRowWise) {
        this.isRowWise = isRowWise;
        this.predecessorIds = java.util.List.copyOf(predecessorIds);
        this.description = description;
        this.rowId = rowId;
        this.rpdId = rpdId;
        this.name = name;
        this.refreshPeriod = refreshPeriod;
        this.isSession = isSession;
        this.isEnabled = isEnabled;
        this.initString = initString;
    }

    @Override
    public String rowId() {
        return rowId;
    }

    @Override
    public String rpdId() {
        return rpdId;
    }
}
