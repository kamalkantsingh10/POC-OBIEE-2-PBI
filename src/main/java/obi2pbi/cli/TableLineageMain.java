package obi2pbi.cli;

import java.io.IOException;
import java.io.PrintStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.List;
import obi2pbi.core.KbData;
import obi2pbi.core.TableLineage;
import obi2pbi.in.kb.KbFolderReader;
import obi2pbi.in.kb.KbFormatException;
import obi2pbi.out.CsvWriter;

/**
 * The entry point of {@code build/table-lineage.jar}, a jar of its own: the table-lineage sheet, one flat CSV
 * with one row per chain from presentation table to database table, for one or more Knowledge Bases. A handout
 * to read by eye; see {@link TableLineage}.
 *
 * <p>Exit 0 on success; 2 for wrong usage or a Knowledge Base it cannot use, with nothing written.
 */
public final class TableLineageMain {

    static final String USAGE = "usage: java -jar table-lineage.jar <knowledge base folder>... --out <file.csv>\n"
            + "\n"
            + "Writes table-level lineage (subject area, presentation table, logical table, logical table source,\n"
            + "physical alias and original, intermediate view, final table or view SQL) as one flat CSV, one row\n"
            + "per chain. Several Knowledge Base folders give one sheet. It reads the Knowledge Bases only.\n"
            + "\n"
            + "Exit codes: 0 success; 2 wrong usage or unusable Knowledge Base, nothing written.\n";

    private TableLineageMain() {
    }

    public static void main(String[] args) {
        System.exit(run(args, System.out, System.err));
    }

    /** Runs a command line and returns the exit code. Never calls {@code System.exit}, so tests can use it. */
    public static int run(String[] args, PrintStream out, PrintStream err) {
        List<Path> kbs = new ArrayList<>();
        Path file = null;
        for (int i = 0; i < args.length; i++) {
            String argument = args[i];
            if (argument.equals("--help") || argument.equals("-h")) {
                out.print(USAGE);
                return Command.OK;
            } else if (argument.equals("--out")) {
                if (i + 1 >= args.length) {
                    return wrongUsage(err, "--out needs a file name");
                }
                file = Paths.get(args[++i]);
            } else if (argument.startsWith("-")) {
                return wrongUsage(err, "unknown option " + argument);
            } else {
                kbs.add(Paths.get(argument));
            }
        }
        if (kbs.isEmpty()) {
            return wrongUsage(err, "no Knowledge Base folder given");
        }
        if (file == null) {
            return wrongUsage(err, "no --out file given");
        }
        if (Files.isDirectory(file)) {
            return wrongUsage(err, file + " is a folder; --out names the CSV file to write");
        }

        List<String[]> rows = new ArrayList<>();
        try {
            for (Path folder : kbs) {
                KbData kb = KbFolderReader.read(folder, TableLineage.NEEDED);
                String unusable = TableLineage.unusable(kb);
                if (!unusable.isEmpty()) {
                    err.println("error: " + folder + ": " + unusable);
                    return Command.WRONG_USAGE;
                }
                rows.addAll(TableLineage.build(kb));
            }
        } catch (KbFormatException e) {
            err.println("error: " + e.getMessage());
            return Command.WRONG_USAGE;
        } catch (IOException e) {
            err.println("error: could not read: " + e.getMessage());
            return Command.WRONG_USAGE;
        }

        try {
            CsvWriter.writeSorted(file, TableLineage.HEADER, rows);
        } catch (IOException e) {
            err.println("error: could not write " + file + ": " + e.getMessage());
            return Command.WRONG_USAGE;
        }

        out.println("rows:          " + rows.size());
        out.println("aliases:       " + count(rows, "physical_table_alias"));
        out.println("opaque views:  " + count(rows, "intermediate_view"));
        out.println("no physical:   " + (rows.size() - count(rows, "physical_table_original")));
        out.println("written:       " + file);
        int risky = TableLineage.atRisk(rows);
        if (risky > 0) {
            err.println("warning: " + risky + " value(s) would be altered by a spreadsheet on opening this file "
                    + "(a leading =, +, - or @, or a number such as 00123 or 1E5). The file holds them exactly; "
                    + "import it as text to keep them.");
        }
        return Command.OK;
    }

    private static int count(List<String[]> rows, String column) {
        int index = TableLineage.HEADER.indexOf(column);
        int count = 0;
        for (String[] row : rows) {
            if (!row[index].isEmpty()) {
                count++;
            }
        }
        return count;
    }

    private static int wrongUsage(PrintStream err, String message) {
        err.println("error: " + message);
        err.println();
        err.print(USAGE);
        return Command.WRONG_USAGE;
    }
}
