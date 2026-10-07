import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

from helpers import REPO, good_spec, make_repo
from dah import hook

PERF = os.environ.get("DAH_PERF") == "1"


class HookTests(unittest.TestCase):
    def setUp(self):
        self.root = make_repo()
        self.spec = good_spec(self.root)
        self.brd = self.spec / "brd.md"

    def tearDown(self):
        shutil.rmtree(self.root)

    def fire(self, payload, host="auto", cwd=None):
        raw = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
        code, out, err = hook.run(raw, host, cwd or Path(tempfile.gettempdir()))
        return code, (json.loads(out) if out else None), err

    def payloads(self):
        rel = "specs/receipts/brd.md"
        patch = f"*** Begin Patch\n*** Update File: {rel}\n@@\n-x\n+y\n*** End Patch\n"
        return {
            "claude": {"hook_event_name": "PostToolUse", "cwd": str(self.root), "tool_name": "Write",
                       "tool_input": {"file_path": str(self.brd), "content": "irrelevant"}, "tool_response": {}},
            "copilot": {"cwd": str(self.root), "toolName": "edit", "toolArgs": json.dumps({"path": rel})},
            "vscode": {"hook_event_name": "PostToolUse", "cwd": str(self.root), "tool_name": "replace_string_in_file",
                       "tool_input": {"filePath": str(self.brd), "oldString": "a", "newString": "b"}},
            "codex": {"hook_event_name": "PostToolUse", "cwd": str(self.root / "specs"), "tool_name": "apply_patch",
                      "tool_input": {"command": patch.replace(rel, "receipts/brd.md")}},
            "gemini": {"hook_event_name": "AfterTool", "cwd": str(self.root), "tool_name": "write_file",
                       "tool_input": {"file_path": rel, "content": "x"}, "tool_response": {"llmContent": "ok"}},
            "cursor": {"hook_event_name": "postToolUse", "tool_name": "Write", "tool_input": {"file_path": str(self.brd)},
                       "tool_output": "ok", "workspace_roots": [str(self.root)]},
        }

    def test_each_host_payload_is_scored_with_its_field(self):
        fields = {"claude": "hookSpecificOutput", "codex": "hookSpecificOutput", "gemini": "hookSpecificOutput",
                  "vscode": "hookSpecificOutput", "copilot": "additionalContext", "cursor": "additional_context"}
        for host, payload in self.payloads().items():
            shutil.rmtree(self.root / ".dah", ignore_errors=True)
            code, out, _ = self.fire(payload, host)
            self.assertEqual(code, 0, host)
            self.assertEqual(list(out), [fields[host]], host)
            message = out[fields[host]]["additionalContext"] if host in ("claude", "codex", "gemini", "vscode") else out[fields[host]]
            self.assertTrue(message.startswith("DAH specs/receipts/brd.md"), (host, message))
            self.assertIn("specs/receipts/prd.md", message)
            if host == "gemini":
                self.assertEqual(out["hookSpecificOutput"]["hookEventName"], "AfterTool")

    def test_auto_emits_union(self):
        _, out, _ = self.fire(self.payloads()["claude"])
        self.assertEqual(set(out), {"additionalContext", "additional_context", "hookSpecificOutput"})
        self.assertTrue((self.spec / ".eval" / "brd.json").is_file())
        self.assertTrue((self.spec / ".eval" / "history.jsonl").is_file())

    def test_silent_for_irrelevant_malformed_and_outside(self):
        (self.root / "README.md").write_text("x")
        outside = Path(tempfile.mkdtemp())
        (outside / "specs" / "x").mkdir(parents=True)
        (outside / "specs" / "x" / "brd.md").write_text("- BR-001: x")
        try:
            for payload in (
                {"tool_input": {"file_path": str(self.root / "README.md")}},
                b"{not json .md",
                {"tool_input": {"file_path": str(outside / "specs" / "x" / "brd.md")}},
                {"tool_input": {"file_path": str(self.root / "specs" / "receipts" / "sources" / "interviews.md")}},
                ["not", "a", "dict", ".md"],
            ):
                self.assertEqual(self.fire(payload), (0, None, ""), payload)
        finally:
            shutil.rmtree(outside)

    def test_content_and_tool_output_mentions_are_ignored(self):
        other = good_spec(self.root, "other", ("inputs",))
        payload = {"cwd": str(self.root), "tool_input": {"file_path": str(self.spec / "inputs.md"),
                                                         "content": str(other / "inputs.md")},
                   "tool_response": {"filePath": str(other / "inputs.md")}}
        _, out, _ = self.fire(payload)
        message = out["additionalContext"]
        self.assertNotIn("specs/other/", message)
        self.assertEqual([line.split()[1] for line in message.splitlines() if line.startswith("DAH ")],
                         ["specs/receipts/inputs.md", "specs/receipts/brd.md", "specs/receipts/prd.md"])

    def test_dedupe_double_firing_and_rescoring_after_inputs_change(self):
        claude = self.payloads()["claude"]
        copilot = dict(self.payloads()["copilot"], hook_event_name="postToolUse")
        self.assertIsNotNone(self.fire(claude)[1])
        self.assertIsNone(self.fire(copilot)[1])
        inputs = self.spec / "inputs.md"
        inputs.write_text(inputs.read_text().replace("Median time", "Median elapsed time"))
        _, out, _ = self.fire({"cwd": str(self.root), "tool_input": {"file_path": str(inputs)}})
        self.assertIn("DAH specs/receipts/brd.md", out["additionalContext"])

    def test_block_on_gate_opt_in(self):
        config = json.loads((self.root / "dah.json").read_text())
        config["hook"]["block_on_gate"] = True
        (self.root / "dah.json").write_text(json.dumps(config))
        self.brd.write_text(self.brd.read_text().replace("(IN-004, BO-001)", "(IN-099, BO-001)"))
        code, out, err = self.fire(self.payloads()["claude"])
        self.assertEqual((code, out), (2, None))
        self.assertIn("gates FAIL: dangling_refs", err)


class HookProcessTests(unittest.TestCase):
    """Run the real CLI as a host would, from a subfolder and from outside the repository."""

    def setUp(self):
        self.root = make_repo()
        self.spec = good_spec(self.root)
        self.env = dict(os.environ, PYTHONPATH=str(REPO))

    def tearDown(self):
        shutil.rmtree(self.root)

    def run_hook(self, payload, cwd):
        start = time.perf_counter()
        done = subprocess.run([sys.executable, "-m", "dah", "hook"], input=json.dumps(payload).encode(),
                              cwd=cwd, env=self.env, capture_output=True, timeout=30)
        return done, time.perf_counter() - start

    def test_subfolder_and_outside_launch(self):
        payload = {"cwd": str(self.root / "specs"), "tool_input": {"file_path": "receipts/prd.md"}}
        done, _ = self.run_hook(payload, self.root / "specs")
        self.assertEqual(done.returncode, 0)
        self.assertIn("DAH specs/receipts/prd.md", json.loads(done.stdout)["additionalContext"])
        shutil.rmtree(self.root / ".dah")
        done, _ = self.run_hook(payload, Path(tempfile.gettempdir()))
        self.assertIn("DAH specs/receipts/prd.md", json.loads(done.stdout)["additionalContext"])

    @unittest.skipUnless(PERF, "set DAH_PERF=1 to assert hook latency")
    def test_latency(self):
        noop, elapsed_noop = self.run_hook({"tool_input": {"command": "ls"}}, self.root)
        self.assertEqual(noop.stdout, b"")
        done, elapsed = self.run_hook({"tool_input": {"file_path": str(self.spec / "brd.md")}}, self.root)
        self.assertTrue(done.stdout)
        print(f"\nhook latency: no-op {elapsed_noop * 1000:.0f} ms, BRD+PRD {elapsed * 1000:.0f} ms")
        self.assertLess(elapsed_noop, 0.15)
        self.assertLess(elapsed, 0.5)


if __name__ == "__main__":
    unittest.main()
