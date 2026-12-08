"""Resolve whether skills load full procedural guidance or only their lean contract.

Lean guidance keeps each skill's goal, required output, and done criteria; full guidance
also loads the step-by-step procedure. Stronger models tend to do better with less
procedure and weaker models with more, so ``auto`` picks by the host-reported model.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from fnmatch import fnmatchcase
from typing import Any, Dict, Optional

MODES = ("full", "lean")
MODEL_ENV = "DAH_MODEL"


@dataclass(frozen=True)
class Guidance:
    mode: str
    reason: str
    model: Optional[str]


def resolve(config: Dict[str, Any], model: Optional[str] = None, phase: Optional[str] = None) -> Guidance:
    """Return the guidance mode for ``model`` (or ``$DAH_MODEL``) and ``phase`` under ``config['guidance']``."""
    settings = config.get("guidance") or {}
    setting = str(settings.get("mode", "auto")).lower()
    fallback = str(settings.get("default", "full")).lower()
    if fallback not in MODES:
        raise ValueError(f"invalid guidance.default {fallback!r}: expected full or lean")
    model = (model or os.environ.get(MODEL_ENV) or "").strip() or None
    if setting in MODES:
        return Guidance(setting, "set in dah.json guidance.mode", model)
    if setting != "auto":
        raise ValueError(f"invalid guidance.mode {setting!r}: expected auto, full, or lean")
    full_phases = [str(p).lower() for p in settings.get("full_phases", [])]
    if phase and phase.strip().lower() in full_phases:
        return Guidance("full", f"auto: phase {phase.strip().lower()} is in full_phases", model)
    if model is None:
        return Guidance(fallback, "auto: model unknown; using guidance.default", None)
    name = model.lower()
    for mode in MODES:
        for pattern in settings.get(f"{mode}_models", []):
            if fnmatchcase(name, str(pattern).lower()):
                return Guidance(mode, f"auto: {model} matches {mode}_models {pattern!r}", model)
    return Guidance(fallback, f"auto: {model} matches no pattern; using guidance.default", model)
