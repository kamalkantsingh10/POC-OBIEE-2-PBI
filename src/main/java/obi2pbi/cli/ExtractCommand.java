package obi2pbi.cli;

import java.io.IOException;
import java.io.PrintStream;
import java.nio.file.InvalidPathException;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.List;
import obi2pbi.core.Estate;
import obi2pbi.core.ReportColumnUses;
import obi2pbi.core.ReportLineage;
import obi2pbi.in.catalog.CatalogReader;
import obi2pbi.in.mds.RepositoryLayoutException;
import obi2pbi.in.mds.RepositoryReader;
import obi2pbi.out.KnowledgeBaseWriter;
import obi2pbi.out.NotAKnowledgeBaseException;

/**
 * {@code extract <estate-folder> [--out <folder>]}: reads an estate and writes its Knowledge Base.
 *
 * <p>Everything is read before anything is deleted or written, so a run that fails on its input leaves the
 * output folder as it was. A bad source file or object does not stop the run: it becomes a row in
 * {@code errors.csv} and the exit code is 3.
 */
public final class ExtractCommand implements Command {

    @Override
    public String name() {
        return "extract";
    }

    @Override
    public String summary() {
        return "read an estate folder and write its Knowledge Base";
    }

    @Override
    public String usage() {
        return "usage: java -jar obi2pbi.jar extract <estate-folder> [--estate <name>] [--out <folder>] [--timestamp <text>]\n"
                + "       java -jar obi2pbi.jar extract --rpd <folder> --catalog <folder> [--estate <name>] [--out <folder>] ...\n"
                + "\n"
                + "  <estate-folder>     the folder to read; its name is the estate name unless --estate is given,\n"
                + "                      except knowledge/input, whose estate is named 'estate'\n"
                + "  --rpd <folder>      instead of an estate folder: the repository export where it is (the folder\n"
                + "                      holding oracle/bi/server/base/, or that base folder); nothing is copied\n"
                + "  --catalog <folder>  likewise, the Web Catalog where it is. Either may be left out, not both;\n"
                + "                      the two are paired because they are read in one run\n"
                + "  --estate <name>     the estate name (default: 'estate', or the estate folder's name). Never\n"
                + "                      needed in a project: it holds one estate\n"
                + "  --out <folder>      where to write the Knowledge Base (default: knowledge/full/csv)\n"
                + "  --timestamp <text>  the time stamp to put in manifest.csv, for repeatable output\n"
                + "                      (default: the current time)\n"
                + "\n"
                + EstateLayout.EXPECTED
                + "\n"
                + "In a project the call is: extract knowledge/input --out knowledge/full/csv\n"
                + "\n"
                + "The output folder is rewritten on each run. A folder that is not empty and has no\n"
                + "manifest.csv is refused. Exit codes: 0 written, errors.csv empty; 3 written, errors.csv\n"
                + "has rows; 2 wrong usage, nothing written.\n";
    }

    @Override
    public int run(List<String> arguments, PrintStream out, PrintStream err) throws UsageException {
        String folderArgument = null;
        String outArgument = null;
        String timestamp = null;
        String estateArgument = null;
        String rpdArgument = null;
        String catalogArgument = null;
        for (int i = 0; i < arguments.size(); i++) {
            String argument = arguments.get(i);
            if (argument.equals("--out") || argument.equals("--timestamp") || argument.equals("--estate")
                    || argument.equals("--rpd") || argument.equals("--catalog")) {
                if (i + 1 >= arguments.size()) {
                    throw new UsageException(argument + " needs a value", true);
                }
                String value = arguments.get(++i);
                if (argument.equals("--out")) {
                    outArgument = value;
                } else if (argument.equals("--rpd")) {
                    rpdArgument = value;
                } else if (argument.equals("--catalog")) {
                    catalogArgument = value;
                } else if (argument.equals("--estate")) {
                    estateArgument = value;
                } else {
                    timestamp = value;
                }
            } else if (argument.startsWith("--")) {
                throw new UsageException("unknown option '" + argument + "'", true);
            } else if (folderArgument == null) {
                folderArgument = argument;
            } else {
                throw new UsageException("more than one estate folder given: '" + folderArgument + "' and '"
                        + argument + "'", true);
            }
        }
        boolean byHalves = rpdArgument != null || catalogArgument != null;
        if (folderArgument == null && !byHalves) {
            throw new UsageException("no estate folder given", true);
        }
        if (folderArgument != null && byHalves) {
            throw new UsageException("give an estate folder or --rpd/--catalog, not both", true);
        }

        EstateLayout layout;
        Path outFolder;
        String source = folderArgument;
        try {
            if (byHalves) {
                layout = EstateLayout.fromHalves(rpdArgument == null ? null : Paths.get(rpdArgument),
                        catalogArgument == null ? null : Paths.get(catalogArgument), estateArgument);
                source = (rpdArgument == null ? "" : "--rpd " + rpdArgument)
                        + (rpdArgument != null && catalogArgument != null ? " " : "")
                        + (catalogArgument == null ? "" : "--catalog " + catalogArgument);
            } else {
                layout = EstateLayout.resolve(Paths.get(folderArgument), estateArgument);
            }
            outFolder = outArgument != null ? Paths.get(outArgument) : Paths.get("knowledge", "full", "csv");
        } catch (InvalidPathException e) {
            throw new UsageException("not a usable path: " + e.getMessage(), true);
        }

        try {
            // Checked before the work, acted on after it: a refusal costs nothing, and a failed read
            // leaves the output folder untouched.
            KnowledgeBaseWriter.checkOurs(outFolder);
            Estate estate = extract(layout);
            KnowledgeBaseWriter.write(estate, outFolder, source, timestamp);
            printSummary(layout, estate, outFolder, out);
            return estate.errors.isEmpty() ? OK : PROBLEMS_FOUND;
        } catch (NotAKnowledgeBaseException | RepositoryLayoutException e) {
            throw new UsageException(e.getMessage(), false);
        } catch (IOException e) {
            throw new UsageException("cannot write the Knowledge Base to " + outFolder + ": " + e, false);
        }
    }

    /** Reads every half the Operator supplied, each into an Estate of its own, and merges them. */
    static Estate extract(EstateLayout layout) throws RepositoryLayoutException {
        Estate estate = new Estate();
        estate.rpdIds.add(layout.name);
        estate.halvesPresent.put(layout.name, layout.halves());
        if (layout.rpd != null) {
            estate.merge(RepositoryReader.load(layout.rpd, layout.name));
        }
        if (layout.catalog != null) {
            estate.merge(CatalogReader.load(layout.catalog, layout.name));
        }
        // After the merge: neither reader sees the other half. Only halves in one estate folder are linked.
        ReportLineage.resolve(estate);
        ReportColumnUses.resolve(estate);
        estate.checkIdentifierUniqueness();
        return estate;
    }

    private static void printSummary(EstateLayout layout, Estate estate, Path outFolder, PrintStream out) {
        out.println("estate:   " + layout.name + " (" + String.join(" + ", layout.halves()) + ")");
        out.println("parsed:   " + estate.parsedTotal() + " objects");
        out.println("skipped:  " + estate.skippedTotal() + " objects");
        out.println("gaps:     " + estate.unparsed.size() + " not modelled  -> " + outFolder.resolve("unparsed.csv"));
        out.println("errors:   " + estate.errors.size() + "                 -> " + outFolder.resolve("errors.csv"));
        out.println("written:  " + outFolder);
    }
}
