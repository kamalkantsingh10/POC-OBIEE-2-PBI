package obi2pbi;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.stream.Collectors;
import java.util.stream.Stream;

/**
 * The agent and its skills are written once under {@code skills/} and copied unchanged to the two client
 * folders (Architecture AD-13), and they stay short enough for a small context (AD-17).
 *
 * <p>When a copy differs, run {@code ./build.sh skills} (or {@code build.cmd skills}).
 */
public final class SkillCopiesTest {

    private static final String[] CLIENT_FOLDERS = {".agents/skills", ".claude/skills"};
    /** The skill that holds the migration's steps (AD-39); it replaced obiee-migration-agent. */
    private static final String AGENT = "obiee-migration";
    /** Our four agents, copies of BMad's analyst, architect, product manager and developer (AD-39). */
    private static final List<String> OUR_AGENTS = List.of("baahubali", "bhallaladeva", "kattappa", "sivagami");
    /**
     * Copies of BMad skills (AD-39, Story 8.14). They keep BMad's own activation, which runs BMad's resolver with
     * uv and says what to do when that fails, so the words of that activation are allowed in them and nowhere else.
     */
    private static final List<String> BMAD_COPIES = List.of("baahubali", "bhallaladeva", "kattappa", "obiee-mepic", "sivagami");
    private static final int AGENT_LINES = 150;
    private static final int SKILL_LINES = 300;

    private static Path skills() {
        return TestSupport.root().resolve("skills");
    }

    private static List<Path> skillFolders() throws IOException {
        try (Stream<Path> found = Files.list(skills())) {
            return found.filter(Files::isDirectory).sorted().collect(Collectors.toList());
        }
    }

    /** Every file below a folder, as paths relative to it with forward slashes, sorted. */
    private static List<String> files(Path folder) throws IOException {
        if (!Files.isDirectory(folder)) {
            return new ArrayList<>();
        }
        try (Stream<Path> found = Files.walk(folder)) {
            return found.filter(Files::isRegularFile)
                    .map(p -> folder.relativize(p).toString().replace('\\', '/'))
                    .sorted().collect(Collectors.toList());
        }
    }

    private static int lineCount(Path file) throws IOException {
        return Files.readAllLines(file, StandardCharsets.UTF_8).size();
    }

    public void testTheAgentAndItsSkillsAreThere() throws IOException {
        List<String> names = new ArrayList<>();
        for (Path folder : skillFolders()) {
            names.add(folder.getFileName().toString());
            Check.that(Files.isRegularFile(folder.resolve("SKILL.md")), folder + " has a SKILL.md");
            String text = Files.readString(folder.resolve("SKILL.md"), StandardCharsets.UTF_8);
            Check.that(text.startsWith("---\nname: " + folder.getFileName() + "\ndescription: "),
                    folder + "/SKILL.md starts with its name and a description");
        }
        Check.equal(List.of("baahubali", "bhallaladeva", "kattappa", "obiee-as-is", "obiee-ask", "obiee-dummy-data",
                "obiee-mepic", AGENT, "obiee-review", "obiee-test-plan", "obiee-to-be", "obiee-trace", "sivagami"),
                names, "the skills under skills/");
        Check.that(!Files.exists(skills().resolve("obiee-migration-agent")), "there is no obiee-migration-agent (AD-39)");
        for (String agent : OUR_AGENTS) {
            Check.that(Files.isRegularFile(skills().resolve(agent + "/customize.toml")), agent + " has its customize.toml");
        }
        Check.that(Files.isRegularFile(skills().resolve("obiee-as-is/references/document-structure.md")),
                "the as-is skill has its document structure");
        Check.that(Files.isRegularFile(skills().resolve("obiee-trace/references/scoring.md")),
                "the trace skill has its scoring guide");
        Check.that(Files.isRegularFile(skills().resolve("obiee-review/references/matches.md")),
                "the review skill has its match review");
        Check.that(Files.isRegularFile(skills().resolve("obiee-review/references/to-be.md")),
                "the review skill has its to-be review");
        for (String file : new String[] {"document-structure.md", "obiee-features.md", "answers.md"}) {
            Check.that(Files.isRegularFile(skills().resolve("obiee-to-be/references/" + file)),
                    "the to-be skill has references/" + file);
        }
    }

    public void testEachCopyIsIdenticalToTheSkillItWasCopiedFrom() throws IOException {
        for (Path folder : skillFolders()) {
            String name = folder.getFileName().toString();
            List<String> expected = files(folder);
            for (String client : CLIENT_FOLDERS) {
                Path copy = TestSupport.root().resolve(client).resolve(name);
                Check.equal(expected, files(copy), "the files of " + client + "/" + name
                        + " (run ./build.sh skills)");
                for (String file : expected) {
                    Check.sameBytes(Files.readAllBytes(folder.resolve(file)), Files.readAllBytes(copy.resolve(file)),
                            client + "/" + name + "/" + file + " differs from skills/" + name + "/" + file
                                    + " (run ./build.sh skills)");
                }
            }
        }
    }

    public void testSkillFilesStayShort() throws IOException {
        for (Path folder : skillFolders()) {
            String name = folder.getFileName().toString();
            for (String file : files(folder)) {
                int limit = name.equals(AGENT) ? AGENT_LINES : SKILL_LINES;
                int lines = lineCount(folder.resolve(file));
                Check.that(lines < limit, "skills/" + name + "/" + file + " has " + lines
                        + " lines; it must stay under " + limit);
            }
        }
    }

    public void testTheCopilotEntriesLoadOurAgentsFromTheAgentsFolder() throws IOException {
        for (String agent : OUR_AGENTS) {
            Path entry = TestSupport.root().resolve(".github/agents/" + agent + ".agent.md");
            Check.that(Files.isRegularFile(entry), entry + " exists");
            String text = Files.readString(entry, StandardCharsets.UTF_8);
            Check.that(text.startsWith("---\ndescription: "), entry + " starts with a description");
            Check.contains(text, "{project-root}/.agents/skills/" + agent + "/SKILL.md", entry + " loads the agent's skill");
        }
        Check.that(!Files.exists(TestSupport.root().resolve(".github/agents/obiee-migration-agent.agent.md")),
                "there is no Copilot entry for obiee-migration-agent (AD-39)");
    }

    /**
     * AD-13, as changed on 11 December 2026: the jar builds the Knowledge Base, cuts Slices and checks documents;
     * after that a skill may use Python, with nothing but its standard library, because the target system has
     * Python and cannot install libraries. So nothing may lean on BMad's scripts, on uv, or on an installed
     * package, and the skills use Python only to run tools/kb.py.
     */
    public void testSkillsDependOnNothingButJavaAndPlainPython() throws IOException {
        for (Path folder : skillFolders()) {
            String skill = folder.getFileName().toString();
            // Since Epic 7 every skill calls the tool, tools/kb.py, and nothing else of Python: no module run with -m.
            boolean mayUsePython = true;
            // A copy of a BMad skill keeps BMad's activation (uv run of BMad's resolver, with its fallback).
            String[] bannedHere = BMAD_COPIES.contains(skill)
                    ? new String[] {"pip install", "pip3 install", "conda ", "python -m", "python3 -m", "import pandas", "import numpy"}
                    : new String[] {"uv run", "_bmad", "{skill-root}", "pip install", "pip3 install", "conda ", "python -m", "python3 -m",
                            "import pandas", "import numpy"};
            for (String file : files(folder)) {
                String text = Files.readString(folder.resolve(file), StandardCharsets.UTF_8);
                for (String banned : bannedHere) {
                    Check.that(!text.contains(banned), "skills/" + folder.getFileName() + "/" + file
                            + " must not mention '" + banned + "'");
                }
                if (!mayUsePython) {
                    for (String banned : new String[] {"python3", "python -m", ".py"}) {
                        Check.that(!text.contains(banned), "skills/" + folder.getFileName() + "/" + file
                                + " must not mention '" + banned + "'");
                    }
                }
                // One tool, one way to call it: no other script, and no module run with -m.
                for (String banned : new String[] {"python -m", "python3 -m", "tools/kbq"}) {
                    Check.that(!text.contains(banned), "skills/" + folder.getFileName() + "/" + file
                            + " must not mention '" + banned + "'");
                }
            }
        }
        Check.that(Files.isRegularFile(TestSupport.root().resolve("tools/kb.py")), "the tool the ask skill calls is there");
        Check.that(!Files.exists(TestSupport.root().resolve("tools/kbq.py")), "the query library of 11 December is gone");
    }
}
