"""Generate and check the self-contained Copilot plugin from canonical harness files."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional

SOURCE = Path(__file__).resolve().parent.parent
PACKAGE = SOURCE / "plugins" / "disciplined-ai-harness"
STATIC_FILES = {
    ".dah-plugin", "plugin.json", "mcp.json", "README.md",
    "com.github.copilot/hooks/hooks.json",
}
SKILL_NOTE = (
    "\n## Plugin runtime\n\n"
    "Use the Disciplined AI Harness plugin rules when this skill refers to `AGENTS.md`. "
    "Run `python3 -m dah` commands through the `dah_run` MCP tool with the same arguments "
    "and the absolute project workspace. See the plugin README for direct CLI use.\n"
)
RULE_NOTE = (
    "\n## Plugin runtime\n\n"
    "For `python3 -m dah` commands, use the `dah_run` MCP tool with the same arguments "
    "and the absolute project workspace. If MCP is unavailable, run "
    "`python3 \"<plugin-root>/dah/plugin_entry.py\"` with those arguments from the project. "
    "The plugin root is the installed package, not the project. Ask which project to use "
    "when the workspace is ambiguous.\n"
)


def _read_tree(base: Path) -> List[Path]:
    if not base.is_dir():
        raise ValueError(f"source directory not found: {base}")
    files = []
    for path in sorted(base.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"source symlink is not allowed: {path}")
        if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc":
            files.append(path)
    return files


def _agent_text(text: str) -> str:
    pattern = r"Follow `AGENTS\.md` and `\.agents/skills/([^/]+)/SKILL\.md`\."
    text = re.sub(pattern, lambda match: (
        f"Follow the Disciplined AI Harness plugin rules and load the `{match.group(1)}` skill."
    ), text)
    return text.replace("`.agents/skills/dah-rpi/references/review.md`",
                        "the `dah-rpi` skill's `references/review.md`")


def generated_files(source: Path) -> Dict[str, bytes]:
    """Render only the canonical files needed by the plugin."""
    files: Dict[str, bytes] = {}

    def add(relative: str, content: bytes) -> None:
        if relative in files:
            raise ValueError(f"duplicate plugin destination: {relative}")
        files[relative] = content

    for path in sorted((source / "dah").glob("*.py")):
        if path.is_symlink():
            raise ValueError(f"source symlink is not allowed: {path}")
        add(f"dah/{path.name}", path.read_bytes())
    skills = source / ".agents" / "skills"
    for path in _read_tree(skills):
        relative = path.relative_to(skills).as_posix()
        content = path.read_bytes()
        if path.name == "SKILL.md":
            content = (content.decode("utf-8").rstrip() + "\n" + SKILL_NOTE).encode("utf-8")
        add(f"skills/{relative}", content)
    for directory, pattern in ((source / ".github/agents", "*.agent.md"), (source / ".claude/agents", "*.md")):
        if not directory.is_dir():
            raise ValueError(f"source directory not found: {directory}")
        for path in sorted(directory.glob(pattern)):
            if path.is_symlink():
                raise ValueError(f"source symlink is not allowed: {path}")
            name = path.name if path.name.endswith(".agent.md") else path.stem + ".agent.md"
            add(f"com.github.copilot/agents/{name}", _agent_text(path.read_text(encoding="utf-8")).encode("utf-8"))
    rules = (source / "AGENTS.md").read_text(encoding="utf-8")
    rules = re.sub(r"`\.agents/skills/([^/]+)/SKILL\.md`", lambda match: f"`{match.group(1)}` skill", rules)
    body = rules.rstrip() + "\n" + RULE_NOTE
    description = "description: Disciplined AI Harness plugin workflow and guardrails\n"
    vscode_rules = "---\n" + description + "applyTo: '**'\n---\n\n" + body
    cli_rules = "---\n" + description + "alwaysApply: true\n---\n\n" + body
    add("com.github.copilot/rules/dah.instructions.md", vscode_rules.encode("utf-8"))
    add("com.github.copilot/rules/dah.mdc", cli_rules.encode("utf-8"))
    add("LICENSE", (source / "LICENSE").read_bytes())
    notice = (source / "NOTICE.md").read_text(encoding="utf-8").rstrip()
    notice += ("\n\n## Plugin package paths\n\n"
               "The plugin places the listed skills under `skills/`, Copilot and Claude agent "
               "definitions under `com.github.copilot/agents/`, and the harness rules under "
               "`com.github.copilot/rules/`. Plugin runtime guidance and paths have been adapted.\n")
    add("NOTICE.md", notice.encode("utf-8"))
    return files


def _actual_files(package: Path) -> set[str]:
    if not package.is_dir():
        return set()
    return {path.relative_to(package).as_posix() for path in package.rglob("*")
            if path.is_file() or path.is_symlink()}


def drift(source: Path = SOURCE, package: Path = PACKAGE) -> List[str]:
    """List missing, changed, unexpected, or symlinked package files."""
    expected = generated_files(source)
    actual = _actual_files(package)
    changed = set(actual - (set(expected) | STATIC_FILES))
    for relative in set(expected) | STATIC_FILES:
        path = package / relative
        if path.is_symlink() or not path.is_file():
            changed.add(relative)
        elif relative in expected and path.read_bytes() != expected[relative]:
            changed.add(relative)
    return sorted(changed)


def write(source: Path = SOURCE, package: Path = PACKAGE) -> None:
    """Update generated assets without deleting unexpected files."""
    expected = generated_files(source)
    if package.is_symlink():
        raise ValueError(f"package directory must not be a symlink: {package}")
    extras = _actual_files(package) - (set(expected) | STATIC_FILES)
    if extras:
        raise ValueError("unexpected package files; review them before regenerating: " + ", ".join(sorted(extras)))
    for relative, content in expected.items():
        path = package / relative
        current = path
        while current != package:
            if current.is_symlink():
                raise ValueError(f"package symlink is not allowed: {current}")
            current = current.parent
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)


def main(argv: Optional[List[str]] = None) -> int:
    """Check generated package assets, or update them with ``--write``."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="update generated package files")
    args = parser.parse_args(argv)
    try:
        if args.write:
            write()
        changed = drift()
    except (OSError, UnicodeError, ValueError) as error:
        print(f"dah plugin: {error}", file=sys.stderr)
        return 2
    if changed:
        print("\n".join("drift " + path for path in changed))
        return 1
    print("plugin files match canonical harness assets")
    return 0


if __name__ == "__main__":
    sys.exit(main())
