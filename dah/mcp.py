"""Minimal stdio MCP server (JSON-RPC 2.0, newline-delimited) using only the standard library."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, TextIO

from dah import __version__
from dah.config import find_root, load_config

PROTOCOL_VERSIONS = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]
TOOLS = [
    {"name": "dah_eval", "description": "Score inputs.md, brd.md, or prd.md: score, gates, ranked fixes.",
     "inputSchema": {"type": "object", "properties": {
         "path": {"type": "string", "description": "Document path relative to the repository root"},
         "format": {"type": "string", "enum": ["compact", "markdown", "json"]}}, "required": ["path"]}},
    {"name": "dah_trace", "description": "Trace coverage and gaps for a spec (IN to BRD to PRD to AC to T to commits to RV).",
     "inputSchema": {"type": "object", "properties": {
         "spec": {"type": "string", "description": "Spec slug"}, "matrix": {"type": "boolean"}}, "required": ["spec"]}},
    {"name": "dah_next_id", "description": "Next free ID for a prefix in a spec, for example BR or FR.",
     "inputSchema": {"type": "object", "properties": {
         "spec": {"type": "string"}, "prefix": {"type": "string"}}, "required": ["spec", "prefix"]}},
    {"name": "dah_judge_pack", "description": "Hash-bound LLM judge pack (rubric, schema, document, upstream items).",
     "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
    {"name": "dah_status", "description": "Phase, document scores, and trace state for every spec.",
     "inputSchema": {"type": "object", "properties": {}}},
]


class ToolError(Exception):
    """A tool-level failure reported with ``isError: true``."""


class Server:
    """Dispatch MCP requests against the harness root."""

    def __init__(self, root: Optional[Path], tools: Optional[List[Dict[str, Any]]] = None):
        self.root = root
        self.config = load_config(root) if root else None
        self.tools = TOOLS if tools is None else tools

    def _path(self, value: Any) -> Path:
        if not isinstance(value, str) or not value:
            raise ToolError("path is required")
        assert self.root is not None
        path = Path(value)
        path = (path if path.is_absolute() else self.root / path).resolve()
        try:
            path.relative_to(self.root.resolve())
        except ValueError:
            raise ToolError("path must be inside the repository root") from None
        return path

    def _spec(self, value: Any) -> Path:
        if not isinstance(value, str) or not value or "/" in value or "\\" in value or value.startswith("."):
            raise ToolError("spec must be a slug")
        assert self.root is not None and self.config is not None
        path = self.root / self.config["specs_dir"] / value
        if not path.is_dir():
            raise ToolError(f"spec not found: {value}")
        return path

    def call(self, name: str, args: Dict[str, Any]) -> str:
        if self.root is None or self.config is None:
            raise ToolError("no dah.json found; start the server inside the repository or set DAH_ROOT")
        from dah import report
        from dah.score import EvalError, evaluate_path
        from dah.spec import doc_kind, load_spec, spec_dir_for
        try:
            if name == "dah_eval":
                result = evaluate_path(self._path(args.get("path")), self.root, self.config)
                fmt = args.get("format", "compact")
                if fmt == "json":
                    return json.dumps(report.to_dict(result), indent=2)
                return report.markdown(result) if fmt == "markdown" else report.compact(result, max_chars=10_000)
            if name == "dah_trace":
                from dah.trace import matrix, trace
                spec = load_spec(self._spec(args.get("spec")), self.root, self.config)
                result = trace(spec, self.root)
                lines = [result.summary()] + ["gap: " + g for g in result.gaps] + ["warn: " + w for w in result.warnings]
                text = "\n".join(lines)
                return text + ("\n\n" + matrix(spec, result) if args.get("matrix") else "")
            if name == "dah_next_id":
                from dah.tools import next_id
                return next_id(self._spec(args.get("spec")), str(args.get("prefix", "")), self.root, self.config)
            if name == "dah_judge_pack":
                from dah.judge import build_pack
                path = self._path(args.get("path"))
                kind = doc_kind(path, self.config)
                if kind not in self.config["evaluated"] or not path.is_file():
                    raise ToolError("path must be an existing inputs.md, brd.md, or prd.md")
                spec = load_spec(spec_dir_for(path, self.root, self.config) or path.parent, self.root, self.config)
                return build_pack(spec, kind)
            if name == "dah_status":
                from dah.tools import status
                return status(self.root, self.config)
        except EvalError as error:
            raise ToolError(str(error)) from None
        raise ToolError(f"unknown tool: {name}")

    def handle(self, message: Any) -> Optional[Dict[str, Any]]:
        if not isinstance(message, dict) or message.get("jsonrpc") != "2.0":
            return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request"}}
        method = message.get("method")
        ident = message.get("id")
        if ident is None:
            return None
        params = message.get("params") or {}
        if method == "initialize":
            requested = params.get("protocolVersion")
            version = requested if requested in PROTOCOL_VERSIONS else PROTOCOL_VERSIONS[0]
            result = {"protocolVersion": version, "capabilities": {"tools": {"listChanged": False}},
                      "serverInfo": {"name": "dah", "version": __version__},
                      "instructions": "Score and trace spec documents. Call dah_eval after editing inputs, BRD, or PRD."}
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result = {"tools": self.tools}
        elif method == "tools/call":
            try:
                text = self.call(str(params.get("name")), params.get("arguments") or {})
                result = {"content": [{"type": "text", "text": text}], "isError": False}
            except ToolError as error:
                result = {"content": [{"type": "text", "text": str(error)}], "isError": True}
            except Exception as error:  # noqa: BLE001 - report, keep serving
                result = {"content": [{"type": "text", "text": f"{type(error).__name__}: {error}"}], "isError": True}
        else:
            return {"jsonrpc": "2.0", "id": ident, "error": {"code": -32601, "message": f"Method not found: {method}"}}
        return {"jsonrpc": "2.0", "id": ident, "result": result}


def serve(stdin: TextIO, stdout: TextIO, root: Optional[Path], server: Optional[Server] = None) -> None:
    """Read newline-delimited JSON-RPC from ``stdin`` and write responses to ``stdout``."""
    server = server or Server(root)
    write: Callable[[Dict[str, Any]], None] = lambda obj: (stdout.write(json.dumps(obj, separators=(",", ":")) + "\n"),
                                                          stdout.flush())
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except ValueError:
            write({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}})
            continue
        response = server.handle(message)
        if response is not None:
            write(response)


def main() -> int:
    """Run the server until stdin closes."""
    env_root = os.environ.get("DAH_ROOT")
    root = find_root(Path(env_root)) if env_root else find_root(Path.cwd())
    serve(sys.stdin, sys.stdout, root)
    return 0
