"""Team tools: next IDs, approval, scaffolding, status, CI check, and watch mode."""
from __future__ import annotations

import datetime as _dt
import json
import os
import re
import time
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

from dah import budget, lexicon, mdparse, report
from dah.config import CONFIG_NAME, DEFAULTS, load_project_config
from dah.runtime import bundled_root
from dah.score import EvalError, Result, evaluate_path, score_doc
from dah.spec import list_specs, load_spec
from dah.trace import TraceResult, trace

SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,48}$")
TRACE_STRICT_PHASES = {"plan", "implement", "review", "done"}
TEMPLATES = {
    "inputs": ".agents/skills/dah-inputs/assets/inputs.md",
    "brd": ".agents/skills/dah-brd/assets/brd.md",
    "prd": ".agents/skills/dah-prd/assets/prd.md",
    "log": ".agents/skills/dah-rpi/assets/log.md",
}
FALLBACK = {
    "inputs": "---\nspec: {{slug}}\ndoc: inputs\nstatus: draft\n---\n# Inputs: {{title}}\n\n## Sources\n\n## Inputs\n",
    "log": "# Log: {{title}}\n",
}


def next_id(spec_path: Path, prefix: str, root: Path, config: Dict) -> str:
    """Next free ``PREFIX-###`` across every document of the spec."""
    prefix = prefix.upper()
    if prefix not in config["families"]:
        raise EvalError(f"unknown prefix {prefix}; known: {', '.join(config['families'])}")
    spec = load_spec(spec_path, root, config)
    numbers = [int(i.id.split("-")[1]) for d in spec.docs.values() for i in d.items if i.family == prefix]
    return f"{prefix}-{(max(numbers) if numbers else 0) + 1:03d}"


def set_frontmatter(text: str, updates: Dict[str, str]) -> str:
    """Set flat frontmatter keys without touching the document body."""
    lines = text.splitlines(keepends=True)
    if lines and lines[0].strip() == "---":
        for end in range(1, len(lines)):
            if lines[end].strip() == "---":
                seen, block = set(), []
                for line in lines[1:end]:
                    key = line.split(":", 1)[0].strip() if ":" in line else None
                    if key in updates:
                        block.append(f"{key}: {updates[key]}\n")
                        seen.add(key)
                    else:
                        block.append(line)
                block += [f"{k}: {v}\n" for k, v in updates.items() if k not in seen]
                return "---\n" + "".join(block) + "---\n" + "".join(lines[end + 1:])
    head = "".join(f"{k}: {v}\n" for k, v in updates.items())
    return "---\n" + head + "---\n" + text


def approve(path: Path, by: str) -> Result:
    """Record a human approval bound to the current body hash (humans only)."""
    if not by.strip():
        raise EvalError("--by is required")
    result = evaluate_path(path)
    blocking = [g for g in result.gates if not g.passed and g.name != "approval"]
    if blocking:
        raise EvalError("cannot approve: " + ", ".join(f"{g.name} ({g.detail})" for g in blocking))
    text = path.read_text(encoding="utf-8")
    path.write_text(set_frontmatter(text, {
        "status": "approved", "approved_by": by.strip(), "approved_sha": result.doc_sha,
    }), encoding="utf-8")
    return evaluate_path(path)


def _render(template: str, slug: str, title: str) -> str:
    today = _dt.date.today().isoformat()
    return template.replace("{{slug}}", slug).replace("{{title}}", title).replace("{{date}}", today)


def init_project(root: Path) -> List[str]:
    """Initialize project configuration and ignore runtime state without copying code."""
    root = root.resolve()
    if not root.is_dir():
        raise EvalError(f"project directory does not exist: {root}")
    path = root / CONFIG_NAME
    ignore = root / ".gitignore"
    if ignore.is_symlink():
        raise EvalError(f"refusing to modify symlink: {ignore}")
    try:
        if path.exists() or path.is_symlink():
            config = load_project_config(root)
        else:
            config = DEFAULTS
        existing = ignore.read_text(encoding="utf-8") if ignore.exists() else ""
        patterns = [".dah/", f"{Path(config['specs_dir']).as_posix()}/**/.eval/"]
        missing = [line for line in patterns if line not in existing.splitlines()]
        actions = []
        if not path.exists():
            with path.open("x", encoding="utf-8") as handle:
                handle.write(json.dumps(DEFAULTS, indent=2) + "\n")
            actions.append(f"created {CONFIG_NAME}")
        if missing:
            separator = "\n" if existing and not existing.endswith("\n") else ""
            ignore.write_text(existing + separator + "\n".join(missing) + "\n", encoding="utf-8")
            actions.append("updated .gitignore")
        return actions or ["project already initialized"]
    except (OSError, ValueError) as error:
        raise EvalError(str(error)) from error


def new_spec(root: Path, config: Dict, slug: str, title: str = "", with_docs: Optional[List[str]] = None) -> Path:
    """Create ``specs/<slug>/`` with state, inputs, log, and optional BRD/PRD templates."""
    if not SLUG_RE.match(slug):
        raise EvalError("slug must be lower-kebab-case, 2-49 characters")
    path = root / config["specs_dir"] / slug
    if path.exists():
        raise EvalError(f"{path.relative_to(root)} already exists")
    title = title or slug.replace("-", " ").title()
    wanted = ["inputs", "log"] + [d for d in (with_docs or []) if d in ("brd", "prd")]
    templates: Dict[str, str] = {}
    bundle = bundled_root()
    for kind in wanted:
        if bundle:
            relative = Path(TEMPLATES[kind]).relative_to(".agents/skills")
            source = bundle / "skills" / relative
            if not source.is_file():
                raise EvalError(f"missing bundled {kind} template: {source}")
        else:
            source = root / TEMPLATES[kind]
        templates[kind] = source.read_text(encoding="utf-8") if source.is_file() else FALLBACK.get(kind, "")
    path.mkdir(parents=True)
    today = _dt.date.today().isoformat()
    state = {
        "slug": slug, "title": title, "phase": "discover", "mode": "manual", "owner": "",
        "created": today, "updated": today, "next": "Capture sources and inputs (dah-inputs skill)",
        "decisions": [], "blockers": [], "follow_ups": [], "dt": None,
    }
    (path / "state.json").write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    for kind in wanted:
        name = "log.md" if kind == "log" else config["docs"][kind]["file"]
        (path / name).write_text(_render(templates[kind], slug, title), encoding="utf-8")
    return path


def evaluate_spec(spec, config: Dict) -> Dict[str, Result]:
    """Evaluate every evaluated document present in ``spec``."""
    return {kind: score_doc(spec, kind, config) for kind in config["evaluated"] if kind in spec.docs}


def status(root: Path, config: Dict) -> str:
    """Markdown status table for every spec."""
    rows = ["| Spec | Phase | inputs | brd | prd | Trace | Next |", "|---|---|---|---|---|---|---|"]
    for spec_path in list_specs(root, config):
        spec = load_spec(spec_path, root, config)
        results = evaluate_spec(spec, config)
        cells = []
        for kind in ("inputs", "brd", "prd"):
            res = results.get(kind)
            cells.append(f"{res.score} {res.band} ({res.status})" if res else "-")
        tr = trace(spec, root)
        state = "ok" if tr.ok else f"{len(tr.gaps)} gap(s)"
        rows.append(f"| {spec.slug} | {spec.state.get('phase', '-')} | " + " | ".join(cells)
                    + f" | {state} | {spec.state.get('next', '-')} |")
    if len(rows) == 2:
        rows.append("| (no specs) | | | | | | |")
    return "\n".join(rows) + "\n"


def check(root: Path, config: Dict, strict: bool = False) -> Tuple[bool, str]:
    """CI gate: document gates on every status, trace gaps from Plan onward, and budgets.

    Research, plan, and review documents over their word budget produce warnings, not errors.
    """
    errors: List[str] = []
    warnings: List[str] = []
    lines = ["## DAH check", "", "| Spec | Doc | Score | Band | Status | Gates |", "|---|---|---|---|---|---|"]
    for spec_path in list_specs(root, config):
        spec = load_spec(spec_path, root, config)
        for kind, res in evaluate_spec(spec, config).items():
            failed = [g for g in res.gates if not g.passed]
            lines.append(f"| {spec.slug} | {kind} | {res.score} | {res.band} | {res.status} | "
                         + ("ok" if not failed else ", ".join(g.name for g in failed)) + " |")
            for gate in failed:
                message = f"{res.rel_path()}: gate {gate.name} ({gate.detail})"
                if gate.name == "targets" and res.status not in ("review", "approved"):
                    warnings.append(f"{message} at status {res.status}")
                else:
                    errors.append(message)
            if strict and res.status in ("review", "approved") and res.score < config["bands"]["ready"]:
                errors.append(f"{res.rel_path()}: score {res.score} < {config['bands']['ready']} at status {res.status}")
        for kind, doc in spec.docs.items():
            limit = config["word_budgets"].get(kind)
            if limit and kind not in config["evaluated"]:
                count = len(lexicon.words(mdparse.strip_comments(doc.body)))
                if count > limit:
                    warnings.append(f"{spec.slug} {doc.path.name}: {count} words > budget {limit}")
        tr: TraceResult = trace(spec, root)
        phase = str(spec.state.get("phase", "")).lower()
        bucket = errors if phase in TRACE_STRICT_PHASES else warnings
        bucket += [f"{spec.slug} trace: {gap}" for gap in tr.gaps]
        warnings += [f"{spec.slug} trace: {w}" for w in tr.warnings]
        if strict and tr.unqualified:
            errors.append(f"{spec.slug}: unqualified trailer refs " + ", ".join(tr.unqualified))
    measured = budget.measure(root, config)
    errors += ["budget: " + v for v in measured.violations]
    lines += ["", "Budget: " + ("ok" if not measured.violations else f"{len(measured.violations)} violation(s)")]
    if warnings:
        lines += ["", "Warnings:"] + [f"- {w}" for w in warnings]
    if errors:
        lines += ["", "Errors:"] + [f"- {e}" for e in errors]
    lines += ["", "Result: " + ("PASS" if not errors else "FAIL")]
    text = "\n".join(lines) + "\n"
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        try:
            with open(summary, "a", encoding="utf-8") as handle:
                handle.write(text)
        except OSError:
            pass
    return not errors, text


def _targets(root: Path, config: Dict, scope: Optional[Path]) -> List[Path]:
    files = []
    base = scope if scope and scope.is_dir() else None
    if scope and scope.is_file():
        return [scope]
    spec_paths = [base] if base and (base / "state.json").exists() else list_specs(root, config)
    for spec_path in spec_paths:
        for kind in config["evaluated"]:
            candidate = spec_path / config["docs"][kind]["file"]
            if candidate.is_file():
                files.append(candidate)
    return files


def watch(root: Path, config: Dict, scope: Optional[Path] = None, interval: float = 1.0,
          once: bool = False, out: Callable[[str], None] = print) -> None:
    """Poll document modification times and print compact scorecards with deltas."""
    seen: Dict[Path, float] = {}
    last: Dict[Path, int] = {}
    while True:
        for path in _targets(root, config, scope):
            try:
                mtime = path.stat().st_mtime
            except OSError:
                continue
            if seen.get(path) == mtime:
                continue
            seen[path] = mtime
            try:
                result = evaluate_path(path, root, config)
            except EvalError as error:
                out(f"DAH {path.name}: {error}")
                continue
            delta = None if path not in last else result.score - last[path]
            last[path] = result.score
            out(report.compact(result, delta, config["hook"]["max_chars"]))
        if once:
            return
        time.sleep(interval)
