"""Tests for using the bundled harness independently of its source checkout."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from helpers import REPO, clean_env, good_spec
from dah import budget, tools
from dah.config import load_config
from dah.score import EvalError, evaluate_path


class PluginProjectTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="dah plugin ")
        self.base = Path(self.temporary.name)
        self.project = self.base / "project with spaces"
        self.bundle = self.base / "plugin with spaces"
        self.project.mkdir()
        self.bundle.mkdir()
        shutil.copytree(REPO / ".agents" / "skills", self.bundle / "skills")
        agents = self.bundle / "com.github.copilot" / "agents"
        rules = self.bundle / "com.github.copilot" / "rules"
        agents.mkdir(parents=True)
        rules.mkdir(parents=True)
        for source in (REPO / ".github" / "agents").glob("*.agent.md"):
            shutil.copy(source, agents / source.name)
        shutil.copy(REPO / "AGENTS.md", rules / "dah.instructions.md")
        shutil.copy(REPO / "AGENTS.md", rules / "dah.mdc")

    def tearDown(self):
        self.temporary.cleanup()

    def test_initialize_is_additive_and_copies_no_harness_code(self):
        ignore = self.project / ".gitignore"
        ignore.write_text("existing.log\n", encoding="utf-8")
        tools.init_project(self.project)
        first = ignore.read_text(encoding="utf-8")
        self.assertIn("existing.log\n", first)
        self.assertIn(".dah/\n", first)
        self.assertIn("specs/**/.eval/\n", first)
        self.assertIsInstance(json.loads((self.project / "dah.json").read_text()), dict)
        self.assertFalse((self.project / "dah").exists())
        self.assertFalse((self.project / ".agents").exists())
        tools.init_project(self.project)
        self.assertEqual(ignore.read_text(encoding="utf-8"), first)

    def test_initialize_rejects_invalid_existing_configuration(self):
        config = self.project / "dah.json"
        config.write_text("{invalid", encoding="utf-8")
        with self.assertRaisesRegex(EvalError, "invalid"):
            tools.init_project(self.project)
        self.assertEqual(config.read_text(encoding="utf-8"), "{invalid")
        self.assertFalse((self.project / ".gitignore").exists())

    def test_initialize_rejects_document_paths_outside_the_project(self):
        config = self.project / "dah.json"
        for name in ("../../other/brd.md", "/"):
            with self.subTest(name=name):
                config.write_text(json.dumps({"docs": {"brd": {"file": name}}}), encoding="utf-8")
                with self.assertRaisesRegex(EvalError, "invalid.*file"):
                    tools.init_project(self.project)
                self.assertFalse((self.project / ".gitignore").exists())

    def test_initialize_rejects_conflicting_document_files(self):
        config = self.project / "dah.json"
        for name in ("inputs.md", "log.md", "brd.txt"):
            with self.subTest(name=name):
                config.write_text(json.dumps({"docs": {"brd": {"file": name}}}), encoding="utf-8")
                with self.assertRaisesRegex(EvalError, "invalid.*file"):
                    tools.init_project(self.project)
                self.assertFalse((self.project / ".gitignore").exists())

    def test_initialize_rejects_a_spec_directory_in_a_nested_project(self):
        nested = self.project / "nested"
        nested.mkdir()
        (nested / "dah.json").write_text("{}", encoding="utf-8")
        (self.project / "dah.json").write_text(json.dumps({"specs_dir": "nested/specs"}), encoding="utf-8")
        with self.assertRaisesRegex(EvalError, "different project"):
            tools.init_project(self.project)
        self.assertFalse((self.project / ".gitignore").exists())

    def test_new_spec_uses_bundled_templates(self):
        tools.init_project(self.project)
        with patch("dah.tools.bundled_root", return_value=self.bundle):
            spec = tools.new_spec(self.project, load_config(self.project), "demo-app", "Demo", ["brd", "prd"])
        for name in ("inputs.md", "brd.md", "prd.md", "log.md"):
            text = (spec / name).read_text(encoding="utf-8")
            self.assertNotIn("{{", text)
            self.assertGreater(len(text), 100)
        for kind in ("inputs", "brd", "prd"):
            result = evaluate_path(spec / f"{kind}.md", self.project, load_config(self.project))
            self.assertFalse([f for f in result.metrics["sections"].findings if f.startswith("missing")])

    def test_missing_bundled_template_fails_before_creating_a_spec(self):
        tools.init_project(self.project)
        (self.bundle / "skills" / "dah-brd" / "assets" / "brd.md").unlink()
        with patch("dah.tools.bundled_root", return_value=self.bundle):
            with self.assertRaisesRegex(EvalError, "bundled.*template"):
                tools.new_spec(self.project, load_config(self.project), "demo-app", with_docs=["brd"])
        self.assertFalse((self.project / "specs" / "demo-app").exists())

    def test_plugin_budget_measures_assets_and_rejects_missing_phase_files(self):
        tools.init_project(self.project)
        with patch("dah.budget.bundled_root", return_value=self.bundle):
            measured = budget.measure(self.project, load_config(self.project))
            self.assertTrue(measured.files)
            self.assertEqual(measured.violations, [])
            (self.bundle / "skills" / "dah-rpi" / "references" / "plan.md").unlink()
            (self.bundle / "com.github.copilot" / "rules" / "dah.mdc").unlink()
            measured = budget.measure(self.project, load_config(self.project))
        self.assertTrue(any("plan.md" in violation for violation in measured.violations))
        self.assertTrue(any("dah.mdc" in violation for violation in measured.violations))


class PluginRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="dah runtime ")
        self.base = Path(self.temporary.name)
        self.bundle = self.base / "plugin with spaces"
        self.bundle.mkdir()
        shutil.copytree(REPO / "dah", self.bundle / "dah", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(REPO / ".agents" / "skills", self.bundle / "skills")
        (self.bundle / ".dah-plugin").write_text("plugin\n", encoding="utf-8")
        self.projects = [self.base / "project one", self.base / "project two"]
        for root, slug in zip(self.projects, ("alpha", "beta")):
            root.mkdir()
            shutil.copy(REPO / "dah.json", root / "dah.json")
            good_spec(root, slug)
        self.command = [sys.executable, "-I", str(self.bundle / "dah" / "plugin_entry.py")]

    def tearDown(self):
        self.temporary.cleanup()

    def session(self, messages):
        payload = "\n".join(json.dumps(message) for message in messages) + "\n"
        done = subprocess.run(self.command + ["mcp"], input=payload, cwd=self.bundle, env=clean_env(),
                              capture_output=True, text=True, timeout=30)
        self.assertEqual(done.returncode, 0, done.stderr)
        return [json.loads(line) for line in done.stdout.splitlines()]

    @staticmethod
    def call(ident, name, arguments):
        return {"jsonrpc": "2.0", "id": ident, "method": "tools/call",
                "params": {"name": name, "arguments": arguments}}

    def test_mcp_requires_and_isolates_the_selected_project(self):
        first, second = map(str, self.projects)
        messages = [
            {"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
            self.call(2, "dah_status", {"workspace": first}),
            self.call(3, "dah_status", {"workspace": second}),
            self.call(4, "dah_status", {}),
            self.call(5, "dah_eval", {"workspace": first, "path": str(self.projects[1] / "specs/beta/brd.md")}),
            self.call(6, "dah_run", {"workspace": first, "args": ["eval", str(self.projects[1] / "specs/beta/brd.md")]}),
        ]
        replies = self.session(messages)
        listed = {tool["name"]: tool for tool in replies[0]["result"]["tools"]}
        self.assertTrue({"dah_eval", "dah_trace", "dah_next_id", "dah_judge_pack", "dah_status", "dah_run"} <= set(listed))
        self.assertIn("workspace", listed["dah_status"]["inputSchema"]["required"])
        text_a = replies[1]["result"]["content"][0]["text"]
        text_b = replies[2]["result"]["content"][0]["text"]
        self.assertIn("| alpha |", text_a)
        self.assertNotIn("| beta |", text_a)
        self.assertIn("| beta |", text_b)
        self.assertNotIn("| alpha |", text_b)
        self.assertTrue(all(reply["result"]["isError"] for reply in replies[3:]))

    def test_mcp_initializes_and_creates_a_spec_in_an_empty_project(self):
        project = self.base / "empty project"
        project.mkdir()
        replies = self.session([
            self.call(1, "dah_run", {"workspace": str(project), "args": ["init"]}),
            self.call(2, "dah_run", {"workspace": str(project), "args": ["new", "demo-app", "--with", "brd,prd"]}),
            self.call(3, "dah_eval", {"workspace": str(project), "path": "specs/demo-app/brd.md"}),
        ])
        self.assertTrue(all(not reply["result"]["isError"] for reply in replies), replies)
        self.assertIn("DAH specs/demo-app/brd.md", replies[2]["result"]["content"][0]["text"])
        self.assertGreater((project / "specs/demo-app/brd.md").stat().st_size, 100)
        self.assertFalse((project / "dah").exists())
        self.assertFalse((project / ".agents").exists())

    def test_mcp_reports_invalid_config_and_disallowed_commands(self):
        project = self.projects[0]
        (project / "dah.json").write_text("{invalid", encoding="utf-8")
        replies = self.session([
            self.call(1, "dah_status", {"workspace": str(project)}),
            self.call(2, "dah_run", {"workspace": str(self.projects[1]), "args": ["approve", "specs/beta/brd.md"]}),
            self.call(3, "dah_status", {"workspace": str(self.bundle)}),
        ])
        self.assertTrue(all(reply["result"]["isError"] for reply in replies), replies)

    def test_mcp_rejects_a_document_in_a_nested_project(self):
        nested = self.projects[0] / "nested"
        nested.mkdir()
        shutil.copy(REPO / "dah.json", nested / "dah.json")
        good_spec(nested, "nested")
        replies = self.session([
            self.call(1, "dah_eval", {"workspace": str(self.projects[0]), "path": "nested/specs/nested/brd.md"}),
            self.call(2, "dah_run", {"workspace": str(self.projects[0]),
                                      "args": ["eval", "nested/specs/nested/brd.md"]}),
            self.call(3, "dah_judge_pack", {"workspace": str(self.projects[0]), "path": "nested/specs/nested/brd.md"}),
        ])
        self.assertTrue(all(reply["result"]["isError"] for reply in replies), replies)

    def test_mcp_rejects_a_spec_link_to_another_project(self):
        (self.projects[0] / "specs" / "foreign").symlink_to(self.projects[1] / "specs" / "beta")
        replies = self.session([
            self.call(1, "dah_status", {"workspace": str(self.projects[0])}),
            self.call(2, "dah_trace", {"workspace": str(self.projects[0]), "spec": "foreign"}),
            self.call(3, "dah_next_id", {"workspace": str(self.projects[0]), "spec": "foreign", "prefix": "BR"}),
            self.call(4, "dah_run", {"workspace": str(self.projects[0]), "args": ["trace", "foreign"]}),
        ])
        self.assertTrue(all(reply["result"]["isError"] for reply in replies), replies)

    def test_hook_rejects_a_linked_document_from_another_project(self):
        doc = self.projects[0] / "specs" / "alpha" / "prd.md"
        doc.unlink()
        doc.symlink_to(self.projects[1] / "specs" / "beta" / "prd.md")
        payload = {"cwd": str(self.projects[0]), "toolName": "edit",
                   "toolArgs": json.dumps({"path": "specs/alpha/brd.md"})}
        done = subprocess.run(self.command + ["hook", "--host", "auto"], input=json.dumps(payload),
                              cwd=self.bundle, env=clean_env(), capture_output=True, text=True, timeout=30)
        self.assertEqual(done.returncode, 0)
        self.assertEqual(done.stdout, "")
        self.assertIn("outside the selected project", done.stderr)
        self.assertFalse((self.projects[0] / "specs" / "alpha" / ".eval").exists())

    def test_hook_rejects_output_links_outside_the_project(self):
        target = self.projects[1] / "untouched.json"
        target.write_text("unchanged", encoding="utf-8")
        sidecar = self.projects[0] / "specs" / "alpha" / ".eval"
        sidecar.mkdir()
        (sidecar / "brd.json").symlink_to(target)
        payload = {"cwd": str(self.projects[0]), "toolName": "edit",
                   "toolArgs": json.dumps({"path": "specs/alpha/brd.md"})}
        done = subprocess.run(self.command + ["hook", "--host", "auto"], input=json.dumps(payload),
                              cwd=self.bundle, env=clean_env(), capture_output=True, text=True, timeout=30)
        self.assertEqual(done.returncode, 0)
        self.assertIn("outside the selected project", done.stderr)
        self.assertEqual(target.read_text(encoding="utf-8"), "unchanged")

    def test_hook_rejects_a_cache_directory_link_outside_the_project(self):
        (self.projects[0] / ".dah").symlink_to(self.projects[1], target_is_directory=True)
        payload = {"cwd": str(self.projects[0]), "toolName": "edit",
                   "toolArgs": json.dumps({"path": "specs/alpha/brd.md"})}
        done = subprocess.run(self.command + ["hook", "--host", "auto"], input=json.dumps(payload),
                              cwd=self.projects[0], env=clean_env(), capture_output=True, text=True, timeout=30)
        self.assertEqual(done.returncode, 0)
        self.assertIn("outside the selected project", done.stderr)
        self.assertFalse((self.projects[1] / "cache").exists())
        self.assertFalse((self.projects[1] / "hook.log").exists())

    def test_hook_scores_project_document_from_plugin_cwd(self):
        payload = {"cwd": str(self.projects[0]), "toolName": "edit",
                   "toolArgs": json.dumps({"path": "specs/alpha/brd.md"})}
        done = subprocess.run(self.command + ["hook", "--host", "auto"], input=json.dumps(payload),
                              cwd=self.bundle, env=clean_env(), capture_output=True, text=True, timeout=30)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("DAH specs/alpha/brd.md", json.loads(done.stdout)["additionalContext"])
        self.assertTrue((self.projects[0] / "specs/alpha/.eval/brd.json").is_file())
        self.assertFalse((self.projects[1] / "specs/beta/.eval").exists())

    def test_hook_surfaces_invalid_project_configuration(self):
        (self.projects[0] / "dah.json").write_text("{invalid", encoding="utf-8")
        payload = {"cwd": str(self.projects[0]), "toolName": "edit",
                   "toolArgs": json.dumps({"path": "specs/alpha/brd.md"})}
        done = subprocess.run(self.command + ["hook", "--host", "auto"], input=json.dumps(payload),
                              cwd=self.bundle, env=clean_env(), capture_output=True, text=True, timeout=30)
        self.assertEqual(done.returncode, 0)
        self.assertEqual(done.stdout, "")
        self.assertIn("invalid", done.stderr)


class PluginPackageTests(unittest.TestCase):
    def setUp(self):
        self.package = REPO / "plugins" / "disciplined-ai-harness"

    def test_package_has_current_components_only_and_no_drift(self):
        from dah import plugin

        self.assertEqual(plugin.drift(REPO, self.package), [])
        skills = {path.name for path in (REPO / ".agents/skills").iterdir() if path.is_dir()}
        packaged_skills = {path.name for path in (self.package / "skills").iterdir() if path.is_dir()}
        self.assertEqual(packaged_skills, skills)
        agents = {path.name for path in (REPO / ".github/agents").glob("*.agent.md")}
        agents.update(path.stem + ".agent.md" for path in (REPO / ".claude/agents").glob("*.md"))
        packaged_agents = {path.name for path in (self.package / "com.github.copilot/agents").glob("*.agent.md")}
        self.assertEqual(packaged_agents, agents)
        self.assertFalse(any(path.is_symlink() for path in self.package.rglob("*")))
        self.assertFalse(any("data" in path.relative_to(self.package).parts for path in self.package.rglob("*")))
        self.assertTrue((self.package / "LICENSE").is_file())
        self.assertTrue((self.package / "NOTICE.md").is_file())

    def test_generator_detects_changed_and_unexpected_files(self):
        from dah import plugin

        with tempfile.TemporaryDirectory(prefix="dah package drift ") as tmp:
            copy = Path(tmp) / "bundle"
            shutil.copytree(self.package, copy)
            (copy / "skills/dah-rpi/SKILL.md").write_text("stale", encoding="utf-8")
            (copy / "unexpected.txt").write_text("fixture", encoding="utf-8")
            changes = plugin.drift(REPO, copy)
            self.assertIn("skills/dah-rpi/SKILL.md", changes)
            self.assertIn("unexpected.txt", changes)

    def test_rules_use_compatible_activation_in_each_copilot_host(self):
        rules = self.package / "com.github.copilot" / "rules"
        vscode = (rules / "dah.instructions.md").read_text(encoding="utf-8")
        cli = (rules / "dah.mdc").read_text(encoding="utf-8")
        self.assertIn("applyTo: '**'", vscode)
        self.assertIn("alwaysApply: true", cli)
        self.assertEqual(vscode.split("---\n", 2)[-1], cli.split("---\n", 2)[-1])

    def test_manifest_wiring_runs_from_copied_package(self):
        with tempfile.TemporaryDirectory(prefix="dah copied package ") as tmp:
            base = Path(tmp)
            package = base / "installed plugin"
            shutil.copytree(self.package, package)
            project = base / "user project"
            project.mkdir()
            shutil.copy(REPO / "dah.json", project / "dah.json")
            good_spec(project, "alpha")
            manifest = json.loads((package / "plugin.json").read_text())
            mcp = json.loads((package / "mcp.json").read_text())
            hook = json.loads((package / "com.github.copilot/hooks/hooks.json").read_text())
            self.assertEqual(manifest["$schema"], "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json")
            self.assertEqual(mcp["$schema"], "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json")
            server = mcp["mcpServers"]["dah"]
            command = [server["command"]] + [arg.replace("${PLUGIN_ROOT}", str(package)) for arg in server["args"]]
            env = clean_env()
            env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + env["PATH"]
            env["PLUGIN_ROOT"] = str(package)
            call = PluginRuntimeTests.call(1, "dah_status", {"workspace": str(project)})
            done = subprocess.run(command, input=json.dumps(call) + "\n", cwd=package, env=env,
                                  capture_output=True, text=True, timeout=30)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn("| alpha |", json.loads(done.stdout)["result"]["content"][0]["text"])
            payload = {"cwd": str(project), "toolName": "edit",
                       "toolArgs": json.dumps({"path": "specs/alpha/brd.md"})}
            hook_command = hook["hooks"]["postToolUse"][0]["bash"]
            done = subprocess.run(["sh", "-c", hook_command], input=json.dumps(payload), cwd=package,
                                  env=env, capture_output=True, text=True, timeout=30)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn("DAH specs/alpha/brd.md", json.loads(done.stdout)["additionalContext"])

    def test_documented_cli_workflow_uses_copied_package(self):
        with tempfile.TemporaryDirectory(prefix="dah cli workflow ") as tmp:
            base = Path(tmp)
            package = base / "installed plugin"
            shutil.copytree(self.package, package)
            project = base / "user project"
            project.mkdir()
            command = [sys.executable, "-I", str(package / "dah/plugin_entry.py")]
            for arguments in (["init"], ["new", "field-app", "--with", "brd,prd"]):
                done = subprocess.run(command + arguments, cwd=project, env=clean_env(),
                                      capture_output=True, text=True, timeout=30)
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            done = subprocess.run(command + ["eval", "specs/field-app/brd.md"], cwd=project, env=clean_env(),
                                  capture_output=True, text=True, timeout=30)
            self.assertIn(done.returncode, (0, 1), done.stderr)
            self.assertIn("DAH specs/field-app/brd.md", done.stdout)
            self.assertFalse((project / "dah").exists())
            self.assertFalse((project / ".agents").exists())


if __name__ == "__main__":
    unittest.main()
