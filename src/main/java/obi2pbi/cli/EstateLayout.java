package obi2pbi.cli;

import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.List;
import obi2pbi.core.IdentifierException;
import obi2pbi.core.Identifiers;

/**
 * What the Operator pointed the jar at: an estate folder, its name, and which halves it holds.
 *
 * <p>Decided from folder names alone; no file is opened. The estate name is the folder's own name
 * (Architecture AD-4), and a repository and a catalog belong together only because the Operator put them
 * in one estate folder (AD-7). Links are followed, so {@code rpd} and {@code catalog} may be links to
 * folders elsewhere.
 */
public final class EstateLayout {

    /**
     * The estate name when none is given and no folder names it: a project holds one estate, so the name is never
     * asked for. It begins every row identifier, so it stays the same from one build to the next.
     */
    public static final String DEFAULT_NAME = "estate";
    /** The project's own input folder, {@code knowledge/input}; its name is not an estate name. */
    static final String INPUT_FOLDER = "input";

    public static final String RPD = "rpd";
    public static final String CATALOG = "catalog";
    /** The note that keeps an empty half folder in the project. A half that holds nothing else is absent. */
    public static final String PLACEHOLDER = "PUT-THE-EXPORT-HERE.md";

    public static final String EXPECTED =
            "expected layout:\n"
                    + "  <estate-folder>/rpd/oracle/bi/server/base/<ObjectType>/*.xml   the repository export (MDS XML)\n"
                    + "  <estate-folder>/catalog/...                                     the Web Catalog\n"
                    + "Either half may be absent. The estate name is the folder's own name, or the one given\n"
                    + "with --estate: lower-case\n"
                    + "letters and digits, with single hyphens between groups, for example 'sales-prod'.\n";

    public final String name;
    /** The estate folder, or null when the halves were given one by one. */
    public final Path folder;
    /** The repository export's root, or null when the estate has no {@code rpd/}. */
    public final Path rpd;
    /** The Web Catalog's root, or null when the estate has no {@code catalog/}. */
    public final Path catalog;

    private EstateLayout(String name, Path folder, Path rpd, Path catalog) {
        this.name = name;
        this.folder = folder;
        this.rpd = rpd;
        this.catalog = catalog;
    }

    /** The halves present, in the fixed order {@code rpd}, {@code catalog}. */
    public List<String> halves() {
        List<String> halves = new ArrayList<>();
        if (rpd != null) {
            halves.add(RPD);
        }
        if (catalog != null) {
            halves.add(CATALOG);
        }
        return halves;
    }

    private static boolean holdsOnlyThePlaceholder(Path half) throws UsageException {
        try (java.util.stream.Stream<Path> entries = Files.list(half)) {
            return entries.allMatch(entry -> entry.getFileName().toString().equals(PLACEHOLDER));
        } catch (java.io.IOException e) {
            throw new UsageException("cannot read " + half + ": " + e.getMessage(), false);
        }
    }

    /**
     * The halves given one by one ({@code --rpd}, {@code --catalog}), each read where it is (Story 7.12). Either may be
     * null, not both. Without {@code --estate} the name is {@link #DEFAULT_NAME}: there is no folder to take it from,
     * and a project holds one estate, so nobody is asked for one. The repository may be named
     * by the folder holding {@code oracle/bi/server/base/} or by that {@code base} folder itself.
     */
    public static EstateLayout fromHalves(Path rpd, Path catalog, String estateName) throws UsageException {
        if (rpd == null && catalog == null) {
            throw new UsageException("give --rpd, --catalog or both", true);
        }
        if (estateName == null) {
            estateName = DEFAULT_NAME;
        }
        Path repository = null;
        if (rpd != null) {
            if (Files.isRegularFile(rpd)) {
                throw new UsageException(rpd + " is a file. The repository is read as an MDS XML export: a folder that holds "
                        + "oracle/bi/server/base/<ObjectType>/*.xml. A binary .rpd file must first be exported to MDS XML "
                        + "(with the Oracle BI Administration Tool).", false);
            }
            if (!Files.isDirectory(rpd)) {
                throw new UsageException(rpd + " is not a folder (--rpd)", false);
            }
            repository = rpd;
            Path normal = rpd.toAbsolutePath().normalize();
            if (normal.getNameCount() >= 4 && normal.endsWith(Paths.get("oracle", "bi", "server", "base"))) {
                repository = normal.getParent().getParent().getParent().getParent();
            }
            if (!Files.isDirectory(repository.resolve("oracle").resolve("bi").resolve("server").resolve("base"))) {
                throw new UsageException(rpd + " is not a repository export: it holds no oracle/bi/server/base/ folder. "
                        + "Give the folder that holds oracle/, or the base folder itself.", false);
            }
        }
        if (catalog != null) {
            if (!Files.isDirectory(catalog)) {
                throw new UsageException(catalog + " is not a folder (--catalog)", false);
            }
            if (holdsOnlyThePlaceholder(catalog)) {
                throw new UsageException(catalog + " is empty (--catalog)", false);
            }
        }
        try {
            Identifiers.validateEstateName(estateName);
        } catch (IdentifierException e) {
            throw new UsageException(e.getMessage() + "\nGive another name with --estate.", false);
        }
        return new EstateLayout(estateName, null, repository, catalog);
    }

    public static EstateLayout resolve(Path folder) throws UsageException {
        return resolve(folder, null);
    }

    /** As {@link #resolve(Path)}, with the estate name given outright when {@code estateName} is not null. */
    public static EstateLayout resolve(Path folder, String estateName) throws UsageException {
        if (!Files.isDirectory(folder)) {
            throw new UsageException(folder + " is not a folder.\n\n" + EXPECTED, false);
        }
        Path rpd = folder.resolve(RPD);
        Path catalog = folder.resolve(CATALOG);
        boolean hasRpd = Files.isDirectory(rpd) && !holdsOnlyThePlaceholder(rpd);
        boolean hasCatalog = Files.isDirectory(catalog) && !holdsOnlyThePlaceholder(catalog);
        if (!hasRpd && !hasCatalog && (Files.isDirectory(rpd) || Files.isDirectory(catalog))) {
            throw new UsageException(folder + " holds no export yet: rpd/ and catalog/ are empty.\n"
                    + "Put the repository export into rpd/ and the Web Catalog into catalog/, then run this again.\n\n"
                    + EXPECTED, false);
        }
        if (!hasRpd && !hasCatalog) {
            String hint = "";
            if (Files.isDirectory(folder.resolve("oracle").resolve("bi").resolve("server").resolve("base"))) {
                hint = "It looks like a repository export itself. Put it (or a link to it) at "
                        + "<estate-folder>/rpd and give the estate folder.\n";
            }
            throw new UsageException(
                    folder + " is not an estate folder: it holds neither rpd/ nor catalog/.\n" + hint + "\n"
                            + EXPECTED, false);
        }
        Path named = folder.toAbsolutePath().normalize().getFileName();
        String name = estateName != null ? estateName
                : named == null ? ""
                // The project's knowledge/input: its name says nothing about the estate, so the default holds.
                : named.toString().equals(INPUT_FOLDER) ? DEFAULT_NAME
                : named.toString();
        try {
            Identifiers.validateEstateName(name);
        } catch (IdentifierException e) {
            throw new UsageException(e.getMessage() + "\n" + (estateName != null ? "Give another name with --estate."
                    : "Rename the estate folder, or give the estate's name with --estate <name>.") + "\n\n" + EXPECTED, false);
        }
        return new EstateLayout(name, folder, hasRpd ? rpd : null, hasCatalog ? catalog : null);
    }
}
