"""Token budgets for always-on files, agents, skills, references, templates, and phase loads.

Tokens are estimated as ceil(characters / 4) for both this harness and any compared
repository, so comparisons use one formula.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from dah.runtime import bundled_root

CLASSES: List[Tuple[str, List[str]]] = [
    ("always_on", ["AGENTS.md"]),
    ("agent", [".github/agents/*.agent.md", ".claude/agents/*.md"]),
    ("skill", [".agents/skills/*/SKILL.md"]),
    ("reference", [".agents/skills/*/references/*.md"]),
    ("template", [".agents/skills/*/assets/*.md"]),
]
_RPI = ["AGENTS.md", ".github/agents/dah-rpi.agent.md", ".agents/skills/dah-rpi/SKILL.md"]
PHASES: Dict[str, List[str]] = {
    "rpi research": _RPI + [".agents/skills/dah-rpi/references/research.md", ".agents/skills/dah-rpi/assets/research.md"],
    "rpi plan": _RPI + [".agents/skills/dah-rpi/references/plan.md", ".agents/skills/dah-rpi/assets/plan.md"],
    "rpi implement": _RPI + [".agents/skills/dah-rpi/references/implement.md", ".agents/skills/dah-rpi/assets/log.md"],
    "rpi review": _RPI + [".agents/skills/dah-rpi/references/review.md", ".agents/skills/dah-rpi/assets/review.md"],
    "dt session": ["AGENTS.md", ".github/agents/dah-dt-coach.agent.md", ".agents/skills/dah-design-thinking/SKILL.md",
                   ".agents/skills/dah-design-thinking/references/problem.md"],
    "brd session": ["AGENTS.md", ".github/agents/dah-brd-builder.agent.md", ".agents/skills/dah-brd/SKILL.md",
                    ".agents/skills/dah-brd/assets/brd.md"],
    "prd session": ["AGENTS.md", ".github/agents/dah-prd-builder.agent.md", ".agents/skills/dah-prd/SKILL.md",
                    ".agents/skills/dah-prd/assets/prd.md"],
}
_HVE = ".github/copilot-instructions.md"
_HVE_RPI = [_HVE, ".github/agents/hve-core/rpi-agent.agent.md"]
_REQ = ".github/skills/project-planning/requirements-author"
HVE_PHASES: Dict[str, List[str]] = {
    "rpi research": _HVE_RPI + [".github/skills/rpi/rpi-research/SKILL.md", ".github/skills/rpi/rpi-research/references/research.md",
                                ".github/skills/rpi/rpi-research/templates/research.md"],
    "rpi plan": _HVE_RPI + [".github/skills/rpi/rpi-plan/SKILL.md", ".github/skills/rpi/rpi-plan/references/planning.md",
                            ".github/skills/rpi/rpi-plan/templates/implementation-plan.md"],
    "rpi implement": _HVE_RPI + [".github/skills/rpi/rpi-implement/SKILL.md", ".github/skills/rpi/rpi-implement/references/implementation.md",
                                 ".github/skills/rpi/rpi-implement/templates/changes-log.md"],
    "rpi review": _HVE_RPI + [".github/skills/rpi/rpi-review/SKILL.md", ".github/skills/rpi/rpi-review/references/review.md",
                              ".github/skills/rpi/rpi-review/templates/review-log.md"],
    "dt session": [_HVE, ".github/agents/design-thinking/dt-coach.agent.md",
                   ".github/skills/design-thinking/dt-coaching-foundation/SKILL.md",
                   ".github/skills/design-thinking/dt-methods/references/method-01-scope.md"],
    "brd session": [_HVE, ".github/agents/project-planning/brd-builder.agent.md", _REQ + "/SKILL.md",
                    _REQ + "/templates/brd/brd-full.md"],
    "prd session": [_HVE, ".github/agents/project-planning/prd-builder.agent.md", _REQ + "/SKILL.md",
                    _REQ + "/templates/prd/prd-full.md"],
}
TEMPLATES: Dict[str, Tuple[str, str]] = {
    "brd template": (".agents/skills/dah-brd/assets/brd.md", _REQ + "/templates/brd/brd-full.md"),
    "prd template": (".agents/skills/dah-prd/assets/prd.md", _REQ + "/templates/prd/prd-full.md"),
}


def _plugin_path(path: str) -> str:
    if path == "AGENTS.md":
        return "com.github.copilot/rules/dah.instructions.md"
    if path.startswith(".agents/skills/"):
        return "skills/" + path[len(".agents/skills/"):]
    if path.startswith(".github/agents/"):
        return "com.github.copilot/agents/" + path[len(".github/agents/"):]
    return path


def _plugin_phase(files: List[str]) -> List[str]:
    paths = [_plugin_path(path) for path in files]
    if "AGENTS.md" in files:
        paths.append("com.github.copilot/rules/dah.mdc")
    return paths


def tokens(path: Path) -> int:
    """Estimated tokens: ceil(characters / 4)."""
    return math.ceil(len(path.read_text(encoding="utf-8", errors="replace")) / 4)


@dataclass
class BudgetResult:
    """Per-file and per-phase budget rows."""

    files: List[Tuple[str, str, int, int]] = field(default_factory=list)
    phases: List[Tuple[str, int, int, List[str]]] = field(default_factory=list)
    required_missing: List[str] = field(default_factory=list)

    @property
    def violations(self) -> List[str]:
        out = [f"{path} ({cls}) {used} > {limit}" for cls, path, used, limit in self.files if used > limit]
        out += [f"{name} phase load {used} > {limit}" for name, used, limit, _ in self.phases if used > limit]
        out += [f"missing bundled file: {path}" for path in self.required_missing]
        return out


def measure(root: Path, config: Dict) -> BudgetResult:
    """Measure harness files against configured token budgets."""
    budgets = config["token_budgets"]
    result = BudgetResult()
    bundle = bundled_root()
    if bundle:
        root = bundle
    for cls, patterns in CLASSES:
        if bundle:
            if cls == "agent":
                patterns = ["com.github.copilot/agents/*.agent.md"]
            elif cls == "always_on":
                patterns = _plugin_phase(patterns)
            else:
                patterns = [_plugin_path(pattern) for pattern in patterns]
        for pattern in patterns:
            for path in sorted(root.glob(pattern)):
                result.files.append((cls, path.relative_to(root).as_posix(), tokens(path), budgets[cls]))
    for name, files in PHASES.items():
        if bundle:
            files = _plugin_phase(files)
        present = [root / f for f in files if (root / f).is_file()]
        missing = [f for f in files if not (root / f).is_file()]
        result.phases.append((name, sum(tokens(p) for p in present), budgets["phase_load"], missing))
        if bundle:
            result.required_missing.extend(f for f in missing if f not in result.required_missing)
    return result


def phase_load(base: Path, files: List[str]) -> Tuple[Optional[int], List[str]]:
    """Sum tokens for existing files; report missing ones."""
    missing = [f for f in files if not (base / f).is_file()]
    present = [base / f for f in files if (base / f).is_file()]
    return (sum(tokens(p) for p in present) if present else None), missing


def compare(root: Path, other: Path) -> List[Tuple[str, Optional[int], Optional[int], List[str]]]:
    """Compare phase loads and templates with an hve-core checkout using the same formula."""
    rows = []
    bundle = bundled_root()
    if bundle:
        root = bundle
    for name in PHASES:
        files = _plugin_phase(PHASES[name]) if bundle else PHASES[name]
        mine, _ = phase_load(root, files)
        theirs, missing = phase_load(other, HVE_PHASES[name])
        rows.append((name, mine, theirs, missing))
    for name, (mine_path, theirs_path) in TEMPLATES.items():
        mine, _ = phase_load(root, [_plugin_path(mine_path) if bundle else mine_path])
        theirs, missing = phase_load(other, [theirs_path])
        rows.append((name, mine, theirs, missing))
    return rows
