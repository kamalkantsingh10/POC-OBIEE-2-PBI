package obi2pbi.core;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * The table {@code variable_uses}: every place where a text of the Knowledge Base names a variable inside
 * {@code VALUEOF(...)}. A formula can use a variable without referring to it: the name is only in the text,
 * and no {@code _refs} list holds the variable. Finding those names takes a parser ({@link Variables#namesIn}),
 * so the extractor does it once and writes the result as rows that can be joined.
 */
public final class VariableUses {

    public static final String TABLE = "variable_uses";

    private static final List<String> EXPRESSION_COLUMNS = List.of("display_name", "text", "init_string", "formula",
            "column_formula");

    private VariableUses() {
    }

    /** True for a column that holds expression text in which a variable can be named. */
    public static boolean isExpression(String column) {
        if (column.endsWith("_refs")) {
            return false;
        }
        return column.contains("expr") || column.startsWith("where") || column.startsWith("fragment")
                || column.startsWith("group_by") || EXPRESSION_COLUMNS.contains(column);
    }

    /**
     * One row for each name in each expression cell of each table that describes the estate, and for each
     * variable of that name: {@code row_id, rpd_id, owner_table, owner_id, column, name, variable_id}. A name no
     * variable has gives one row with an empty {@code variable_id}. A name is matched exactly; when no variable
     * has exactly that name, the variables whose name differs only in letter case.
     */
    public static List<String[]> rows(Estate estate) {
        KbTable variables = KbSchema.table("variables");
        List<String> variableHeader = variables.header();
        int variableId = variableHeader.indexOf("row_id");
        int variableName = variableHeader.indexOf("name");
        Map<String, List<String>> idsByName = new HashMap<>();
        for (String[] variable : variables.rows(estate)) {
            if (!variable[variableName].isEmpty()) {
                idsByName.computeIfAbsent(variable[variableName], k -> new ArrayList<>(1)).add(variable[variableId]);
            }
        }
        List<String[]> rows = new ArrayList<>();
        for (KbTable table : KbSchema.TABLES) {
            if (!table.hasRows() || table.name.equals(TABLE) || table.layer.equals(KbTable.RUN)) {
                continue;
            }
            List<String> header = table.header();
            int id = header.indexOf("row_id");
            int estateColumn = header.indexOf("rpd_id");
            List<Integer> expressions = new ArrayList<>();
            for (int c = 0; c < header.size(); c++) {
                if (isExpression(header.get(c))) {
                    expressions.add(c);
                }
            }
            if (id < 0 || expressions.isEmpty()) {
                continue;
            }
            for (String[] row : table.rows(estate)) {
                for (int c : expressions) {
                    if (row[c] == null || row[c].isEmpty()) {
                        continue;
                    }
                    int n = 0;
                    for (String name : Variables.namesIn(row[c])) {
                        List<String> ids = Variables.idsFor(name, idsByName);
                        if (ids.isEmpty()) {
                            ids = List.of("");
                        }
                        for (String variable : ids) {
                            rows.add(new String[] {row[id] + "#" + header.get(c) + "#use" + n++,
                                    estateColumn < 0 ? "" : row[estateColumn], table.name, row[id], header.get(c),
                                    name, variable});
                        }
                    }
                }
            }
        }
        return rows;
    }
}
