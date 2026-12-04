#!/usr/bin/env python3
"""Build a 16:9 PowerPoint deck from a DAH deck spec (JSON) and lint its layout.

Usage:
    python3 build_deck.py deck.json -o deck.pptx [--deny "Name A,Name B"] [--check-only]
    python3 build_deck.py --extract existing.pptx > deck.json

Requires python-pptx. Findings are printed as JSON; the exit code is 1 when any
finding has severity "error".
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

try:
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
    from pptx.util import Pt
except ImportError:
    Presentation = None

WIDTH, HEIGHT, MARGIN = 960.0, 540.0, 40.0
LAYOUTS = ("title", "section", "bullets", "two-column", "table", "kpis", "flagship")
DEFAULT_THEME = {
    "font": "Aptos",
    "accent": "7D30CC",
    "background": "F0FAFF",
    "panel": "FFFFFF",
    "highlight": "EFE3F8",
    "text": "1F2E52",
    "muted": "5B6475",
    "tiles": ["0078D4", "008073", "7E31CC", "EA5B12"],
}
# Conservative average glyph width (em) and line height used to estimate text fit.
CHAR_WIDTH = 0.5
LINE_HEIGHT = 1.2
INDENT = 36.0
BULLET_MARK = re.compile(r"^\s*[•–]\s+")


def _need_pptx() -> None:
    if Presentation is None:
        raise SystemExit("python-pptx is required: python3 -m pip install python-pptx")


class Deck:
    """Accumulates slides and layout findings for one presentation."""

    def __init__(self, spec: Dict[str, Any]):
        self.spec = spec
        self.theme = {**DEFAULT_THEME, **spec.get("theme", {})}
        self.findings: List[Dict[str, Any]] = []
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = Pt(WIDTH), Pt(HEIGHT)
        self.blank = self.prs.slide_layouts[6]
        self.index = 0

    def finding(self, severity: str, message: str) -> None:
        self.findings.append({"slide": self.index, "severity": severity, "message": message})

    def rgb(self, key_or_hex: str) -> "RGBColor":
        value = str(self.theme.get(key_or_hex, key_or_hex))
        if not re.fullmatch(r"[0-9A-Fa-f]{6}", value):
            raise ValueError(f"colour must be a theme key or 6-digit hex, got {key_or_hex!r}")
        return RGBColor.from_string(value.upper())

    def _bounds(self, box: Sequence[float], name: str) -> None:
        x, y, w, h = box
        if x < 0 or y < 0 or x + w > WIDTH + 0.01 or y + h > HEIGHT + 0.01:
            self.finding("error", f"{name} is outside the slide")

    def rect(self, slide, box: Sequence[float], fill: str, name: str, rounded: bool = False):
        self._bounds(box, name)
        x, y, w, h = box
        kind = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
        shape = slide.shapes.add_shape(kind, Pt(x), Pt(y), Pt(w), Pt(h))
        shape.fill.solid()
        shape.fill.fore_color.rgb = self.rgb(fill)
        shape.line.fill.background()
        shape.shadow.inherit = False
        shape.name = name
        return shape

    def text(self, slide, box: Sequence[float], paragraphs: Sequence[Any], *, size: float,
             name: str, min_size: float = 10, color: str = "text", bold: bool = False,
             align: str = "left", anchor: str = "top") -> float:
        """Add a text box, shrinking the font until the estimated text fits; return the size used."""
        self._bounds(box, name)
        x, y, w, h = box
        runs = [p for p in (_as_paragraph(item) for item in paragraphs) if p["text"].strip()]
        fitted = size
        while fitted > min_size and _estimated_height(runs, w, fitted) > h:
            fitted -= 1
        if _estimated_height(runs, w, fitted) > h:
            self.finding("error", f"{name} overflows its box at {fitted:g} pt; shorten it or split the slide")
        shape = slide.shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(h))
        shape.name = name
        frame = shape.text_frame
        frame.word_wrap = True
        frame.auto_size = MSO_AUTO_SIZE.NONE
        frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
        frame.vertical_anchor = {"top": MSO_ANCHOR.TOP, "middle": MSO_ANCHOR.MIDDLE}[anchor]
        for i, spec in enumerate(runs or [{"text": ""}]):
            para = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
            para.alignment = {"left": PP_ALIGN.LEFT, "right": PP_ALIGN.RIGHT}[align]
            para.level = spec.get("level", 0)
            para.space_after = Pt(fitted * 0.35)
            run = para.add_run()
            run.text = spec["text"]
            run.font.name = self.theme["font"]
            run.font.size = Pt(round(fitted * spec.get("scale", 1), 1))
            run.font.bold = spec.get("bold", bold)
            run.font.color.rgb = self.rgb(spec.get("color", color))
        return fitted

    def new_slide(self, spec: Dict[str, Any]):
        self.index += 1
        slide = self.prs.slides.add_slide(self.blank)
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = self.rgb("background")
        notes = str(spec.get("notes", "")).strip()
        if notes:
            slide.notes_slide.notes_text_frame.text = notes
        elif spec.get("layout") not in ("title", "section"):
            self.finding("warning", "no speaker notes; add the talk track and source pointers")
        return slide

    def header(self, slide, spec: Dict[str, Any]) -> None:
        self.rect(slide, (0, 0, WIDTH, 8), "accent", "Accent bar")
        top = 24.0
        if spec.get("tag"):
            self.text(slide, (MARGIN, 18, 600, 14), [spec["tag"]], size=10, min_size=8,
                      color="accent", bold=True, name="Tag")
            top = 34.0
        if not str(spec.get("title", "")).strip():
            self.finding("error", "slide has no title")
        self.text(slide, (MARGIN, top, WIDTH - 2 * MARGIN, 40), [spec.get("title", "")],
                  size=26, min_size=18, bold=True, name="Title")
        if spec.get("subtitle"):
            self.text(slide, (MARGIN, top + 42, WIDTH - 2 * MARGIN, 22), [spec["subtitle"]],
                      size=14, min_size=10, color="muted", name="Subtitle")

    def footer(self, slide, flagged: bool) -> None:
        left = str(self.spec.get("footer", ""))
        if flagged:
            left = f"{left}   {self.spec.get('flag_note', '† Confirm this value before presenting')}".strip()
        if left:
            self.text(slide, (MARGIN, 510, 780, 16), [left], size=9, min_size=7, color="muted", name="Footer")
        self.text(slide, (WIDTH - MARGIN - 60, 510, 60, 16), [str(self.index)], size=9, min_size=7,
                  color="muted", name="Slide number", align="right")

    def kpi_tiles(self, slide, kpis: List[Dict[str, Any]], top: float, height: float) -> bool:
        """Draw KPI tiles; return True when any value is flagged for confirmation."""
        if not kpis:
            self.finding("error", "kpis list is empty")
            return False
        gap = 12.0
        width = (WIDTH - 2 * MARGIN - gap * (len(kpis) - 1)) / len(kpis)
        flagged = False
        for i, kpi in enumerate(kpis, 1):
            colour = self.theme["tiles"][(i - 1) % len(self.theme["tiles"])]
            x = MARGIN + (i - 1) * (width + gap)
            self.rect(slide, (x, top, width, height), _tint(colour), f"KPI {i}", rounded=True)
            value = str(kpi.get("value", ""))
            if kpi.get("flag"):
                value += "†"
                flagged = True
            if not value.strip() or not str(kpi.get("label", "")).strip():
                self.finding("error", f"KPI {i} needs a value and a label")
            self.text(slide, (x + 12, top + 8, width - 24, height * 0.45), [value], size=30, min_size=14,
                      color=colour, bold=True, name=f"KPI {i} value")
            self.text(slide, (x + 12, top + 10 + height * 0.45, width - 24, height * 0.55 - 18),
                      [kpi.get("label", "")], size=12, min_size=8, name=f"KPI {i} label")
        return flagged


def _as_paragraph(item: Any) -> Dict[str, Any]:
    return dict(item) if isinstance(item, dict) else {"text": str(item)}


def _estimated_height(paragraphs: Sequence[Dict[str, Any]], width: float, size: float) -> float:
    total = 0.0
    for para in paragraphs:
        pt = size * para.get("scale", 1)
        indent = INDENT * para.get("level", 0)
        per_line = max(1, int((width - indent) / (pt * CHAR_WIDTH)))
        lines = sum(max(1, math.ceil(len(part) / per_line)) for part in str(para["text"]).split("\n"))
        total += lines * pt * LINE_HEIGHT + pt * 0.35
    return total


def _tint(hex_colour: str, amount: float = 0.86) -> str:
    rgb = [int(hex_colour[i:i + 2], 16) for i in (0, 2, 4)]
    return "".join(f"{round(c + (255 - c) * amount):02X}" for c in rgb)


def _bullets(items: Sequence[Any], marker: str = "•") -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for item in items:
        if isinstance(item, list):
            out.extend({"text": f"– {sub}", "scale": 0.9, "level": 1} for sub in item)
        else:
            out.append({"text": f"{marker} {item}"})
    return out


def _require(deck: Deck, spec: Dict[str, Any], *keys: str) -> bool:
    missing = [key for key in keys if not spec.get(key)]
    for key in missing:
        deck.finding("error", f"{spec.get('layout')} slide is missing '{key}'")
    return not missing


def build_title(deck: Deck, slide, spec: Dict[str, Any]) -> bool:
    deck.rect(slide, (0, 0, WIDTH, HEIGHT), "accent", "Background band")
    if not str(spec.get("title", "")).strip():
        deck.finding("error", "slide has no title")
    deck.text(slide, (60, 170, 840, 120), [spec.get("title", "")], size=40, min_size=24,
              color="FFFFFF", bold=True, name="Title", anchor="middle")
    if spec.get("subtitle"):
        deck.text(slide, (60, 300, 840, 60), [spec["subtitle"]], size=18, min_size=12,
                  color="FFFFFF", name="Subtitle")
    return False


def build_section(deck: Deck, slide, spec: Dict[str, Any]) -> bool:
    deck.rect(slide, (0, 0, 16, HEIGHT), "accent", "Section band")
    if not str(spec.get("title", "")).strip():
        deck.finding("error", "slide has no title")
    deck.text(slide, (MARGIN + 20, 200, 820, 80), [spec.get("title", "")], size=34, min_size=22,
              bold=True, name="Title", anchor="middle")
    if spec.get("subtitle"):
        deck.text(slide, (MARGIN + 20, 285, 820, 40), [spec["subtitle"]], size=16, min_size=11,
                  color="muted", name="Subtitle")
    return False


def build_bullets(deck: Deck, slide, spec: Dict[str, Any]) -> bool:
    deck.header(slide, spec)
    if _require(deck, spec, "bullets"):
        deck.text(slide, (MARGIN, 112, WIDTH - 2 * MARGIN, 380), _bullets(spec["bullets"]),
                  size=20, min_size=12, name="Body")
    return False


def build_two_column(deck: Deck, slide, spec: Dict[str, Any]) -> bool:
    deck.header(slide, spec)
    if not _require(deck, spec, "left", "right"):
        return False
    width = (WIDTH - 2 * MARGIN - 20) / 2
    for i, side in enumerate(("left", "right")):
        column = spec[side]
        x = MARGIN + i * (width + 20)
        deck.rect(slide, (x, 112, width, 380), "panel" if i == 0 else "highlight", f"{side} panel", rounded=True)
        paras = [{"text": column.get("heading", ""), "bold": True, "scale": 1.1}] + _bullets(column.get("bullets", []))
        deck.text(slide, (x + 18, 128, width - 36, 348), paras, size=16, min_size=10, name=f"{side} text")
    return False


def _row_heights(rows: List[List[Any]], col_width: float, size: float) -> List[float]:
    return [max(_estimated_height([{"text": str(c)}], col_width - 14, size) + 8 for c in row) for row in rows]


def build_table(deck: Deck, slide, spec: Dict[str, Any]) -> bool:
    deck.header(slide, spec)
    if not _require(deck, spec, "columns", "rows"):
        return False
    columns, rows = spec["columns"], spec["rows"]
    bad = [i for i, row in enumerate(rows, 1) if len(row) != len(columns)]
    if bad:
        deck.finding("error", f"table rows {bad} do not match {len(columns)} columns")
        return False
    top, avail, width = 112.0, 380.0, WIDTH - 2 * MARGIN
    col_width = width / len(columns)
    all_rows = [columns] + rows
    size = 14.0
    while size > 9 and sum(_row_heights(all_rows, col_width, size)) > avail:
        size -= 1
    heights = _row_heights(all_rows, col_width, size)
    if sum(heights) > avail:
        deck.finding("error", "table overflows the slide; split rows across slides or shorten cells")
    table = slide.shapes.add_table(len(all_rows), len(columns), Pt(MARGIN), Pt(top), Pt(width),
                                   Pt(min(sum(heights), avail))).table
    for r, row in enumerate(all_rows):
        table.rows[r].height = Pt(heights[r])
        for c, value in enumerate(row):
            cell = table.cell(r, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = deck.rgb("accent" if r == 0 else ("panel" if r % 2 else "highlight"))
            cell.text_frame.word_wrap = True
            cell.text_frame.text = str(value)
            for para in cell.text_frame.paragraphs:
                for run in para.runs:
                    run.font.name = deck.theme["font"]
                    run.font.size = Pt(size)
                    run.font.bold = r == 0
                    run.font.color.rgb = deck.rgb("FFFFFF" if r == 0 else "text")
    return False


def build_kpis(deck: Deck, slide, spec: Dict[str, Any]) -> bool:
    deck.header(slide, spec)
    flagged = deck.kpi_tiles(slide, spec.get("kpis", []), 150, 160)
    if spec.get("caption"):
        deck.text(slide, (MARGIN, 340, WIDTH - 2 * MARGIN, 140), [spec["caption"]], size=16,
                  min_size=10, color="muted", name="Caption")
    return flagged


def build_flagship(deck: Deck, slide, spec: Dict[str, Any]) -> bool:
    """Before/after story with numbered steps and a KPI strip."""
    deck.header(slide, spec)
    if not _require(deck, spec, "before", "after", "kpis"):
        return False
    width = (WIDTH - 2 * MARGIN - 20) / 2
    before, after = spec["before"], spec["after"]
    deck.rect(slide, (MARGIN, 108, width, 280), "panel", "Before panel", rounded=True)
    paras = [{"text": before.get("heading", "Before"), "bold": True, "scale": 1.15}]
    paras += _bullets(before.get("points", []))
    deck.text(slide, (MARGIN + 16, 122, width - 32, 252), paras, size=15, min_size=9, name="Before text")
    x = MARGIN + width + 20
    deck.rect(slide, (x, 108, width, 280), "highlight", "After panel", rounded=True)
    paras = [{"text": after.get("heading", "After"), "bold": True, "scale": 1.15}]
    for n, step in enumerate(after.get("steps", []), 1):
        paras.append({"text": f"{n}. {step.get('title', '')}", "bold": True})
        if step.get("text"):
            paras.append({"text": step["text"], "scale": 0.9, "level": 1})
    if after.get("brought"):
        paras.append({"text": f"✓ {after['brought']}", "bold": True, "color": "accent"})
    deck.text(slide, (x + 16, 122, width - 32, 252), paras, size=15, min_size=9, name="After text")
    return deck.kpi_tiles(slide, spec["kpis"], 400, 96)


BUILDERS = {
    "title": build_title, "section": build_section, "bullets": build_bullets,
    "two-column": build_two_column, "table": build_table, "kpis": build_kpis,
    "flagship": build_flagship,
}


def _visible_text(*items: Any) -> str:
    """Flatten on-slide strings (speaker notes excluded) for restricted-term checks."""
    def walk(value: Any) -> List[str]:
        if isinstance(value, dict):
            return [s for k, v in value.items() if k != "notes" for s in walk(v)]
        if isinstance(value, list):
            return [s for v in value for s in walk(v)]
        return [str(value)]
    return "\n".join(s for item in items for s in walk(item))


def build(spec: Dict[str, Any], deny: Sequence[str] = ()) -> Deck:
    """Render every slide in the spec and return the deck with its findings."""
    _need_pptx()
    if not isinstance(spec.get("slides"), list) or not spec["slides"]:
        raise ValueError("deck spec needs a non-empty 'slides' list")
    deck = Deck(spec)
    shared = _visible_text(spec.get("footer", ""), spec.get("flag_note", ""))
    for slide_spec in spec["slides"]:
        layout = slide_spec.get("layout")
        slide = deck.new_slide(slide_spec)
        if layout not in BUILDERS:
            deck.finding("error", f"unknown layout {layout!r}; use one of {', '.join(LAYOUTS)}")
            continue
        flagged = BUILDERS[layout](deck, slide, slide_spec)
        if layout not in ("title", "section"):
            deck.footer(slide, flagged)
        visible = _visible_text(slide_spec) + "\n" + shared
        for term in deny:
            if re.search(rf"(?<!\w){re.escape(term)}(?!\w)", visible, re.IGNORECASE):
                deck.finding("error", f"restricted term {term!r} appears on the slide; move it to notes")
    return deck


def extract(path: Path) -> Dict[str, Any]:
    """Outline an existing deck as a bullets-layout spec for update or cleanup."""
    _need_pptx()
    prs = Presentation(str(path))
    slides = []
    for slide in prs.slides:
        title, body = "", []
        title_shape = slide.shapes.title
        for shape in slide.shapes:
            if not shape.has_text_frame or not shape.text_frame.text.strip():
                continue
            text = shape.text_frame.text.strip()
            if not title and (shape.name == "Title" or shape == title_shape):
                title = text
            elif shape.name not in ("Footer", "Slide number", "Tag"):
                body.extend(BULLET_MARK.sub("", line).strip() for line in text.split("\n") if line.strip())
        notes = slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else ""
        slides.append({"layout": "bullets", "title": title, "bullets": body, "notes": notes})
    return {"title": slides[0]["title"] if slides else "", "slides": slides}


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Build and lint a DAH slide deck.")
    parser.add_argument("spec", nargs="?", help="deck spec JSON file")
    parser.add_argument("-o", "--output", help="output .pptx path")
    parser.add_argument("--deny", default="", help="comma-separated terms that must not appear on slides")
    parser.add_argument("--check-only", action="store_true", help="lint without writing the deck")
    parser.add_argument("--extract", metavar="PPTX", help="print an outline spec for an existing deck")
    args = parser.parse_args(argv)
    if args.extract:
        print(json.dumps(extract(Path(args.extract)), indent=2, ensure_ascii=False))
        return 0
    if not args.spec or not (args.output or args.check_only):
        parser.error("give a spec and -o OUTPUT, or --check-only")
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    deck = build(spec, [t.strip() for t in args.deny.split(",") if t.strip()])
    if not args.check_only:
        deck.prs.save(args.output)
    errors = sum(1 for f in deck.findings if f["severity"] == "error")
    print(json.dumps({"slides": deck.index, "output": None if args.check_only else args.output,
                      "errors": errors, "findings": deck.findings}, indent=2, ensure_ascii=False))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
