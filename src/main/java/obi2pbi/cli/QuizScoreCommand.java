package obi2pbi.cli;

import java.io.IOException;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.InvalidPathException;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import obi2pbi.core.QuizScore;
import obi2pbi.in.kb.CsvReader;
import obi2pbi.in.kb.CsvTable;
import obi2pbi.out.CsvWriter;

/**
 * {@code quiz-score --questions <folder> --answers <file>}: marks a developer test's answers against its key and
 * writes {@code <folder>/score.csv}.
 */
public final class QuizScoreCommand implements Command {

    static final List<String> SCORE_HEADER = List.of("question_id", "category", "expected", "given", "verdict", "reason");
    private static final int SHOWN = 40;

    @Override
    public String name() {
        return "quiz-score";
    }

    @Override
    public String summary() {
        return "mark the answers to a developer test: right, wrong or missing";
    }

    @Override
    public String usage() {
        return "usage: java -jar obi2pbi.jar quiz-score --questions <folder> --answers <answers-file>\n"
                + "\n"
                + "  --questions <folder>    the folder quiz wrote (it holds answer-key.csv)\n"
                + "  --answers <file>        the answers: markdown with one line per question, Q<n>: <answer>\n"
                + "                          (\"not in the document\" when the document does not say; \"not recorded\"\n"
                + "                          when it says the export does not hold it); or a CSV file with the\n"
                + "                          columns question_id and answer\n"
                + "\n"
                + "Names are compared ignoring letter case, quotation marks and white space; formulas and SQL ignoring\n"
                + "runs of white space only; lists item by item, in order where order matters. Writes\n"
                + "<folder>/score.csv (question_id, category, expected, given, verdict, reason) and prints the count\n"
                + "per category. docs/skill-conventions.md, section 11, has the rules.\n"
                + "\n"
                + "Exit codes: 0 every answer right (a right \"not recorded\" counts); 3 a wrong or missing answer;\n"
                + "2 wrong usage or a missing file.\n";
    }

    @Override
    public int run(List<String> arguments, PrintStream out, PrintStream err) throws UsageException {
        String questionsArgument = null;
        String answersArgument = null;
        for (int i = 0; i < arguments.size(); i++) {
            String argument = arguments.get(i);
            if (argument.equals("--questions") || argument.equals("--answers")) {
                if (i + 1 >= arguments.size()) {
                    throw new UsageException(argument + " needs a value", true);
                }
                if (argument.equals("--questions")) {
                    questionsArgument = arguments.get(++i);
                } else {
                    answersArgument = arguments.get(++i);
                }
            } else {
                throw new UsageException("unknown argument '" + argument + "'", true);
            }
        }
        if (questionsArgument == null || answersArgument == null) {
            throw new UsageException("give --questions and --answers", true);
        }
        Path folder;
        CsvTable key;
        Map<String, String> answers = new LinkedHashMap<>();
        try {
            folder = Paths.get(questionsArgument);
            Path keyFile = folder.resolve("answer-key.csv");
            Path answersFile = Paths.get(answersArgument);
            if (!Files.isRegularFile(keyFile)) {
                throw new UsageException(questionsArgument + " has no answer-key.csv; run quiz first.", false);
            }
            if (!Files.isRegularFile(answersFile)) {
                throw new UsageException("the answers file " + answersArgument + " was not found.", false);
            }
            key = CsvReader.read(keyFile);
            for (String column : QuizCommand.KEY_HEADER) {
                if (key.indexOf(column) < 0) {
                    throw new UsageException(keyFile + " has no column " + column + "; run quiz again.", false);
                }
            }
            if (answersArgument.toLowerCase(java.util.Locale.ROOT).endsWith(".csv")) {
                CsvTable table = CsvReader.read(answersFile);
                if (table.indexOf("question_id") < 0 || table.indexOf("answer") < 0) {
                    throw new UsageException(answersArgument + " needs the columns question_id and answer.", false);
                }
                for (String[] row : table.rows) {
                    answers.put(table.value(row, "question_id").trim(), table.value(row, "answer"));
                }
            } else {
                answers = QuizScore.parse(new String(Files.readAllBytes(answersFile), StandardCharsets.UTF_8));
            }
        } catch (InvalidPathException e) {
            throw new UsageException("not a usable path: " + e.getMessage(), true);
        } catch (IOException e) {
            throw new UsageException("cannot read the inputs: " + e.getMessage(), false);
        }

        List<String[]> scored = new ArrayList<>();
        for (String[] row : key.rows) {
            String id = key.value(row, "question_id");
            String given = answers.get(id);
            QuizScore.Verdict verdict = QuizScore.mark(key.value(row, "expected"), key.value(row, "answer_kind"),
                    key.value(row, "not_recorded").equals("true"), given);
            scored.add(new String[] {id, key.value(row, "category"), key.value(row, "expected"), given == null ? "" : given,
                    verdict.verdict, verdict.reason});
        }
        List<String> unknown = new ArrayList<>();
        for (String id : answers.keySet()) {
            boolean known = false;
            for (String[] row : key.rows) {
                known |= key.value(row, "question_id").equals(id);
            }
            if (!known) {
                unknown.add(id);
            }
        }
        try {
            CsvWriter.write(folder.resolve("score.csv"), SCORE_HEADER, scored);
        } catch (IOException e) {
            throw new UsageException("cannot write " + folder.resolve("score.csv") + ": " + e, false);
        }
        int[] total = new int[3];
        out.println(String.format("%-26s %5s %5s %7s %5s", "category", "right", "wrong", "missing", "of"));
        for (Map.Entry<String, int[]> count : QuizScore.tally(scored, 1, 4).entrySet()) {
            int[] c = count.getValue();
            out.println(String.format("%-26s %5d %5d %7d %5d", count.getKey(), c[0], c[1], c[2], c[0] + c[1] + c[2]));
            for (int i = 0; i < 3; i++) {
                total[i] += c[i];
            }
        }
        int all = total[0] + total[1] + total[2];
        out.println(String.format("%-26s %5d %5d %7d %5d", "total", total[0], total[1], total[2], all));
        out.println("score:      " + total[0] + " of " + all + " right" + (all == 0 ? "" : " ("
                + Math.round(100.0 * total[0] / all) + "%)") + "  -> " + folder.resolve("score.csv"));
        int shown = 0;
        for (String[] row : scored) {
            if (!row[4].equals(QuizScore.RIGHT) && shown++ < SHOWN) {
                out.println(String.format("  %-5s %-26s %-8s %s", row[0], row[1], row[4], row[5]));
            }
        }
        if (!unknown.isEmpty()) {
            out.println("note:       answers to questions the key does not have, not scored: " + String.join(", ", unknown));
        }
        return total[0] == all ? OK : PROBLEMS_FOUND;
    }
}
