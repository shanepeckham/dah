"""Trace coverage across the spec chain and git commit trailers."""
from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

from dah.spec import Spec

TRAILER_TOKEN_RE = re.compile(r"[\s,;]+")
ID_RE = re.compile(r"^[A-Z]{1,4}-\d{3,}$")
LATE_PHASES = {"review", "done"}


@dataclass
class TraceResult:
    """Coverage counts, blocking gaps, and warnings for one spec."""

    slug: str
    phase: str
    coverage: Dict[str, Tuple[int, int]] = field(default_factory=dict)
    gaps: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    commits: Dict[str, List[str]] = field(default_factory=dict)
    unqualified: List[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.gaps

    def summary(self) -> str:
        parts = [f"{label} {done}/{total}" for label, (done, total) in self.coverage.items()]
        state = "ok" if self.ok else f"{len(self.gaps)} gap(s)"
        return f"{self.slug}: {state}" + (" (" + " \u00b7 ".join(parts) + ")" if parts else "")


def git_trailers(root: Path) -> Optional[List[Tuple[str, List[str]]]]:
    """Return ``(sha, [Refs values])`` for every commit, or ``None`` when git is unavailable."""
    fmt = "%H%x1f%(trailers:key=Refs,valueonly,separator=%x2C)%x1e"
    try:
        subprocess.run(["git", "-C", str(root), "rev-parse", "--git-dir"],
                       capture_output=True, text=True, check=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    try:
        completed = subprocess.run(
            ["git", "-C", str(root), "log", "--format=" + fmt],
            capture_output=True, text=True, check=True, timeout=20,
        )
    except subprocess.CalledProcessError:
        return []
    except (OSError, subprocess.SubprocessError):
        return None
    commits = []
    for record in completed.stdout.split("\x1e"):
        if not record.strip():
            continue
        sha, _, refs = record.strip("\n").partition("\x1f")
        values = [token for token in TRAILER_TOKEN_RE.split(refs) if token]
        commits.append((sha.strip(), values))
    return commits


def _cites(spec: Spec, item, families: Set[str]) -> bool:
    return any(ref.split("-")[0] in families and ref in spec.index for ref in item.refs)


def trace(spec: Spec, root: Path) -> TraceResult:
    """Compute required links, coverage, and commit links for ``spec``."""
    phase = str(spec.state.get("phase", "")).lower()
    result = TraceResult(slug=spec.slug, phase=phase)
    docs = spec.docs
    for ident, defs in spec.duplicates.items():
        result.gaps.append(f"duplicate {ident} in " + ", ".join(f"{d.doc}.md" for d in defs))
    for doc in docs.values():
        refs = {r for item in doc.items for r in item.refs} | {p.id for p in doc.prose_refs}
        for ref in sorted(refs - set(spec.index)):
            result.gaps.append(f"{doc.kind}.md references missing {ref}")

    inputs = spec.items_of("IN")
    if "brd" in docs and inputs:
        cited = {r for item in docs["brd"].items for r in item.refs} | {p.id for p in docs["brd"].prose_refs}
        result.coverage["IN used"] = (sum(1 for i in inputs if i.id in cited), len(inputs))
        result.gaps += [f"{br.id} cites no IN" for br in spec.items_of("BR") if not _cites(spec, br, {"IN"})]
    if "prd" in docs:
        upstream = {"BR", "BO", "IN", "CON"}
        result.gaps += [f"{i.id} cites no BR/BO/IN" for i in spec.items_of("FR", "US", "NFR")
                        if not _cites(spec, i, upstream)]
        brs = spec.items_of("BR")
        if brs:
            cited = {r for item in docs["prd"].items for r in item.refs} | {p.id for p in docs["prd"].prose_refs}
            result.coverage["BR specified"] = (sum(1 for b in brs if b.id in cited), len(brs))
        ac_refs = {r for ac in spec.items_of("AC") for r in ac.refs}
        reqs = spec.items_of("FR", "US")
        result.coverage["FR/US with AC"] = (sum(1 for r in reqs if r.id in ac_refs), len(reqs))
        result.gaps += [f"{r.id} has no AC" for r in reqs if r.id not in ac_refs]

    tasks = spec.items_of("T")
    if "plan" in docs:
        result.gaps += [f"{t.id} cites no FR/US/NFR/AC" for t in tasks if not _cites(spec, t, {"FR", "US", "NFR", "AC"})]
        planned: Set[str] = set()
        for task in tasks:
            for ref in task.refs:
                planned.add(ref)
                cited = spec.item(ref)
                if cited is not None and cited.family == "AC":
                    planned.update(cited.refs)
        wanted = spec.items_of("FR", "US", "NFR")
        result.coverage["FR/US/NFR planned"] = (sum(1 for w in wanted if w.id in planned), len(wanted))
        deferred = {ref.id for ref in docs["plan"].prose_refs if ref.section.strip().lower() == "deferred"}
        unplanned = [w.id for w in wanted if w.id not in planned and w.id not in deferred]
        if unplanned:
            result.warnings.append("not planned: " + ", ".join(unplanned[:10]))
        later = [w.id for w in wanted if w.id not in planned and w.id in deferred]
        if later:
            result.warnings.append("deferred: " + ", ".join(later[:10]))

    commits = git_trailers(root)
    if commits is None:
        result.warnings.append("git unavailable: commit links skipped")
    else:
        unqualified: Set[str] = set()
        for sha, values in commits:
            for token in values:
                slug, sep, ident = token.partition("/")
                if sep and slug == spec.slug and ID_RE.match(ident):
                    result.commits.setdefault(ident, []).append(sha[:8])
                elif not sep and ID_RE.match(token) and token in spec.index:
                    unqualified.add(token)
        if unqualified:
            result.warnings.append(f"unqualified trailer refs (use {spec.slug}/<ID>): " + ", ".join(sorted(unqualified)))
            result.unqualified = sorted(unqualified)
        done = [t for t in tasks if t.checked]
        if done:
            result.coverage["done T committed"] = (sum(1 for t in done if t.id in result.commits), len(done))
        missing = [t.id for t in done if t.id not in result.commits]
        if missing and spec.state.get("example"):
            result.warnings.append("example spec: commit links informational")
        elif missing and phase in LATE_PHASES:
            result.gaps += [f"{t} done without a commit 'Refs: {spec.slug}/{t}'" for t in missing]
    if "review" in docs:
        reviews = spec.items_of("RV")
        linked = [rv for rv in reviews if _cites(spec, rv, {"T", "FR", "US", "NFR", "AC"})]
        result.coverage["RV linked"] = (len(linked), len(reviews))
        result.gaps += [f"{rv.id} cites no T/FR/AC" for rv in reviews if rv not in linked]
    return result


def matrix(spec: Spec, result: TraceResult) -> str:
    """Generated Markdown matrix: never paste it into a spec document."""
    acs = spec.items_of("AC")
    tasks = spec.items_of("T")
    reviews = spec.items_of("RV")
    lines = ["| Requirement | Derives from | AC | Tasks | Commits | Reviews |", "|---|---|---|---|---|---|"]
    for item in spec.items_of("FR", "US", "NFR"):
        up = [r for r in item.refs if r.split("-")[0] in {"BR", "BO", "IN", "CON"}]
        ac = [a.id for a in acs if item.id in a.refs]
        ts = [t.id for t in tasks if item.id in t.refs or any(a in t.refs for a in ac)]
        cm = sorted({sha for t in ts for sha in result.commits.get(t, [])})
        rv = [r.id for r in reviews if item.id in r.refs or any(t in r.refs for t in ts) or any(a in r.refs for a in ac)]
        cells = [", ".join(x) or "-" for x in (up, ac, ts, cm, rv)]
        lines.append(f"| {item.id} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"
