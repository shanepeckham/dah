"""Install the harness into another repository without clobbering team configuration.

Copied files are skipped when present unless ``force`` is set. Host settings files
are merged additively: DAH entries are added when absent and existing keys are never
removed or overwritten.
"""
from __future__ import annotations

import copy
import json
import re
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional

SOURCE = Path(__file__).resolve().parents[1]
CORE_TREES = ["dah", ".agents/skills"]
CORE_COPIES = [".github/workflows/dah.yml", ".github/pull_request_template.md"]
HOSTS: Dict[str, Dict[str, List[str]]] = {
    "copilot": {
        "copy": [".github/hooks/dah.json", ".github/agents/dah-rpi.agent.md", ".github/agents/dah-dt-coach.agent.md",
                 ".github/agents/dah-brd-builder.agent.md", ".github/agents/dah-prd-builder.agent.md",
                 ".github/agents/dah-workshop-questions.agent.md"],
        "merge": [".mcp.json", ".vscode/mcp.json"],
    },
    "claude": {"copy": [".claude/agents/dah-researcher.md", ".claude/agents/dah-reviewer.md"],
               "merge": [".claude/settings.json", ".mcp.json"]},
    "codex": {"merge": [".codex/hooks.json"], "toml": [".codex/config.toml"]},
    "gemini": {"merge": [".gemini/settings.json"]},
    "cursor": {"merge": [".cursor/hooks.json", ".cursor/mcp.json"]},
}
GITIGNORE_LINES = [".dah/", "specs/**/.eval/", "__pycache__/"]
MARKERS = ("dah hook", "dah mcp", "dah.launch")


def _marked(value: Any) -> bool:
    blob = json.dumps(value, sort_keys=True)
    return any(marker in blob for marker in MARKERS)


def merge_additive(dst: Dict[str, Any], src: Dict[str, Any], path: str = "") -> List[str]:
    """Add what ``dst`` lacks and upgrade DAH-marked entries; never touch unmarked team entries."""
    added: List[str] = []
    for key, value in src.items():
        here = f"{path}.{key}" if path else key
        if key not in dst:
            dst[key] = copy.deepcopy(value)
            added.append(here)
        elif key == "dah" and isinstance(dst[key], dict) and _marked(dst[key]) and _marked(value):
            if dst[key] != value:
                dst[key] = copy.deepcopy(value)
                added.append(here + " (upgraded)")
        elif isinstance(dst[key], dict) and isinstance(value, dict):
            added += merge_additive(dst[key], value, here)
        elif isinstance(dst[key], list) and isinstance(value, list):
            for entry in value:
                if not _marked(entry):
                    if entry not in dst[key]:
                        dst[key].append(copy.deepcopy(entry))
                        added.append(here + "[+]")
                    continue
                marked = [i for i, existing in enumerate(dst[key]) if _marked(existing)]
                if not marked:
                    dst[key].append(copy.deepcopy(entry))
                    added.append(here + "[+]")
                    continue
                if dst[key][marked[0]] != entry:
                    dst[key][marked[0]] = copy.deepcopy(entry)
                    added.append(here + "[upgraded]")
                for extra in reversed(marked[1:]):
                    del dst[key][extra]
                    added.append(here + "[deduplicated]")
        elif isinstance(dst[key], str) and isinstance(value, list):
            merged = [dst[key]] + [v for v in value if v != dst[key]]
            if len(merged) > 1:
                dst[key] = merged
                added.append(here)
    return added


class Installer:
    """Collect and optionally apply install actions."""

    def __init__(self, target: Path, source: Path, dry_run: bool, force: bool):
        self.target, self.source, self.dry_run, self.force = target, source, dry_run, force
        self.actions: List[str] = []

    def note(self, verb: str, rel: str, extra: str = "") -> None:
        self.actions.append(f"{'would ' if self.dry_run else ''}{verb} {rel}{(' ' + extra) if extra else ''}")

    def write(self, rel: str, text: str) -> None:
        if not self.dry_run:
            path = self.target / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")

    def copy_file(self, rel: str, dest_rel: Optional[str] = None) -> None:
        dest_rel = dest_rel or rel
        src = self.source / rel
        if not src.is_file():
            self.note("skip", rel, "(missing in source)")
            return
        dest = self.target / dest_rel
        if dest.exists() and not self.force:
            self.note("keep", dest_rel, "(exists)")
            return
        self.note("overwrite" if dest.exists() else "create", dest_rel)
        if not self.dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)

    def copy_tree(self, rel: str, dest_rel: Optional[str] = None) -> None:
        base = self.source / rel
        for src in sorted(base.rglob("*")):
            if src.is_file() and "__pycache__" not in src.parts and src.suffix != ".pyc":
                inner = src.relative_to(self.source).as_posix()
                self.copy_file(inner, (dest_rel + inner[len(rel):]) if dest_rel else None)

    def merge_json(self, rel: str) -> None:
        src_path = self.source / rel
        if not src_path.is_file():
            self.note("skip", rel, "(missing in source)")
            return
        src = json.loads(src_path.read_text(encoding="utf-8"))
        dest = self.target / rel
        if not dest.exists():
            self.note("create", rel)
            self.write(rel, json.dumps(src, indent=2) + "\n")
            return
        try:
            existing = json.loads(dest.read_text(encoding="utf-8"))
        except ValueError:
            self.note("skip", rel, "(invalid JSON) add manually:\n" + json.dumps(src, indent=2))
            return
        if not isinstance(existing, dict):
            self.note("skip", rel, "(not a JSON object) add manually:\n" + json.dumps(src, indent=2))
            return
        added = merge_additive(existing, src)
        if not added:
            self.note("keep", rel, "(already configured)")
            return
        self.note("merge", rel, "(+" + ", ".join(added) + ")")
        self.write(rel, json.dumps(existing, indent=2) + "\n")

    def append_toml(self, rel: str) -> None:
        src_text = (self.source / rel).read_text(encoding="utf-8")
        dest = self.target / rel
        if not dest.exists():
            self.note("create", rel)
            self.write(rel, src_text)
            return
        text = dest.read_text(encoding="utf-8")
        if "[mcp_servers.dah]" in text:
            block = re.compile(r"^\[mcp_servers\.dah\]\n.*?(?=^\[|\Z)", re.M | re.S)
            current = block.search(text)
            replacement = src_text.rstrip("\n") + "\n"
            if current and text[current.end():].strip():
                replacement += "\n"
            updated = block.sub(lambda _m: replacement, text, count=1)
            if updated == text:
                self.note("keep", rel, "(already configured)")
                return
            self.note("merge", rel, "(upgraded [mcp_servers.dah])")
            self.write(rel, updated)
            return
        self.note("merge", rel, "(+[mcp_servers.dah])")
        self.write(rel, text.rstrip("\n") + "\n\n" + src_text)

    def agents_md(self) -> None:
        dest = self.target / "AGENTS.md"
        text = (self.source / "AGENTS.md").read_text(encoding="utf-8")
        if not dest.exists():
            self.note("create", "AGENTS.md")
            self.write("AGENTS.md", text)
        elif "Disciplined AI Harness" in dest.read_text(encoding="utf-8"):
            self.note("keep", "AGENTS.md", "(already contains DAH rules)")
        else:
            self.note("keep", "AGENTS.md", "(exists) merge these rules into it:\n" + text)

    def claude_md(self) -> None:
        dest = self.target / "CLAUDE.md"
        if not dest.exists():
            self.note("create", "CLAUDE.md")
            self.write("CLAUDE.md", "@AGENTS.md\n")
        elif "@AGENTS.md" not in dest.read_text(encoding="utf-8"):
            self.note("keep", "CLAUDE.md", "(exists) add this line: @AGENTS.md")
        else:
            self.note("keep", "CLAUDE.md", "(already imports AGENTS.md)")

    def gitignore(self) -> None:
        dest = self.target / ".gitignore"
        existing = dest.read_text(encoding="utf-8").splitlines() if dest.exists() else []
        missing = [line for line in GITIGNORE_LINES if line not in existing]
        if not missing:
            self.note("keep", ".gitignore", "(already configured)")
            return
        self.note("merge" if dest.exists() else "create", ".gitignore", "(+" + ", ".join(missing) + ")")
        self.write(".gitignore", "\n".join(existing + missing) + "\n")


def install(target: Path, hosts: Optional[List[str]] = None, dry_run: bool = False, force: bool = False,
            claude_skills: bool = False, source: Path = SOURCE) -> List[str]:
    """Install core files and the selected host integrations into ``target``."""
    selected = hosts or list(HOSTS)
    unknown = [h for h in selected if h not in HOSTS]
    if unknown:
        raise ValueError("unknown host(s): " + ", ".join(unknown))
    target = target.resolve()
    if target == source.resolve():
        raise ValueError("target is the harness repository itself")
    if not dry_run:
        target.mkdir(parents=True, exist_ok=True)
    job = Installer(target, source, dry_run, force)
    if (target / "dah.json").exists():
        job.note("keep", "dah.json", "(exists)")
    else:
        job.copy_file("dah.json")
    for tree in CORE_TREES:
        job.copy_tree(tree)
    job.agents_md()
    job.gitignore()
    for rel in CORE_COPIES:
        job.copy_file(rel)
    if "claude" in selected:
        job.claude_md()
    merged = set()
    for host in selected:
        spec = HOSTS[host]
        for rel in spec.get("copy", []):
            job.copy_file(rel)
        for rel in spec.get("merge", []):
            if rel not in merged:
                merged.add(rel)
                job.merge_json(rel)
        for rel in spec.get("toml", []):
            job.append_toml(rel)
    if claude_skills:
        job.copy_tree(".agents/skills", ".claude/skills")
    return job.actions
