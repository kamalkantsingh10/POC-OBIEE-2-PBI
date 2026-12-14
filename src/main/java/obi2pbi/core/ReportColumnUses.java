package obi2pbi.core;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * The table {@code report_column_uses}: every reference to a presentation column inside a text of the
 * catalog, wherever it stands: a report column's formula (a calculation as well as a plain reference), a
 * filter expression of a report or of a saved filter, a report's prompt. {@link ReportLineage} links a report
 * column only when its formula is nothing but {@code "Table"."Column"}; the columns inside a calculation can
 * be found only by reading the text, and reading a formula is the extractor's work (Architecture AD-29). So
 * the extractor reads it once ({@link ColumnReferences}) and writes one row for each reference.
 *
 * <p>Which texts are read:
 * <ul>
 * <li>{@code analysis_columns.formula}. A binned column's formula is several texts written one after the
 * other with the bin values between them, so there two quotes in a row close one name and open the next,
 * and an apostrophe is an ordinary character;</li>
 * <li>{@code analysis_filters.expr_text}, for the filters of reports and of saved filters, except an
 * expression that is a literal value ({@code xsd:...}, {@code sawx:untypedLiteral}) or a variable
 * ({@code sawx:variable}): such a value is not written in the formula language, and a quote in it is part
 * of the value. A dashboard prompt row has no text;</li>
 * <li>{@code analysis_prompts.column_formula}.</li>
 * </ul>
 * {@code saved_filters.expr_text} is not read: it is the own text of the saved filter's outermost
 * expression, which is also the first {@code analysis_filters} row of the saved filter, and reading both
 * would count each reference twice.
 *
 * <p>Where the subject area comes from, in this order: the reference itself when it has three parts; the
 * criteria block of the text (a column's own block; for a filter, the block it is written in; for a prompt,
 * the report's first block); nothing, for a saved filter, whose own subject area attribute is not read
 * (see {@code SavedFilterReader}). A reference is then matched as {@link ReportLineage} matches a plain one
 * ({@link PresentationIndex}): names exactly as written, failing that without regard to letter case,
 * failing both by alias ({@code alias}); when more than one presentation column fits, the row says
 * {@code ambiguous} and names none.
 *
 * <p>A text whose quoted name, string literal or comment is never closed keeps the rows of the references
 * before the break, and gives one row in {@code errors} (kind {@code unreadable}): the references after it
 * should have been read and were not. Such an error is not counted in {@code coverage}: the object itself
 * was read.
 */
public final class ReportColumnUses {

    public static final String TABLE = "report_column_uses";

    /** A presentation column has these names exactly as written. */
    public static final String EXACT = ReportLineageRow.EXACT;
    /** A presentation column has these names once letter case is ignored. */
    public static final String CASE_NORMALISED = ReportLineageRow.CASE_NORMALISED;
    /** A presentation column has these names when the repository's aliases count (Story 10.3). */
    public static final String ALIAS = ReportLineageRow.ALIAS;
    /** No presentation column has these names, or no subject area is known, or the reference has four parts or more. */
    public static final String UNRESOLVED = ReportLineageRow.UNRESOLVED;
    /** The reference names a column of an uploaded dataset, which was never in the repository. */
    public static final String OUTSIDE_SEMANTIC_MODEL = ReportLineageRow.OUTSIDE_SEMANTIC_MODEL;

    public static final String ANALYSIS_COLUMNS = "analysis_columns";
    public static final String ANALYSIS_FILTERS = "analysis_filters";
    public static final String ANALYSIS_PROMPTS = "analysis_prompts";

    private static final String BINNED = "sawx:binned";
    private static final String UPLOADED_DATASET = "XSA(";

    private ReportColumnUses() {
    }

    /**
     * Replaces {@code estate.reportColumnUses} with one row for each reference in each text, and adds one
     * error for each text that could not be read to its end. Run after both halves are merged. Running it
     * twice gives the same rows; the errors are added again, so it is run once per extraction.
     */
    public static void resolve(Estate estate) {
        estate.reportColumnUses.clear();
        if (estate.analysisColumns.isEmpty() && estate.analysisFilters.isEmpty() && estate.analysisPrompts.isEmpty()) {
            return;
        }
        PresentationIndex index = new PresentationIndex(estate);
        Map<String, AnalysisCriteria> criteria = new HashMap<>();
        // A filter of a report is numbered <report>#f<block>.<n>: the prefix names its criteria block.
        Map<String, AnalysisCriteria> blockOfFilterPrefix = new HashMap<>();
        Map<String, AnalysisCriteria> firstBlockOf = new HashMap<>();
        for (AnalysisCriteria block : estate.analysisCriteria) {
            criteria.put(block.rowId, block);
            blockOfFilterPrefix.put(block.analysisId + "#f" + block.position + ".", block);
            if (block.position == 0) {
                firstBlockOf.put(block.analysisId, block);
            }
        }

        for (AnalysisColumn column : estate.analysisColumns) {
            read(estate, index, ANALYSIS_COLUMNS, column.rowId, column.rpdId, "formula", column.formula,
                    !BINNED.equals(column.formulaType), column.analysisId, criteria.get(column.criteriaId),
                    column.criteriaId, "");
        }
        for (AnalysisFilter filter : estate.analysisFilters) {
            if (isLiteral(filter.exprType) || filter.exprText.isEmpty()) {
                continue;
            }
            if (AnalysisFilter.SCOPE_ANALYSIS.equals(filter.scope)) {
                int dot = filter.rowId.lastIndexOf('.');
                AnalysisCriteria block = dot < 0 ? null : blockOfFilterPrefix.get(filter.rowId.substring(0, dot + 1));
                read(estate, index, ANALYSIS_FILTERS, filter.rowId, filter.rpdId, "expr_text", filter.exprText, true,
                        filter.ownerId, block, block == null ? "" : block.rowId, "");
            } else if (AnalysisFilter.SCOPE_SAVED_FILTER.equals(filter.scope)) {
                read(estate, index, ANALYSIS_FILTERS, filter.rowId, filter.rpdId, "expr_text", filter.exprText, true,
                        "", null, "", filter.ownerId);
            }
        }
        for (AnalysisPrompt prompt : estate.analysisPrompts) {
            AnalysisCriteria block = firstBlockOf.get(prompt.analysisId);
            read(estate, index, ANALYSIS_PROMPTS, prompt.rowId, prompt.rpdId, "column_formula", prompt.columnFormula,
                    true, prompt.analysisId, block, block == null ? "" : block.rowId, "");
        }
    }

    /** True for a filter expression that is a value, not a text in the formula language. */
    static boolean isLiteral(String exprType) {
        return exprType.startsWith("xsd:") || exprType.equals("sawx:untypedLiteral")
                || exprType.equals("sawx:variable");
    }

    private static void read(Estate estate, PresentationIndex index, String ownerTable, String ownerId, String rpdId,
            String column, String text, boolean oneText, String analysisId, AnalysisCriteria block, String criteriaId,
            String savedFilterId) {
        if (text == null || text.isEmpty()) {
            return;
        }
        ColumnReferences.Scan scan = ColumnReferences.scan(text, oneText);
        if (scan.brokenAt >= 0) {
            estate.errors.add(new ExtractionError(rpdId, ExtractionError.UNREADABLE, ownerId, ownerTable,
                    "The " + scan.broken + " that starts at character " + scan.brokenAt + " of " + column
                            + " is never closed; the column references after it were not looked for, and "
                            + TABLE + " has no rows for them."));
        }
        String stated = block == null ? "" : block.subjectArea;
        int n = 0;
        for (ColumnReferences.Reference reference : scan.references) {
            estate.reportColumnUses.add(use(index, ownerTable, ownerId, rpdId, column, n++, reference, stated,
                    analysisId, criteriaId, savedFilterId));
        }
    }

    private static ReportColumnUse use(PresentationIndex index, String ownerTable, String ownerId, String rpdId,
            String column, int position, ColumnReferences.Reference reference, String stated, String analysisId,
            String criteriaId, String savedFilterId) {
        String rowId = ownerId + "#" + column + "#use" + position;
        List<String> parts = reference.parts;
        String writtenArea = "";
        String table = "";
        String name = "";
        String from;
        String areaName;
        if (!reference.dataset.isEmpty()) {
            if (parts.size() == 2) {
                table = parts.get(0);
                name = parts.get(1);
            }
            return new ReportColumnUse(rowId, rpdId, ownerTable, ownerId, column, position, reference.text,
                    reference.dataset, table, name, analysisId, criteriaId, savedFilterId,
                    ReportColumnUse.FROM_REFERENCE, "", "", OUTSIDE_SEMANTIC_MODEL);
        }
        if (parts.size() == 3) {
            writtenArea = parts.get(0);
            table = parts.get(1);
            name = parts.get(2);
            from = ReportColumnUse.FROM_REFERENCE;
            areaName = writtenArea;
        } else if (parts.size() == 2) {
            table = parts.get(0);
            name = parts.get(1);
            areaName = ReportLineage.stripQuotes(stated);
            from = areaName.isEmpty() ? ReportColumnUse.FROM_NOTHING : ReportColumnUse.FROM_CRITERIA_BLOCK;
        } else {
            // Four parts or more: no form of a column reference has them. The text says what was written.
            return new ReportColumnUse(rowId, rpdId, ownerTable, ownerId, column, position, reference.text,
                    "", "", "", analysisId, criteriaId, savedFilterId, ReportColumnUse.FROM_NOTHING, "", "",
                    UNRESOLVED);
        }
        if (from.equals(ReportColumnUse.FROM_CRITERIA_BLOCK) && stated.startsWith(UPLOADED_DATASET)) {
            // The block's query is over an uploaded dataset: its columns were never in the repository.
            return new ReportColumnUse(rowId, rpdId, ownerTable, ownerId, column, position, reference.text,
                    "", table, name, analysisId, criteriaId, savedFilterId, from, "", "", OUTSIDE_SEMANTIC_MODEL);
        }
        String areaId = areaName.isEmpty() ? "" : index.areaId(rpdId, areaName);
        String presentationId = "";
        String resolution = UNRESOLVED;
        if (!areaName.isEmpty()) {
            presentationId = index.exact(rpdId, areaName, table, name);
            if (!presentationId.isEmpty()) {
                resolution = EXACT;
                if (index.severalExact(rpdId, areaName, table, name)) {
                    presentationId = "";
                    resolution = ReportColumnUse.AMBIGUOUS;
                }
            } else {
                presentationId = index.folded(rpdId, areaName, table, name);
                if (!presentationId.isEmpty()) {
                    resolution = CASE_NORMALISED;
                    if (index.severalFolded(rpdId, areaName, table, name)) {
                        presentationId = "";
                        resolution = ReportColumnUse.AMBIGUOUS;
                    }
                } else {
                    // Story 10.3: by alias, only when no name fits.
                    java.util.Set<String> byAlias = index.byAlias(rpdId, areaName, table, name);
                    if (byAlias.size() == 1) {
                        presentationId = byAlias.iterator().next();
                        resolution = ALIAS;
                    } else if (byAlias.size() > 1) {
                        resolution = ReportColumnUse.AMBIGUOUS;
                    }
                }
            }
        }
        return new ReportColumnUse(rowId, rpdId, ownerTable, ownerId, column, position, reference.text, writtenArea,
                table, name, analysisId, criteriaId, savedFilterId, from, areaId, presentationId, resolution);
    }

    /** The rows as {@code report_column_uses.csv} holds them, in the order of the columns in the schema. */
    public static List<String[]> rows(Estate estate) {
        List<String[]> rows = new ArrayList<>();
        for (ReportColumnUse u : estate.reportColumnUses) {
            rows.add(new String[] {u.rowId, u.rpdId, u.ownerTable, u.ownerId, u.column, Integer.toString(u.position),
                    u.referenceText, u.writtenSubjectArea, u.writtenTable, u.writtenColumn, u.analysisId, u.criteriaId,
                    u.savedFilterId, u.subjectAreaFrom, u.subjectAreaId, u.presentationColumnId, u.resolution});
        }
        return rows;
    }
}
