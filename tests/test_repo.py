"""Conformance checks for the harness repository itself."""
import json
import re
import shutil
import unittest

from helpers import REPO, make_repo
from dah import budget, mdparse
from dah.config import DEFAULTS, load_config
from dah.score import evaluate_path
from dah.tools import new_spec

SKILL_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
DERIVED = {"rpi", "design-thinking", "inputs", "brd", "prd"}


def frontmatter(path):
    meta, _ = mdparse.split_frontmatter(path.read_text(encoding="utf-8"))
    return meta


class RepoTests(unittest.TestCase):
    def test_config_matches_defaults(self):
        self.assertEqual(json.loads((REPO / "dah.json").read_text()), DEFAULTS)

    def test_budgets(self):
        self.assertEqual(budget.measure(REPO, load_config(REPO)).violations, [])

    def test_skills_follow_agent_skills_spec_and_license_allocation(self):
        skills = sorted((REPO / ".agents" / "skills").iterdir())
        self.assertEqual({p.name for p in skills}, DERIVED | {"req-review", "ship"})
        notice = (REPO / "NOTICE.md").read_text()
        for skill in skills:
            meta = frontmatter(skill / "SKILL.md")
            self.assertEqual(meta["name"], skill.name)
            self.assertTrue(SKILL_NAME_RE.match(meta["name"]) and len(meta["name"]) <= 64)
            self.assertTrue(0 < len(meta["description"]) <= 1024)
            expected = "MIT AND CC-BY-4.0" if skill.name in DERIVED else "MIT"
            self.assertEqual(meta["license"], expected, skill.name)
            if skill.name in DERIVED:
                self.assertIn(f".agents/skills/{skill.name}/", notice)
            for ref in re.findall(r"`((?:references|assets)/[\w.-]+)`", (skill / "SKILL.md").read_text()):
                self.assertTrue((skill / ref).is_file(), f"{skill.name}: {ref}")

    def test_agents_point_to_existing_skills(self):
        agents = list((REPO / ".github" / "agents").glob("*.agent.md")) + list((REPO / ".claude" / "agents").glob("*.md"))
        self.assertEqual(len(agents), 6)
        for agent in agents:
            meta = frontmatter(agent)
            self.assertTrue(meta.get("name") and meta.get("description"), agent.name)
            for ref in re.findall(r"`(\.agents/skills/[\w./-]+)`", agent.read_text()):
                self.assertTrue((REPO / ref).is_file(), f"{agent.name}: {ref}")

    def test_agents_md_skill_index_and_claude_import(self):
        text = (REPO / "AGENTS.md").read_text()
        for ref in re.findall(r"`(\.agents/skills/[\w./-]+)`", text):
            self.assertTrue((REPO / ref).is_file(), ref)
        self.assertEqual((REPO / "CLAUDE.md").read_text().strip(), "@AGENTS.md")

    def test_host_configs_wire_hook_and_mcp(self):
        hook_files = [".github/hooks/dah.json", ".claude/settings.json", ".codex/hooks.json",
                      ".gemini/settings.json", ".cursor/hooks.json"]
        mcp_files = [".mcp.json", ".cursor/mcp.json", ".vscode/mcp.json", ".gemini/settings.json"]
        for rel in hook_files:
            self.assertIn("python3 -m dah hook", json.dumps(json.loads((REPO / rel).read_text())), rel)
        for rel in mcp_files:
            self.assertIn("python3 -m dah mcp", json.dumps(json.loads((REPO / rel).read_text())), rel)
        self.assertIn("[mcp_servers.dah]", (REPO / ".codex" / "config.toml").read_text())
        gemini = json.loads((REPO / ".gemini" / "settings.json").read_text())
        self.assertIn("AGENTS.md", gemini["context"]["fileName"])


class TemplateTests(unittest.TestCase):
    def setUp(self):
        self.root = make_repo()
        shutil.copytree(REPO / ".agents", self.root / ".agents")
        self.config = load_config(self.root)

    def tearDown(self):
        shutil.rmtree(self.root)

    def test_scaffold_from_shipped_templates(self):
        spec = new_spec(self.root, self.config, "demo", "Demo", ["brd", "prd"])
        for name in ("inputs.md", "brd.md", "prd.md", "log.md"):
            self.assertNotIn("{{", (spec / name).read_text(), name)
        for kind in ("inputs", "brd", "prd"):
            result = evaluate_path(spec / f"{kind}.md", self.root, self.config)
            missing = [f for f in result.metrics["sections"].findings if f.startswith("missing")]
            self.assertEqual(missing, [], kind)
            self.assertEqual(result.status, "draft")
            self.assertEqual(result.metrics["placeholders"].score, 1.0, kind)
            self.assertEqual(frontmatter(spec / f"{kind}.md")["spec"], "demo")

    def test_rpi_templates_parse(self):
        for name in ("research.md", "plan.md", "review.md"):
            path = REPO / ".agents" / "skills" / "rpi" / "assets" / name
            meta = frontmatter(path)
            self.assertEqual(meta["doc"], name[:-3])


if __name__ == "__main__":
    unittest.main()
