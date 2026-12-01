package obi2pbi.cli;

import java.io.PrintStream;
import java.util.Arrays;

/**
 * The entry point of {@code build/kb-extract.jar}, a jar of its own: the {@code extract} command alone, which reads
 * an estate folder (repository export and Web Catalog) and writes its Knowledge Base. Same arguments, output and
 * exit codes as {@code java -jar obi2pbi.jar extract}; see {@link ExtractCommand}.
 */
public final class KbExtractMain {

    private KbExtractMain() {
    }

    public static void main(String[] args) {
        System.exit(run(args, System.out, System.err));
    }

    /** Runs a command line and returns the exit code. Never calls {@code System.exit}, so tests can use it. */
    public static int run(String[] args, PrintStream out, PrintStream err) {
        Command extract = new ExtractCommand();
        String usage = extract.usage().replace("java -jar obi2pbi.jar extract", "java -jar kb-extract.jar");
        if (Arrays.stream(args).anyMatch(a -> a.equals("--help") || a.equals("-h"))) {
            out.print(usage);
            return Command.OK;
        }
        try {
            return extract.run(Arrays.asList(args), out, err);
        } catch (UsageException e) {
            err.println("error: " + e.getMessage());
            if (e.showUsage()) {
                err.println();
                err.print(usage);
            }
            return Command.WRONG_USAGE;
        }
    }
}
