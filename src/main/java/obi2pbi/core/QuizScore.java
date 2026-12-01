package obi2pbi.core;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Marks the answers to a developer test against its key (the {@code quiz-score} command): right, wrong or
 * missing. No I/O.
 *
 * <p><b>Answers.</b> One line per question, {@code Q<n>: <answer>}; lines that follow without a {@code Q<n>:} of their
 * own continue the answer (for a long SQL text). An answer wrapped in backticks or a code fence is taken without
 * them. {@code not in the document} (or an empty answer, or no line) is missing; {@code not recorded} says the
 * export does not hold the answer.
 *
 * <p><b>Comparing.</b> A name ({@value Quiz#NAME}): letter case, quotation marks and runs of white space are ignored,
 * and so is white space around {@code . = ; : ( ) ,}, and one full stop at the end. A formula or SQL text
 * ({@value Quiz#TEXT}): only runs of white space are collapsed; letter case and quotation marks count. A list: items
 * separated by semicolons (or, when there is none, by {@code >} or commas), each compared as a name; for
 * {@value Quiz#ORDERED} in order, for {@value Quiz#UNORDERED} as a set. A question whose key is
 * {@code not recorded} is right only when the answer is {@code not recorded}; any other answer to it is wrong, since
 * the export does not hold one.
 */
public final class QuizScore {

    public static final String RIGHT = "right";
    public static final String WRONG = "wrong";
    public static final String MISSING = "missing";

    private static final Pattern QUESTION_LINE = Pattern.compile(
            "^\\s*\\**\\s*(Q[0-9]+)\\s*(?:\\*\\*)?\\s*[:.)]\\s*(?:\\*\\*)?\\s?(.*)$");

    /** A verdict and its reason. */
    public static final class Verdict {
        public final String verdict;
        public final String reason;

        Verdict(String verdict, String reason) {
            this.verdict = verdict;
            this.reason = reason;
        }
    }

    private QuizScore() {
    }

    /** The answers of a markdown answers file, question id to answer, in file order. */
    public static Map<String, String> parse(String text) {
        Map<String, String> answers = new LinkedHashMap<>();
        String current = null;
        StringBuilder answer = new StringBuilder();
        for (String line : text.replace("\r\n", "\n").split("\n", -1)) {
            Matcher match = QUESTION_LINE.matcher(line);
            if (match.matches()) {
                if (current != null) {
                    answers.put(current, answer.toString());
                }
                current = match.group(1);
                answer.setLength(0);
                answer.append(match.group(2));
            } else if (current != null) {
                answer.append('\n').append(line);
            }
        }
        if (current != null) {
            answers.put(current, answer.toString());
        }
        answers.replaceAll((id, value) -> unwrap(value));
        return answers;
    }

    /** Without surrounding white space, code fences and backticks. */
    static String unwrap(String answer) {
        String value = answer.strip();
        if (value.startsWith("```")) {
            int firstLine = value.indexOf('\n');
            value = firstLine < 0 ? value.substring(3) : value.substring(firstLine + 1);
            if (value.endsWith("```")) {
                value = value.substring(0, value.length() - 3);
            }
            value = value.strip();
        }
        while (value.length() >= 2 && value.startsWith("`") && value.endsWith("`")) {
            value = value.substring(1, value.length() - 1).strip();
        }
        return value;
    }

    /** Marks one answer; {@code given} null when the answers file has no line for the question. */
    public static Verdict mark(String expected, String kind, boolean notRecorded, String given) {
        if (given == null || given.isBlank() || name(given).equals("not in the document")) {
            return new Verdict(MISSING, given == null ? "no answer line" : "answered as not in the document");
        }
        boolean saysNotRecorded = name(given).startsWith(Quiz.NOT_RECORDED);
        if (notRecorded) {
            return saysNotRecorded ? new Verdict(RIGHT, "the export does not hold it, and the answer says so")
                    : new Verdict(WRONG, "the export does not hold this; the answer gives a value it cannot have come from");
        }
        if (saysNotRecorded && !kind.equals(Quiz.ORDERED) && !kind.equals(Quiz.UNORDERED)) {
            return new Verdict(WRONG, "the export holds it; the answer says not recorded");
        }
        switch (kind) {
            case Quiz.TEXT:
                return text(expected).equals(text(given)) ? new Verdict(RIGHT, "same text, white space aside")
                        : new Verdict(WRONG, "the text differs (only runs of white space are ignored)");
            case Quiz.ORDERED:
            case Quiz.UNORDERED: {
                List<String> want = items(expected);
                List<String> have = items(given);
                if (kind.equals(Quiz.UNORDERED)) {
                    want.sort(null);
                    have.sort(null);
                }
                if (want.equals(have)) {
                    return new Verdict(RIGHT, "the same " + want.size() + " item(s)"
                            + (kind.equals(Quiz.ORDERED) ? " in the same order" : ""));
                }
                if (want.size() != have.size()) {
                    return new Verdict(WRONG, want.size() + " item(s) expected, " + have.size() + " given");
                }
                List<String> sortedWant = new ArrayList<>(want);
                List<String> sortedHave = new ArrayList<>(have);
                sortedWant.sort(null);
                sortedHave.sort(null);
                return new Verdict(WRONG, sortedWant.equals(sortedHave) ? "the right items in the wrong order"
                        : "the items differ");
            }
            default:
                return name(expected).equals(name(given)) ? new Verdict(RIGHT, "same name, case and quotes aside")
                        : new Verdict(WRONG, "the name differs");
        }
    }

    /** A name for comparing: lower case, no quotation marks, no white space around punctuation, one space for a run. */
    public static String name(String value) {
        String text = value.toLowerCase(Locale.ROOT).replaceAll("[\"'`‘’“”]", "");
        text = text.replaceAll("\\s+", " ").trim();
        text = text.replaceAll("\\s*([.=;:(),])\\s*", "$1");
        if (text.endsWith(".") && text.length() > 1) {
            text = text.substring(0, text.length() - 1);
        }
        return text;
    }

    /** A formula or SQL text for comparing: runs of white space as one space, trimmed. */
    public static String text(String value) {
        return value.replaceAll("\\s+", " ").trim();
    }

    /** List items, each as a name. */
    static List<String> items(String value) {
        String separator = value.contains(";") ? ";" : value.contains(">") ? ">" : ",";
        List<String> items = new ArrayList<>();
        for (String item : value.split(Pattern.quote(separator), -1)) {
            String normal = name(item);
            if (!normal.isEmpty()) {
                items.add(normal);
            }
        }
        return items;
    }

    /** Counts per category: {right, wrong, missing}. */
    public static Map<String, int[]> tally(List<String[]> scored, int categoryColumn, int verdictColumn) {
        Map<String, int[]> counts = new TreeMap<>(Text.CODE_POINT_ORDER);
        for (String[] row : scored) {
            int[] count = counts.computeIfAbsent(row[categoryColumn], k -> new int[3]);
            String verdict = row[verdictColumn];
            count[verdict.equals(RIGHT) ? 0 : verdict.equals(WRONG) ? 1 : 2]++;
        }
        return counts;
    }
}
