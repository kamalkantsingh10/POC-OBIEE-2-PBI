package obi2pbi.core;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import java.util.TreeMap;
import java.util.regex.Pattern;

/**
 * The developer test (docs/templates/as-is-template.md, "The developer test"): questions a developer must be able
 * to answer from an as-is document alone, generated from a Slice with their answers. No I/O, no AI.
 *
 * <p>Every question names its objects as a developer would (presentation table and field, logical table and
 * column, database table and column, hierarchy, variable), never by Row identifier. Each answer is taken from
 * the Slice's rows, exactly; where the Slice holds nothing, the answer is "not recorded" and the question is
 * marked {@code not_recorded}, so that a document that invents an answer is caught.
 *
 * <p>Deterministic: the same Slice, number per category and seed give the same questions. Per category at most
 * {@code perCategory} questions are picked, spread over the tables they are about (round robin over the tables,
 * each table's candidates and the order of the tables shuffled with {@link Random} seeded from the seed and the
 * category's name; {@code Random} and {@code String.hashCode} are fixed by the Java specification). When a category
 * has both questions the export answers and questions it does not, at least one of each is picked.
 */
public final class Quiz {

    /** How an answer is compared (QuizScore). */
    public static final String NAME = "name";
    public static final String TEXT = "text";
    public static final String ORDERED = "ordered_list";
    public static final String UNORDERED = "unordered_list";

    public static final String NOT_RECORDED = "not recorded";

    public static final List<String> CATEGORIES = List.of("field_to_database_column", "measure_aggregation",
            "column_formula", "source_content_filter", "source_grain", "source_tables_and_joins", "business_join",
            "database_join", "hierarchy_levels", "hierarchy_level_key", "parent_child_definition", "variable_default",
            "variable_init_sql", "row_filter_text", "permission", "column_type", "column_nullable", "table_key",
            "query_table_sql", "report_formula");

    private static final Pattern PLAIN_REFERENCE = Pattern.compile("\\s*(\"[^\"]*\"\\.)*\"[^\"]*\"\\s*");

    /** One question with its answer. */
    public static final class Question {
        public String id = "";
        public final String category;
        public final String text;
        /** How to write the answer, shown to the answerer. */
        public final String answerAs;
        public final String expected;
        public final String kind;
        public final List<String> rowIds;
        public final boolean notRecorded;
        final String group;

        Question(String category, String group, String text, String answerAs, String expected, String kind,
                List<String> rowIds, boolean notRecorded) {
            this.category = category;
            this.group = group;
            this.text = text;
            this.answerAs = answerAs;
            this.expected = expected;
            this.kind = kind;
            this.rowIds = List.copyOf(rowIds);
            this.notRecorded = notRecorded;
        }
    }

    private final KbData slice;
    private final Map<String, Map<String, Map<String, String>>> byId = new HashMap<>();
    private final Map<String, List<Question>> candidates = new LinkedHashMap<>();
    private final Set<String> duplicatePhysicalNames = new LinkedHashSet<>();

    private Quiz(KbData slice) {
        this.slice = slice;
        Set<String> seen = new LinkedHashSet<>();
        for (Map<String, String> table : rec("physical_tables")) {
            if (!seen.add(table.get("name"))) {
                duplicatePhysicalNames.add(table.get("name"));
            }
        }
        for (String category : CATEGORIES) {
            candidates.put(category, new ArrayList<>());
        }
    }

    /** The questions, numbered Q1, Q2 ... in category order. */
    public static List<Question> generate(KbData slice, int perCategory, long seed) {
        Quiz quiz = new Quiz(slice);
        quiz.fields();
        quiz.measures();
        quiz.formulas();
        quiz.sources();
        quiz.businessJoins();
        quiz.databaseJoins();
        quiz.hierarchies();
        quiz.parentChild();
        quiz.variables();
        quiz.security();
        quiz.physicalColumns();
        quiz.tableKeys();
        quiz.queryTables();
        quiz.reports();
        List<Question> all = new ArrayList<>();
        for (String category : CATEGORIES) {
            all.addAll(pick(quiz.candidates.get(category), perCategory, new Random(seed * 31 + category.hashCode())));
        }
        for (int i = 0; i < all.size(); i++) {
            all.get(i).id = "Q" + (i + 1);
        }
        return all;
    }

    /** Spread over groups: groups in shuffled order, each group's candidates shuffled, taken round robin. */
    static List<Question> pick(List<Question> candidates, int n, Random random) {
        Map<String, List<Question>> groups = new TreeMap<>(Text.CODE_POINT_ORDER);
        for (Question question : candidates) {
            groups.computeIfAbsent(question.group, k -> new ArrayList<>()).add(question);
        }
        List<List<Question>> order = new ArrayList<>(groups.values());
        for (List<Question> group : order) {
            Collections.shuffle(group, random);
        }
        Collections.shuffle(order, random);
        List<Question> picked = new ArrayList<>();
        for (int round = 0; picked.size() < n; round++) {
            boolean any = false;
            for (List<Question> group : order) {
                if (round < group.size() && picked.size() < n) {
                    picked.add(group.get(round));
                    any = true;
                }
            }
            if (!any) {
                break;
            }
        }
        // When the category has answers the export holds and answers it does not, the pick has both: a document
        // that invents answers, or one that leaves out what is recorded, is caught either way.
        for (boolean wanted : new boolean[] {true, false}) {
            boolean has = picked.stream().anyMatch(q -> q.notRecorded == wanted);
            if (!has && picked.size() > 1) {
                for (List<Question> group : order) {
                    Question other = group.stream().filter(q -> q.notRecorded == wanted).findFirst().orElse(null);
                    if (other != null) {
                        picked.set(picked.size() - 1, other);
                        break;
                    }
                }
            }
        }
        return picked;
    }

    private void add(String category, String group, String text, String answerAs, String expected, String kind,
            List<String> rowIds) {
        boolean notRecorded = expected.equals(NOT_RECORDED);
        candidates.get(category).add(new Question(category, group, text, answerAs, expected, notRecorded ? NAME : kind,
                rowIds, notRecorded));
    }

    // ------------------------------------------------------------------ the categories

    /** A presentation field and a named source: the database column it reads, or the expression. */
    private void fields() {
        for (Map<String, String> path : rec("lineage")) {
            Map<String, String> field = one("presentation_columns", path.get("presentation_column_id"));
            Map<String, String> source = one("logical_table_sources", path.get("source_id"));
            if (field == null || source == null || source.get("name").isEmpty()) {
                continue;
            }
            Map<String, String> map = null;
            for (Map<String, String> m : rec("lts_column_map")) {
                if (m.get("source_id").equals(source.get("row_id")) && m.get("logical_column_id").equals(path.get("logical_column_id"))) {
                    map = m;
                    break;
                }
            }
            if (map == null) {
                continue;
            }
            String expression = map.get("physical_expr_text_desc");
            String expected;
            String kind;
            List<String> refs = lines(map.get("physical_expr_refs"));
            if (refs.isEmpty() && !map.get("physical_column_id").isEmpty()) {
                refs = List.of(map.get("physical_column_id"));
            }
            if (refs.size() == 1 && PLAIN_REFERENCE.matcher(expression).matches() && one("physical_columns", refs.get(0)) != null) {
                expected = physicalColumn(refs.get(0));
                kind = NAME;
            } else if (expression.isEmpty()) {
                expected = NOT_RECORDED;
                kind = NAME;
            } else {
                expected = expression;
                kind = TEXT;
            }
            String table = name("presentation_tables", field.get("table_id"));
            add("field_to_database_column", table, "Presentation table \"" + table + "\", field \"" + field.get("name")
                    + "\": when it is read through table source \"" + source.get("name") + "\" of logical table \""
                    + name("logical_tables", source.get("logical_table_id")) + "\", which database column does it come from?",
                    "the database table and column as TABLE.COLUMN; if the source computes it, the expression exactly",
                    expected, kind, List.of(map.get("row_id")));
        }
    }

    /** A measure's default aggregation, and any other aggregation rule it has. */
    private void measures() {
        for (Map<String, String> column : rec("logical_columns")) {
            if (!"true".equals(column.get("is_measure"))) {
                continue;
            }
            List<String> functions = new ArrayList<>();
            List<String> ids = new ArrayList<>();
            List<Map<String, String>> rules = where("aggregation_rules", "logical_column_id", column.get("row_id"));
            for (Map<String, String> rule : rules) {
                if ("true".equals(rule.get("is_default"))) {
                    functions.add(0, ColumnSearch.function(rule.get("expr_text")));
                    ids.add(0, rule.get("row_id"));
                } else {
                    functions.add(ColumnSearch.function(rule.get("expr_text")));
                    ids.add(rule.get("row_id"));
                }
            }
            String table = name("logical_tables", column.get("table_id"));
            add("measure_aggregation", table, "Measure \"" + column.get("name") + "\" of logical table \"" + table
                    + "\": how is it aggregated by default, and does it have other aggregation rules (per dimension)?",
                    "the default aggregation function (for example SUM); if there are other rules, their functions "
                            + "after it, separated by semicolons",
                    functions.isEmpty() ? NOT_RECORDED : String.join("; ", functions), functions.size() > 1 ? ORDERED : NAME,
                    ids.isEmpty() ? List.of(column.get("row_id")) : ids);
        }
    }

    /** A derived column's formula, exactly. */
    private void formulas() {
        for (Map<String, String> column : rec("logical_columns")) {
            if (column.get("derived_expr_text_desc").isEmpty()) {
                continue;
            }
            String table = name("logical_tables", column.get("table_id"));
            add("column_formula", table, "Logical column \"" + column.get("name") + "\" of logical table \"" + table
                    + "\" is computed by a formula. What is the formula, exactly?",
                    "the formula exactly as the repository writes it", column.get("derived_expr_text_desc"), TEXT,
                    List.of(column.get("row_id")));
        }
    }

    /** Per named source: content filter, grain, and the tables and joins of a source that reads several tables. */
    private void sources() {
        for (Map<String, String> source : rec("logical_table_sources")) {
            if (source.get("name").isEmpty()) {
                continue;
            }
            String table = name("logical_tables", source.get("logical_table_id"));
            String about = "Table source \"" + source.get("name") + "\" of logical table \"" + table + "\"";
            List<String> id = List.of(source.get("row_id"));
            add("source_content_filter", table, about + ": what content filter (WHERE clause) does it apply?",
                    "the filter exactly, or \"not recorded\"", orNot(source.get("where_text_desc")), TEXT, id);
            add("source_grain", table, about + ": what is its level of detail (grain)?",
                    "the level-of-detail expression exactly, or \"not recorded\"", orNot(source.get("group_by_text_desc")),
                    TEXT, id);
            List<Map<String, String>> tables = where("lts_tables", "source_id", source.get("row_id"));
            if (tables.size() < 2) {
                continue;
            }
            tables.sort((a, b) -> Integer.compare(number(a.get("position")), number(b.get("position"))));
            List<String> items = new ArrayList<>();
            List<String> ids = new ArrayList<>(id);
            for (Map<String, String> t : tables) {
                items.add(physicalTable(t.get("physical_table_id")));
                ids.add(t.get("row_id"));
            }
            Set<String> joined = new LinkedHashSet<>();
            for (Map<String, String> join : where("lts_joins", "source_id", source.get("row_id"))) {
                String key = join.get("physical_join_id").isEmpty() ? join.get("row_id") : join.get("physical_join_id");
                if (joined.add(key)) {
                    items.add(join.get("join_type").isEmpty() ? NOT_RECORDED : join.get("join_type").trim());
                    ids.add(join.get("row_id"));
                }
            }
            add("source_tables_and_joins", table, about + " reads several database tables. Which tables, in the source's "
                    + "order, and what is the type of each join between them?",
                    "the table names in order, then the join type of each join, separated by semicolons "
                            + "(for example TABLE_A; TABLE_B; Inner)", String.join("; ", items), ORDERED, ids);
        }
    }

    private void businessJoins() {
        for (Map<String, String> join : rec("bmm_joins")) {
            String a = name("logical_tables", join.get("table1_id"));
            String b = name("logical_tables", join.get("table2_id"));
            add("business_join", a, "In the business model, logical tables \"" + a + "\" and \"" + b + "\" are joined. What "
                    + "is the join type, and the cardinality on the side of \"" + a + "\" and on the side of \"" + b + "\"?",
                    "join type; cardinality on the first table's side; cardinality on the second table's side "
                            + "(for example Inner; 0..1; 0..n)",
                    orNot(join.get("join_type").trim()) + "; " + orNot(join.get("multiplicity1")) + "; "
                            + orNot(join.get("multiplicity2")), ORDERED, List.of(join.get("row_id")));
        }
    }

    private void databaseJoins() {
        for (Map<String, String> join : rec("physical_joins")) {
            String from = physicalTable(join.get("table1_id"));
            String to = join.get("table2_id").isEmpty() ? NOT_RECORDED : physicalTable(join.get("table2_id"));
            if ("foreign_key".equals(join.get("kind"))) {
                List<String> left = lines(join.get("columns"));
                List<String> right = lines(join.get("referenced_columns"));
                List<String> pairs = new ArrayList<>();
                for (int i = 0; i < Math.max(left.size(), right.size()); i++) {
                    pairs.add((i < left.size() ? columnName(left.get(i)) : NOT_RECORDED) + " = "
                            + (i < right.size() ? columnName(right.get(i)) : NOT_RECORDED));
                }
                add("database_join", from, "Foreign key \"" + join.get("name") + "\" of database table " + from + " points at "
                        + to + ". Which columns does it join, on each side?",
                        "pairs FROM_COLUMN = TO_COLUMN, in the key's order, separated by semicolons",
                        pairs.isEmpty() ? NOT_RECORDED : String.join("; ", pairs), ORDERED, List.of(join.get("row_id")));
            } else {
                add("database_join", from, "Database tables " + from + " and " + to + " are joined by a complex join (\""
                        + join.get("name") + "\"). What is its condition, exactly?",
                        "the join condition exactly", orNot(join.get("expr_text_desc")), TEXT, List.of(join.get("row_id")));
            }
        }
    }

    private void hierarchies() {
        for (Map<String, String> dimension : rec("logical_dimensions")) {
            List<Map<String, String>> levels = where("logical_levels", "dimension_id", dimension.get("row_id"));
            levels.sort((a, b) -> Integer.compare(number(a.get("position")), number(b.get("position"))));
            List<String> names = new ArrayList<>();
            List<String> ids = new ArrayList<>();
            for (Map<String, String> level : levels) {
                names.add(level.get("name"));
                ids.add(level.get("row_id"));
            }
            add("hierarchy_levels", dimension.get("name"), "Hierarchy (dimension) \"" + dimension.get("name") + "\": what "
                    + "are its levels, from the top (the grand total) down?", "the level names in order, separated by "
                    + "semicolons", names.isEmpty() ? NOT_RECORDED : String.join("; ", names), ORDERED,
                    ids.isEmpty() ? List.of(dimension.get("row_id")) : ids);
            for (Map<String, String> level : levels) {
                if ("true".equals(level.get("is_grand_total"))) {
                    continue;
                }
                List<String> columns = new ArrayList<>();
                List<String> keyIds = new ArrayList<>();
                for (Map<String, String> key : where("logical_level_keys", "level_id", level.get("row_id"))) {
                    if ("true".equals(key.get("is_primary"))) {
                        for (String column : lines(key.get("columns"))) {
                            columns.add(name("logical_columns", column));
                        }
                        keyIds.add(key.get("row_id"));
                    }
                }
                add("hierarchy_level_key", dimension.get("name"), "Level \"" + level.get("name") + "\" of hierarchy \""
                        + dimension.get("name") + "\": which logical column(s) make up its primary key?",
                        "the logical column names, separated by semicolons, or \"not recorded\"",
                        columns.isEmpty() ? NOT_RECORDED : String.join("; ", columns), UNORDERED,
                        keyIds.isEmpty() ? List.of(level.get("row_id")) : keyIds);
            }
        }
    }

    private void parentChild() {
        for (Map<String, String> table : rec("physical_tables")) {
            if (table.get("member_key_column_id").isEmpty() && table.get("parent_key_column_id").isEmpty()) {
                continue;
            }
            List<String> parts = new ArrayList<>();
            for (String column : List.of("member_key_column_id", "parent_key_column_id", "distance_column_id", "leaf_column_id")) {
                parts.add(table.get(column).isEmpty() ? NOT_RECORDED : columnName(table.get(column)));
            }
            String name = physicalTable(table.get("row_id"));
            add("parent_child_definition", name, "Database table " + name + " is the relationship table of a parent-child "
                    + "hierarchy. Which of its columns hold the member, the parent, the distance and the leaf flag?",
                    "four column names in that order, separated by semicolons; \"not recorded\" for one the export does "
                            + "not name", String.join("; ", parts), ORDERED, List.of(table.get("row_id")));
        }
    }

    private void variables() {
        for (Map<String, String> variable : rec("variables")) {
            boolean withheld = "true".equals(variable.get("redacted"));
            String kind = "true".equals(variable.get("is_session")) ? "Session variable" : "Repository variable";
            add("variable_default", variable.get("name"), kind + " \"" + variable.get("name") + "\": what is its default "
                    + "value, exactly?", "the default value exactly as the repository writes it, or \"not recorded\"",
                    withheld ? NOT_RECORDED : orNot(variable.get("expr_text_desc")), TEXT, List.of(variable.get("row_id")));
            Map<String, String> block = one("init_blocks", variable.get("init_block_id"));
            add("variable_init_sql", variable.get("name"), kind + " \"" + variable.get("name") + "\": what SQL does the "
                    + "initialization block that sets it run?", "the SQL exactly, or \"not recorded\"",
                    block == null ? NOT_RECORDED : orNot(block.get("init_string")), TEXT,
                    List.of(block == null ? variable.get("row_id") : block.get("row_id")));
        }
    }

    /** Row filters (or, when the slice has none, the question whether a logical table has one), and permissions. */
    private void security() {
        Map<String, List<String[]>> grants = new TreeMap<>(Text.CODE_POINT_ORDER);
        boolean filters = false;
        for (Map<String, String> row : rec("security_rls")) {
            String kind = row.get("kind");
            if (kind.equals("row_filter")) {
                filters = true;
                String subject = subject(row.get("subject_id"));
                add("row_filter_text", subject, "The row filter on " + subject + " for role " + role(row) + ": what is it, "
                        + "exactly?", "the filter exactly", orNot(row.get("expr_text_desc")), TEXT, List.of(row.get("row_id")));
            } else if (kind.equals("object_privilege") && !row.get("subject_id").isEmpty()) {
                String detail = row.get("detail");
                int via = detail.indexOf(" via ");
                String right = via > 0 ? detail.substring(0, via) : detail;
                String roleName = NOT_RECORDED;
                if (via > 0) {
                    String pkg = detail.substring(via + 5);
                    for (Map<String, String> query : rec("security_rls")) {
                        if (query.get("kind").equals("query_privilege") && query.get("row_id").startsWith(pkg + ".q")) {
                            roleName = role(query);
                        }
                    }
                }
                grants.computeIfAbsent(row.get("subject_id"), k -> new ArrayList<>()).add(new String[] {right + ": "
                        + roleName, row.get("row_id")});
            }
        }
        if (!filters) {
            for (Map<String, String> table : rec("logical_tables")) {
                String name = "logical table \"" + table.get("name") + "\"";
                add("row_filter_text", table.get("name"), "What row filter (a rule that limits the rows a user sees) "
                        + "applies to " + name + "? Give it exactly.", "the filter exactly, or \"not recorded\"",
                        NOT_RECORDED, TEXT, List.of(table.get("row_id")));
            }
        }
        for (Map.Entry<String, List<String[]>> grant : grants.entrySet()) {
            Set<String> items = new LinkedHashSet<>();
            List<String> ids = new ArrayList<>();
            for (String[] g : grant.getValue()) {
                items.add(g[0]);
                ids.add(g[1]);
            }
            String subject = subject(grant.getKey());
            add("permission", subject, "Which permissions are granted on " + subject + ", and to which role?",
                    "each as PERMISSION: ROLE (for example read: Sales Role), separated by semicolons",
                    String.join("; ", items), UNORDERED, ids);
        }
    }

    private void physicalColumns() {
        for (Map<String, String> column : rec("physical_columns")) {
            String name = physicalColumn(column.get("row_id"));
            String table = physicalTable(column.get("table_id"));
            List<String> id = List.of(column.get("row_id"));
            add("column_type", table, "Database column " + name + ": what are its data type and precision?",
                    "TYPE; PRECISION (for example VARCHAR; 40), with \"not recorded\" for a part the export does not give",
                    orNot(column.get("data_type")) + "; " + orNot(column.get("precision")), ORDERED, id);
            add("column_nullable", table, "Database column " + name + ": is it nullable, as the repository records it?",
                    "true, false, or \"not recorded\"", orNot(column.get("nullable")), NAME, id);
        }
    }

    private void tableKeys() {
        for (Map<String, String> table : rec("physical_tables")) {
            String name = physicalTable(table.get("row_id"));
            List<Map<String, String>> keys = where("physical_keys", "table_id", table.get("row_id"));
            if (keys.isEmpty()) {
                add("table_key", name, "Database table " + name + ": which columns make up its key?",
                        "the column names, separated by semicolons, or \"not recorded\"", NOT_RECORDED, UNORDERED,
                        List.of(table.get("row_id")));
            }
            for (Map<String, String> key : keys) {
                List<String> columns = new ArrayList<>();
                for (String column : lines(key.get("columns"))) {
                    columns.add(columnName(column));
                }
                add("table_key", name, "Database table " + name + ": which columns make up its key"
                        + (keys.size() > 1 ? " \"" + key.get("name") + "\"" : "") + "?",
                        "the column names, separated by semicolons, or \"not recorded\"",
                        columns.isEmpty() ? NOT_RECORDED : String.join("; ", columns), UNORDERED, List.of(key.get("row_id")));
            }
        }
    }

    private void queryTables() {
        for (Map<String, String> table : rec("physical_tables")) {
            if (!"select".equals(table.get("table_type"))) {
                continue;
            }
            String name = physicalTable(table.get("row_id"));
            for (Map<String, String> definition : where("physical_table_definitions", "table_id", table.get("row_id"))) {
                add("query_table_sql", name, "Database table " + name + " is a query kept in the repository. What SQL does "
                        + "it run" + (definition.get("database").isEmpty() ? "" : " for database type \""
                        + definition.get("database") + "\"") + ", exactly?", "the SQL exactly",
                        orNot(definition.get("text")), TEXT, List.of(definition.get("row_id")));
            }
        }
    }

    private void reports() {
        for (Map<String, String> column : rec("analysis_columns")) {
            if (!Packets.isCalculation(column)) {
                continue;
            }
            Map<String, String> report = one("analyses", column.get("analysis_id"));
            String path = report == null ? column.get("analysis_id") : report.get("catalog_path");
            String heading = column.get("heading").isEmpty() ? "with column id " + column.get("column_id")
                    : "\"" + column.get("heading") + "\"";
            add("report_formula", path, "In report \"" + path + "\", the column " + heading + " (position "
                    + column.get("position") + ") is a calculation. What is its formula, exactly?", "the formula exactly",
                    orNot(column.get("formula")), TEXT, List.of(column.get("row_id")));
        }
    }

    // ------------------------------------------------------------------ names, as a developer says them

    private String physicalTable(String id) {
        Map<String, String> table = one("physical_tables", id);
        if (table == null) {
            return id;
        }
        return duplicatePhysicalNames.contains(table.get("name")) ? table.get("name") + " (in " + table.get("container") + ")"
                : table.get("name");
    }

    /** TABLE.COLUMN */
    private String physicalColumn(String id) {
        Map<String, String> column = one("physical_columns", id);
        return column == null ? id : physicalTable(column.get("table_id")) + "." + column.get("name");
    }

    private String columnName(String id) {
        Map<String, String> column = one("physical_columns", id);
        return column == null ? id : column.get("name");
    }

    private String subject(String id) {
        String[][] kinds = {{"presentation_columns", "presentation column"}, {"presentation_tables", "presentation table"},
            {"presentation_subject_areas", "subject area"}, {"logical_columns", "logical column"},
            {"logical_tables", "logical table"}, {"logical_table_sources", "table source"},
            {"physical_tables", "database table"}, {"physical_columns", "database column"}};
        for (String[] kind : kinds) {
            Map<String, String> row = one(kind[0], id);
            if (row == null) {
                continue;
            }
            String parent = row.containsKey("table_id") ? name(kind[0].startsWith("presentation") ? "presentation_tables"
                    : kind[0].startsWith("logical") ? "logical_tables" : "physical_tables", row.get("table_id")) : "";
            return kind[1] + " \"" + (parent.isEmpty() ? "" : parent + "\".\"") + row.get("name") + "\"";
        }
        return "the object " + id;
    }

    private static String role(Map<String, String> query) {
        if (!query.getOrDefault("role_display_name", "").isEmpty()) {
            return query.get("role_display_name");
        }
        return query.get("role").isEmpty() ? NOT_RECORDED : query.get("role");
    }

    // ------------------------------------------------------------------ rows

    private static String orNot(String value) {
        return value == null || value.trim().isEmpty() ? NOT_RECORDED : value;
    }

    private List<Map<String, String>> rec(String table) {
        return slice.table(table).records();
    }

    private Map<String, String> one(String table, String id) {
        Map<String, Map<String, String>> index = byId.computeIfAbsent(table, t -> {
            Map<String, Map<String, String>> rows = new HashMap<>();
            for (Map<String, String> row : rec(t)) {
                rows.putIfAbsent(row.get("row_id"), row);
            }
            return rows;
        });
        return id == null ? null : index.get(id);
    }

    private String name(String table, String id) {
        Map<String, String> row = one(table, id);
        return row == null ? id : row.get("name");
    }

    private List<Map<String, String>> where(String table, String column, String value) {
        List<Map<String, String>> found = new ArrayList<>();
        for (Map<String, String> row : rec(table)) {
            if (value.equals(row.get(column))) {
                found.add(row);
            }
        }
        return found;
    }

    private static List<String> lines(String cell) {
        List<String> lines = new ArrayList<>();
        if (cell != null) {
            for (String line : cell.split("\n")) {
                if (!line.isEmpty()) {
                    lines.add(line);
                }
            }
        }
        return lines;
    }

    private static int number(String text) {
        try {
            return Integer.parseInt(text.trim());
        } catch (NumberFormatException e) {
            return Integer.MAX_VALUE;
        }
    }
}
