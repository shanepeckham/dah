"""Combine metrics into dimension scores, a composite score, a band, and ranked fixes."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

from dah import judge, metrics
from dah.config import find_root, load_config
from dah.spec import Spec, doc_kind, load_spec, spec_dir_for


class EvalError(Exception):
    """Raised when a path cannot be evaluated."""


@dataclass
class Result:
    """Evaluation result for one document."""

    path: Path
    root: Path
    kind: str
    slug: str
    status: str
    score: int
    band: str
    dimensions: Dict[str, Optional[int]]
    metrics: Dict[str, metrics.Metric]
    gates: List[metrics.Gate]
    fixes: List[str]
    doc_sha: str
    judge: Optional[Dict[str, Any]] = None
    extra: Dict[str, Any] = field(default_factory=dict)

    @property
    def gates_ok(self) -> bool:
        return all(g.passed for g in self.gates)

    def rel_path(self) -> str:
        try:
            return self.path.resolve().relative_to(self.root.resolve()).as_posix()
        except ValueError:
            return self.path.as_posix()


def band_for(score: float, gates_ok: bool, config: Dict[str, Any]) -> str:
    """Return ``blocked`` when a gate fails, otherwise the score band."""
    if not gates_ok:
        return "blocked"
    if score >= config["bands"]["ready"]:
        return "ready"
    if score >= config["bands"]["needs_work"]:
        return "needs-work"
    return "poor"


def rank_fixes(kind: str, results: Dict[str, metrics.Metric], gate_list: List[metrics.Gate],
               config: Dict[str, Any], limit: int = 5) -> List[str]:
    """Order fixes by weight times deficit, failed gates first."""
    ranked = [(float("inf"), f"gate {g.name}: {g.detail}") for g in gate_list if not g.passed]
    for metric_weights in config["weights"].get(kind, {}).values():
        for name, weight in metric_weights.items():
            metric = results.get(name)
            if metric is None or metric.score is None or metric.score >= 0.999:
                continue
            message = metric.findings[0] if metric.findings else "improve"
            ranked.append((weight * (1 - metric.score), f"{name}: {message}"))
    ranked.sort(key=lambda pair: pair[0], reverse=True)
    return [text if len(text) <= 160 else text[:157] + "..." for _, text in ranked[:limit]]


def score_doc(spec: Spec, kind: str, config: Dict[str, Any]) -> Result:
    """Evaluate one loaded document of ``spec``."""
    doc = spec.docs[kind]
    ctx = metrics.Context(doc, spec, config)
    results = metrics.compute(ctx)
    gate_list = metrics.gates(ctx)
    weights = config["weights"].get(kind, {})
    total_weight, total = 0.0, 0.0
    dimensions: Dict[str, Optional[int]] = {}
    for dimension, metric_weights in weights.items():
        dim_weight, dim_total = 0.0, 0.0
        for name, weight in metric_weights.items():
            metric = results.get(name)
            if metric is None or metric.score is None:
                continue
            dim_weight += weight
            dim_total += weight * metric.score
        dimensions[dimension] = round(100 * dim_total / dim_weight) if dim_weight else None
        total_weight += dim_weight
        total += dim_total
    composite = 100 * total / total_weight if total_weight else 0.0
    verdict = judge.read(spec.path, kind, doc.body_sha)
    judge_weight = float(config.get("judge", {}).get("weight", 0) or 0)
    if verdict and verdict.get("fresh") and judge_weight > 0:
        composite = (1 - judge_weight) * composite + judge_weight * verdict["percent"]
    rounded = int(round(composite))
    return Result(
        path=doc.path, root=spec.root, kind=kind, slug=spec.slug,
        status=doc.meta.get("status", "draft").strip().lower() or "draft",
        score=rounded, band=band_for(rounded, all(g.passed for g in gate_list), config),
        dimensions=dimensions, metrics=results, gates=gate_list,
        fixes=rank_fixes(kind, results, gate_list, config), doc_sha=doc.body_sha, judge=verdict,
    )


def evaluate_path(path: Path, root: Optional[Path] = None, config: Optional[Dict[str, Any]] = None) -> Result:
    """Evaluate ``inputs.md``, ``brd.md``, or ``prd.md`` at ``path``."""
    path = Path(path).resolve()
    if not path.is_file():
        raise EvalError(f"not a file: {path}")
    root = root or find_root(path)
    if root is None:
        raise EvalError("no dah.json found at or above " + str(path.parent))
    config = config or load_config(root)
    kind = doc_kind(path, config)
    if kind not in config["evaluated"]:
        names = ", ".join(config["docs"][k]["file"] for k in config["evaluated"])
        raise EvalError(f"{path.name} is not evaluated; expected one of: {names}")
    spec_path = spec_dir_for(path, root, config) or path.parent
    spec = load_spec(spec_path, root, config)
    return score_doc(spec, kind, config)
