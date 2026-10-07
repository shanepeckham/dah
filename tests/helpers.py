"""Shared helpers for building throwaway harness repositories in tests."""
from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, Optional

REPO = Path(__file__).resolve().parents[1]
FIXTURES = REPO / "tests" / "fixtures"


def make_repo(files: Optional[Dict[str, str]] = None, git: bool = False) -> Path:
    """Create a temp repository with ``dah.json`` and the given relative files."""
    root = Path(tempfile.mkdtemp(prefix="dah-test-"))
    shutil.copy(REPO / "dah.json", root / "dah.json")
    for rel, text in (files or {}).items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    if git:
        run(["git", "init", "-q", "-b", "main"], root)
        run(["git", "config", "user.email", "test@example.com"], root)
        run(["git", "config", "user.name", "Test"], root)
        run(["git", "config", "commit.gpgsign", "false"], root)
    return root


def run(cmd, cwd: Path) -> str:
    return subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, text=True).stdout


def good_spec(root: Path, slug: str = "receipts", docs=("inputs", "brd", "prd")) -> Path:
    """Copy the good fixture documents into ``root/specs/<slug>``."""
    target = root / "specs" / slug
    target.mkdir(parents=True, exist_ok=True)
    (target / "sources").mkdir(exist_ok=True)
    shutil.copy(FIXTURES / "good" / "sources" / "interviews.md", target / "sources" / "interviews.md")
    for kind in docs:
        shutil.copy(FIXTURES / "good" / f"{kind}.md", target / f"{kind}.md")
    (target / "state.json").write_text(json.dumps({"slug": slug, "phase": "specify"}), encoding="utf-8")
    return target


def fixture(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")
