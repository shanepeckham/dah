"""Agent hook adapter: score edited spec documents and return compact feedback.

Reads one host payload (Copilot, VS Code, Claude Code, Codex, Gemini CLI, Cursor) on
stdin, finds edited ``inputs.md``/``brd.md``/``prd.md`` files from known path keys and
patch headers only, evaluates them, writes sidecars under ``specs/<slug>/.eval/``, and
prints one JSON object. It exits 0 silently for anything it cannot use, and never
executes payload content.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import unquote, urlparse

from dah.config import config_hash, find_root, load_config, load_project_config
from dah.runtime import bundled_root

MAX_PAYLOAD = 4 * 1024 * 1024
MAX_NODES = 5000
PATH_KEYS = {"file_path", "filePath", "filepath", "path", "paths", "target_file", "targetFile",
             "uri", "files", "file", "fsPath", "filename", "fileName"}
PATCH_KEYS = {"command", "patch", "input", "cmd"}
SKIP_KEYS = {"content", "contents", "old_string", "new_string", "oldString", "newString", "old_str", "new_str",
             "edits", "tool_response", "toolResponse", "tool_output", "toolOutput", "transcript_path",
             "transcriptPath", "result", "response", "output", "text", "textResultForLlm", "prompt"}
JSON_STRING_KEYS = {"toolArgs", "tool_input", "toolInput", "arguments", "args", "input"}
PATCH_HEADER_RE = re.compile(r"^(?:\*\*\* (?:Update|Add) File:|\*\*\* Move to:|\+\+\+ (?:b/)?)\s*(\S.*?)\s*$", re.M)


def _config_for(root: Path) -> Dict[str, Any]:
    return load_project_config(root) if bundled_root() else load_config(root)


def discover(payload: Any) -> List[str]:
    """Collect candidate path strings from known keys and patch headers."""
    found: List[str] = []
    budget = [MAX_NODES]

    def walk(node: Any, key: Optional[str], depth: int) -> None:
        budget[0] -= 1
        if budget[0] < 0 or depth > 8:
            return
        if isinstance(node, dict):
            for child_key, value in node.items():
                if child_key in SKIP_KEYS:
                    continue
                if child_key in JSON_STRING_KEYS and isinstance(value, str) and value.lstrip().startswith("{"):
                    try:
                        value = json.loads(value)
                    except ValueError:
                        pass
                walk(value, child_key, depth + 1)
        elif isinstance(node, list):
            for value in node[:200]:
                walk(value, key, depth + 1)
        elif isinstance(node, str):
            if key in PATH_KEYS and "\n" not in node and len(node) < 1024:
                found.append(node.strip())
            elif key in PATCH_KEYS:
                found.extend(m.group(1) for m in PATCH_HEADER_RE.finditer(node[:200_000]))

    walk(payload, None, 0)
    return found


def _to_path(raw: str, base: Path) -> Optional[Path]:
    if raw.startswith("file://"):
        raw = unquote(urlparse(raw).path)
    if not raw or raw == "/dev/null":
        return None
    path = Path(raw)
    if not path.is_absolute():
        path = base / path
    try:
        return path.resolve()
    except OSError:
        return None


def locate(payload: Dict[str, Any], cwd: Path) -> List[Tuple[Path, Path, str]]:
    """Return ``(root, spec_dir, kind)`` for edited evaluated documents."""
    payload_cwd = payload.get("cwd") or payload.get("workspace_root") or payload.get("workspaceRoot")
    base = Path(payload_cwd) if isinstance(payload_cwd, str) and Path(payload_cwd).is_dir() else cwd
    hits: List[Tuple[Path, Path, str]] = []
    for raw in discover(payload):
        path = _to_path(raw, base)
        if path is None or not path.is_file():
            continue
        root = find_root(path.parent)
        if root is None:
            continue
        config = _config_for(root)
        specs = (root / config["specs_dir"]).resolve()
        try:
            rel = path.relative_to(specs)
        except ValueError:
            continue
        kinds = {config["docs"][k]["file"]: k for k in config["evaluated"]}
        if len(rel.parts) != 2 or rel.parts[1] not in kinds:
            continue
        hit = (root, specs / rel.parts[0], kinds[rel.parts[1]])
        if hit not in hits:
            hits.append(hit)
    return hits


def expand(hits: List[Tuple[Path, Path, str]], max_docs: int, config_for) -> List[Tuple[Path, Path, str]]:
    """Add downstream documents whose scores depend on an edited upstream document."""
    downstream = {"inputs": ["brd", "prd"], "brd": ["prd"], "prd": []}
    ordered = list(hits)
    for root, spec_dir, kind in hits:
        config = config_for(root)
        for other in downstream.get(kind, []):
            if (spec_dir / config["docs"][other]["file"]).is_file() and (root, spec_dir, other) not in ordered:
                ordered.append((root, spec_dir, other))
    return ordered[:max_docs]


def _inputs_hash(event: str, spec_dir: Path, kind: str, config: Dict[str, Any]) -> str:
    digest = hashlib.sha256()
    digest.update(event.encode() + b"\0" + kind.encode() + b"\0" + config_hash(config).encode())
    for doc in config["docs"].values():
        path = spec_dir / doc["file"]
        if path.is_file():
            digest.update(path.name.encode() + b"\0" + path.read_bytes())
    return digest.hexdigest()


def acquire(root: Path, key: str, window: float) -> bool:
    """Atomic dedupe lock; False when this exact evaluation input already ran within ``window`` seconds."""
    cache = root / ".dah" / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    lock = cache / (key[:32] + ".lock")
    now = time.time()
    try:
        os.close(os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY))
    except FileExistsError:
        try:
            if now - lock.stat().st_mtime < window:
                return False
            os.utime(lock, None)
        except OSError:
            return False
    for old in cache.glob("*.lock"):
        try:
            if now - old.stat().st_mtime > max(window, 86400):
                old.unlink()
        except OSError:
            pass
    return True


def _delta(history: Path, kind: str, sha: str, score: int) -> Optional[int]:
    try:
        lines = history.read_text(encoding="utf-8").splitlines()[-500:]
    except OSError:
        return None
    for line in reversed(lines):
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if entry.get("kind") == kind and entry.get("sha") != sha:
            return score - int(entry.get("score", score))
    return None


def emit(message: str, host: str, event: str) -> Dict[str, Any]:
    """Build host-specific output; ``auto`` includes every known field."""
    specific = {"hookSpecificOutput": {"hookEventName": event, "additionalContext": message}}
    if host == "copilot":
        return {"additionalContext": message}
    if host == "cursor":
        return {"additional_context": message}
    if host in ("claude", "vscode", "codex", "gemini"):
        return specific
    return {"additionalContext": message, "additional_context": message, **specific}


def run(raw: bytes, host: str, cwd: Path) -> Tuple[int, str, str]:
    """Process one payload; returns ``(exit_code, stdout, stderr)``."""
    if len(raw) > MAX_PAYLOAD or b".md" not in raw:
        return 0, "", ""
    try:
        payload = json.loads(raw.decode("utf-8", errors="replace"))
    except ValueError:
        return 0, "", ""
    if not isinstance(payload, dict):
        return 0, "", ""
    configs: Dict[Path, Dict[str, Any]] = {}

    def config_for(root: Path) -> Dict[str, Any]:
        if root not in configs:
            configs[root] = _config_for(root)
        return configs[root]

    hits = locate(payload, cwd)
    if not hits:
        return 0, "", ""
    first = config_for(hits[0][0])
    targets = expand(hits, int(first["hook"].get("max_docs", 3)), config_for)
    event_raw = str(payload.get("hook_event_name") or payload.get("hookEventName") or "")
    event = event_raw or ("AfterTool" if host == "gemini" else "PostToolUse")
    from dah import report
    from dah.score import score_doc
    from dah.spec import load_spec, validate_project_paths
    messages: List[str] = []
    blocked = False
    loaded: Dict[Path, Any] = {}
    for root, spec_dir, kind in targets:
        config = config_for(root)
        if bundled_root():
            validate_project_paths(spec_dir, root, config)
        key = _inputs_hash(event.lower(), spec_dir, kind, config)
        if not acquire(root, key, float(config["hook"].get("dedupe_seconds", 86400))):
            continue
        if spec_dir not in loaded:
            loaded[spec_dir] = load_spec(spec_dir, root, config)
        result = score_doc(loaded[spec_dir], kind, config)
        sidecar = spec_dir / ".eval"
        sidecar.mkdir(exist_ok=True)
        history = sidecar / "history.jsonl"
        delta = _delta(history, kind, result.doc_sha, result.score)
        (sidecar / f"{kind}.json").write_text(json.dumps(report.to_dict(result), indent=2), encoding="utf-8")
        with history.open("a", encoding="utf-8") as handle:
            stamp = _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")
            handle.write(json.dumps({"ts": stamp, "kind": kind, "score": result.score, "sha": result.doc_sha}) + "\n")
        messages.append(report.compact(result, delta, int(config["hook"].get("max_chars", 900))))
        blocked = blocked or (bool(config["hook"].get("block_on_gate")) and not result.gates_ok)
    if not messages:
        return 0, "", ""
    message = "\n".join(messages)
    if blocked:
        return 2, "", message
    return 0, json.dumps(emit(message, host, event)), ""


def _log(root: Optional[Path], error: Exception) -> None:
    if root is None:
        return
    try:
        log = root / ".dah" / "hook.log"
        if bundled_root():
            try:
                log.resolve().relative_to(root.resolve())
            except ValueError:
                return
            owner = find_root(log.parent)
            if owner is not None and owner != root.resolve():
                return
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("a", encoding="utf-8") as handle:
            handle.write(f"{_dt.datetime.now().isoformat()} {type(error).__name__}: {error}\n")
    except OSError:
        pass


def main_raw(raw: bytes, host: str = "auto", root_hint: Optional[Path] = None) -> int:
    """Process an already-read payload; never raises. ``root_hint`` is the bootstrap's root."""
    try:
        code, out, err = run(raw, host, root_hint or Path.cwd())
    except Exception as error:  # noqa: BLE001 - a hook must never break the agent loop
        _log(root_hint or find_root(Path.cwd()), error)
        if bundled_root():
            sys.stderr.write(f"dah hook: {type(error).__name__}: {error}\n")
        return 0
    if out:
        sys.stdout.write(out + "\n")
    if err:
        sys.stderr.write(err + "\n")
    return code


def main(host: str = "auto") -> int:
    """CLI entry point (``python3 -m dah hook``)."""
    try:
        raw = sys.stdin.buffer.read(MAX_PAYLOAD + 1)
    except OSError:
        return 0
    return main_raw(raw, host)
