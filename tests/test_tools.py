import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from helpers import FIXTURES, REPO, good_spec, make_repo, run
from dah import budget, install, tools
from dah.config import load_config
from dah.spec import load_spec
from dah.trace import matrix, trace

PLAN = """# Plan
- [x] T-001 (FR-001, AC-001): Build capture screen.
- [ ] T-002 (FR-002): Build readability check.
- [ ] T-003 (FR-003, FR-004, US-001, NFR-001, NFR-002): Attach, retain, and performance work.
"""
REVIEW = """# Review
- RV-001 (T-001, AC-001): Capture screen meets AC-001.
"""


class TraceTests(unittest.TestCase):
    def setUp(self):
        self.root = make_repo(git=True)
        self.spec_path = good_spec(self.root)
        (self.spec_path / "plan.md").write_text(PLAN, encoding="utf-8")
        self.config = load_config(self.root)

    def tearDown(self):
        shutil.rmtree(self.root)

    def load(self):
        return load_spec(self.spec_path, self.root, self.config)

    def commit(self, message):
        run(["git", "add", "-A"], self.root)
        run(["git", "commit", "-q", "-m", message], self.root)

    def test_coverage_and_required_links(self):
        result = trace(self.load(), self.root)
        self.assertTrue(result.ok, result.gaps)
        self.assertEqual(result.coverage["FR/US with AC"], (5, 5))
        self.assertEqual(result.coverage["FR/US/NFR planned"], (7, 7))
        plan = "# Plan\n- [x] T-001 (FR-001, AC-001): Build capture screen.\n\n## Deferred\n\n- Later loop (pilot first; owner Sam Ito): FR-002, FR-003, FR-004, US-001, NFR-001, NFR-002.\n"
        (self.spec_path / "plan.md").write_text(plan, encoding="utf-8")
        result = trace(self.load(), self.root)
        self.assertEqual([gap for gap in result.gaps if "duplicate" in gap], [])
        self.assertNotIn("not planned", " ".join(result.warnings))
        self.assertIn("deferred: FR-002, FR-003, FR-004, US-001, NFR-001, NFR-002", result.warnings)

    def test_end_to_end_chain_with_qualified_trailer_and_review(self):
        (self.spec_path / "review.md").write_text(REVIEW, encoding="utf-8")
        state = {"slug": "receipts", "phase": "review"}
        (self.spec_path / "state.json").write_text(json.dumps(state), encoding="utf-8")
        self.assertIn("T-001 done without a commit 'Refs: receipts/T-001'", trace(self.load(), self.root).gaps)
        self.commit("feat: capture screen\n\nRefs: receipts/T-001, receipts/FR-001")
        result = trace(self.load(), self.root)
        self.assertTrue(result.ok, result.gaps)
        self.assertEqual(result.coverage["done T committed"], (1, 1))
        self.assertEqual(result.coverage["RV linked"], (1, 1))
        table = matrix(self.load(), result)
        self.assertRegex(table, r"\| FR-001 \| BR-001 \| AC-001 \| T-001 \| [0-9a-f]{8} \| RV-001 \|")

    def test_unqualified_trailers_and_two_specs_sharing_ids(self):
        other = good_spec(self.root, "other")
        (other / "plan.md").write_text(PLAN, encoding="utf-8")
        self.commit("feat: work\n\nRefs: other/T-001, T-002")
        mine = trace(self.load(), self.root)
        self.assertNotIn("T-001", mine.commits)
        self.assertEqual(mine.unqualified, ["T-002"])
        theirs = trace(load_spec(other, self.root, self.config), self.root)
        self.assertIn("T-001", theirs.commits)

    def test_missing_links_are_gaps(self):
        prd = self.spec_path / "prd.md"
        prd.write_text(prd.read_text().replace("- AC-005 (US-001)", "- AC-005 (FR-001)"), encoding="utf-8")
        (self.spec_path / "plan.md").write_text(PLAN + "- [ ] T-004: Untraced chore.\n", encoding="utf-8")
        gaps = trace(self.load(), self.root).gaps
        self.assertIn("US-001 has no AC", gaps)
        self.assertIn("T-004 cites no FR/US/NFR/AC", gaps)


class CheckAndStatusTests(unittest.TestCase):
    def setUp(self):
        self.root = make_repo()
        self.spec_path = good_spec(self.root)
        self.config = load_config(self.root)

    def tearDown(self):
        shutil.rmtree(self.root)

    def test_check_passes_on_good_spec(self):
        ok, text = tools.check(self.root, self.config)
        self.assertTrue(ok, text)
        self.assertIn("Result: PASS", text)

    def test_check_fails_draft_duplicates_and_writes_step_summary(self):
        prd = self.spec_path / "prd.md"
        prd.write_text(prd.read_text().replace("status: review", "status: draft").replace("- RSK-002", "- RSK-001"))
        summary = Path(tempfile.mkstemp()[1])
        os.environ["GITHUB_STEP_SUMMARY"] = str(summary)
        try:
            ok, text = tools.check(self.root, self.config)
        finally:
            del os.environ["GITHUB_STEP_SUMMARY"]
        self.assertFalse(ok)
        self.assertIn("gate duplicate_ids", text)
        self.assertIn("Result: FAIL", summary.read_text())
        summary.unlink()

    def test_strict_fails_review_doc_below_ready(self):
        poor = self.root / "specs" / "poor"
        poor.mkdir()
        shutil.copy(FIXTURES / "poor" / "inputs.md", poor / "inputs.md")
        text = (FIXTURES / "poor" / "brd.md").read_text().replace("status: draft", "status: review")
        text = text.replace("- BO-001: Improve user satisfaction significantly.",
                            "- BO-001 (DEC-001): Raise user satisfaction from 60% to 75% by 2027-03-31.")
        text += "\n## Decisions\n\n- DEC-001: Satisfaction baseline of 60% and target of 75% agreed by Product lead Sam Ito on 2026-09-01.\n"
        (poor / "brd.md").write_text(text, encoding="utf-8")
        ok, _ = tools.check(self.root, self.config, strict=False)
        strict_ok, text = tools.check(self.root, self.config, strict=True)
        self.assertTrue(ok)
        self.assertFalse(strict_ok, text)

    def test_check_warns_on_rpi_doc_word_budget(self):
        limit = self.config["word_budgets"]["plan"]
        plan = self.spec_path / "plan.md"
        plan.write_text("<!-- " + "note " * limit + "-->\n" + "word " * limit + "\n", encoding="utf-8")
        self.assertNotIn("plan.md:", tools.check(self.root, self.config)[1])
        plan.write_text("word " * (limit + 1) + "\n", encoding="utf-8")
        for strict in (False, True):
            ok, text = tools.check(self.root, self.config, strict=strict)
            self.assertTrue(ok, text)
            self.assertIn(f"- receipts plan.md: {limit + 1} words > budget {limit}", text.split("Warnings:")[1])

    def test_targets_gate_warns_in_draft_and_fails_at_review(self):
        (self.spec_path / "prd.md").unlink()
        brd = self.spec_path / "brd.md"
        old = "- BO-001 (IN-003, DEC-001): Cut claims rejected for missing or unreadable receipts from 18% to 5% by 2027-03-31."
        text = brd.read_text()
        self.assertIn(old, text)
        text = text.replace(old, "- BO-001 (IN-003, Q-001): Cut claims rejected for missing or unreadable receipts from 18% to a target set by Q-001.")
        brd.write_text(text.replace("status: review", "status: draft"), encoding="utf-8")
        ok, report_text = tools.check(self.root, self.config)
        self.assertTrue(ok, report_text)
        self.assertIn("brd.md: gate targets (BO-001 no target, no deadline) at status draft", report_text.split("Warnings:")[1])
        brd.write_text(brd.read_text().replace("status: draft", "status: review"), encoding="utf-8")
        ok, report_text = tools.check(self.root, self.config)
        self.assertFalse(ok)
        self.assertIn("gate targets (BO-001 no target, no deadline)", report_text.split("Errors:")[1])

    def test_trace_gaps_block_from_plan_phase(self):
        (self.spec_path / "plan.md").write_text("- [ ] T-001: Untraced.\n", encoding="utf-8")
        self.assertTrue(tools.check(self.root, self.config)[0])
        (self.spec_path / "state.json").write_text(json.dumps({"phase": "plan"}), encoding="utf-8")
        self.assertFalse(tools.check(self.root, self.config)[0])

    def test_status_table(self):
        table = tools.status(self.root, self.config)
        self.assertIn("| receipts | specify | 100 ready (review)", table)

    def test_next_id_is_spec_wide(self):
        self.assertEqual(tools.next_id(self.spec_path, "rsk", self.root, self.config), "RSK-003")
        self.assertEqual(tools.next_id(self.spec_path, "T", self.root, self.config), "T-001")

    def test_new_spec_scaffold(self):
        path = tools.new_spec(self.root, self.config, "field-app", "Field app", ["brd"])
        self.assertTrue((path / "inputs.md").is_file() and (path / "brd.md").is_file())
        self.assertEqual(json.loads((path / "state.json").read_text())["phase"], "discover")
        with self.assertRaises(Exception):
            tools.new_spec(self.root, self.config, "Bad Slug")

    def test_watch_once_prints_scorecards(self):
        lines = []
        tools.watch(self.root, self.config, self.spec_path, once=True, out=lines.append)
        self.assertEqual(len(lines), 3)
        self.assertTrue(all(line.startswith("DAH specs/receipts/") for line in lines))


class BudgetTests(unittest.TestCase):
    def test_budget_violation_and_phase_load(self):
        root = make_repo({"AGENTS.md": "x" * 3604, ".agents/skills/dah-rpi/SKILL.md": "y" * 400})
        try:
            result = budget.measure(root, load_config(root))
            self.assertIn("AGENTS.md (always_on) 901 > 900", result.violations)
            research = dict((name, used) for name, used, _, _ in result.phases)["rpi research"]
            self.assertEqual(research, 1001)
        finally:
            shutil.rmtree(root)


class InstallTests(unittest.TestCase):
    def setUp(self):
        self.source = Path(tempfile.mkdtemp(prefix="dah-src-"))
        files = {
            "dah.json": "{}", "AGENTS.md": "# Disciplined AI Harness\n", "dah/__init__.py": "",
            ".agents/skills/dah-rpi/SKILL.md": "skill", ".github/hooks/dah.json": "{}",
            ".claude/settings.json": json.dumps({"hooks": {"PostToolUse": [
                {"matcher": "Edit|Write", "hooks": [{"type": "command", "command": "python3 -m dah hook"}]}]}}),
            ".mcp.json": json.dumps({"mcpServers": {"dah": {"command": "sh", "args": ["-c", "python3 -m dah mcp"]}}}),
            ".gemini/settings.json": json.dumps({"context": {"fileName": ["AGENTS.md", "GEMINI.md"]}}),
            ".codex/config.toml": "[mcp_servers.dah]\ncommand = \"sh\"\n",
        }
        for rel, text in files.items():
            path = self.source / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        self.target = Path(tempfile.mkdtemp(prefix="dah-dst-"))

    def tearDown(self):
        shutil.rmtree(self.source)
        shutil.rmtree(self.target)

    def write(self, rel, data):
        path = self.target / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")

    def test_additive_merge_keeps_existing_settings(self):
        self.write(".claude/settings.json", {"model": "x", "hooks": {"PostToolUse": [{"matcher": "Bash", "hooks": []}]}})
        self.write(".mcp.json", {"mcpServers": {"github": {"command": "gh"}}})
        self.write(".gemini/settings.json", {"context": {"fileName": "GEMINI.md"}, "theme": "dark"})
        self.write(".codex/config.toml", "model = \"gpt\"\n")
        actions = install.install(self.target, source=self.source)
        claude = json.loads((self.target / ".claude/settings.json").read_text())
        self.assertEqual(claude["model"], "x")
        self.assertEqual(len(claude["hooks"]["PostToolUse"]), 2)
        mcp = json.loads((self.target / ".mcp.json").read_text())
        self.assertEqual(set(mcp["mcpServers"]), {"github", "dah"})
        gemini = json.loads((self.target / ".gemini/settings.json").read_text())
        self.assertEqual(gemini["context"]["fileName"], ["GEMINI.md", "AGENTS.md"])
        self.assertIn("[mcp_servers.dah]", (self.target / ".codex/config.toml").read_text())
        self.assertIn("merge .claude/settings.json (+hooks.PostToolUse[+])", actions)
        again = install.install(self.target, source=self.source)
        self.assertTrue(all(not a.startswith(("merge", "create")) for a in again), again)

    def test_existing_agents_md_and_dry_run(self):
        self.write("AGENTS.md", "# Team rules\n")
        actions = install.install(self.target, ["copilot"], dry_run=True, source=self.source)
        self.assertTrue(any(a.startswith("would keep AGENTS.md (exists) merge") for a in actions))
        self.assertFalse((self.target / "dah").exists())

    def test_invalid_json_is_not_overwritten(self):
        self.write(".mcp.json", "{not json")
        actions = install.install(self.target, ["claude"], source=self.source)
        self.assertEqual((self.target / ".mcp.json").read_text(), "{not json")
        self.assertTrue(any("invalid JSON" in a for a in actions))
        self.assertEqual((self.target / "CLAUDE.md").read_text(), "@AGENTS.md\n")

    def test_upgrade_old_dah_entries_with_real_host_files(self):
        old_hook = {"type": "command", "command": "cd x && python3 -m dah hook --host auto", "timeout": 15}
        old_mcp = {"command": "sh", "args": ["-c", "cd x && exec python3 -m dah mcp"]}
        team_hook = {"matcher": "Bash", "hooks": [{"type": "command", "command": "./audit.sh"}]}
        self.write(".claude/settings.json", {"model": "x", "hooks": {"PostToolUse": [
            team_hook, {"matcher": "Edit|Write|MultiEdit", "hooks": [old_hook]}]}})
        self.write(".mcp.json", {"mcpServers": {"github": {"command": "gh"}, "dah": old_mcp}})
        self.write(".vscode/mcp.json", {"servers": {"dah": dict(old_mcp, type="stdio")}})
        self.write(".codex/config.toml", 'model = "gpt"\n\n[mcp_servers.dah]\ncommand = "sh"\n'
                   'args = ["-c", "python3 -m dah mcp"]\n\n[other]\nx = 1\n')
        install.install(self.target, source=REPO)
        current = {rel: json.loads((REPO / rel).read_text()) for rel in (".claude/settings.json", ".mcp.json", ".vscode/mcp.json")}
        claude = json.loads((self.target / ".claude/settings.json").read_text())
        self.assertEqual(claude["model"], "x")
        self.assertEqual(claude["hooks"]["PostToolUse"], [team_hook] + current[".claude/settings.json"]["hooks"]["PostToolUse"])
        mcp = json.loads((self.target / ".mcp.json").read_text())
        self.assertEqual(mcp["mcpServers"]["github"], {"command": "gh"})
        self.assertEqual(mcp["mcpServers"]["dah"], current[".mcp.json"]["mcpServers"]["dah"])
        vscode = json.loads((self.target / ".vscode/mcp.json").read_text())
        self.assertEqual(vscode["servers"]["dah"], current[".vscode/mcp.json"]["servers"]["dah"])
        toml = (self.target / ".codex/config.toml").read_text()
        self.assertEqual(toml.count("[mcp_servers.dah]"), 1)
        self.assertIn("dah.launch", toml)
        self.assertIn('model = "gpt"', toml)
        self.assertIn("[other]\nx = 1", toml)
        again = install.install(self.target, source=REPO)
        self.assertTrue(all(not a.startswith(("merge", "create")) for a in again), again)

    def test_unknown_host(self):
        with self.assertRaises(ValueError):
            install.install(self.target, ["vim"], source=self.source)


if __name__ == "__main__":
    unittest.main()


class GuidanceTests(unittest.TestCase):
    def setUp(self):
        from dah.guidance import resolve
        self.resolve = resolve
        self.config = load_config(REPO)

    def test_auto_picks_mode_from_model_patterns(self):
        self.assertEqual(self.resolve(self.config, "Claude-Opus-5.5").mode, "lean")
        self.assertEqual(self.resolve(self.config, "gpt-6.2-astra").mode, "lean")
        self.assertEqual(self.resolve(self.config, "claude-sonnet-5.5").mode, "full")
        self.assertEqual(self.resolve(self.config, "gpt-6.2-sol").mode, "lean")
        self.assertEqual(self.resolve(self.config, "claude-haiku-5.5").mode, "full")

    def test_full_phases_override_model_under_auto(self):
        self.assertEqual(self.resolve(self.config, "gpt-6.2-sol", "Implement").mode, "full")
        self.assertEqual(self.resolve(self.config, "claude-opus-5.5", "review").mode, "full")
        self.assertEqual(self.resolve(self.config, "claude-opus-5.5", "plan").mode, "lean")
        config = {"guidance": {**self.config["guidance"], "mode": "lean"}}
        self.assertEqual(self.resolve(config, "gpt-6.2-sol", "review").mode, "lean")

    def test_unknown_or_missing_model_uses_default(self):
        old = os.environ.pop("DAH_MODEL", None)
        try:
            self.assertEqual(self.resolve(self.config, "mystery-1").mode, "full")
            self.assertEqual(self.resolve(self.config, None).mode, "full")
            os.environ["DAH_MODEL"] = "claude-opus-5.5"
            self.assertEqual(self.resolve(self.config, None).mode, "lean")
        finally:
            os.environ.pop("DAH_MODEL", None)
            if old is not None:
                os.environ["DAH_MODEL"] = old

    def test_explicit_mode_overrides_model(self):
        config = {"guidance": {**self.config["guidance"], "mode": "full"}}
        self.assertEqual(self.resolve(config, "claude-opus-5.5").mode, "full")

    def test_invalid_mode_is_rejected(self):
        with self.assertRaises(ValueError):
            self.resolve({"guidance": {"mode": "terse"}}, "x")

    def test_cli_reports_mode_as_json(self):
        out = run(["python3", "-m", "dah", "guidance", "--model", "claude-opus-5.5", "--format", "json"], REPO)
        self.assertEqual(json.loads(out)["mode"], "lean")
        out = run(["python3", "-m", "dah", "guidance", "--model", "claude-opus-5.5", "--phase", "review", "--format", "json"], REPO)
        self.assertEqual(json.loads(out)["mode"], "full")
