"""Run the exact committed host launch commands, as hosts would, from outside the repository."""
import json
import os
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

from helpers import REPO, clean_env
from dah import launch
from dah.config import find_root

PERF = os.environ.get("DAH_PERF") == "1"
SPEC = "specs/example-field-manuals"


def load(rel):
    return json.loads((REPO / rel).read_text())


def hook_commands():
    return {
        "copilot": load(".github/hooks/dah.json")["hooks"]["postToolUse"][0]["bash"],
        "claude": load(".claude/settings.json")["hooks"]["PostToolUse"][0]["hooks"][0]["command"],
        "codex": load(".codex/hooks.json")["hooks"]["PostToolUse"][0]["hooks"][0]["command"],
        "gemini": load(".gemini/settings.json")["hooks"]["AfterTool"][0]["hooks"][0]["command"],
        "cursor": load(".cursor/hooks.json")["hooks"]["postToolUse"][0]["command"],
    }


def mcp_servers():
    return {
        "mcp.json": load(".mcp.json")["mcpServers"]["dah"],
        "gemini": load(".gemini/settings.json")["mcpServers"]["dah"],
        "codex": {"command": "python3", "args": launch.mcp_args()},
        "cursor": load(".cursor/mcp.json")["mcpServers"]["dah"],
        "vscode": load(".vscode/mcp.json")["servers"]["dah"],
    }


class ConformanceTests(unittest.TestCase):
    def test_committed_host_files_match_generator(self):
        self.assertEqual(launch.drift(REPO), [])
        self.assertEqual((REPO / ".codex" / "config.toml").read_text(), launch.codex_toml())

    def test_codex_toml_parses_to_generator_args(self):
        try:
            import tomllib
        except ImportError:
            self.skipTest("tomllib needs Python 3.11+; byte equality is checked above")
        data = tomllib.loads((REPO / ".codex" / "config.toml").read_text())
        self.assertEqual(data["mcp_servers"]["dah"]["args"], launch.mcp_args())

    def test_character_rules(self):
        self.assertNotIn("\n", launch.BOOTSTRAP)
        for char in ("'", "\\", "$"):
            self.assertNotIn(char, launch.BOOTSTRAP)
        for host, command in hook_commands().items():
            self.assertEqual(command.count("'"), 2, host)
            self.assertNotIn("\n", command, host)
        for rel in launch.host_files():
            text = (REPO / rel).read_text().replace(launch.WORKSPACE, "")
            self.assertNotIn("${", text, rel)

    def test_shims_cli_only_in_harness_source(self):
        done = subprocess.run(["python3", "-m", "dah", "shims"], cwd=REPO, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        other = Path(tempfile.mkdtemp())
        try:
            shutil.copytree(REPO / "dah", other / "dah", ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copy(REPO / "dah.json", other / "dah.json")
            done = subprocess.run(["python3", "-m", "dah", "shims", "--write"], cwd=other,
                                  capture_output=True, text=True, env=clean_env())
            self.assertEqual(done.returncode, 2)
            self.assertFalse((other / ".mcp.json").exists())
        finally:
            shutil.rmtree(other)


class LaunchTests(unittest.TestCase):
    def setUp(self):
        self.copy = Path(tempfile.mkdtemp(prefix="dah-copy-"))
        shutil.copytree(REPO / "dah", self.copy / "dah", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(REPO / "dah.json", self.copy / "dah.json")
        shutil.copytree(REPO / SPEC, self.copy / SPEC, ignore=shutil.ignore_patterns(".eval"))
        self.outside = Path(tempfile.mkdtemp(prefix="dah-outside-"))
        (self.outside / "json.py").write_text("raise RuntimeError('decoy json imported')\n")
        self.assertIsNone(find_root(self.outside))
        self.env = clean_env()

    def tearDown(self):
        shutil.rmtree(self.copy)
        shutil.rmtree(self.outside)

    def fire(self, command, payload, cwd):
        shutil.rmtree(self.copy / ".dah", ignore_errors=True)
        done = subprocess.run(["sh", "-c", command], input=json.dumps(payload).encode(), cwd=cwd,
                              env=self.env, capture_output=True, timeout=30)
        return done.returncode, done.stdout.decode(), done.stderr.decode()

    def payload(self, host, cwd):
        doc = str(self.copy / SPEC / "brd.md")
        if host == "cursor":
            return {"hook_event_name": "postToolUse", "tool_name": "Write", "tool_input": {"file_path": doc},
                    "workspace_roots": [str(self.copy)]}
        return {"hook_event_name": "PostToolUse", "cwd": str(cwd), "tool_input": {"file_path": doc}}

    def test_hooks_from_outside_and_subfolder(self):
        for host, command in hook_commands().items():
            for start in (self.outside, self.copy / "specs"):
                cwd_hint = self.copy if start == self.outside else start
                code, out, err = self.fire(command, self.payload(host, cwd_hint), start)
                self.assertEqual(code, 0, (host, start, err))
                self.assertIn("DAH specs/example-field-manuals/brd.md", out, (host, start, err))

    def test_unrelated_payload_is_silent(self):
        command = hook_commands()["claude"]
        payload = {"cwd": str(self.outside), "tool_input": {"file_path": "/etc/hosts.md"}}
        self.assertEqual(self.fire(command, payload, self.outside), (0, "", ""))
        self.assertEqual(self.fire(command, {"broken": True}, self.outside)[:2], (0, ""))
        done = subprocess.run(["sh", "-c", command], input=b"{not json", cwd=self.outside, env=self.env,
                              capture_output=True, timeout=30)
        self.assertEqual((done.returncode, done.stdout, done.stderr), (0, b"", b""))

    def test_mcp_servers_from_outside(self):
        messages = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25"}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "dah_status", "arguments": {}}},
        ]
        lines = ("\n".join(json.dumps(m) for m in messages) + "\n").encode()
        for name, server in mcp_servers().items():
            text = json.dumps(server).replace(launch.WORKSPACE, str(self.copy))
            resolved = json.loads(text)
            env = dict(self.env, **resolved.get("env", {}))
            if "env" not in resolved:
                env["DAH_ROOT"] = str(self.copy)
            cwd = resolved.get("cwd", str(self.outside))
            done = subprocess.run([resolved["command"], *resolved["args"]], input=lines, cwd=cwd, env=env,
                                  capture_output=True, timeout=30)
            replies = [json.loads(line) for line in done.stdout.decode().splitlines()]
            self.assertEqual(replies[0]["result"]["serverInfo"]["name"], "dah", name)
            self.assertIn("example-field-manuals", replies[1]["result"]["content"][0]["text"], name)

    @unittest.skipUnless(PERF, "set DAH_PERF=1 to assert hook latency")
    def test_latency(self):
        command = hook_commands()["claude"]
        self.fire(command, self.payload("claude", self.copy), self.outside)  # warm bytecode cache once
        start = time.perf_counter()
        self.fire(command, {"cwd": str(self.copy), "tool_input": {"command": "ls"}}, self.outside)
        noop = time.perf_counter() - start
        start = time.perf_counter()
        _, out, _ = self.fire(command, self.payload("claude", self.copy), self.outside)
        scored = time.perf_counter() - start
        self.assertIn("DAH specs/", out)
        print(f"\ncommitted hook latency: no-op {noop * 1000:.0f} ms, BRD+PRD {scored * 1000:.0f} ms")
        self.assertLess(noop, 0.15)
        self.assertLess(scored, 0.5)


if __name__ == "__main__":
    unittest.main()
