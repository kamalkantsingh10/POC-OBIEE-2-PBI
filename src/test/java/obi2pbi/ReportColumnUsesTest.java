package obi2pbi;

import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;
import obi2pbi.core.AnalysisColumn;
import obi2pbi.core.AnalysisCriteria;
import obi2pbi.core.AnalysisFilter;
import obi2pbi.core.AnalysisPrompt;
import obi2pbi.core.ColumnReferences;
import obi2pbi.core.Estate;
import obi2pbi.core.PresentationColumn;
import obi2pbi.core.PresentationTable;
import obi2pbi.core.ReportColumnUse;
import obi2pbi.core.ReportColumnUses;
import obi2pbi.core.SubjectArea;
import obi2pbi.in.kb.CsvTable;

/**
 * The table report_column_uses: every reference to a presentation column inside a formula, a filter or a
 * prompt of the catalog (Architecture AD-29, story 7.3). First the tokenizer that finds the references, then
 * the matching, then the table as the extractor writes it.
 */
public final class ReportColumnUsesTest {

    // ------------------------------------------------------------------ the tokenizer

    /** The references of a text, each as "part|part|..." or, for an uploaded dataset, "dataset -> part|part". */
    private static List<String> found(String text) {
        return found(ColumnReferences.scan(text));
    }

    private static List<String> found(ColumnReferences.Scan scan) {
        List<String> all = new ArrayList<>();
        for (ColumnReferences.Reference r : scan.references) {
            all.add((r.dataset.isEmpty() ? "" : r.dataset + " -> ") + String.join("|", r.parts));
        }
        return all;
    }

    public void testAReferenceInsideACalculationIsFound() {
        Check.equal(List.of("Facts|Amount"), found("\"Facts\".\"Amount\" * 2"), "a calculation");
        Check.equal(List.of("Facts|Amount"), found("\"Facts\".\"Amount\""), "a plain reference is one too");
        ColumnReferences.Scan scan = ColumnReferences.scan("1 + \"Facts\".\"Amount\"");
        Check.equal(4, scan.references.get(0).start, "where it starts");
        Check.equal("\"Facts\".\"Amount\"", scan.references.get(0).text, "the text as written");
        Check.equal(-1, scan.brokenAt, "all was read");
    }

    public void testADoubledQuoteInsideANameIsOneQuote() {
        Check.equal(List.of("Facts|Am\"ount"), found("\"Facts\".\"Am\"\"ount\""), "\"\" is one quote");
        Check.equal(List.of("Facts|\"Big\" Amount"), found("\"Facts\".\"\"\"Big\"\" Amount\""), "at the start too");
    }

    public void testNothingInsideAStringLiteralIsAReference() {
        Check.equal(List.of("Products|Brand"),
                found("CASE WHEN \"Products\".\"Brand\" = '\"A\".\"B\"' THEN 1 ELSE 0 END"), "a name in a literal");
        Check.equal(List.of("Products|Brand"),
                found("CASE WHEN \"Products\".\"Brand\" = 'it''s \"A\".\"B\"' THEN 1 END"), "'' inside a literal");
        Check.equal(List.of("T|C"), found("'' || \"T\".\"C\""), "an empty literal");
    }

    public void testWhiteSpaceAndLineBreaksAroundTheDotsAreAllowed() {
        ColumnReferences.Scan scan = ColumnReferences.scan("SUM(\"Facts\" .\n   \"Amount\")");
        Check.equal(List.of("Facts|Amount"), found(scan), "parts");
        Check.equal("\"Facts\" .\n   \"Amount\"", scan.references.get(0).text, "kept as written");
        Check.equal(List.of("A|T|C"), found("\"A\"\t.\r\n\"T\" . \"C\""), "three parts");
    }

    public void testThreeAndFourParts() {
        Check.equal(List.of("Linked SA|Facts|Amount"), found("\"Linked SA\".\"Facts\".\"Amount\" / 100"), "three");
        Check.equal(List.of("a|b|c|d"), found("\"a\".\"b\".\"c\".\"d\""), "four, kept for the table to mark");
    }

    public void testAColumnOfAnUploadedDatasetIsFoundWithItsDataset() {
        ColumnReferences.Scan scan = ColumnReferences.scan("BIN(XSA('u'.'d').\"Columns\".\"X\" BY 1)");
        Check.equal(List.of("XSA('u'.'d') -> Columns|X"), found(scan), "the dataset and the parts");
        Check.equal("XSA('u'.'d').\"Columns\".\"X\"", scan.references.get(0).text, "the text starts at XSA");
        Check.equal(List.of(), found("xsa('u'.'d').\"Columns\".\"X\""), "letter case matters, as in report_lineage");
        Check.equal(List.of(), found("F(1).\"Columns\".\"X\""), "after another bracket and a dot: not a reference");
    }

    public void testFunctionNamesAndKeywordsAreNotNames() {
        Check.equal(List.of("F|A", "T|Y"), found("SUM(\"F\".\"A\" BY \"T\".\"Y\")"), "SUM ... BY");
        Check.equal(List.of("F|A", "T|Y"), found("FILTER(\"F\".\"A\" USING (\"T\".\"Y\" = 2020))"), "FILTER USING");
        Check.equal(List.of("F|A", "T|Y"), found("AGO(\"F\".\"A\", \"T\".\"Y\", 1)"), "AGO");
        Check.equal(List.of("F|A"), found("TOPN(\"F\".\"A\", 5)"), "TOPN");
        Check.equal(List.of("F|A"), found("RANK(\"F\".\"A\")"), "RANK");
        Check.equal(List.of("T|Y"), found("CAST(\"T\".\"Y\" AS CHAR(4))"), "CAST AS");
        Check.equal(List.of("P|B", "F|A"), found("CASE WHEN \"P\".\"B\" IN ('X') THEN \"F\".\"A\" END"), "CASE WHEN");
    }

    public void testVariablesAreNotReferences() {
        Check.equal(List.of(), found("VALUEOF(NQ_SESSION.\"X\")"), "a session variable");
        Check.equal(List.of(), found("VALUEOF(NQ_SESSION.\"A\".\"B\")"), "after an unquoted name and a dot");
        Check.equal(List.of(), found("VALUEOF(\"X\")"), "a repository variable");
        Check.equal(List.of(), found("valueof(\"A\".\"B\")"), "directly inside VALUEOF, any letter case");
        Check.equal(List.of(), found("@{year}{2020}"), "a presentation variable");
        Check.equal(List.of("T|C"), found("@{col}{\"T\".\"C\"}"), "its default value is read like any text");
    }

    public void testOneQuotedNameAloneIsNotAReference() {
        Check.equal(List.of(), found("\"Amount\" + 1"), "no dot");
        Check.equal(List.of(), found("\"\".\"Amount\""), "an empty name is no name");
    }

    public void testARunFollowedByADotAndAnUnquotedNameIsALevel() {
        Check.equal(List.of(), found("\"Time\".\"Time Hierarchy\".Month"), "a level");
        Check.equal(List.of("F|A"), found("AGO(\"F\".\"A\", \"Time\".\"H\".Year, 1)"), "the column beside it is kept");
    }

    public void testAnUnclosedTextEndsTheReadingAndKeepsWhatCameBefore() {
        ColumnReferences.Scan name = ColumnReferences.scan("\"F\".\"A\" + \"T\".\"C");
        Check.equal(List.of("F|A"), found(name), "before the break");
        Check.equal(14, name.brokenAt, "where the open name starts");
        Check.equal("quoted name", name.broken, "what was not closed");
        ColumnReferences.Scan literal = ColumnReferences.scan("\"F\".\"A\" = 'abc \"T\".\"C\"");
        Check.equal(List.of("F|A"), found(literal), "nothing after an open literal");
        Check.equal("string literal", literal.broken, "a literal");
        ColumnReferences.Scan comment = ColumnReferences.scan("\"F\".\"A\" /* \"T\".\"C\"");
        Check.equal(List.of("F|A"), found(comment), "nothing after an open comment");
        Check.equal("comment", comment.broken, "a comment");
        Check.equal("", ColumnReferences.scan("\"F\".\"A\"").broken, "nothing broken");
    }

    public void testTheSameReferenceTwiceIsFoundTwice() {
        Check.equal(List.of("F|A", "F|A"), found("\"F\".\"A\" / \"F\".\"A\""), "two uses");
    }

    public void testABlockCommentIsSkippedAndTwoDashesAreNotAComment() {
        Check.equal(List.of("C|D"), found("/* \"A\".\"B\" */ \"C\".\"D\""), "inside /* */: nothing");
        Check.equal(List.of("A|B", "C|D"), found("\"A\".\"B\" -- \"C\".\"D\""),
                "-- is two minus signs in a formula; both references are read");
    }

    public void testABinnedFormulaIsSeveralTextsOneAfterTheOther() {
        String binned = "\"Products\".\"Brand\"\"Products\".\"Brand\"Men's1-Billing\"Products\".\"Brand\"FunPod";
        ColumnReferences.Scan scan = ColumnReferences.scan(binned, false);
        Check.equal(List.of("Products|Brand", "Products|Brand", "Products|Brand"), found(scan), "three uses");
        Check.equal(-1, scan.brokenAt, "an apostrophe in a bin value is an ordinary character");
        Check.equal(List.of("Products|Brand\"Products|X"), found("\"Products\".\"Brand\"\"Products\".\"X\""),
                "read as one text, \"\" joins the two names");
    }

    // ------------------------------------------------------------------ the matching

    private static final String A = "e::pres::A";
    private static final String B = "e::pres::B";
    private static final String R = "e::cat::r";

    /**
     * Subject areas A and B, each with table T and columns C, Region and REGION; report r with block 0 on A
     * and block 1 on {@code secondArea}.
     */
    private static Estate estate(String firstArea, String secondArea) {
        Estate estate = new Estate();
        for (String area : List.of("A", "B")) {
            String areaId = "e::pres::" + area;
            estate.subjectAreas.add(new SubjectArea(areaId, "e", area, "M", "", "", List.of()));
            estate.presentationTables.add(new PresentationTable(areaId + ".T", "e", areaId, "T", "", List.of()));
            for (String column : List.of("C", "Region", "REGION")) {
                estate.presentationColumns.add(new PresentationColumn(areaId + ".T." + column, "e", areaId + ".T",
                        column, "", "", ""));
            }
        }
        estate.analysisCriteria.add(new AnalysisCriteria(R + "#criteria0", "e", R, 0, firstArea));
        estate.analysisCriteria.add(new AnalysisCriteria(R + "#criteria1", "e", R, 1, secondArea));
        return estate;
    }

    private static void column(Estate estate, int block, int n, String type, String formula) {
        estate.analysisColumns.add(new AnalysisColumn(R + "#c" + block + "." + n, "e", R, R + "#criteria" + block,
                n, "c" + n, "", "", "", type, formula, false, false));
    }

    private static void filter(Estate estate, String rowId, String scope, String owner, String type, String text) {
        estate.analysisFilters.add(new AnalysisFilter(rowId, "e", scope, owner, 0, "", type, text, "", "", "", false,
                "", 0));
    }

    private static ReportColumnUse use(Estate estate, String rowId) {
        for (ReportColumnUse u : estate.reportColumnUses) {
            if (u.rowId.equals(rowId)) {
                return u;
            }
        }
        throw new AssertionError("no row " + rowId + " among " + ids(estate));
    }

    private static List<String> ids(Estate estate) {
        List<String> ids = new ArrayList<>();
        for (ReportColumnUse u : estate.reportColumnUses) {
            ids.add(u.rowId);
        }
        return ids;
    }

    private static void expect(ReportColumnUse u, String resolution, String presentation, String from, String areaId) {
        Check.equal(resolution, u.resolution, u.rowId + " resolution");
        Check.equal(presentation, u.presentationColumnId, u.rowId + " presentation_column_id");
        Check.equal(from, u.subjectAreaFrom, u.rowId + " subject_area_from");
        Check.equal(areaId, u.subjectAreaId, u.rowId + " subject_area_id");
    }

    public void testEachResolutionOfAReportColumn() {
        Estate estate = estate("\"A\"", "\"B\"");
        column(estate, 0, 0, "sawx:sqlExpression", "\"T\".\"C\" * 2");
        column(estate, 0, 1, "sawx:sqlExpression", "SUM(\"t\".\"c\")");
        column(estate, 0, 2, "sawx:sqlExpression", "\"T\".\"Missing\" + \"T\".\"region\"");
        column(estate, 0, 3, "sawx:sqlExpression", "\"T\".\"Region\"");
        column(estate, 0, 4, "sawx:sqlExpression", "XSA('u'.'d').\"Columns\".\"X\"");
        column(estate, 0, 5, "sawx:sqlExpression", "\"B\".\"T\".\"C\" - \"T\".\"C\"");
        column(estate, 0, 6, "sawx:sqlExpression", "\"x\".\"A\".\"T\".\"C\"");
        column(estate, 0, 7, "sawx:sqlExpression", "\"Nowhere\".\"T\".\"C\"");
        ReportColumnUses.resolve(estate);

        String c = R + "#c0.";
        expect(use(estate, c + "0#formula#use0"), "exact", A + ".T.C", "criteria_block", A);
        expect(use(estate, c + "1#formula#use0"), "case_normalised", A + ".T.C", "criteria_block", A);
        expect(use(estate, c + "2#formula#use0"), "unresolved", "", "criteria_block", A);
        expect(use(estate, c + "2#formula#use1"), "ambiguous", "", "criteria_block", A);
        expect(use(estate, c + "3#formula#use0"), "exact", A + ".T.Region", "criteria_block", A);
        expect(use(estate, c + "4#formula#use0"), "outside_semantic_model", "", "reference", "");
        expect(use(estate, c + "5#formula#use0"), "exact", B + ".T.C", "reference", B);
        expect(use(estate, c + "5#formula#use1"), "exact", A + ".T.C", "criteria_block", A);
        expect(use(estate, c + "6#formula#use0"), "unresolved", "", "none", "");
        expect(use(estate, c + "7#formula#use0"), "unresolved", "", "reference", "");
        Check.equal(10, estate.reportColumnUses.size(), "one row per reference");

        ReportColumnUse three = use(estate, c + "5#formula#use0");
        Check.equal("B", three.writtenSubjectArea, "the written subject area, without quotes");
        Check.equal("T", three.writtenTable, "table");
        Check.equal("C", three.writtenColumn, "column");
        Check.equal("\"B\".\"T\".\"C\"", three.referenceText, "as written");
        Check.equal(R, three.analysisId, "the report");
        Check.equal(R + "#criteria0", three.criteriaId, "the block");
        Check.equal("analysis_columns", three.ownerTable, "owner_table");
        Check.equal(R + "#c0.5", three.ownerId, "owner_id");
        Check.equal("formula", three.column, "column");
        Check.equal(1, use(estate, c + "5#formula#use1").position, "position");
        ReportColumnUse dataset = use(estate, c + "4#formula#use0");
        Check.equal("XSA('u'.'d')", dataset.writtenSubjectArea, "the dataset as written");
        Check.equal("Columns", dataset.writtenTable, "table");
        Check.equal("X", dataset.writtenColumn, "column");
        ReportColumnUse four = use(estate, c + "6#formula#use0");
        Check.equal("\"x\".\"A\".\"T\".\"C\"", four.referenceText, "four parts: the text says what was written");
        Check.equal("", four.writtenTable, "and no part is taken for a table");
        Check.equal(0, estate.errors.size(), "no error");
    }

    public void testAQueryOnAnUploadedDatasetIsOutsideTheSemanticModel() {
        Estate estate = estate("XSA('u'.'d')", "\"B\"");
        column(estate, 0, 0, "sawx:sqlExpression", "\"Columns\".\"X\" + 1");
        ReportColumnUses.resolve(estate);
        expect(use(estate, R + "#c0.0#formula#use0"), "outside_semantic_model", "", "criteria_block", "");
    }

    public void testWithoutASubjectAreaNothingIsLookedUp() {
        Estate estate = estate("", "\"B\"");
        column(estate, 0, 0, "sawx:sqlExpression", "\"T\".\"C\"");
        ReportColumnUses.resolve(estate);
        expect(use(estate, R + "#c0.0#formula#use0"), "unresolved", "", "none", "");
    }

    public void testEachTextOfAUnionReportUsesItsOwnBlock() {
        Estate estate = estate("\"A\"", "\"B\"");
        column(estate, 0, 0, "sawx:sqlExpression", "\"T\".\"C\"");
        column(estate, 1, 0, "sawx:sqlExpression", "\"T\".\"C\"");
        filter(estate, R + "#f0.0", AnalysisFilter.SCOPE_ANALYSIS, R, "sawx:sqlExpression", "\"T\".\"C\"");
        filter(estate, R + "#f1.0", AnalysisFilter.SCOPE_ANALYSIS, R, "sawx:sqlExpression", "\"T\".\"C\"");
        ReportColumnUses.resolve(estate);
        expect(use(estate, R + "#c0.0#formula#use0"), "exact", A + ".T.C", "criteria_block", A);
        expect(use(estate, R + "#c1.0#formula#use0"), "exact", B + ".T.C", "criteria_block", B);
        expect(use(estate, R + "#f0.0#expr_text#use0"), "exact", A + ".T.C", "criteria_block", A);
        expect(use(estate, R + "#f1.0#expr_text#use0"), "exact", B + ".T.C", "criteria_block", B);
        Check.equal(R + "#criteria1", use(estate, R + "#f1.0#expr_text#use0").criteriaId, "the filter's own block");
    }

    public void testFiltersPromptsAndSavedFilters() {
        Estate estate = estate("\"A\"", "\"B\"");
        filter(estate, R + "#f0.0", AnalysisFilter.SCOPE_ANALYSIS, R, "sawx:sqlExpression", "\"T\".\"C\"");
        filter(estate, R + "#f0.1", AnalysisFilter.SCOPE_ANALYSIS, R, "xsd:string", "\"T\".\"C\"");
        filter(estate, R + "#f0.2", AnalysisFilter.SCOPE_ANALYSIS, R, "sawx:untypedLiteral", "O'Brien");
        filter(estate, R + "#f0.3", AnalysisFilter.SCOPE_ANALYSIS, R, "sawx:variable", "NQ_SESSION.USER");
        filter(estate, R + "#f0.4", AnalysisFilter.SCOPE_ANALYSIS, R, "sawx:sql", "\"T\".\"C\" <> \"B\".\"T\".\"REGION\"");
        filter(estate, "e::cat::p#f0", AnalysisFilter.SCOPE_DASHBOARD, "e::cat::p", "", "");
        String saved = "e::cat::shared/sf";
        filter(estate, saved + "#f0", AnalysisFilter.SCOPE_SAVED_FILTER, saved, "sawx:sqlExpression", "\"T\".\"C\"");
        filter(estate, saved + "#f1", AnalysisFilter.SCOPE_SAVED_FILTER, saved, "sawx:sqlExpression", "\"A\".\"T\".\"C\"");
        estate.analysisPrompts.add(new AnalysisPrompt(R + "#p0", "e", R, 0, "saw:columnFilterPrompt",
                "sawx:sqlExpression", "\"T\".\"Region\"", "", "in", "saw:browse"));
        ReportColumnUses.resolve(estate);

        Check.equal(List.of(R + "#f0.0#expr_text#use0", R + "#f0.4#expr_text#use0", R + "#f0.4#expr_text#use1",
                saved + "#f0#expr_text#use0", saved + "#f1#expr_text#use0", R + "#p0#column_formula#use0"),
                ids(estate), "literal values, variables and dashboard prompts give no rows");
        ReportColumnUse f = use(estate, R + "#f0.0#expr_text#use0");
        expect(f, "exact", A + ".T.C", "criteria_block", A);
        Check.equal("analysis_filters", f.ownerTable, "owner_table");
        Check.equal(R, f.analysisId, "the report");
        Check.equal("", f.savedFilterId, "not a saved filter");
        expect(use(estate, R + "#f0.4#expr_text#use1"), "exact", B + ".T.REGION", "reference", B);

        ReportColumnUse two = use(estate, saved + "#f0#expr_text#use0");
        expect(two, "unresolved", "", "none", "");
        Check.equal("", two.analysisId, "a saved filter belongs to no report");
        Check.equal("", two.criteriaId, "nor to a block");
        Check.equal(saved, two.savedFilterId, "saved_filter_id");
        expect(use(estate, saved + "#f1#expr_text#use0"), "exact", A + ".T.C", "reference", A);

        ReportColumnUse prompt = use(estate, R + "#p0#column_formula#use0");
        expect(prompt, "exact", A + ".T.Region", "criteria_block", A);
        Check.equal("analysis_prompts", prompt.ownerTable, "owner_table");
        Check.equal(R + "#criteria0", prompt.criteriaId, "a prompt takes the report's first block");
    }

    public void testATextThatCannotBeReadToItsEndGivesOneError() {
        Estate estate = estate("\"A\"", "\"B\"");
        column(estate, 0, 0, "sawx:sqlExpression", "\"T\".\"C\" + 'abc \"T\".\"Region\"");
        ReportColumnUses.resolve(estate);
        Check.equal(List.of(R + "#c0.0#formula#use0"), ids(estate), "the reference before the break is kept");
        Check.equal(1, estate.errors.size(), "one error");
        Check.equal("unreadable", estate.errors.get(0).kind, "kind");
        Check.equal(R + "#c0.0", estate.errors.get(0).sourceId, "source_id: the row that holds the text");
        Check.equal("analysis_columns", estate.errors.get(0).objectType, "object_type: its table");
        Check.contains(estate.errors.get(0).reason, "string literal that starts at character 10 of formula",
                "the reason says what and where");
    }

    public void testABinnedFormulaIsReadAsSeveralTexts() {
        Estate estate = estate("\"A\"", "\"B\"");
        column(estate, 0, 0, "sawx:binned", "\"T\".\"C\"\"T\".\"C\"Men's1-Low\"T\".\"C\"Other");
        ReportColumnUses.resolve(estate);
        Check.equal(3, estate.reportColumnUses.size(), "three uses");
        Check.equal(0, estate.errors.size(), "the apostrophe of a bin value breaks nothing");
        expect(use(estate, R + "#c0.0#formula#use2"), "exact", A + ".T.C", "criteria_block", A);
    }

    public void testResolvingTwiceGivesTheSameRows() {
        Estate estate = estate("\"A\"", "\"B\"");
        column(estate, 0, 0, "sawx:sqlExpression", "\"T\".\"C\"");
        ReportColumnUses.resolve(estate);
        ReportColumnUses.resolve(estate);
        Check.equal(1, estate.reportColumnUses.size(), "the rows are replaced, not added to");
    }

    // ------------------------------------------------------------------ the table, as extracted

    public void testTheLinkedEstateGivesARowForEveryReference() throws Exception {
        Path work = TestSupport.work("report-column-uses");
        Path estate = work.resolve("linked");
        Path fixture = TestSupport.root().resolve("src/test/fixtures/linked-estate");
        TestSupport.copyTree(fixture.resolve("rpd"), estate.resolve("rpd"));
        TestSupport.copyTree(fixture.resolve("catalog"), estate.resolve("catalog"));
        Path kb = work.resolve("kb");
        TestSupport.Run run = TestSupport.extract(estate, kb);
        Check.equal(0, run.exit, run.out + run.err);

        CsvTable t = TestSupport.table(kb, ReportColumnUses.TABLE);
        Check.equal(List.of("row_id", "rpd_id", "owner_table", "owner_id", "column", "position", "reference_text",
                "written_subject_area", "written_table", "written_column", "analysis_id", "criteria_id",
                "saved_filter_id", "subject_area_from", "subject_area_id", "presentation_column_id", "resolution"),
                t.header, "the columns");
        String e = "linked::cat::shared/linked/every outcome#c0.";
        String pres = "linked::pres::Linked SA.Facts.";
        expectRow(t, e + "0#formula#use0", "exact", pres + "Amount");
        expectRow(t, e + "1#formula#use0", "case_normalised", pres + "Quantity");
        expectRow(t, e + "3#formula#use0", "unresolved", "");
        expectRow(t, e + "4#formula#use0", "exact", pres + "Amount");
        expectRow(t, e + "5#formula#use0", "outside_semantic_model", "");
        expectRow(t, e + "8#formula#use0", "exact", pres + "Amount");
        expectRow(t, e + "10#formula#use0", "ambiguous", "");
        expectRow(t, e + "11#formula#use0", "outside_semantic_model", "");
        Check.equal(List.of(), TestSupport.rows(t, "owner_id", e + "7"), "an empty formula has no reference");
        Check.equal(List.of(), TestSupport.rows(t, "owner_id", e + "12"), "xsa( in small letters is not a dataset");
        Check.equal("reference", t.value(TestSupport.row(t, "row_id", e + "8#formula#use0"), "subject_area_from"),
                "the written subject area");

        // Every report column whose formula is one plain reference has a row here with the same link.
        CsvTable lineage = TestSupport.table(kb, "report_lineage");
        for (String[] row : lineage.rows) {
            String resolution = lineage.value(row, "resolution");
            if (!resolution.equals("exact") && !resolution.equals("unresolved")) {
                continue;
            }
            String id = lineage.value(row, "analysis_column_id") + "#formula#use0";
            Check.equal(lineage.value(row, "presentation_column_id"),
                    t.value(TestSupport.row(t, "row_id", id), "presentation_column_id"), id);
        }
        Set<String> resolutions = new TreeSet<>(TestSupport.column(t, "resolution"));
        Check.equal(new TreeSet<>(List.of("ambiguous", "case_normalised", "exact", "outside_semantic_model",
                "unresolved")), resolutions, "every value of resolution occurs");
        Check.equal(0, TestSupport.table(kb, "errors").rows.size(), "no error");
    }

    private static void expectRow(CsvTable t, String rowId, String resolution, String presentation) {
        String[] row = TestSupport.row(t, "row_id", rowId);
        Check.equal(resolution, t.value(row, "resolution"), rowId + " resolution");
        Check.equal(presentation, t.value(row, "presentation_column_id"), rowId + " presentation_column_id");
    }
}
