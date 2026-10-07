"""Render evaluation results as compact text, Markdown, or JSON."""
from __future__ import annotations

from typing import Any, Dict, Optional

from dah.score import Result


def compact(result: Result, delta: Optional[int] = None, max_chars: int = 900) -> str:
    """Three-line scorecard for hooks and terminals."""
    failed = [g.name for g in result.gates if not g.passed]
    gate_text = "gates ok" if not failed else "gates FAIL: " + ", ".join(failed)
    change = "" if delta in (None, 0) else f" \u0394{delta:+d}"
    head = f"DAH {result.rel_path()} {result.score}/100 {result.band}{change} \u00b7 {gate_text}"
    dims = " \u00b7 ".join(f"{name} {value}" for name, value in result.dimensions.items() if value is not None)
    if result.judge and result.judge.get("valid"):
        state = "fresh" if result.judge.get("fresh") else "stale"
        dims += f" \u00b7 judge {result.judge['mean']}/5 {state}"
    fixes = " \u00b7 ".join(f"[{i}] {fix}" for i, fix in enumerate(result.fixes, 1)) or "none"
    text = f"{head}\n{dims}\nfix: {fixes}"
    return text if len(text) <= max_chars else text[: max_chars - 3] + "..."


def to_dict(result: Result) -> Dict[str, Any]:
    """JSON-serializable form."""
    return {
        "path": result.rel_path(), "kind": result.kind, "spec": result.slug, "status": result.status,
        "score": result.score, "band": result.band, "gates_ok": result.gates_ok,
        "dimensions": result.dimensions,
        "metrics": {name: {"score": None if m.score is None else round(m.score, 3), "findings": m.findings}
                    for name, m in result.metrics.items()},
        "gates": [{"name": g.name, "passed": g.passed, "detail": g.detail} for g in result.gates],
        "fixes": result.fixes, "doc_sha": result.doc_sha, "judge": result.judge,
    }


def markdown(result: Result) -> str:
    """Markdown report for humans and CI summaries."""
    gates = " \u00b7 ".join(("\u2705 " if g.passed else "\u274c ") + g.name + ("" if g.passed else f" ({g.detail})")
                            for g in result.gates)
    lines = [f"### {result.rel_path()}: {result.score}/100 {result.band} (status {result.status})", "",
             f"Gates: {gates}", "", "| Metric | Score | Findings |", "|---|---|---|"]
    for name, metric in result.metrics.items():
        score = "n/a" if metric.score is None else f"{round(100 * metric.score)}"
        findings = "; ".join(metric.findings[:3]).replace("|", "/")
        lines.append(f"| {name} | {score} | {findings} |")
    if result.judge:
        lines += ["", f"Judge: {result.judge}"]
    return "\n".join(lines) + "\n"
