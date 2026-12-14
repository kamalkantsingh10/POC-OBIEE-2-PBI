package obi2pbi.in.mds;

import java.util.ArrayList;
import java.util.List;
import obi2pbi.core.ExtractionError;
import obi2pbi.core.Identifiers;
import obi2pbi.core.InitBlock;
import obi2pbi.core.InitBlockQuery;
import obi2pbi.core.Text;
import obi2pbi.in.xml.XmlNode;

/**
 * Reads {@code InitBlock} files: the query that fills variables, exactly as written.
 *
 * <p>The query text is never withheld and the block's name is not tested, as in the reference
 * implementation; only a variable's own value is (see {@link VariableReader}).
 *
 * <p>Since Story 10.3 the block's query for each type of database ({@code DBMapItem}) is a row of
 * {@code init_block_queries}, and the block carries the blocks that must run first, its description and its
 * row-wise flag ({@code isRowWiseInit}).
 * A database type that cannot be part of an identifier gives the row {@code #query<n>} instead.
 *
 * <p>Not read, and therefore reported in {@code unparsed.csv}: which variables the block fills (that link
 * is on the variable), the connection pool ({@code connectionPoolRef}), the row-wise cache flag
 * ({@code isRowWiseCacheEnabled}), the base time ({@code baseTime}) and {@code iconIndex}. Connection
 * details are not read anywhere.
 */
public final class InitBlockReader implements ObjectReader {

    private static final String INIT_BLOCK = "InitBlock";
    private static final String DB_MAP_ITEM = "DBMapItem";

    @Override
    public String objectType() {
        return INIT_BLOCK;
    }

    @Override
    public void bind(XmlNode root, ReadContext context) {
        String name = root.attr("name");
        if (name.isEmpty()) {
            context.error(ExtractionError.MISSING_NAME, ReadContext.sourceIdOf(root), INIT_BLOCK, "no name");
            return;
        }
        String rowId = context.makeId(root, INIT_BLOCK, Identifiers.VARIABLE, "init", name);
        if (rowId != null) {
            context.index.bind(root, rowId);
        }
    }

    @Override
    public void read(XmlNode root, ReadContext context) {
        String rowId = context.index.identifierOf(root);
        if (rowId == null) {
            return;
        }
        XmlNode initString = root.firstChild("InitString");
        // The blocks that must run first, in source order; one that is not found leaves an empty entry.
        List<String> predecessors = new ArrayList<>();
        XmlNode list = root.firstChild("RefPredecessors");
        if (list != null) {
            for (XmlNode ref : list.children("RefInitBlock")) {
                predecessors.add(context.index.resolve(ref.attr("predecessorRef")));
            }
        }
        XmlNode description = root.firstChild("Description");
        context.estate.initBlocks.add(new InitBlock(
                rowId, context.rpdId, root.attr("name"), root.attr("refreshPeriod"), root.attr("isSessionVar"),
                root.attr("isEnabled"), initString == null ? "" : initString.text(), predecessors,
                description == null ? "" : description.text(), root.attr("isRowWiseInit")));
        context.parsed(INIT_BLOCK);

        // One row per database type the block has a query for, in source order.
        int position = 0;
        for (XmlNode item : root.children(DB_MAP_ITEM)) {
            String type = item.attr("name");
            XmlNode value = item.firstChild("Value");
            context.estate.initBlockQueries.add(new InitBlockQuery(queryId(rowId, type, position), context.rpdId,
                    rowId, type, value == null ? "" : value.text()));
            context.parsed(DB_MAP_ITEM);
            position++;
        }
    }

    /**
     * {@code <block row_id>#<database type>}; {@code #query<n>} (n from 0, the item's place in the block)
     * when the type is blank or holds the identifier separator, so the identifier can still be read back.
     */
    static String queryId(String blockId, String databaseType, int position) {
        boolean usable = !Text.isBlank(databaseType) && !databaseType.contains(Identifiers.SEPARATOR);
        return blockId + "#" + (usable ? databaseType : "query" + position);
    }
}
