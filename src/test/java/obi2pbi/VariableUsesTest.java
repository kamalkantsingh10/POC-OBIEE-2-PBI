package obi2pbi;

import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

import obi2pbi.core.VariableUses;
import obi2pbi.in.kb.CsvTable;

/** The table variable_uses: where a text names a variable inside VALUEOF(...). */
public class VariableUsesTest {

    public void testEveryNameInsideValueofIsARowThatNamesItsTextAndItsVariable() {
        Path work = TestSupport.work("variable-uses");
        Path estate = TestSupport.estateFrom(work, "testrpd", TestSupport.testRpd());
        Path kb = work.resolve("kb");
        Check.equal(0, TestSupport.extract(estate, kb).exit, "the fixture is extracted");
        CsvTable uses = TestSupport.table(kb, VariableUses.TABLE);
        Check.equal(List.of("row_id", "rpd_id", "owner_table", "owner_id", "column", "name", "variable_id"), uses.header,
                "the columns");
        // The fixture's one filter, VALUEOF(X), is kept in four texts: the source's filter as template and as
        // OBIEE shows it, and the same two as a row-level rule. The fixture defines no variable X.
        String source = "testrpd::bmm::Sample Sales.Fact Revenue.src.SRC_DETAIL";
        List<String> found = new ArrayList<>();
        for (String[] row : uses.rows) {
            found.add(String.join(" | ", row));
        }
        Check.equal(List.of(
                source + "#filter#expr_text#use0 | testrpd | security_rls | " + source + "#filter | expr_text | X | ",
                source + "#filter#expr_text_desc#use0 | testrpd | security_rls | " + source + "#filter | expr_text_desc | X | ",
                source + "#where_text#use0 | testrpd | logical_table_sources | " + source + " | where_text | X | ",
                source + "#where_text_desc#use0 | testrpd | logical_table_sources | " + source + " | where_text_desc | X | "),
                found, "one row per name per text; the variable is empty because none is defined");
    }

    public void testOnlyColumnsThatHoldExpressionTextAreRead() {
        Check.equal(true, VariableUses.isExpression("derived_expr_text"), "a formula");
        Check.equal(true, VariableUses.isExpression("where_text_desc"), "a source's filter");
        Check.equal(true, VariableUses.isExpression("init_string"), "an init block's statement");
        Check.equal(true, VariableUses.isExpression("column_formula"), "a report column's formula");
        Check.equal(false, VariableUses.isExpression("derived_expr_refs"), "a reference list is not text");
        Check.equal(false, VariableUses.isExpression("name"), "a name is not an expression");
    }
}
