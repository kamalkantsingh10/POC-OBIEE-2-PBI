package obi2pbi.core;

import java.util.ArrayList;
import java.util.List;

/**
 * Finds the column references a text of the catalog writes: {@code "Table"."Column"},
 * {@code "Subject Area"."Table"."Column"} and {@code XSA('user'.'dataset')."Columns"."Column"}, wherever they
 * stand in a formula, a filter expression or a prompt.
 *
 * <p>The text is cut into tokens first, and references are read from the tokens, so that a name inside a
 * string literal or a comment is never taken for a reference. What a token is:
 * <ul>
 * <li>a quoted name, {@code "..."}; {@code ""} inside it is one double quote;</li>
 * <li>a string literal, {@code '...'}; {@code ''} inside it is one apostrophe. Nothing inside it is read;</li>
 * <li>a comment, {@code /* ... *}{@code /}, which is passed over. {@code --} is <b>not</b> a comment here: in a
 * formula it is also two minus signs, and reading it as a comment would hide every reference after it;</li>
 * <li>a word (a function name, a keyword, a number, an unquoted name), a dot, a bracket, or any other
 * character.</li>
 * </ul>
 *
 * <p>A reference is a run of quoted names joined by dots, with any white space around the dots. What is not
 * a reference:
 * <ul>
 * <li>one quoted name with no dot ({@code "Amount"}): it can be another column of the same report or a level,
 * and nothing in the text says which;</li>
 * <li>a run that follows an unquoted name and a dot ({@code NQ_SESSION."X"}, {@code Measures."Count"}): an
 * unquoted name is never part of a reference, and the first of these is a variable;</li>
 * <li>a run directly inside {@code VALUEOF(}: a variable;</li>
 * <li>a run followed by a dot and an unquoted name ({@code "Time"."Time Hierarchy".Month}): a level of a
 * hierarchy, not a column;</li>
 * <li>a run that follows a closing bracket and a dot, unless the bracket closes {@code XSA(}.</li>
 * </ul>
 * A presentation variable, {@code @{name}{default}}, is not a reference; a reference written as its default
 * value is read like any other, because it is what the formula uses when the variable is not set.
 *
 * <p>A quoted name, a string literal or a comment that is not closed ends the reading: the references before
 * it are kept, and {@link Scan#brokenAt} says where it started.
 */
public final class ColumnReferences {

    /** How a reference to an uploaded dataset starts. Letter case matters, as in {@link ReportLineage}. */
    private static final String UPLOADED_DATASET = "XSA";
    private static final String VARIABLE_CALL = "VALUEOF";

    private static final int QUOTED = 0;
    private static final int WORD = 1;
    private static final int DOT = 2;
    private static final int OPEN = 3;
    private static final int CLOSE = 4;
    private static final int OTHER = 5;

    private ColumnReferences() {
    }

    /** One reference, as the text writes it. */
    public static final class Reference {
        /** Where the reference starts in the text, counted in characters from 0. */
        public final int start;
        /** The reference exactly as written, white space around the dots included. */
        public final String text;
        /** The quoted names in order, without their quotes, {@code ""} read as one quote. */
        public final List<String> parts;
        /** For a reference to an uploaded dataset: {@code XSA(...)} as written; otherwise empty. */
        public final String dataset;

        Reference(int start, String text, List<String> parts, String dataset) {
            this.start = start;
            this.text = text;
            this.parts = List.copyOf(parts);
            this.dataset = dataset;
        }
    }

    /** What reading one text gave. */
    public static final class Scan {
        /** The references in the order of the text, repeats included. */
        public final List<Reference> references;
        /** Where the quoted name, string literal or comment that is never closed starts; -1 when all was read. */
        public final int brokenAt;
        /** What was not closed: {@code quoted name}, {@code string literal} or {@code comment}; empty when all was read. */
        public final String broken;

        Scan(List<Reference> references, int brokenAt, String broken) {
            this.references = references;
            this.brokenAt = brokenAt;
            this.broken = broken;
        }
    }

    /** Reads a text in which {@code ""} inside a quoted name is one double quote. */
    public static Scan scan(String text) {
        return scan(text, true);
    }

    /**
     * @param oneText false for a text that is several texts written one after the other with nothing in
     *                between, and values between them that are not quoted (the formula cell of a binned report
     *                column): there a quote that directly follows a closing quote opens the next name, and an
     *                apostrophe is an ordinary character, because a value such as {@code Men's} stands as it is
     */
    public static Scan scan(String text, boolean oneText) {
        boolean doubledQuoteIsOne = oneText;
        Tokens tokens = new Tokens();
        int n = text.length();
        int brokenAt = -1;
        String broken = "";
        List<Integer> open = new ArrayList<>();
        int i = 0;
        while (i < n) {
            char c = text.charAt(i);
            if (Text.isWhitespace(c)) {
                i++;
            } else if (c == '/' && i + 1 < n && text.charAt(i + 1) == '*') {
                int close = text.indexOf("*/", i + 2);
                if (close < 0) {
                    brokenAt = i;
                    broken = "comment";
                    break;
                }
                i = close + 2;
            } else if (c == '\'' && oneText) {
                int j = i + 1;
                boolean closed = false;
                while (j < n) {
                    if (text.charAt(j) == '\'') {
                        if (j + 1 < n && text.charAt(j + 1) == '\'') {
                            j += 2;
                            continue;
                        }
                        closed = true;
                        break;
                    }
                    j++;
                }
                if (!closed) {
                    brokenAt = i;
                    broken = "string literal";
                    break;
                }
                tokens.add(OTHER, i, j + 1, null);
                i = j + 1;
            } else if (c == '"') {
                StringBuilder name = new StringBuilder();
                int j = i + 1;
                boolean closed = false;
                while (j < n) {
                    char d = text.charAt(j);
                    if (d == '"') {
                        if (doubledQuoteIsOne && j + 1 < n && text.charAt(j + 1) == '"') {
                            name.append('"');
                            j += 2;
                            continue;
                        }
                        closed = true;
                        break;
                    }
                    name.append(d);
                    j++;
                }
                if (!closed) {
                    brokenAt = i;
                    broken = "quoted name";
                    break;
                }
                // A name of no characters is not a name; it still parts what stands on either side of it.
                tokens.add(name.length() == 0 ? OTHER : QUOTED, i, j + 1, name.toString());
                i = j + 1;
            } else if (c == '.') {
                tokens.add(DOT, i, i + 1, null);
                i++;
            } else if (c == '(') {
                open.add(tokens.size());
                tokens.add(OPEN, i, i + 1, null);
                i++;
            } else if (c == ')') {
                int match = open.isEmpty() ? -1 : open.remove(open.size() - 1);
                tokens.add(CLOSE, i, i + 1, null);
                tokens.match.set(tokens.size() - 1, match);
                i++;
            } else if (isWordCharacter(c)) {
                int j = i + 1;
                while (j < n && isWordCharacter(text.charAt(j))) {
                    j++;
                }
                tokens.add(WORD, i, j, text.substring(i, j));
                i = j;
            } else {
                tokens.add(OTHER, i, i + 1, null);
                i++;
            }
        }
        return new Scan(references(text, tokens), brokenAt, broken);
    }

    private static List<Reference> references(String text, Tokens tokens) {
        List<Reference> found = new ArrayList<>();
        int t = 0;
        while (t < tokens.size()) {
            if (tokens.type(t) != QUOTED) {
                t++;
                continue;
            }
            List<String> parts = new ArrayList<>(3);
            parts.add(tokens.name.get(t));
            int last = t;
            while (tokens.type(last + 1) == DOT && tokens.type(last + 2) == QUOTED) {
                last += 2;
                parts.add(tokens.name.get(last));
            }
            boolean levelOfHierarchy = tokens.type(last + 1) == DOT && tokens.type(last + 2) == WORD;
            int start = tokens.start.get(t);
            String dataset = "";
            boolean qualified = false;
            if (tokens.type(t - 1) == DOT) {
                int before = tokens.type(t - 2);
                if (before == CLOSE) {
                    int opened = tokens.match.get(t - 2);
                    if (opened > 0 && tokens.type(opened - 1) == WORD
                            && tokens.name.get(opened - 1).equals(UPLOADED_DATASET)) {
                        start = tokens.start.get(opened - 1);
                        dataset = text.substring(start, tokens.end.get(t - 2));
                    } else {
                        qualified = true;
                    }
                } else if (before == WORD) {
                    qualified = true;
                }
            } else if (tokens.type(t - 1) == OPEN && tokens.type(t - 2) == WORD
                    && tokens.name.get(t - 2).equalsIgnoreCase(VARIABLE_CALL)) {
                qualified = true;
            }
            boolean isReference = !dataset.isEmpty() || (!qualified && !levelOfHierarchy && parts.size() > 1);
            if (isReference) {
                found.add(new Reference(start, text.substring(start, tokens.end.get(last)), parts, dataset));
            }
            t = last + 1;
        }
        return found;
    }

    /** A character of an unquoted name, a keyword or a number. */
    private static boolean isWordCharacter(char c) {
        return c == '_' || c == '$' || Character.isLetterOrDigit(c);
    }

    /** The tokens of one text, as parallel lists; asking for a token outside the text gives no type. */
    private static final class Tokens {
        final List<Integer> types = new ArrayList<>();
        final List<Integer> start = new ArrayList<>();
        final List<Integer> end = new ArrayList<>();
        final List<String> name = new ArrayList<>();
        /** For a closing bracket, the token of the bracket it closes, or -1. */
        final List<Integer> match = new ArrayList<>();

        void add(int type, int from, int to, String text) {
            types.add(type);
            start.add(from);
            end.add(to);
            name.add(text);
            match.add(-1);
        }

        int size() {
            return types.size();
        }

        int type(int index) {
            return index < 0 || index >= types.size() ? -1 : types.get(index);
        }
    }
}
