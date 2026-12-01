package obi2pbi;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;
import obi2pbi.core.KbData;
import obi2pbi.core.Quiz;
import obi2pbi.core.QuizScore;
import obi2pbi.in.kb.CsvTable;

/**
 * The developer test (docs/templates/as-is-template.md): {@code quiz} generates questions and a separate answer key
 * from a Slice; {@code quiz-score} marks answers right, wrong or missing.
 */
public final class QuizTest {

    /** A small Knowledge Base with something for every category, built in memory. */
    private static KbData small() {
        SliceFixture f = SliceFixture.estate("e").area().column("Amount", true, "").column("Qty", true, "")
                .column("Margin", true, "\"BM\".\"F\".\"Amount\" - \"BM\".\"F\".\"Qty\"");
        f.add("aggregation_rules", "row_id", f.bmm("BM.F.Amount#aggr0"), "logical_column_id", f.bmm("BM.F.Amount"),
                "is_default", "true", "expr_text", " SUM(\"%1\")");
        f.add("aggregation_rules", "row_id", f.bmm("BM.F.Amount#aggr1"), "logical_column_id", f.bmm("BM.F.Amount"),
                "is_default", "false", "expr_text", "LAST(\"%1\")");
        f.add("analyses", "row_id", f.cat("shared/r"), "name", "r", "catalog_path", "shared/r");
        f.add("analysis_columns", "row_id", f.cat("shared/r#c0.0"), "analysis_id", f.cat("shared/r"), "position", "0",
                "column_id", "c0", "heading", "Double", "formula", "\"T\".\"Amount\" * 2", "is_computation", "false");
        return f.build();
    }

    public void testGenerationIsDeterministicAndTheSeedChoosesWhich() throws Exception {
        Path a = TestSupport.work("quiz-a");
        Path b = TestSupport.work("quiz-b");
        Path kb = SliceFixture.estate("e").area().column("A1", true, "").column("A2", false, "").column("A3", false, "")
                .column("A4", false, "").write(a.resolve("kb"));
        Check.equal(0, SliceFixture.slice(kb, a.resolve("slices"), "--all").exit, "slice");
        Path slice = a.resolve("slices/sa");
        for (Path out : List.of(a.resolve("quiz"), b.resolve("quiz"))) {
            Check.equal(0, TestSupport.run("quiz", "--slice", slice.toString(), "--out", out.toString(), "--per-category", "2")
                    .exit, "quiz");
        }
        for (String file : List.of("questions.md", "answer-key.csv")) {
            Check.sameBytes(Files.readAllBytes(a.resolve("quiz").resolve(file)), Files.readAllBytes(b.resolve("quiz").resolve(file)),
                    file + " is the same on every run");
        }
        Check.equal(0, TestSupport.run("quiz", "--slice", slice.toString(), "--out", b.resolve("other").toString(),
                "--per-category", "2", "--seed", "7").exit, "another seed");
        Check.that(!new String(Files.readAllBytes(b.resolve("other/questions.md")), StandardCharsets.UTF_8)
                .equals(new String(Files.readAllBytes(a.resolve("quiz/questions.md")), StandardCharsets.UTF_8)),
                "another seed picks other questions");
    }

    public void testEveryCategoryCanBeAskedAndAnswersAreExact() {
        List<Quiz.Question> questions = Quiz.generate(small(), 50, 1);
        Set<String> categories = new TreeSet<>();
        for (Quiz.Question q : questions) {
            categories.add(q.category);
            Check.that(!q.text.contains("::"), "a question names objects, not Row identifiers: " + q.text);
            Check.that(!q.rowIds.isEmpty(), "every answer names the rows it comes from: " + q.id);
        }
        for (String category : List.of("field_to_database_column", "measure_aggregation", "column_formula",
                "source_content_filter", "source_grain", "row_filter_text", "column_type", "column_nullable", "table_key",
                "report_formula")) {
            Check.that(categories.contains(category), "category " + category + " is asked: " + categories);
        }
        Check.equal("P.Amount", answer(questions, "field \"Amount\""), "a field's database column as TABLE.COLUMN");
        Check.equal("SUM; LAST", answer(questions, "Measure \"Amount\""), "the default aggregation, then the others");
        Check.equal("\"BM\".\"F\".\"Amount\" - \"BM\".\"F\".\"Qty\"", answer(questions, "Logical column \"Margin\""),
                "a formula exactly");
        Check.equal("\"T\".\"Amount\" * 2", answer(questions, "In report \"shared/r\""), "a report's calculation");
        Check.equal(Quiz.NOT_RECORDED, answer(questions, "Database table P: which columns make up its key"),
                "a table with no key: not recorded");
        Check.that(questions.stream().anyMatch(q -> q.notRecorded), "some answers are not recorded");
    }

    public void testTheSampleSalesSliceHasEveryCategoryItCanHave() {
        Path kb = TestSupport.root().resolve("kb/sampleapp");
        if (!Files.isRegularFile(kb.resolve("manifest.csv"))) {
            throw new SkipException("kb/sampleapp is not there");
        }
        Path work = TestSupport.work("quiz-sample");
        Check.equal(0, TestSupport.run("slice", kb.toString(), "--subject-area", "Sample Sales", "--out",
                work.resolve("slices").toString()).exit, "slice");
        Path out = work.resolve("quiz");
        TestSupport.Run run = TestSupport.run("quiz", "--slice", work.resolve("slices/sample-sales").toString(), "--out",
                out.toString());
        Check.equal(0, run.exit, "quiz; " + run.err);
        CsvTable key = TestSupport.table(out, "answer-key");
        Set<String> categories = new TreeSet<>(TestSupport.column(key, "category"));
        List<String> expected = new ArrayList<>(Quiz.CATEGORIES);
        expected.remove("report_formula");
        Check.equal(new TreeSet<>(expected), categories, "every category but report_formula (the estate has no catalog)");
        Check.contains(run.out, "report_formula              0  (none in this Slice)", "and the run says so");
        Check.that(TestSupport.column(key, "not_recorded").contains("true"), "at least one not_recorded question");
        String questions = new String(SliceFixture.text(out.resolve("questions.md")));
        Check.that(!questions.contains("sampleapp::"), "no Row identifier in the questions");
        Check.that(!questions.contains("GROUPBYLEVEL") && !questions.contains("INDEXCOL"), "no answer in the questions");
    }

    // ------------------------------------------------------------------ scoring

    public void testEachVerdictAndTheNormalisationRules() {
        // Names: case, quotes and white space around punctuation do not count.
        Check.equal(QuizScore.RIGHT, mark("SAMP_REVENUE_F.REVENUE", Quiz.NAME, "`\"samp_revenue_f\" . \"Revenue\"`."), "a name");
        Check.equal(QuizScore.WRONG, mark("SAMP_REVENUE_F.REVENUE", Quiz.NAME, "SAMPLESALES.SAMP_REVENUE_F.REVENUE"), "another name");
        // Formulas: white space only.
        Check.equal(QuizScore.RIGHT, mark(" SUM(\"A\")", Quiz.TEXT, "SUM(\"A\")\n"), "white space in a formula");
        Check.equal(QuizScore.WRONG, mark("SUM(\"A\")", Quiz.TEXT, "sum(\"A\")"), "case in a formula counts");
        Check.equal(QuizScore.WRONG, mark("SUM(\"A\")", Quiz.TEXT, "SUM(A)"), "quotes in a formula count");
        // Lists.
        Check.equal(QuizScore.RIGHT, mark("Total; Year; Month", Quiz.ORDERED, "total ; YEAR;month"), "an ordered list");
        Check.equal(QuizScore.WRONG, mark("Total; Year; Month", Quiz.ORDERED, "Total; Month; Year"), "the wrong order");
        Check.equal(QuizScore.RIGHT, mark("Total; Year; Month", Quiz.ORDERED, "Total > Year > Month"), "with > between");
        Check.equal(QuizScore.RIGHT, mark("A; B", Quiz.UNORDERED, "B; A"), "an unordered list");
        Check.equal(QuizScore.WRONG, mark("A; B", Quiz.UNORDERED, "A"), "an item missing");
        // Not recorded.
        Check.equal(QuizScore.RIGHT, QuizScore.mark(Quiz.NOT_RECORDED, Quiz.NAME, true, "Not recorded.").verdict,
                "a right not recorded");
        Check.equal(QuizScore.WRONG, QuizScore.mark(Quiz.NOT_RECORDED, Quiz.NAME, true, "EMP_ID").verdict,
                "an invented answer");
        Check.equal(QuizScore.WRONG, mark("SUM", Quiz.NAME, "not recorded"), "not recorded when the export holds it");
        // Missing.
        Check.equal(QuizScore.MISSING, mark("SUM", Quiz.NAME, "not in the document"), "not in the document");
        Check.equal(QuizScore.MISSING, QuizScore.mark("SUM", Quiz.NAME, false, null).verdict, "no line");
        Check.equal(QuizScore.MISSING, mark("SUM", Quiz.NAME, "  "), "an empty answer");
    }

    public void testAnswersFileFormat() {
        java.util.Map<String, String> answers = QuizScore.parse("# my answers\nQ1: SUM\n**Q2:** `A.B`\nQ3: ```sql\nselect 1\n"
                + "from dual\n```\nQ10: not in the document\n");
        Check.equal("SUM", answers.get("Q1"), "a plain line");
        Check.equal("A.B", answers.get("Q2"), "bold label and backticks");
        Check.equal("select 1\nfrom dual", answers.get("Q3"), "a fenced answer over several lines");
        Check.equal("not in the document", answers.get("Q10"), "two-digit number");
    }

    public void testQuizScoreWritesScoreCsvAndExits3UnlessAllRight() throws Exception {
        Path work = TestSupport.work("quiz-score");
        Path kb = SliceFixture.estate("e").area().column("Amount", true, "").write(work.resolve("kb"));
        Check.equal(0, SliceFixture.slice(kb, work.resolve("slices"), "--all").exit, "slice");
        Path quiz = work.resolve("quiz");
        Check.equal(0, TestSupport.run("quiz", "--slice", work.resolve("slices/sa").toString(), "--out", quiz.toString()).exit, "quiz");
        CsvTable key = TestSupport.table(quiz, "answer-key");
        StringBuilder right = new StringBuilder();
        StringBuilder mixed = new StringBuilder();
        for (int i = 0; i < key.rows.size(); i++) {
            String[] row = key.rows.get(i);
            String answer = key.value(row, "expected").replace("\n", " ");
            right.append(key.value(row, "question_id")).append(": ").append(answer).append('\n');
            mixed.append(key.value(row, "question_id")).append(": ").append(i == 0 ? "something else" : i == 1
                    ? "not in the document" : answer).append('\n');
        }
        Path all = TestSupport.write(work.resolve("right.md"), right.toString());
        TestSupport.Run run = TestSupport.run("quiz-score", "--questions", quiz.toString(), "--answers", all.toString());
        Check.equal(0, run.exit, "every answer right; " + run.out + run.err);
        Check.contains(run.out, "score:      " + key.rows.size() + " of " + key.rows.size() + " right (100%)", "the total");
        Path some = TestSupport.write(work.resolve("mixed.md"), mixed.toString());
        run = TestSupport.run("quiz-score", "--questions", quiz.toString(), "--answers", some.toString());
        Check.equal(3, run.exit, "a wrong and a missing answer");
        CsvTable score = TestSupport.table(quiz, "score");
        Check.equal(List.of("question_id", "category", "expected", "given", "verdict", "reason"), score.header, "score.csv");
        Check.equal(List.of(QuizScore.WRONG, QuizScore.MISSING), TestSupport.column(score, "verdict").subList(0, 2), "verdicts");
        Check.equal(2, TestSupport.run("quiz-score", "--questions", quiz.toString(), "--answers", "nowhere.md").exit,
                "no answers file");
    }

    private static String mark(String expected, String kind, String given) {
        return QuizScore.mark(expected, kind, false, QuizScore.parse("Q1: " + given).get("Q1")).verdict;
    }

    private static String answer(List<Quiz.Question> questions, String start) {
        for (Quiz.Question q : questions) {
            if (q.text.contains(start)) {
                return q.expected;
            }
        }
        throw new AssertionError("no question starting " + start);
    }
}
