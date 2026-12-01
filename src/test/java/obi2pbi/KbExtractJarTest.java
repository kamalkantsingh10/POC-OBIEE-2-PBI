package obi2pbi;

import java.io.ByteArrayOutputStream;
import java.io.DataInputStream;
import java.io.InputStream;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Enumeration;
import java.util.List;
import java.util.jar.JarEntry;
import java.util.jar.JarFile;
import obi2pbi.cli.KbExtractMain;

/** {@code build/kb-extract.jar}: the extractor alone, giving the same Knowledge Base as {@code obi2pbi.jar extract}. */
public final class KbExtractJarTest {

    private static final int JAVA_11_CLASS_VERSION = 55;

    public void testItWritesTheSameKnowledgeBaseAsTheMainJar() throws Exception {
        Path work = TestSupport.work("kb-extract");
        Path estate = TestSupport.estateFrom(work, "cp", TestSupport.constructed());
        TestSupport.copyTree(TestSupport.constructedCatalog(), estate.resolve("catalog"));
        Path main = work.resolve("main");
        Check.equal(0, TestSupport.extract(estate, main).exit, "extract with the main jar");

        Path alone = work.resolve("alone");
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        ByteArrayOutputStream err = new ByteArrayOutputStream();
        int exit;
        try (PrintStream o = new PrintStream(out, true, StandardCharsets.UTF_8);
                PrintStream e = new PrintStream(err, true, StandardCharsets.UTF_8)) {
            exit = KbExtractMain.run(new String[] {estate.toString(), "--out", alone.toString(), "--timestamp", "-"},
                    o, e);
        }
        Check.equal(0, exit, "exit; " + err.toString(StandardCharsets.UTF_8));
        Check.equal(TestSupport.fileNames(main), TestSupport.fileNames(alone), "the same files");
        for (String name : TestSupport.fileNames(main)) {
            Check.sameBytes(Files.readAllBytes(main.resolve(name)), Files.readAllBytes(alone.resolve(name)), name);
        }
    }

    public void testItsUsageNamesItselfAndWrongUsageIsRefused() {
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        ByteArrayOutputStream err = new ByteArrayOutputStream();
        try (PrintStream o = new PrintStream(out, true, StandardCharsets.UTF_8);
                PrintStream e = new PrintStream(err, true, StandardCharsets.UTF_8)) {
            Check.equal(0, KbExtractMain.run(new String[] {"--help"}, o, e), "help");
            Check.equal(2, KbExtractMain.run(new String[0], o, e), "no estate folder");
        }
        Check.contains(out.toString(StandardCharsets.UTF_8), "usage: java -jar kb-extract.jar <estate-folder>", "usage");
        Check.contains(err.toString(StandardCharsets.UTF_8), "error:", "the error");
    }

    public void testItsJarHoldsJava11ClassFilesAndNotTheOtherCommands() throws Exception {
        Path jarFile = TestSupport.root().resolve("build/kb-extract.jar");
        if (!Files.isRegularFile(jarFile)) {
            throw new SkipException("build/kb-extract.jar is not built");
        }
        List<String> classes = new ArrayList<>();
        try (JarFile jar = new JarFile(jarFile.toFile())) {
            Check.equal("obi2pbi.cli.KbExtractMain", jar.getManifest().getMainAttributes().getValue("Main-Class"),
                    "Main-Class");
            for (Enumeration<JarEntry> entries = jar.entries(); entries.hasMoreElements();) {
                JarEntry entry = entries.nextElement();
                if (!entry.getName().endsWith(".class")) {
                    continue;
                }
                classes.add(entry.getName());
                try (InputStream in = jar.getInputStream(entry); DataInputStream data = new DataInputStream(in)) {
                    Check.equal(0xCAFEBABE, data.readInt(), entry.getName() + ": class file");
                    data.readUnsignedShort();
                    Check.equal(JAVA_11_CLASS_VERSION, data.readUnsignedShort(), entry.getName() + ": version");
                }
            }
        }
        Check.that(classes.contains("obi2pbi/cli/ExtractCommand.class"), "the extractor: " + classes.size());
        Check.that(!classes.contains("obi2pbi/cli/Main.class") && !classes.contains("obi2pbi/core/Quiz.class")
                && !classes.contains("obi2pbi/core/TableLineage.class"), "not the other commands");
    }
}
