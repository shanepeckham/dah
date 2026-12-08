"""Conformance checks for the harness repository itself."""
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from helpers import REPO, make_repo
from dah import budget, install, mdparse, plugin, tools
from dah.config import DEFAULTS, load_config
from dah.score import evaluate_path
from dah.tools import new_spec

SKILL_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LENGTH_CAP_RE = re.compile(
    r"\b(?:at most|up to|under|within|no more than)\s+\d[\d,]*\s+(?:lines?|words?|sentences?|bullets?|rows?)\b"
    r"|\b\d+\s*-\s*\d+\s+(?:lines|words|sentences|bullets|rows)\b", re.IGNORECASE)
DERIVED = {"dah-rpi", "dah-design-thinking", "dah-inputs", "dah-brd", "dah-prd"}


def frontmatter(path):
    meta, _ = mdparse.split_frontmatter(path.read_text(encoding="utf-8"))
    return meta


class RepoTests(unittest.TestCase):
    def test_config_matches_defaults(self):
        self.assertEqual(json.loads((REPO / "dah.json").read_text()), DEFAULTS)

    def test_budgets(self):
        self.assertEqual(budget.measure(REPO, load_config(REPO)).violations, [])
        paths = [path for files in budget.PHASES.values() for path in files]
        paths += [mine for mine, _ in budget.TEMPLATES.values()] + list(tools.TEMPLATES.values()) + install.CORE_COPIES
        paths += [path for host in install.HOSTS.values() for paths_ in host.values() for path in paths_]
        self.assertEqual([path for path in paths if not (REPO / path).is_file()], [])

    def test_skills_follow_agent_skills_spec_and_license_allocation(self):
        skills = sorted((REPO / ".agents" / "skills").iterdir())
        self.assertEqual({p.name for p in skills}, DERIVED | {
            "dah-deck", "dah-knowledge-base", "dah-req-review", "dah-ship", "dah-workshop-questions",
        })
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
        self.assertEqual(len(agents), 8)
        for agent in agents:
            meta = frontmatter(agent)
            self.assertTrue(meta.get("name") and meta.get("description"), agent.name)
            for ref in re.findall(r"`(\.agents/skills/[\w./-]+)`", agent.read_text()):
                self.assertTrue((REPO / ref).is_file(), f"{agent.name}: {ref}")

    def test_skills_state_goal_and_done_and_stop(self):
        for skill in (REPO / ".agents" / "skills").iterdir():
            text = (skill / "SKILL.md").read_text()
            self.assertRegex(text, r"(?m)(?:^|\. )Goal: ", skill.name)
            self.assertIn("\n## Done and stop\n", text, skill.name)

    def test_prd_skill_uses_three_part_contract(self):
        text = (REPO / ".agents" / "skills" / "dah-prd" / "SKILL.md").read_text()
        headings = re.findall(r"(?m)^## (.+)$", text)

        self.assertEqual(headings, ["Goal", "Required output", "Done and stop"])
        self.assertNotRegex(text, r"(?m)^\d+\.")
        self.assertIn("assets/prd.md", text)
        self.assertIn("represent every settled upstream item that belongs in the PRD", text)
        self.assertIn("[When <trigger>,] the <system> shall <response>", text)
        self.assertIn("Keep each FR to one behavior", text)
        self.assertIn("As a <role>, I want <goal>, so that <benefit>", text)
        self.assertIn("threshold, unit, comparator", text)
        self.assertIn("Given <context>, when <action>, then <observable result>", text)
        self.assertIn("unique IDs across the spec", text)
        self.assertIn("Do not re-emit or redefine any upstream item as a new PRD item", text)
        self.assertIn("In Risks and Open Questions, list only new items", text)
        self.assertIn("refer to inherited items by ID only in prose, not as standalone list entries", text)
        self.assertIn("even when a related BR states the desired outcome", text)
        self.assertIn("do not draft an FR/US or AC for that behavior or choose a fallback", text)
        self.assertIn("If a BR leaves test-critical behavior ambiguous, do not infer the rule", text)
        self.assertIn("Treat undefined scope terms", text)
        self.assertIn("even when they appear upstream", text)
        self.assertIn("undefined selectable values or single-versus-multiple selection semantics", text)
        self.assertIn("record a new `Q-###` with a named owner", text)
        self.assertIn("system or record set, not only an interval or method", text)
        self.assertIn("explicit comparator and unit", text)
        self.assertIn("the upstream item that states each numeric threshold", text)
        self.assertIn("for any repeated numeric threshold, its establishing source or governing NFR", text)
        self.assertIn("cite each deferred BR once in parentheses", text)
        self.assertIn("do not use an upstream ID as a PRD item label or repeat it in another section", text)
        self.assertIn("dah eval", text)
        self.assertIn("without gaming a metric", text)
        self.assertIn("after it runs, set status to `review`", text)
        self.assertIn("Otherwise, retain `draft`; never set `approved`", text)
        plugin_skill = REPO / "plugins" / "disciplined-ai-harness" / "skills" / "dah-prd" / "SKILL.md"
        self.assertEqual(plugin_skill.read_bytes(), plugin.generated_files(REPO)["skills/dah-prd/SKILL.md"])

    def test_agent_artifacts_have_no_unsourced_length_caps(self):
        files = [REPO / "AGENTS.md"] + sorted((REPO / ".agents" / "skills").rglob("*.md"))
        files += sorted((REPO / ".github" / "agents").glob("*.agent.md")) + sorted((REPO / ".claude" / "agents").glob("*.md"))
        hits = [f"{path.relative_to(REPO)}: {m.group(0)}" for path in files for m in LENGTH_CAP_RE.finditer(path.read_text())]
        self.assertEqual(hits, [])

    def test_handoffs_target_existing_agents(self):
        agents = list((REPO / ".github" / "agents").glob("*.agent.md"))
        names = {frontmatter(agent)["name"] for agent in agents}
        targets = [t for agent in agents for t in re.findall(r"(?m)^\s+agent:\s*(.+?)\s*$", agent.read_text())]
        self.assertTrue(targets)
        self.assertEqual([t for t in targets if t not in names], [])

    def test_agents_md_skill_index_and_claude_import(self):
        text = (REPO / "AGENTS.md").read_text()
        for ref in re.findall(r"`(\.agents/skills/[\w./-]+)`", text):
            self.assertTrue((REPO / ref).is_file(), ref)
        self.assertEqual((REPO / "CLAUDE.md").read_text().strip(), "@AGENTS.md")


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
            path = REPO / ".agents" / "skills" / "dah-rpi" / "assets" / name
            meta = frontmatter(path)
            self.assertEqual(meta["doc"], name[:-3])


@unittest.skipUnless(importlib.util.find_spec("pptx"), "python-pptx not installed")
class DeckBuilderTests(unittest.TestCase):
    SKILL = REPO / ".agents" / "skills" / "dah-deck"

    def build(self, spec, *extra):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "deck.json"
            path.write_text(json.dumps(spec), encoding="utf-8")
            run = subprocess.run([sys.executable, str(self.SKILL / "scripts" / "build_deck.py"), str(path),
                                  "-o", str(Path(tmp) / "deck.pptx"), *extra], capture_output=True, text=True)
        return run.returncode, json.loads(run.stdout)["findings"]

    def test_example_spec_builds_without_errors(self):
        code, findings = self.build(json.loads((self.SKILL / "assets" / "deck.json").read_text()))
        self.assertEqual((code, [f for f in findings if f["severity"] == "error"]), (0, []))

    def test_overflow_and_restricted_terms_are_errors(self):
        spec = {"slides": [{"layout": "bullets", "title": "Acme results", "notes": "n",
                            "bullets": ["word " * 60] * 20}]}
        code, findings = self.build(spec, "--deny", "Acme")
        messages = " ".join(f["message"] for f in findings if f["severity"] == "error")
        self.assertEqual(code, 1)
        self.assertIn("overflows", messages)
        self.assertIn("Acme", messages)


if __name__ == "__main__":
    unittest.main()
