"""Configuration defaults, loading, and repository-root discovery."""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, Optional

CONFIG_NAME = "dah.json"

DEFAULTS: Dict[str, Any] = {
    "specs_dir": "specs",
    "families": {
        "SRC": "inputs", "IN": "inputs",
        "BO": "brd", "BR": "brd", "CON": "brd", "ASM": "brd",
        "FR": "prd", "US": "prd", "NFR": "prd", "AC": "prd", "SM": "prd",
        "F": "research", "T": "plan", "RV": "review",
        "RSK": "*", "Q": "*", "DEC": "*",
    },
    "docs": {
        "inputs": {"file": "inputs.md", "upstream": []},
        "brd": {"file": "brd.md", "upstream": ["inputs"]},
        "prd": {"file": "prd.md", "upstream": ["brd", "inputs"]},
        "research": {"file": "research.md", "upstream": ["prd", "brd", "inputs"]},
        "plan": {"file": "plan.md", "upstream": ["prd", "brd", "research"]},
        "review": {"file": "review.md", "upstream": ["plan", "prd"]},
    },
    "evaluated": ["inputs", "brd", "prd"],
    "sections": {
        "inputs": {
            "Sources": ["sources"],
            "Inputs": ["inputs", "input atoms", "needs and facts"],
        },
        "brd": {
            "Summary": ["summary", "executive summary"],
            "Problem": ["problem", "problem and context", "context"],
            "Stakeholders": ["stakeholders"],
            "Objectives": ["objectives", "business objectives"],
            "Scope": ["scope"],
            "Requirements": ["requirements", "business requirements"],
            "Constraints and Assumptions": ["constraints and assumptions", "constraints", "assumptions"],
            "Risks": ["risks"],
            "Open Questions": ["open questions", "questions"],
        },
        "prd": {
            "Summary": ["summary", "executive summary"],
            "Problem and Users": ["problem and users", "users", "problem"],
            "Goals and Success Metrics": ["goals and success metrics", "success metrics", "goals"],
            "Scope": ["scope"],
            "Requirements": ["requirements", "functional requirements"],
            "Non-Functional Requirements": ["non-functional requirements", "nonfunctional requirements", "quality attributes"],
            "Acceptance Criteria": ["acceptance criteria"],
            "Risks and Dependencies": ["risks and dependencies", "risks"],
            "Open Questions": ["open questions", "questions"],
        },
    },
    "required_families": {
        "inputs": ["SRC", "IN"],
        "brd": ["BO", "BR"],
        "prd": ["FR|US", "AC", "NFR", "SM"],
    },
    "core_families": {"inputs": ["IN"], "brd": ["BR"], "prd": ["FR", "US"]},
    "cite_targets": {
        "BO": ["IN"], "BR": ["IN"], "CON": ["IN"],
        "FR": ["BR", "BO", "CON", "IN"], "US": ["BR", "BO", "IN"],
        "NFR": ["BR", "BO", "CON", "IN"], "SM": ["BO", "BR", "IN"],
        "AC": ["FR", "US", "NFR"],
        "T": ["FR", "US", "NFR", "AC"],
        "RV": ["T", "FR", "US", "NFR", "AC"],
    },
    "word_budgets": {"inputs": 1500, "brd": 1200, "prd": 1800, "research": 900, "plan": 1200, "review": 600},
    "token_budgets": {
        "always_on": 900, "agent": 250, "skill": 1500,
        "reference": 1200, "template": 600, "phase_load": 4500,
    },
    "weights": {
        "inputs": {
            "structure": {"sections": 10, "ids": 5, "placeholders": 5},
            "provenance": {"attribution": 30, "confidence": 20, "quotes_verified": 10},
            "concision": {"item_length": 10, "length_budget": 10},
        },
        "brd": {
            "structure": {"sections": 8, "ids": 4, "placeholders": 3},
            "grounding": {
                "citation_coverage": 9, "citation_precision": 8, "input_coverage": 8,
                "numbers_grounded": 5, "evidence_strength": 5,
            },
            "clarity": {"ambiguity": 10, "atomicity": 6, "modality": 4},
            "objectives": {"smart": 10, "alignment": 5},
            "concision": {"length_budget": 6, "item_length": 4, "sentences": 3, "readability": 2},
        },
        "prd": {
            "structure": {"sections": 6, "ids": 2, "placeholders": 2},
            "traceability": {
                "citation_coverage": 9, "citation_precision": 7,
                "upstream_coverage": 9, "numbers_grounded": 5,
            },
            "clarity": {"ambiguity": 8, "atomicity": 4, "modality": 3},
            "testability": {"ac_coverage": 10, "ac_form": 7, "nfr_quantified": 8},
            "measurability": {"smart": 10},
            "concision": {"length_budget": 4, "item_length": 3, "sentences": 2, "readability": 1},
        },
    },
    "bands": {"ready": 85, "needs_work": 70},
    "thresholds": {
        "item_words": 45, "sentence_words": 30,
        "support_min_shared": 2, "support_min_ratio": 0.25,
    },
    "confidence_weights": {"validated": 1.0, "assumed": 0.6, "unknown": 0.3},
    "lexicon": {"add": {}, "ignore": []},
    "hook": {"max_chars": 900, "max_docs": 3, "dedupe_seconds": 86400, "block_on_gate": False},
    "judge": {"weight": 0},
    "guidance": {
        "mode": "auto", "default": "full",
        "lean_models": ["claude-opus-*", "gpt-6*-astra*", "gpt-6*-sol*"],
        "full_models": ["claude-sonnet-*", "claude-haiku-*"],
        "full_phases": ["implement", "review"],
    },
}


def find_root(start: Optional[Path]) -> Optional[Path]:
    """Return the nearest directory at or above ``start`` that contains ``dah.json``."""
    if start is None:
        return None
    try:
        current = start.resolve()
    except OSError:
        return None
    if current.is_file():
        current = current.parent
    for candidate in (current, *current.parents):
        if (candidate / CONFIG_NAME).is_file():
            return candidate
    return None


def deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """Merge ``override`` into a copy of ``base``; nested dicts merge, other values replace."""
    merged = copy.deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = deep_merge(merged[key], value)
        else:
            merged[key] = copy.deepcopy(value)
    return merged


def load_config(root: Optional[Path]) -> Dict[str, Any]:
    """Load defaults merged with ``<root>/dah.json`` when it exists and is valid."""
    config = copy.deepcopy(DEFAULTS)
    if root is None:
        return config
    path = root / CONFIG_NAME
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return config
    if isinstance(data, dict):
        config = deep_merge(config, data)
    return config


def load_project_config(root: Path) -> Dict[str, Any]:
    """Load a project configuration without silently accepting invalid input."""
    path = root / CONFIG_NAME
    try:
        path.resolve().relative_to(root.resolve())
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ValueError(f"invalid or unreadable {path}: {error}") from error
    if not isinstance(data, dict):
        raise ValueError(f"invalid {path}: expected a JSON object")
    config = deep_merge(DEFAULTS, data)
    specs_dir = config.get("specs_dir")
    if not isinstance(specs_dir, str) or not specs_dir:
        raise ValueError("invalid specs_dir: expected a relative project path")
    specs = Path(specs_dir)
    if specs.is_absolute() or not specs.parts or ".." in specs.parts:
        raise ValueError("invalid specs_dir: expected a relative project path")
    try:
        (root / specs).resolve().relative_to(root.resolve())
    except ValueError:
        raise ValueError("invalid specs_dir: path must be inside the project") from None
    owner = find_root(root / specs)
    if owner is not None and owner != root.resolve():
        raise ValueError("invalid specs_dir: path belongs to a different project")
    docs = config.get("docs")
    if not isinstance(docs, dict):
        raise ValueError("invalid docs: expected an object")
    filenames: Dict[str, str] = {}
    for kind, doc in docs.items():
        name = doc.get("file") if isinstance(doc, dict) else None
        if (not isinstance(name, str) or not name or Path(name).parts != (name,)
                or name in (".", "..", "log.md") or Path(name).is_absolute() or Path(name).suffix != ".md"):
            raise ValueError(f"invalid docs.{kind}.file: expected a distinct Markdown file within the spec")
        if name in filenames:
            raise ValueError(f"invalid docs.{kind}.file: duplicates docs.{filenames[name]}.file")
        filenames[name] = kind
    return config


def config_hash(config: Dict[str, Any]) -> str:
    """Stable hash of the effective configuration."""
    return hashlib.sha256(json.dumps(config, sort_keys=True).encode("utf-8")).hexdigest()
