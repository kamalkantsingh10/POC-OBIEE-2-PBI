package obi2pbi.core;

/**
 * One of the queries an initialization block keeps for a type of database (Story 10.3). The block runs the
 * one written for the database its connection pool uses; {@link InitBlock#initString} is only one of them.
 */
public final class InitBlockQuery implements Row {

    public final String rowId;
    public final String rpdId;
    public final String initBlockId;
    /** The database type exactly as the source names it, for example {@code Oracle9i} or {@code DefaultMulDB}. */
    public final String databaseType;
    /** The query exactly as written. */
    public final String queryText;

    public InitBlockQuery(String rowId, String rpdId, String initBlockId, String databaseType, String queryText) {
        this.rowId = rowId;
        this.rpdId = rpdId;
        this.initBlockId = initBlockId;
        this.databaseType = databaseType;
        this.queryText = queryText;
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
