"""Our agents' menus and the migration's steps agree (stories 7.8 and 8.13, Architecture AD-39).

Our agents (Kattappa, Sivagami, Bhallaladeva, Baahubali) are copies of BMad's analyst, architect, product manager and
developer, in skills/<name>/customize.toml: BMad's original menu, then the migration's steps for that role, each
invoking the skill obiee-migration at one step. That skill's table of steps names, in its last column, the roles
that offer each step. The test fails when a step is on one side and missing from the other, or offered by nobody.
"""

import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
AGENT = os.path.join(ROOT, "skills", "obiee-migration", "SKILL.md")
SKILLS = os.path.join(ROOT, "skills")

# role in the steps' table -> (our agent's skill, the BMad agent it copies)
OUR_AGENTS = {"analyst": ("kattappa", "bmad-agent-analyst"), "architect": ("sivagami", "bmad-agent-architect"),
              "product manager": ("bhallaladeva", "bmad-agent-pm"), "developer": ("baahubali", "bmad-agent-dev")}
PREFIX = "OBIEE migration: "
HAND_OVER = re.compile(r'^Invoke the `obiee-migration` skill and do its step \\"(.+)\\"\.$')


def toml_menu(path):
    """The [[agent.menu]] entries of a customization file, as dicts of their string keys (the few forms used here)."""
    entries = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line == "[[agent.menu]]":
                entries.append({})
                continue
            match = re.match(r'^(\w+) = "((?:[^"\\]|\\.)*)"$', line)
            if match and entries:
                entries[-1][match.group(1)] = match.group(2)
    return entries


def agent_menu():
    """{item name: set of BMad agents} from the agent's menu table."""
    items = {}
    with open(AGENT, encoding="utf-8") as handle:
        text = handle.read()
    menu = text[text.index("## The steps"):]
    menu = menu[:menu.index("\n## ", 3)]
    for line in menu.splitlines():
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line)[1:-1]]
        if len(cells) == 4 and cells[0].isdigit():
            items[cells[1]] = {c.strip() for c in cells[3].split(",") if c.strip()}
    return items


def ours(entries):
    return [e for e in entries if e.get("description", "").startswith(PREFIX)]


class MenuParityTest(unittest.TestCase):
    def test_each_of_our_agents_offers_exactly_the_steps_of_its_role(self):
        items = agent_menu()
        self.assertGreater(len(items), 10)
        for who, (skill, _) in OUR_AGENTS.items():
            path = os.path.join(SKILLS, skill, "customize.toml")
            self.assertTrue(os.path.isfile(path), path)
            offered = set()
            for entry in ours(toml_menu(path)):
                self.assertEqual({"code", "description", "prompt"}, set(entry), entry)
                name = entry["description"][len(PREFIX):]
                hand_over = HAND_OVER.match(entry["prompt"])
                self.assertIsNotNone(hand_over, entry)
                self.assertEqual(name, hand_over.group(1), "the description and the prompt name different steps")
                offered.add(name)
            marked = {name for name, whom in items.items() if who in whom}
            self.assertEqual(marked, offered, "%s's menu and the steps marked '%s' differ" % (skill, who))

    def test_each_bmad_item_of_our_agents_is_its_originals(self):
        # The owner chose which of the original's items to keep; whatever is kept is the original's, unchanged.
        for who, (skill, bmad) in OUR_AGENTS.items():
            original = os.path.join(ROOT, ".claude", "skills", bmad, "customize.toml")
            if not os.path.isfile(original):
                continue
            theirs = {e.get("code"): e for e in toml_menu(original)}
            for entry in toml_menu(os.path.join(SKILLS, skill, "customize.toml")):
                if not entry.get("description", "").startswith(PREFIX):
                    self.assertEqual(theirs.get(entry.get("code")), entry, "%s: %s" % (skill, entry.get("code")))

    def test_codes_are_used_once_in_each_menu(self):
        for skill, _ in OUR_AGENTS.values():
            codes = [e.get("code") for e in toml_menu(os.path.join(SKILLS, skill, "customize.toml"))]
            self.assertEqual(sorted(set(codes)), sorted(codes), skill)

    def test_every_step_is_on_the_menu_of_one_of_our_agents(self):
        unowned = sorted(name for name, whom in agent_menu().items() if not whom)
        self.assertEqual([], unowned)
        for name, whom in agent_menu().items():
            self.assertLessEqual(whom, set(OUR_AGENTS), name)

    def test_there_is_no_separate_migration_agent_and_bmads_agents_carry_none_of_our_steps(self):
        self.assertFalse(os.path.exists(os.path.join(SKILLS, "obiee-migration-agent")))
        self.assertFalse(os.path.exists(os.path.join(ROOT, ".github", "agents", "obiee-migration-agent.agent.md")))
        for _, bmad in OUR_AGENTS.values():
            self.assertFalse(os.path.exists(os.path.join(ROOT, "_bmad", "custom", bmad + ".toml")), bmad)

    def test_the_owners_choices_of_menu_items_hold(self):
        # Story 8.14: Baahubali does the MEPIC stories and carries none of BMad's code items; Bhallaladeva no BMad
        # planning item (the MEPIC is ours).
        codes = lambda skill: {e.get("code") for e in toml_menu(os.path.join(SKILLS, skill, "customize.toml"))}
        self.assertEqual(set(), codes("baahubali") & {"BD", "QA", "CR", "SP", "ER"})
        self.assertEqual(set(), codes("bhallaladeva") & {"PRD", "CE", "IR", "CC"})
        self.assertIn("Do a MEPIC story", agent_menu())
        self.assertEqual({"developer"}, agent_menu()["Do a MEPIC story"])

    def test_each_of_our_agents_has_a_copilot_agent_file(self):
        for skill, _ in OUR_AGENTS.values():
            path = os.path.join(ROOT, ".github", "agents", skill + ".agent.md")
            self.assertTrue(os.path.isfile(path), path)
            with open(path, encoding="utf-8") as handle:
                self.assertIn(".agents/skills/%s/SKILL.md" % skill, handle.read())

    def test_every_skill_the_agent_sends_to_exists(self):
        with open(AGENT, encoding="utf-8") as handle:
            named = set(re.findall(r"`\.\./(obiee-[a-z-]+)/", handle.read()))
        self.assertIn("obiee-as-is", named)
        missing = sorted(n for n in named if not os.path.isfile(os.path.join(SKILLS, n, "SKILL.md")))
        self.assertEqual([], missing)


if __name__ == "__main__":
    unittest.main()
