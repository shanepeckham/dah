import json
import shutil
import subprocess
import tempfile
import unittest

from helpers import REPO, clean_env, good_spec, make_repo


class McpTests(unittest.TestCase):
    """Sessions run through the committed `.mcp.json` launch in a disposable copy, without PYTHONPATH."""

    def setUp(self):
        self.root = make_repo(package=True)
        good_spec(self.root)
        server = json.loads((REPO / ".mcp.json").read_text())["mcpServers"]["dah"]
        self.command = [server["command"], *server["args"]]

    def tearDown(self):
        shutil.rmtree(self.root)

    def session(self, messages, cwd=None, env_root=None):
        env = clean_env()
        if env_root:
            env["DAH_ROOT"] = str(env_root)
        lines = "\n".join(m if isinstance(m, str) else json.dumps(m) for m in messages) + "\n"
        done = subprocess.run(self.command, input=lines.encode(), cwd=cwd or self.root,
                              env=env, capture_output=True, timeout=30)
        return [json.loads(line) for line in done.stdout.decode().splitlines()]

    def call(self, ident, name, arguments):
        return {"jsonrpc": "2.0", "id": ident, "method": "tools/call", "params": {"name": name, "arguments": arguments}}

    def test_handshake_list_and_calls(self):
        out = self.session([
            {"jsonrpc": "2.0", "id": 1, "method": "initialize",
             "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "1"}}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            self.call(3, "dah_eval", {"path": "specs/receipts/brd.md"}),
            self.call(4, "dah_next_id", {"spec": "receipts", "prefix": "FR"}),
            self.call(5, "dah_trace", {"spec": "receipts", "matrix": True}),
            self.call(6, "dah_judge_pack", {"path": "specs/receipts/prd.md"}),
            self.call(7, "dah_status", {}),
            {"jsonrpc": "2.0", "id": 8, "method": "ping"},
        ])
        self.assertEqual([m["id"] for m in out], [1, 2, 3, 4, 5, 6, 7, 8])
        self.assertEqual(out[0]["result"]["protocolVersion"], "2025-06-18")
        self.assertEqual(out[0]["result"]["serverInfo"]["name"], "dah")
        self.assertEqual(len(out[1]["result"]["tools"]), 5)
        text = {m["id"]: m["result"]["content"][0]["text"] for m in out[2:7]}
        self.assertTrue(text[3].startswith("DAH specs/receipts/brd.md"))
        self.assertEqual(text[4], "FR-005")
        self.assertIn("| FR-001 |", text[5])
        self.assertIn("doc_sha:", text[6])
        self.assertIn("| receipts |", text[7])

    def test_errors(self):
        out = self.session([
            "{bad json",
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "1999-01-01"}},
            {"jsonrpc": "2.0", "id": 2, "method": "resources/list"},
            self.call(3, "dah_eval", {"path": "../../etc/passwd"}),
            self.call(4, "dah_trace", {"spec": "../x"}),
            self.call(5, "nope", {}),
        ])
        self.assertEqual(out[0]["error"]["code"], -32700)
        self.assertEqual(out[1]["result"]["protocolVersion"], "2025-11-25")
        self.assertEqual(out[2]["error"]["code"], -32601)
        self.assertTrue(all(m["result"]["isError"] for m in out[3:6]))

    def test_dah_root_from_environment(self):
        out = self.session([self.call(1, "dah_next_id", {"spec": "receipts", "prefix": "BR"})],
                           cwd=tempfile.gettempdir(), env_root=self.root)
        self.assertEqual(out[0]["result"]["content"][0]["text"], "BR-005")


if __name__ == "__main__":
    unittest.main()
