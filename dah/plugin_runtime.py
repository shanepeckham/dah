"""Plugin MCP adapter with explicit, isolated project selection."""
from __future__ import annotations

import copy
import io
import subprocess
import sys
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from typing import Any, Dict, List, Optional

from dah.cli import create_parser
from dah.config import find_root, load_project_config
from dah.mcp import Server, TOOLS, ToolError, serve
from dah.runtime import bundled_root
from dah.spec import ProjectPathError

COMMANDS = {"init", "new", "eval", "next-id", "judge-pack", "trace", "status", "check", "budget"}


def plugin_tools() -> List[Dict[str, Any]]:
    """Expose the regular tools with an explicit project plus a bounded CLI adapter."""
    tools = copy.deepcopy(TOOLS)
    workspace = {"type": "string", "description": "Absolute path to the intended project root"}
    for tool in tools:
        schema = tool["inputSchema"]
        schema["properties"]["workspace"] = workspace
        schema.setdefault("required", []).append("workspace")
    tools.append({
        "name": "dah_run",
        "description": "Run a DAH toolkit command in one project. Use args after 'python3 -m dah'; "
                       "init, new, eval, next-id, judge-pack, trace, status, check, and budget are supported.",
        "inputSchema": {"type": "object", "properties": {
            "workspace": workspace,
            "args": {"type": "array", "items": {"type": "string"}, "minItems": 1,
                     "description": "Command and arguments, for example ['new', 'field-app', '--with', 'brd,prd']"},
        }, "required": ["workspace", "args"]},
    })
    return tools


class PluginServer(Server):
    """Dispatch each tool call to the explicitly selected project."""

    def __init__(self, package: Path):
        super().__init__(None, plugin_tools())
        self.package = package.resolve()

    def _workspace(self, value: Any, allow_uninitialized: bool = False) -> Path:
        if not isinstance(value, str) or not value:
            raise ToolError("workspace is required and must be an absolute project path")
        path = Path(value)
        if not path.is_absolute() or not path.is_dir():
            raise ToolError("workspace must be an existing absolute project directory")
        root = path.resolve()
        try:
            root.relative_to(self.package)
        except ValueError:
            pass
        else:
            raise ToolError("workspace must not be inside the plugin package")
        config = root / "dah.json"
        if config.exists() or config.is_symlink():
            try:
                load_project_config(root)
            except ValueError as error:
                raise ToolError(str(error)) from error
        elif not allow_uninitialized:
            raise ToolError("workspace has no dah.json; run dah_run with args ['init'] first")
        return root

    @staticmethod
    def _within(root: Path, value: Path) -> Path:
        path = (value if value.is_absolute() else root / value).resolve()
        try:
            path.relative_to(root)
        except ValueError:
            raise ToolError("command paths must be inside the selected workspace") from None
        owner = find_root(path if path.is_dir() else path.parent)
        if owner is not None and owner != root:
            raise ToolError("command path belongs to a different project")
        return path

    def _run(self, root: Path, arguments: Any) -> str:
        if not isinstance(arguments, list) or not arguments or any(not isinstance(a, str) for a in arguments):
            raise ToolError("args must be a non-empty array of strings")
        if arguments[0] not in COMMANDS:
            raise ToolError("unsupported command; use the documented plugin toolkit commands")
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            try:
                parsed = create_parser().parse_args(arguments)
            except SystemExit:
                raise ToolError("invalid command arguments: " + output.getvalue().strip()) from None
        if parsed.command == "init" and len(arguments) > 1:
            if self._within(root, parsed.path) != root:
                raise ToolError("init must target the selected workspace")
        elif parsed.command == "eval":
            for path in parsed.paths:
                self._within(root, path)
        elif parsed.command == "judge-pack":
            self._within(root, parsed.path)
        elif parsed.command in ("trace", "next-id"):
            self._within(root, Path(parsed.spec))
        elif parsed.command == "budget" and parsed.compare:
            self._within(root, parsed.compare)
        command = [sys.executable, "-I", str(self.package / "dah" / "plugin_entry.py"), *arguments]
        try:
            done = subprocess.run(command, cwd=root, capture_output=True, text=True, timeout=60)
        except (OSError, subprocess.TimeoutExpired) as error:
            raise ToolError(f"cannot run dah command: {error}") from error
        text = "\n".join(part.strip() for part in (done.stdout, done.stderr) if part.strip())
        if done.returncode:
            raise ToolError(f"dah {parsed.command} exited {done.returncode}" + (f":\n{text}" if text else ""))
        return text or "Command completed."

    def call(self, name: str, args: Dict[str, Any]) -> str:
        if not isinstance(args, dict):
            raise ToolError("arguments must be an object")
        arguments = args.get("args")
        is_init = name == "dah_run" and isinstance(arguments, list) and bool(arguments) and arguments[0] == "init"
        root = self._workspace(args.get("workspace"), allow_uninitialized=is_init)
        if name == "dah_run":
            return self._run(root, arguments)
        path = args.get("path")
        if name in ("dah_eval", "dah_judge_pack") and isinstance(path, str) and path:
            self._within(root, Path(path))
        try:
            return Server(root).call(name, args)
        except ProjectPathError as error:
            raise ToolError(str(error)) from error


def main(argv: Optional[List[str]] = None) -> int:
    """Run the plugin server or the regular toolkit using the bundled code."""
    args = list(sys.argv[1:] if argv is None else argv)
    package = bundled_root()
    if package is None:
        print("dah: plugin marker is missing; use the installed plugin package", file=sys.stderr)
        return 2
    if args == ["mcp"]:
        serve(sys.stdin, sys.stdout, None, PluginServer(package))
        return 0
    from dah.cli import main as cli_main
    try:
        return cli_main(args)
    except ProjectPathError as error:
        print(f"dah: {error}", file=sys.stderr)
        return 2
