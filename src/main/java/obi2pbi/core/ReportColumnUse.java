package obi2pbi.core;

/**
 * One reference to a column inside a text of the catalog: where it stands, how it is written, and the
 * presentation column of the repository it names, or the reason there is none. See {@link ReportColumnUses}.
 */
public final class ReportColumnUse implements Row {

    /** Two presentation columns fit the names and nothing says which is meant. */
    public static final String AMBIGUOUS = ReportLineageRow.AMBIGUOUS;

    /** The subject area was written in the reference itself, in front of the table. */
    public static final String FROM_REFERENCE = "reference";
    /** The subject area is the one the criteria block names. */
    public static final String FROM_CRITERIA_BLOCK = "criteria_block";
    /** Nothing names a subject area, so the reference could not be looked up. */
    public static final String FROM_NOTHING = "none";

    public final String rowId;
    public final String rpdId;
    public final String ownerTable;
    public final String ownerId;
    /** The column of the owner's table that holds the text. */
    public final String column;
    /** The reference's number among the references of its text, counting from 0. */
    public final int position;
    public final String referenceText;
    public final String writtenSubjectArea;
    public final String writtenTable;
    public final String writtenColumn;
    /** The report the text belongs to; empty for an expression of a saved filter. */
    public final String analysisId;
    /** The criteria block whose subject area applies to the text; empty when there is none. */
    public final String criteriaId;
    /** The saved filter the text belongs to; empty for a text of a report. */
    public final String savedFilterId;
    public final String subjectAreaFrom;
    public final String subjectAreaId;
    public final String presentationColumnId;
    public final String resolution;

    public ReportColumnUse(String rowId, String rpdId, String ownerTable, String ownerId, String column, int position,
            String referenceText, String writtenSubjectArea, String writtenTable, String writtenColumn,
            String analysisId, String criteriaId, String savedFilterId, String subjectAreaFrom, String subjectAreaId,
            String presentationColumnId, String resolution) {
        this.rowId = rowId;
        this.rpdId = rpdId;
        this.ownerTable = ownerTable;
        this.ownerId = ownerId;
        this.column = column;
        this.position = position;
        this.referenceText = referenceText;
        this.writtenSubjectArea = writtenSubjectArea;
        this.writtenTable = writtenTable;
        this.writtenColumn = writtenColumn;
        this.analysisId = analysisId;
        this.criteriaId = criteriaId;
        this.savedFilterId = savedFilterId;
        this.subjectAreaFrom = subjectAreaFrom;
        this.subjectAreaId = subjectAreaId;
        this.presentationColumnId = presentationColumnId;
        this.resolution = resolution;
    }

    @Override
    public String rowId() {
        return rowId;
    }

    @Override
    public String rpdId() {
        return rpdId;
    }
}
