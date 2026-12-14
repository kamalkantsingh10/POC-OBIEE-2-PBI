package obi2pbi.in.catalog;

import java.io.IOException;
import java.nio.file.DirectoryIteratorException;
import java.nio.file.DirectoryStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import obi2pbi.core.Text;

/**
 * Finds every file under a catalog root.
 *
 * <p>There is no filter on names: catalog objects have no extension, so every file is a candidate, dot
 * files included. The one thing left out is anything named {@code .git}, at any depth: version-control
 * data, not catalog content. A {@code .gitignore} is not left out; it is read and found not to be a
 * catalog object.
 *
 * <p>Order: depth first, the entries of each folder sorted by their on-disk name in code-point order. This
 * is the reference implementation's order (paths compared segment by segment) and never depends on the
 * order the file system lists things in. Links are followed; a folder reached twice is walked once.
 *
 * <p>BI Publisher (deliberate difference 44): a folder whose decoded name ends in {@code .xdo} (a report) or
 * {@code .xdm} (a data model), letter case ignored, is listed in {@link #publisher}, and every file under it
 * carries the path of the nearest such folder above it. A data model folder inside a report folder is its
 * own entry and its files are its own, not also the report's. The files are still found and indexed like
 * any other.
 */
final class CatalogFiles {

    static final String VERSION_CONTROL = ".git";

    final List<CatalogFile> files = new ArrayList<>();
    /** Folders that could not be listed: the on-disk path below the root, and why. */
    final List<String[]> unlistable = new ArrayList<>();
    /** The BI Publisher folders, in walk order. */
    final List<PublisherFolder> publisher = new ArrayList<>();

    /** One BI Publisher report or data model folder: its decoded catalog path, its type and its files. */
    static final class PublisherFolder {
        static final String REPORT = "BI Publisher report";
        static final String DATA_MODEL = "BI Publisher data model";

        final String decoded;
        final String type;
        int files;

        PublisherFolder(String decoded, String type) {
            this.decoded = decoded;
            this.type = type;
        }

        /** The type of a folder of that decoded name, or null when it is not a BI Publisher folder. */
        static String typeOf(String decodedName) {
            String lower = decodedName.toLowerCase(java.util.Locale.ROOT);
            return lower.endsWith(".xdo") ? REPORT : lower.endsWith(".xdm") ? DATA_MODEL : null;
        }
    }

    private CatalogFiles() {
    }

    static CatalogFiles discover(Path root) {
        CatalogFiles found = new CatalogFiles();
        found.walk(root, "", "", true, null, new HashSet<>());
        return found;
    }

    private void walk(Path folder, String onDisk, String decoded, boolean clean, PublisherFolder inside,
            Set<Path> visited) {
        List<Path> entries;
        try {
            if (!visited.add(folder.toRealPath())) {
                return;
            }
            entries = list(folder);
        } catch (IOException e) {
            unlistable.add(new String[] {onDisk.isEmpty() ? "." : onDisk, "cannot list the folder: " + e});
            return;
        }
        for (Path entry : entries) {
            String name = entry.getFileName().toString();
            if (name.equals(VERSION_CONTROL)) {
                continue;
            }
            CatalogNames.Decoded segment = CatalogNames.decode(name);
            String entryOnDisk = onDisk.isEmpty() ? name : onDisk + "/" + name;
            String entryDecoded = decoded.isEmpty() && onDisk.isEmpty() ? segment.text : decoded + "/" + segment.text;
            boolean entryClean = clean && segment.clean;
            if (Files.isDirectory(entry)) {
                PublisherFolder within = inside;
                String type = PublisherFolder.typeOf(segment.text);
                if (type != null) {
                    within = new PublisherFolder(entryDecoded, type);
                    publisher.add(within);
                }
                walk(entry, entryOnDisk, entryDecoded, entryClean, within, visited);
            } else if (Files.isRegularFile(entry)) {
                if (inside != null) {
                    inside.files++;
                }
                files.add(new CatalogFile(entry, entryOnDisk, entryDecoded, entryClean, inside != null));
            }
        }
    }

    /** The same name as {@code EstateLayout.PLACEHOLDER}; kept here because readers do not depend on the commands. */
    static final String PLACEHOLDER = "PUT-THE-EXPORT-HERE.md";

    private static List<Path> list(Path folder) throws IOException {
        List<Path> entries = new ArrayList<>();
        try (DirectoryStream<Path> stream = Files.newDirectoryStream(folder)) {
            for (Path entry : stream) {
                // The project's own note in an input folder is not part of the export.
                if (!entry.getFileName().toString().equals(PLACEHOLDER)) {
                    entries.add(entry);
                }
            }
        } catch (DirectoryIteratorException e) {
            throw e.getCause();
        }
        entries.sort((a, b) -> Text.compareCodePoints(a.getFileName().toString(), b.getFileName().toString()));
        return entries;
    }
}
