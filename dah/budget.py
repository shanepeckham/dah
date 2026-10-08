"""Token budgets for always-on files, agents, skills, references, templates, and phase loads.

Tokens are estimated as ceil(characters / 4) for both this harness and any compared
repository, so comparisons use one formula.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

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


def tokens(path: Path) -> int:
    """Estimated tokens: ceil(characters / 4)."""
    return math.ceil(len(path.read_text(encoding="utf-8", errors="replace")) / 4)


@dataclass
class BudgetResult:
    """Per-file and per-phase budget rows."""

    files: List[Tuple[str, str, int, int]] = field(default_factory=list)
    phases: List[Tuple[str, int, int, List[str]]] = field(default_factory=list)

    @property
    def violations(self) -> List[str]:
        out = [f"{path} ({cls}) {used} > {limit}" for cls, path, used, limit in self.files if used > limit]
        out += [f"{name} phase load {used} > {limit}" for name, used, limit, _ in self.phases if used > limit]
        return out


def measure(root: Path, config: Dict) -> BudgetResult:
    """Measure harness files against configured token budgets."""
    budgets = config["token_budgets"]
    result = BudgetResult()
    for cls, patterns in CLASSES:
        for pattern in patterns:
            for path in sorted(root.glob(pattern)):
                result.files.append((cls, path.relative_to(root).as_posix(), tokens(path), budgets[cls]))
    for name, files in PHASES.items():
        present = [root / f for f in files if (root / f).is_file()]
        missing = [f for f in files if not (root / f).is_file()]
        result.phases.append((name, sum(tokens(p) for p in present), budgets["phase_load"], missing))
    return result


def phase_load(base: Path, files: List[str]) -> Tuple[Optional[int], List[str]]:
    """Sum tokens for existing files; report missing ones."""
    missing = [f for f in files if not (base / f).is_file()]
    present = [base / f for f in files if (base / f).is_file()]
    return (sum(tokens(p) for p in present) if present else None), missing


def compare(root: Path, other: Path) -> List[Tuple[str, Optional[int], Optional[int], List[str]]]:
    """Compare phase loads and templates with an hve-core checkout using the same formula."""
    rows = []
    for name in PHASES:
        mine, _ = phase_load(root, PHASES[name])
        theirs, missing = phase_load(other, HVE_PHASES[name])
        rows.append((name, mine, theirs, missing))
    for name, (mine_path, theirs_path) in TEMPLATES.items():
        mine, _ = phase_load(root, [mine_path])
        theirs, missing = phase_load(other, [theirs_path])
        rows.append((name, mine, theirs, missing))
    return rows
