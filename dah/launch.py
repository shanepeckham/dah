"""Host launch commands: one working-directory-independent bootstrap for hooks and MCP.

Hosts can start hook and MCP processes in any directory. The bootstrap runs Python
in isolated mode (no current directory or PYTHONPATH on ``sys.path``), exits 0 on
any error, exits before importing anything when a hook payload names no ``.md`` file, finds the repository from documented root signals (``DAH_ROOT``, the
process directory, ``CLAUDE_PROJECT_DIR``, ``GEMINI_PROJECT_DIR``, payload ``cwd``,
payload ``workspace_roots``), and imports ``dah`` only from a directory holding both
``dah.json`` and ``dah/__init__.py``. Host files are generated from this module:
edit it, then run ``python3 -m dah shims --write`` in the harness source repository.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

BOOTSTRAP = (
    "import os,sys;sys.excepthook=lambda *a:os._exit(0);"
    "m=sys.argv[1];r=b\"{}\" if m==\"mcp\" else sys.stdin.buffer.read(4194305);"
    "m==\"mcp\" or b\".md\" in r or sys.exit(0);import json;from pathlib import Path as P;"
    "j=json.loads(r or b\"{}\");j=j if isinstance(j,dict) else {};w=j.get(\"workspace_roots\");"
    "c=[os.environ.get(\"DAH_ROOT\"),os.getcwd(),os.environ.get(\"CLAUDE_PROJECT_DIR\"),"
    "os.environ.get(\"GEMINI_PROJECT_DIR\"),j.get(\"cwd\")]+(w if isinstance(w,list) else []);"
    "d=next((x for s in c if isinstance(s,str) and s for x in (P(s).resolve(),*P(s).resolve().parents)"
    " if (x/\"dah.json\").is_file() and (x/\"dah\"/\"__init__.py\").is_file()),None);"
    "d or sys.exit(0);sys.path.insert(0,str(d));import dah.launch as L;sys.exit(L.run(m,r,d))"
)
HOST_FLAGS = ("auto", "claude", "copilot", "vscode", "codex", "gemini", "cursor")
WORKSPACE = "${workspaceFolder}"


def run(mode: str, raw: bytes, root: Path) -> int:
    """Entry point called by the bootstrap after ``dah`` is importable."""
    if mode == "mcp":
        os.environ.setdefault("DAH_ROOT", str(root))
        from dah import mcp
        return mcp.main()
    from dah.hook import main_raw
    return main_raw(raw, mode, root)


def hook_command(mode: str) -> str:
    """Single-line shell command for a hook host flag."""
    return f"python3 -I -c '{BOOTSTRAP}' {mode}"


def mcp_args() -> list[str]:
    """Arguments for ``python3`` that start the MCP server without a shell."""
    return ["-I", "-c", BOOTSTRAP, "mcp"]


def codex_toml() -> str:
    """The ``[mcp_servers.dah]`` table; the code is a TOML literal string."""
    args = ", ".join(['"-I"', '"-c"', "'" + BOOTSTRAP + "'", '"mcp"'])
    return '[mcp_servers.dah]\ncommand = "python3"\nargs = [' + args + "]\n"


def host_files() -> dict[str, str]:
    """Exact contents of every committed host integration file."""
    server = {"command": "python3", "args": mcp_args()}
    data = {
        ".github/hooks/dah.json": {"version": 1, "hooks": {"postToolUse": [{
            "type": "command", "bash": hook_command("auto"),
            "powershell": "py -3 -m dah hook --host auto", "cwd": ".", "timeoutSec": 15}]}},
        ".claude/settings.json": {"hooks": {"PostToolUse": [{
            "matcher": "Edit|Write|MultiEdit",
            "hooks": [{"type": "command", "command": hook_command("auto"), "timeout": 15}]}]}},
        ".codex/hooks.json": {"hooks": {"PostToolUse": [{
            "matcher": "apply_patch|Edit|Write",
            "hooks": [{"type": "command", "command": hook_command("codex"), "timeout": 15}]}]}},
        ".gemini/settings.json": {
            "context": {"fileName": ["AGENTS.md", "GEMINI.md"]},
            "hooks": {"AfterTool": [{"matcher": "write_file|replace", "hooks": [
                {"type": "command", "command": hook_command("gemini"), "timeout": 15000}]}]},
            "mcpServers": {"dah": dict(server)}},
        ".cursor/hooks.json": {"version": 1, "hooks": {"postToolUse": [
            {"command": hook_command("cursor"), "timeout": 15}]}},
        ".cursor/mcp.json": {"mcpServers": {"dah": {"type": "stdio", **server, "env": {"DAH_ROOT": WORKSPACE}}}},
        ".mcp.json": {"mcpServers": {"dah": dict(server)}},
        ".vscode/mcp.json": {"servers": {"dah": {"type": "stdio", **server, "cwd": WORKSPACE,
                                                 "env": {"DAH_ROOT": WORKSPACE}}}},
    }
    files = {rel: json.dumps(value, indent=2) + "\n" for rel, value in data.items()}
    files[".codex/config.toml"] = codex_toml()
    return files


def is_harness_source(root: Path) -> bool:
    """True only in the harness source repository, never in installed targets."""
    return (root / "tests" / "test_launch.py").is_file() and (root / "dah" / "launch.py").is_file()


def drift(root: Path) -> list[str]:
    """Host files whose committed content differs from the generator."""
    changed = []
    for rel, text in host_files().items():
        path = root / rel
        try:
            current = path.read_text(encoding="utf-8")
        except OSError:
            changed.append(rel)
            continue
        if rel.endswith(".json"):
            try:
                same = json.loads(current) == json.loads(text)
            except ValueError:
                same = False
        else:
            same = current == text
        if not same:
            changed.append(rel)
    return changed


def write(root: Path, only: list[str] | None = None) -> list[str]:
    """Write generated host files; returns the paths written."""
    written = []
    for rel, text in host_files().items():
        if only is None or rel in only:
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            written.append(rel)
    return written
