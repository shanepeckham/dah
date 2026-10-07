"""Parse harness Markdown documents into frontmatter, sections, ID items, and references."""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
LIST_RE = re.compile(r"^(\s*)(?:[-*+]|\d+[.)])\s+(.*)$")
CHECKBOX_RE = re.compile(r"^\[( |x|X)\]\s+(.*)$")
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)


@dataclass
class Item:
    """An ID-defined item such as ``BR-001`` with its text and references."""

    id: str
    family: str
    text: str
    line: int
    section: str
    refs: List[str] = field(default_factory=list)
    checked: Optional[bool] = None
    doc: str = ""


@dataclass
class Section:
    """A heading and the text beneath it, up to the next heading of the same or higher level."""

    title: str
    level: int
    line: int
    body: str


@dataclass
class ProseRef:
    """An ID referenced outside any item definition."""

    id: str
    line: int
    section: str
    text: str


@dataclass
class Doc:
    """A parsed harness document."""

    path: Path
    kind: str
    meta: Dict[str, str]
    body: str
    sections: List[Section]
    items: List[Item]
    prose_refs: List[ProseRef]
    malformed_ids: List[Tuple[str, int]]
    body_sha: str

    def items_of(self, *families: str) -> List[Item]:
        """Return items whose family is one of ``families``."""
        wanted = set(families)
        return [item for item in self.items if item.family in wanted]


def id_patterns(families: Iterable[str]) -> Tuple[re.Pattern, re.Pattern]:
    """Return regexes for well-formed IDs and malformed (1-2 digit) IDs."""
    alternation = "|".join(sorted((re.escape(f) for f in families), key=len, reverse=True))
    good = re.compile(r"(?<![\w/-])(" + alternation + r")-(\d{3,})(?![\w-])")
    bad = re.compile(r"(?<![\w/-])(" + alternation + r")-(\d{1,2})(?![\w-])")
    return good, bad


def strip_comments(text: str) -> str:
    """Remove HTML comments while preserving line numbers."""
    return COMMENT_RE.sub(lambda m: "\n" * m.group(0).count("\n"), text)


def split_frontmatter(text: str) -> Tuple[Dict[str, str], str]:
    """Split a flat ``key: value`` YAML frontmatter block from the body."""
    meta: Dict[str, str] = {}
    if not text.startswith("---"):
        return meta, text
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        return meta, text
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            for raw in lines[1:index]:
                if ":" in raw and not raw.lstrip().startswith("#"):
                    key, _, value = raw.partition(":")
                    meta[key.strip()] = value.strip().strip("'\"")
            return meta, "".join(lines[index + 1:])
    return meta, text


def body_hash(body: str) -> str:
    """Hash of the document body used for approval binding."""
    normalized = "\n".join(line.rstrip() for line in body.strip().splitlines())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def _unique(seq: Iterable[str]) -> List[str]:
    seen: Dict[str, None] = {}
    for value in seq:
        seen.setdefault(value, None)
    return list(seen)


def parse(text: str, path: Path, kind: str, families: Dict[str, str]) -> Doc:
    """Parse ``text`` into a :class:`Doc` using the configured ID families."""
    meta, body = split_frontmatter(text)
    offset = len(text.splitlines()) - len(body.splitlines())
    clean = strip_comments(body)
    lines = clean.splitlines()
    good, bad = id_patterns(families)
    define_re = re.compile(r"^(?:\*\*|__)?(" + good.pattern[good.pattern.index("("):] + r")")

    sections: List[Section] = []
    items: List[Item] = []
    prose_refs: List[ProseRef] = []
    malformed: List[Tuple[str, int]] = []
    in_fence = False
    current_h2 = ""
    open_item: Optional[Item] = None
    item_indent = 0
    item_is_heading = False
    blank_seen = False
    heading_stack: List[Tuple[int, str, int, List[str]]] = []

    def close_sections(level: int) -> None:
        while heading_stack and heading_stack[-1][0] >= level:
            lvl, title, line_no, buf = heading_stack.pop()
            sections.append(Section(title=title, level=lvl, line=line_no, body="\n".join(buf)))

    def add_body_line(line: str) -> None:
        for entry in heading_stack:
            entry[3].append(line)

    def definition(content: str) -> Optional[Tuple[str, str]]:
        content = content.strip()
        match = define_re.match(content)
        if not match:
            return None
        ident = match.group(2) + "-" + match.group(3)
        rest = content[match.end():]
        rest = re.sub(r"^(?:\*\*|__)", "", rest)
        rest = re.sub(r"^\s*[:.\u2013\u2014-]?\s*", "", rest)
        return ident, rest

    for index, line in enumerate(lines):
        line_no = index + 1 + offset
        if FENCE_RE.match(line):
            in_fence = not in_fence
            add_body_line(line)
            open_item = None
            continue
        if in_fence:
            add_body_line(line)
            continue
        for match in bad.finditer(line):
            malformed.append((match.group(0), line_no))
        heading = HEADING_RE.match(line)
        if heading:
            level = len(heading.group(1))
            title = heading.group(2).strip()
            close_sections(level)
            heading_stack.append((level, title, line_no, []))
            if level <= 2:
                current_h2 = title
            open_item = None
            checkbox = CHECKBOX_RE.match(title)
            checked = None
            if checkbox:
                checked = checkbox.group(1).lower() == "x"
                title = checkbox.group(2)
            defined = definition(title) if level >= 2 else None
            if defined:
                ident, rest = defined
                open_item = Item(ident, ident.split("-")[0], rest, line_no, current_h2, checked=checked, doc=kind)
                items.append(open_item)
                item_indent, item_is_heading, blank_seen = -1, True, False
            continue
        add_body_line(line)
        stripped = line.strip()
        listing = LIST_RE.match(line)
        table_cells = None
        if stripped.startswith("|") and not re.match(r"^\|[\s:|-]+\|?$", stripped):
            table_cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        new_def = None
        checked = None
        indent = len(line) - len(line.lstrip(" "))
        if listing:
            content = listing.group(2)
            checkbox = CHECKBOX_RE.match(content)
            if checkbox:
                checked = checkbox.group(1).lower() == "x"
                content = checkbox.group(2)
            new_def = definition(content)
        elif table_cells:
            first = definition(table_cells[0])
            if first and not first[1]:
                new_def = (first[0], " | ".join(table_cells[1:]))
        if new_def:
            ident, rest = new_def
            open_item = Item(ident, ident.split("-")[0], rest, line_no, current_h2, checked=checked, doc=kind)
            items.append(open_item)
            item_indent, item_is_heading, blank_seen = indent, False, False
            continue
        if open_item is not None:
            if not stripped:
                blank_seen = True
                continue
            ends = False
            if item_is_heading:
                ends = False
            elif listing and indent <= item_indent:
                ends = True
            elif blank_seen and indent <= item_indent:
                ends = True
            elif table_cells is not None:
                ends = True
            if not ends:
                open_item.text = (open_item.text + " " + stripped).strip()
                continue
            open_item = None
        if stripped:
            for match in good.finditer(line):
                prose_refs.append(ProseRef(match.group(0), line_no, current_h2, stripped))
    close_sections(0)
    sections.sort(key=lambda s: s.line)

    for item in items:
        item.refs = _unique(m.group(0) for m in good.finditer(item.text) if m.group(0) != item.id)
    return Doc(
        path=path, kind=kind, meta=meta, body=body, sections=sections, items=items,
        prose_refs=prose_refs, malformed_ids=malformed, body_sha=body_hash(body),
    )


def normalize_heading(title: str) -> str:
    """Normalize a heading for section matching."""
    title = re.sub(r"^\s*\d+[.)]?\s+", "", title.lower()).replace("&", "and")
    title = re.sub(r"[^a-z0-9 -]+", " ", title)
    return re.sub(r"\s+", " ", title).strip()
