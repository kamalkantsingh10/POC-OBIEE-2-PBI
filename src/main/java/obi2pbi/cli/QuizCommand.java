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
import obi2pbi.core.KbData;
import obi2pbi.core.Quiz;
import obi2pbi.in.kb.KbFolderReader;
import obi2pbi.in.kb.KbFormatException;
import obi2pbi.out.CsvWriter;

/**
 * {@code quiz --slice <folder> --out <folder> [--per-category N] [--seed S]}: the developer test of an as-is document
 * (docs/templates/as-is-template.md). Writes {@code questions.md}, which the answerer sees, and
 * {@code answer-key.csv}, which the answerer must not see.
 */
public final class QuizCommand implements Command {

    static final List<String> KEY_HEADER = List.of("question_id", "category", "question", "expected", "answer_kind",
            "row_ids", "not_recorded");
    static final int DEFAULT_PER_CATEGORY = 3;
    static final long DEFAULT_SEED = 1;

    @Override
    public String name() {
        return "quiz";
    }

    @Override
    public String summary() {
        return "generate the developer test of a Slice: questions, and a separate answer key";
    }

    @Override
    public String usage() {
        return "usage: java -jar obi2pbi.jar quiz --slice <slice-folder> --out <folder> [--per-category <n>] [--seed <s>]\n"
                + "\n"
                + "  --slice <folder>      a Slice written by slice, for example slices/my-estate/sales\n"
                + "  --out <folder>        where to write questions.md and answer-key.csv\n"
                + "  --per-category <n>    at most n questions per category (default " + DEFAULT_PER_CATEGORY + "; all when "
                + "fewer exist)\n"
                + "  --seed <s>            a whole number choosing which ones (default " + DEFAULT_SEED + ")\n"
                + "\n"
                + "Categories: " + String.join(", ", Quiz.CATEGORIES) + ".\n"
                + "questions.md holds only the numbered questions and how to answer; give it, and the document, to the\n"
                + "answerer. answer-key.csv holds the answers, taken from the Slice exactly, with the Row identifiers\n"
                + "they come from and not_recorded = true where the export does not hold the answer (the right answer\n"
                + "is then \"not recorded\"). Never give the key to the answerer. Score with quiz-score.\n"
                + "The same Slice, --per-category and --seed always give the same files.\n"
                + "\n"
                + "Exit codes: 0 written; 2 wrong usage or no Slice.\n";
    }

    @Override
    public int run(List<String> arguments, PrintStream out, PrintStream err) throws UsageException {
        String sliceArgument = null;
        String outArgument = null;
        int perCategory = DEFAULT_PER_CATEGORY;
        long seed = DEFAULT_SEED;
        for (int i = 0; i < arguments.size(); i++) {
            String argument = arguments.get(i);
            if (List.of("--slice", "--out", "--per-category", "--seed").contains(argument)) {
                if (i + 1 >= arguments.size()) {
                    throw new UsageException(argument + " needs a value", true);
                }
                String value = arguments.get(++i);
                try {
                    if (argument.equals("--slice")) {
                        sliceArgument = value;
                    } else if (argument.equals("--out")) {
                        outArgument = value;
                    } else if (argument.equals("--per-category")) {
                        perCategory = Integer.parseInt(value);
                        if (perCategory < 1) {
                            throw new NumberFormatException();
                        }
                    } else {
                        seed = Long.parseLong(value);
                    }
                } catch (NumberFormatException e) {
                    throw new UsageException(argument + " needs a whole number" + (argument.equals("--per-category")
                            ? " of at least 1" : "") + ", not '" + value + "'", true);
                }
            } else {
                throw new UsageException("unknown argument '" + argument + "'", true);
            }
        }
        if (sliceArgument == null || outArgument == null) {
            throw new UsageException("give --slice and --out", true);
        }
        KbData slice;
        Path folder;
        try {
            folder = Paths.get(outArgument);
            if (!Files.isDirectory(Paths.get(sliceArgument))) {
                throw new UsageException("the Slice folder " + sliceArgument + " was not found.", false);
            }
            slice = KbFolderReader.read(Paths.get(sliceArgument));
        } catch (InvalidPathException e) {
            throw new UsageException("not a usable path: " + e.getMessage(), true);
        } catch (KbFormatException e) {
            throw new UsageException(e.getMessage(), false);
        } catch (IOException e) {
            throw new UsageException("cannot read the Slice: " + e, false);
        }

        List<Quiz.Question> questions = Quiz.generate(slice, perCategory, seed);
        String about = slice.fact("cut_by").equals("tab") ? "tab \"" + slice.fact("tab") + "\""
                : "subject area \"" + slice.fact("subject_area") + "\"";
        StringBuilder text = new StringBuilder();
        text.append("# Developer test: ").append(about).append(" (estate ").append(slice.estate()).append(")\n\n");
        text.append("Answer every question from the document alone: do not open the Knowledge Base, the Slice, the "
                + "repository or the code.\n\n");
        text.append("Write the answers in a file of their own, one line per question, in this form:\n\n");
        text.append("```\nQ1: <answer>\nQ2: <answer>\n```\n\n");
        text.append("- Write `not in the document` when the document does not give the answer.\n");
        text.append("- Write `not recorded` when the document says the export does not hold it.\n");
        text.append("- Copy a formula or SQL text exactly as the document gives it; it may continue on the lines below "
                + "its `Q<n>:` line.\n");
        text.append("- Give a list as its items separated by semicolons, in the order the question asks for.\n\n");
        text.append(questions.size()).append(" questions.\n\n## Questions\n");
        List<String[]> key = new ArrayList<>();
        for (Quiz.Question question : questions) {
            text.append('\n').append(question.id).append(". ").append(question.text).append('\n');
            text.append("   Answer as: ").append(question.answerAs).append(".\n");
            key.add(new String[] {question.id, question.category, question.text, question.expected, question.kind,
                    String.join("\n", question.rowIds), Boolean.toString(question.notRecorded)});
        }
        try {
            Files.createDirectories(folder);
            Files.write(folder.resolve("questions.md"), text.toString().getBytes(StandardCharsets.UTF_8));
            CsvWriter.write(folder.resolve("answer-key.csv"), KEY_HEADER, key);
        } catch (IOException e) {
            throw new UsageException("cannot write to " + folder + ": " + e, false);
        }
        Map<String, int[]> counts = new LinkedHashMap<>();
        for (String category : Quiz.CATEGORIES) {
            counts.put(category, new int[2]);
        }
        int notRecorded = 0;
        for (Quiz.Question question : questions) {
            counts.get(question.category)[0]++;
            if (question.notRecorded) {
                counts.get(question.category)[1]++;
                notRecorded++;
            }
        }
        out.println("slice:      " + sliceArgument + " (" + about + ")");
        out.println("questions:  " + questions.size() + " (" + notRecorded + " whose right answer is \"not recorded\"); "
                + "at most " + perCategory + " per category, seed " + seed);
        for (Map.Entry<String, int[]> count : counts.entrySet()) {
            out.println(String.format("  %-26s %2d%s", count.getKey(), count.getValue()[0], count.getValue()[0] == 0
                    ? "  (none in this Slice)" : count.getValue()[1] == 0 ? "" : "  (" + count.getValue()[1] + " not recorded)"));
        }
        out.println("written:    " + folder.resolve("questions.md") + " (for the answerer)");
        out.println("            " + folder.resolve("answer-key.csv") + " (never for the answerer)");
        return OK;
    }
}
