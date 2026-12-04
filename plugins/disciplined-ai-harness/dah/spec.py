"""Load a spec folder (``specs/<slug>/``) into a spec-wide ID index."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

from dah import mdparse
from dah.config import find_root
from dah.runtime import bundled_root


class ProjectPathError(ValueError):
    """A plugin spec path resolves outside the selected project."""


@dataclass
class Spec:
    """All documents of one spec with a spec-wide ID index."""

    root: Path
    path: Path
    slug: str
    state: Dict[str, Any]
    docs: Dict[str, mdparse.Doc]
    index: Dict[str, mdparse.Item] = field(default_factory=dict)
    duplicates: Dict[str, List[mdparse.Item]] = field(default_factory=dict)

    def item(self, ident: str) -> Optional[mdparse.Item]:
        """Return the first definition of ``ident``."""
        return self.index.get(ident)

    def items_of(self, *families: str) -> List[mdparse.Item]:
        """Return items of the given families across all documents."""
        wanted = set(families)
        return [item for doc in self.docs.values() for item in doc.items if item.family in wanted]


def doc_kind(path: Path, config: Dict[str, Any]) -> Optional[str]:
    """Return the document kind for a file name, or ``None``."""
    for kind, spec in config["docs"].items():
        if path.name == spec["file"]:
            return kind
    return None


def spec_dir_for(path: Path, root: Path, config: Dict[str, Any]) -> Optional[Path]:
    """Return ``root/specs/<slug>`` when ``path`` lies inside it."""
    specs = (root / config["specs_dir"]).resolve()
    try:
        relative = path.resolve().relative_to(specs)
    except ValueError:
        return None
    if not relative.parts:
        return None
    return specs / relative.parts[0]


def load_state(spec_path: Path) -> Dict[str, Any]:
    """Read ``state.json`` or return an empty dict."""
    try:
        data = json.loads((spec_path / "state.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def validate_project_paths(spec_path: Path, root: Path, config: Dict[str, Any]) -> None:
    """Reject spec files and output directories belonging to another project."""
    project = root.resolve()
    sidecar = spec_path / ".eval"
    paths = [spec_path, spec_path / "state.json", sidecar, sidecar / "history.jsonl",
             root / ".dah", root / ".dah" / "cache", root / ".dah" / "hook.log"]
    paths.extend(sidecar / f"{kind}.json" for kind in config["evaluated"])
    paths.extend(spec_path / doc["file"] for doc in config["docs"].values())
    for path in paths:
        resolved = path.resolve()
        try:
            resolved.relative_to(project)
        except ValueError:
            raise ProjectPathError(f"spec path is outside the selected project: {path}") from None
        owner = find_root(resolved if resolved.is_dir() else resolved.parent)
        if owner is not None and owner != project:
            raise ProjectPathError(f"spec path belongs to a different project: {path}")


def load_spec(spec_path: Path, root: Path, config: Dict[str, Any]) -> Spec:
    """Parse every configured document in ``spec_path``."""
    if bundled_root():
        validate_project_paths(spec_path, root, config)
    docs: Dict[str, mdparse.Doc] = {}
    for kind, doc_cfg in config["docs"].items():
        file_path = spec_path / doc_cfg["file"]
        if file_path.is_file():
            text = file_path.read_text(encoding="utf-8", errors="replace")
            docs[kind] = mdparse.parse(text, file_path, kind, config["families"])
    spec = Spec(root=root, path=spec_path, slug=spec_path.name, state=load_state(spec_path), docs=docs)
    for doc in docs.values():
        for item in doc.items:
            if item.id in spec.index:
                spec.duplicates.setdefault(item.id, [spec.index[item.id]]).append(item)
            else:
                spec.index[item.id] = item
    return spec


def list_specs(root: Path, config: Dict[str, Any]) -> List[Path]:
    """Return spec folders under the configured specs directory."""
    specs = root / config["specs_dir"]
    if not specs.is_dir():
        return []
    return sorted(p for p in specs.iterdir() if p.is_dir() and not p.name.startswith("."))
