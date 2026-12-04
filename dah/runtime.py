"""Locate harness assets when running from a bundled Copilot plugin."""
from pathlib import Path
from typing import Optional


def bundled_root() -> Optional[Path]:
    """Return the plugin root only when this toolkit belongs to a plugin."""
    root = Path(__file__).resolve().parent.parent
    return root if (root / ".dah-plugin").is_file() else None
