"""Deterministic quality and groundedness metrics for inputs, BRD, and PRD documents.

Every metric returns a 0-1 score (``None`` when genuinely not applicable) and
findings that name item IDs. Lexical metrics are review signals, not proof of
correctness; see docs/metrics.md for formulas and sources.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Set

from dah import lexicon as lx
from dah.mdparse import Doc, Item, normalize_heading, strip_comments
from dah.spec import Spec

STRONG_MODAL_RE = re.compile(r"\b(?:shall|must|will)\b", re.I)
NORMATIVE_RE = re.compile(r"\b(?:shall|must|will|should)\b", re.I)
SUBJECT_MODAL_RE = re.compile(
    r"(?:^|[,:;]\s*)(?:(?:the|a|an|each|every|all|any)\s+)?([A-Za-z][\w-]*)(?:\s+[\w-]+){0,5}?\s+"
    r"(?:shall|must|will)\s+(?:not\s+)?[a-z]\w+",
    re.I,
)
PRONOUNS = {"it", "they", "this", "that", "these", "those", "he", "she", "we", "you"}
STORY_RE = re.compile(r"^as an?\s+[^,]+,\s*i\s+(?:want|need|can|would like)\s+.+", re.I)
SO_THAT_RE = re.compile(r"\bso that\b", re.I)
CONFIDENCE_RE = re.compile(r"\[(validated|assumed|unknown)\]", re.I)
LEADING_CITATION_RE = re.compile(r"^\s*\([^)]*\)\s*[:.\u2013\u2014-]?\s*")
_MONTH = (r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?"
          r"|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)")
DEADLINE_RE = re.compile(
    r"\b20\d\d-\d\d(?:-\d\d)?\b"
    r"|\b(?:Q[1-4]|H[12])\b(?:\s?(?:FY\s?)?(?:20)?\d\d\b)?"
    r"|\bFY\s?(?:20)?\d\d\b"
    rf"|\b\d{{1,2}}(?:st|nd|rd|th)?\s+{_MONTH}\.?,?\s+20\d\d\b"
    rf"|\b{_MONTH}\.?\s+\d{{1,2}}(?:st|nd|rd|th)?,?\s+20\d\d\b"
    rf"|\b{_MONTH}\.?\s+20\d\d\b"
    r"|\b(?:by|in|before|until|during|end of)\s+(?:(?:early|mid|late)[\s-]+)?20\d\d\b"
    rf"|\bby (?:the )?end of\b|\bend of (?:the )?(?:{_MONTH}\b|year|quarter|half)"
    r"|(?<!\bto )\bwithin \d+(?:[.,]\d+)?\s*(?:days?|weeks?|months?|quarters?|years?)\b",
    re.I,
)
OBJECTIVE_FAMILY = {"brd": "BO", "prd": "SM"}
BASELINE_RE = re.compile(
    r"\bfrom\s+(?:(?:the|a|an|today's|current|present|existing|about|around|approximately|roughly|nearly)\s+)*"
    r"[$\u20ac\u00a3]?\s?\d+(?:[.,]\d+)*\s?(?:%|percent\b|[a-z]+\b)?"
    r"|\b(?:currently|today|now|baseline:?|at present)\s+(?:(?:is|at|of|about|around|approximately)\s+)*"
    r"[$\u20ac\u00a3]?\s?\d+(?:[.,]\d+)*\s?%?",
    re.I,
)
METHOD_RE = re.compile(
    r"\b(?:measured|tracked|monitored|via|using|source|survey|telemetry|analytics|logs?|dashboard|"
    r"report|test|tested|tests|benchmark|probe|audit|audited|monitor|sampled|synthetic|verified)\b",
    re.I,
)
UNIT_RE = re.compile(
    r"\d\s*(?:ms|msec|s|sec|secs|seconds?|minutes?|mins?|hours?|hrs?|h|days?|%|percent|kb|mb|gb|tb|"
    r"weeks?|months?|years?|rps|qps|tps|requests?|users?|sessions?|concurrent|errors?|items?|records?|mbps|kbps|nines)\b",
    re.I,
)
COMPARATOR_RE = re.compile(
    r"(?:\u2264|\u2265|<=|>=|<|>|\bat (?:least|most)\b|\bno (?:more|less) than\b|\bunder\b|\bbelow\b|"
    r"\babove\b|\bwithin\b|\b(?:less|more|fewer) than\b|\bup to\b|\bmaximum\b|\bminimum\b|\bp(?:50|75|90|95|99)\b)",
    re.I,
)
PATH_TOKEN_RE = re.compile(r"(?:^|[\s(`'\"])((?:\.{0,2}/)?[\w.-]+(?:/[\w.-]+)*\.(?:md|txt|vtt|srt|csv|json))\b")
QUOTE_SPAN_RE = re.compile(r"\"([^\"]+)\"|\u201c([^\u201d]+)\u201d")
DECIDER_RE = re.compile(
    r"\b(?:agreed|decided|approved|confirmed|set|chosen|signed off)\b[^.;]*?\bby\s+(?:[a-z]+\s+){0,3}[A-Z][\w'-]+"
    r"|\bowner:\s*[A-Z]"
)


@dataclass
class Metric:
    """One metric result."""

    name: str
    score: Optional[float]
    findings: List[str] = field(default_factory=list)


@dataclass
class Gate:
    """A pass/fail rule that blocks readiness regardless of score."""

    name: str
    passed: bool
    detail: str = ""


class Context:
    """Shared state for computing metrics on one document."""

    def __init__(self, doc: Doc, spec: Spec, config: Dict):
        self.doc = doc
        self.spec = spec
        self.config = config
        self.kind = doc.kind
        self.lexicon = lx.build_lexicon(config["lexicon"].get("add", {}), config["lexicon"].get("ignore", []))
        self.thresholds = config["thresholds"]
        self._stems: Dict[int, Set[str]] = {}

    def stems(self, item: Item) -> Set[str]:
        key = id(item)
        if key not in self._stems:
            self._stems[key] = lx.content_stems(item.text)
        return self._stems[key]

    def supports_stems(self, citing: Set[str], cited: Item) -> bool:
        shared = len(citing & self.stems(cited))
        if shared >= self.thresholds["support_min_shared"]:
            return True
        return shared >= 1 and shared / max(1, len(citing)) >= self.thresholds["support_min_ratio"]

    def supports(self, citing: Item, cited: Optional[Item]) -> bool:
        """Lexical support: the cited item's text shares content with the citing item."""
        return cited is not None and self.supports_stems(self.stems(citing), cited)

    def family_doc(self, family: str) -> str:
        return self.config["families"].get(family, "")

    def cite_required(self) -> List[Item]:
        """Items in this document whose family must cite upstream items."""
        families = [f for f in self.config["cite_targets"] if self.family_doc(f) == self.kind]
        return self.doc.items_of(*families)

    def targets(self, item: Item) -> List[str]:
        return self.config["cite_targets"].get(item.family, [])

    def target_refs(self, item: Item) -> List[str]:
        allowed = set(self.targets(item))
        return [ref for ref in item.refs if ref.split("-")[0] in allowed]

    def confidence(self, item: Item) -> str:
        match = CONFIDENCE_RE.search(item.text)
        return match.group(1).lower() if match else "unknown"

    def confidence_weight(self, item: Item) -> float:
        return float(self.config["confidence_weights"].get(self.confidence(item), 0.3))

    def prose_text(self) -> str:
        lines = []
        in_fence = False
        for line in strip_comments(self.doc.body).splitlines():
            if line.strip().startswith(("```", "~~~")):
                in_fence = not in_fence
                continue
            if in_fence or line.lstrip().startswith(("|", "#")):
                continue
            stripped = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+(?:\[[ xX]\]\s+)?", "", line).strip()
            if stripped:
                lines.append(stripped if stripped[-1] in ".!?:" else stripped + ".")
        return " ".join(lines)


def _mean(values: List[float]) -> Optional[float]:
    return sum(values) / len(values) if values else None


def _requirements(ctx: Context) -> List[Item]:
    return ctx.cite_required()


def m_sections(ctx: Context) -> Metric:
    required = ctx.config["sections"].get(ctx.kind, {})
    if not required:
        return Metric("sections", None)
    level2 = [s for s in ctx.doc.sections if s.level == 2]
    missing, empty = [], []
    for canonical, aliases in required.items():
        names = {normalize_heading(canonical)} | {normalize_heading(a) for a in aliases}
        found = None
        for section in level2:
            title = normalize_heading(section.title)
            if title in names or any(title.startswith(name + " ") for name in names):
                found = section
                break
        if found is None:
            missing.append(canonical)
            continue
        body = lx.PLACEHOLDER_RE.sub("", strip_comments(found.body))
        has_items = any(item.section == found.title for item in ctx.doc.items)
        if not re.search(r"\w", body) and not has_items:
            empty.append(canonical)
    findings = ["missing section: " + name for name in missing] + ["empty section: " + name for name in empty]
    return Metric("sections", (len(required) - len(missing) - len(empty)) / len(required), findings)


def m_ids(ctx: Context) -> Metric:
    items = ctx.doc.items
    duplicates = sorted({item.id for item in items if item.id in ctx.spec.duplicates})
    misplaced = [item for item in items if ctx.family_doc(item.family) not in ("*", ctx.kind)]
    findings = []
    for ident in duplicates:
        where = ", ".join(f"{i.doc}.md:{i.line}" for i in ctx.spec.duplicates[ident])
        findings.append(f"duplicate {ident} ({where})")
    findings += [f"{item.id} belongs in {ctx.family_doc(item.family)}.md" for item in misplaced]
    findings += [f"malformed ID {token} (line {line})" for token, line in ctx.doc.malformed_ids]
    bad = len(duplicates) + len(misplaced) + len(ctx.doc.malformed_ids)
    return Metric("ids", max(0.0, 1 - bad / max(1, len(items))), findings)


def placeholder_hits(doc: Doc) -> List[str]:
    return lx.PLACEHOLDER_RE.findall(strip_comments(doc.body))


def m_placeholders(ctx: Context) -> Metric:
    hits = placeholder_hits(ctx.doc)
    findings = [f"{len(hits)} placeholder(s): {', '.join(sorted(set(hits))[:4])}"] if hits else []
    return Metric("placeholders", max(0.0, 1 - 0.25 * len(hits)), findings)


def m_citation_coverage(ctx: Context) -> Metric:
    items = _requirements(ctx)
    if not items:
        return Metric("citation_coverage", 0.0, ["no requirement items"])
    covered, findings = 0, []
    for item in items:
        refs = ctx.target_refs(item)
        if any(ctx.supports(item, ctx.spec.item(ref)) for ref in refs):
            covered += 1
        elif not refs:
            findings.append(f"{item.id} cites no {'/'.join(ctx.targets(item))}")
        else:
            findings.append(f"{item.id} citations do not support it ({', '.join(refs[:3])})")
    return Metric("citation_coverage", covered / len(items), findings)


def m_citation_precision(ctx: Context) -> Metric:
    items = _requirements(ctx)
    total, supported, weak = 0, 0, []
    for item in items:
        for ref in ctx.target_refs(item):
            total += 1
            if ctx.supports(item, ctx.spec.item(ref)):
                supported += 1
            else:
                weak.append(f"{item.id}->{ref}")
    if total == 0:
        return Metric("citation_precision", 0.0 if items else None, ["no upstream citations"] if items else [])
    findings = [f"unsupported citations: {', '.join(weak[:6])}"] if weak else []
    return Metric("citation_precision", supported / total, findings)


def _covered(ctx: Context, targets: List[Item]) -> Set[str]:
    wanted = {item.id: item for item in targets}
    covered: Set[str] = set()
    for item in ctx.doc.items:
        for ref in item.refs:
            if ref in wanted and ctx.supports(item, wanted[ref]):
                covered.add(ref)
    for prose in ctx.doc.prose_refs:
        if prose.id in wanted and ctx.supports_stems(lx.content_stems(prose.text), wanted[prose.id]):
            covered.add(prose.id)
    return covered


def m_input_coverage(ctx: Context) -> Metric:
    inputs = ctx.spec.items_of("IN")
    if not inputs:
        return Metric("input_coverage", 0.0, ["no IN items in inputs.md"])
    covered = _covered(ctx, inputs)
    total = sum(ctx.confidence_weight(i) for i in inputs)
    reached = sum(ctx.confidence_weight(i) for i in inputs if i.id in covered)
    missing = [i.id for i in inputs if i.id not in covered]
    findings = [f"inputs not addressed: {', '.join(missing[:8])}"] if missing else []
    return Metric("input_coverage", reached / total if total else 0.0, findings)


def m_upstream_coverage(ctx: Context) -> Metric:
    targets = ctx.spec.items_of("BO", "BR")
    label = "BRD items"
    if not targets:
        targets, label = ctx.spec.items_of("IN"), "inputs"
    if not targets:
        return Metric("upstream_coverage", 0.0, ["no upstream BRD or inputs"])
    covered = _covered(ctx, targets)
    missing = [t.id for t in targets if t.id not in covered]
    findings = [f"{label} not addressed: {', '.join(missing[:8])}"] if missing else []
    return Metric("upstream_coverage", 1 - len(missing) / len(targets), findings)


def grounding_source_ok(item: Item) -> bool:
    """A DEC grounds numbers only when it names its decider or cites an input; an ASM only when it cites an input."""
    if item.family == "DEC":
        return bool(DECIDER_RE.search(item.text)) or any(r.split("-")[0] in ("IN", "SRC") for r in item.refs)
    if item.family == "ASM":
        return any(r.split("-")[0] == "IN" for r in item.refs)
    return True


def m_numbers_grounded(ctx: Context) -> Metric:
    total, grounded, bad = 0, 0, []
    for item in _requirements(ctx):
        claims = set(lx.numbers(item.text))
        if not claims:
            continue
        pool: Set[str] = set()
        for ref in item.refs:
            cited = ctx.spec.item(ref)
            if cited is not None and grounding_source_ok(cited):
                pool.update(lx.numbers(cited.text))
        for number in sorted(claims):
            total += 1
            if number in pool:
                grounded += 1
            else:
                bad.append(f"{item.id} '{number}'")
    if total == 0:
        return Metric("numbers_grounded", None)
    findings = [f"numbers not in cited items: {', '.join(bad[:6])}"] if bad else []
    return Metric("numbers_grounded", grounded / total, findings)


def m_evidence_strength(ctx: Context) -> Metric:
    inputs = ctx.spec.items_of("IN")
    if not inputs:
        return Metric("evidence_strength", 0.0, ["no IN items"])
    covered = _covered(ctx, inputs)
    reached = [i for i in inputs if i.id in covered]
    if not reached:
        return Metric("evidence_strength", 0.0, ["no supported IN citations"])
    weak = [i.id for i in reached if ctx.confidence(i) != "validated"]
    findings = [f"rests on assumed/unknown inputs: {', '.join(weak[:6])}"] if weak else []
    return Metric("evidence_strength", sum(ctx.confidence_weight(i) for i in reached) / len(reached), findings)


def dangling_refs(ctx: Context) -> List[str]:
    refs = [ref for item in ctx.doc.items for ref in item.refs] + [p.id for p in ctx.doc.prose_refs]
    return sorted({ref for ref in refs if ref not in ctx.spec.index})


def m_link_validity(ctx: Context) -> Metric:
    refs = [ref for item in ctx.doc.items for ref in item.refs] + [p.id for p in ctx.doc.prose_refs]
    if not refs:
        return Metric("link_validity", None)
    dangling = [ref for ref in refs if ref not in ctx.spec.index]
    findings = [f"dangling: {', '.join(sorted(set(dangling))[:6])}"] if dangling else []
    return Metric("link_validity", 1 - len(dangling) / len(refs), findings)


def m_ambiguity(ctx: Context) -> Metric:
    items = _requirements(ctx)
    if not items:
        return Metric("ambiguity", None)
    penalties, findings = [], []
    for item in items:
        hits = lx.weak_terms(item.text, ctx.lexicon)
        if item.family == "AC":
            hits = [h for h in hits if h not in ("should", "could", "would")]
        penalties.append(min(1.0, 0.5 * len(hits)))
        if hits:
            findings.append(f"{item.id} vague: {', '.join(hits[:4])}")
    return Metric("ambiguity", 1 - sum(penalties) / len(penalties), findings)


def m_atomicity(ctx: Context) -> Metric:
    items = _requirements(ctx)
    if not items:
        return Metric("atomicity", None)
    flagged = []
    for item in items:
        text = lx.without_quotes(item.text).lower()
        modals = len(NORMATIVE_RE.findall(text))
        thens = len(re.findall(r"\bthen\b", text))
        if modals >= 2 or "and/or" in text or ";" in text or len(lx.sentences(item.text)) > 2 or thens >= 2:
            flagged.append(item.id)
    findings = [f"split compound items: {', '.join(flagged[:6])}"] if flagged else []
    return Metric("atomicity", 1 - len(flagged) / len(items), findings)


def _statement(text: str) -> str:
    return LEADING_CITATION_RE.sub("", text, count=1).strip()


def fr_conforms(text: str) -> bool:
    statement = _statement(text)
    match = SUBJECT_MODAL_RE.search(statement)
    return bool(match) and match.group(1).lower() not in PRONOUNS


def m_modality(ctx: Context) -> Metric:
    if ctx.kind == "brd":
        items = ctx.doc.items_of("BR")
        check: Callable[[Item], float] = lambda i: 1.0 if (
            STRONG_MODAL_RE.search(i.text) or re.search(r"\b(?:needs? to|is required to)\b", i.text, re.I)
        ) else 0.0
    else:
        items = ctx.doc.items_of("FR", "US")

        def check(i: Item) -> float:
            if i.family == "US":
                statement = _statement(i.text)
                if not STORY_RE.match(statement):
                    return 0.0
                return 1.0 if SO_THAT_RE.search(statement) else 0.8
            return 1.0 if fr_conforms(i.text) else 0.0
    if not items:
        return Metric("modality", None)
    scores = [check(i) for i in items]
    weak = [i.id for i, s in zip(items, scores) if s < 1.0]
    hint = "use '<actor> shall <response>' or 'As a <role>, I want <goal>, so that <benefit>'"
    findings = [f"{', '.join(weak[:6])}: {hint}"] if weak else []
    return Metric("modality", sum(scores) / len(scores), findings)


def m_alignment(ctx: Context) -> Metric:
    items = ctx.doc.items_of("BR")
    if not items:
        return Metric("alignment", None)
    unaligned = [i.id for i in items if not any(r.startswith("BO-") and r in ctx.spec.index for r in i.refs)]
    findings = [f"cite the objective served: {', '.join(unaligned[:6])}"] if unaligned else []
    return Metric("alignment", 1 - len(unaligned) / len(items), findings)


def objective_gaps(text: str) -> List[str]:
    """Return what an objective or success metric lacks: ``target`` (a value beyond the baseline) and ``deadline``."""
    found = list(DEADLINE_RE.finditer(text))
    dated = [m for m in found if not m.group(0).lower().startswith("within")]
    rest = text
    # With a dated deadline, a "within N days" duration is the target rather than the deadline.
    for match in reversed(dated or found):
        rest = rest[:match.start()] + " " + rest[match.end():]
    gaps = []
    if not lx.numbers(BASELINE_RE.sub(" ", rest)):
        gaps.append("target")
    if not found:
        gaps.append("deadline")
    return gaps


def m_smart(ctx: Context) -> Metric:
    family = OBJECTIVE_FAMILY.get(ctx.kind, "SM")
    items = ctx.doc.items_of(family)
    if not items:
        return Metric("smart", 0.0, [f"no {family} items"])
    scores, findings = [], []
    for item in items:
        text = _statement(item.text)
        vague = [h for h in lx.weak_terms(text, ctx.lexicon)]
        gaps = objective_gaps(text)
        checks = {
            "specific": len(lx.content_stems(text)) >= 4 and not vague,
            "measurable": "target" not in gaps,
            "relevant": bool(ctx.target_refs(item)),
            "time-bound": "deadline" not in gaps,
        }
        if family == "SM":
            checks["method"] = bool(METHOD_RE.search(text))
        missing = [name for name, ok in checks.items() if not ok]
        scores.append((len(checks) - len(missing)) / len(checks))
        if missing:
            findings.append(f"{item.id} not {', '.join(missing)}")
    return Metric("smart", sum(scores) / len(scores), findings)


def m_ac_coverage(ctx: Context) -> Metric:
    requirements = ctx.doc.items_of("FR", "US")
    if not requirements:
        return Metric("ac_coverage", 0.0, ["no FR/US items"])
    criteria = ctx.spec.items_of("AC")
    if not criteria:
        return Metric("ac_coverage", 0.0, ["no AC items"])
    covered = {ref for ac in criteria for ref in ac.refs}
    missing = [r.id for r in requirements if r.id not in covered]
    findings = [f"add acceptance criteria for: {', '.join(missing[:8])}"] if missing else []
    return Metric("ac_coverage", 1 - len(missing) / len(requirements), findings)


def m_ac_form(ctx: Context) -> Metric:
    criteria = ctx.doc.items_of("AC")
    if not criteria:
        return Metric("ac_form", 0.0, ["no AC items"])
    scores, weak = [], []
    for ac in criteria:
        text = ac.text.lower()
        given, when, then = (bool(re.search(r"\b%s\b" % w, text)) for w in ("given", "when", "then"))
        score = 1.0 if (given and when and then) else 0.85 if (when and then) else 0.5 if then else 0.0
        scores.append(score)
        if score < 0.85:
            weak.append(ac.id)
    findings = [f"use Given/When/Then: {', '.join(weak[:6])}"] if weak else []
    return Metric("ac_form", sum(scores) / len(scores), findings)


def m_nfr_quantified(ctx: Context) -> Metric:
    items = ctx.doc.items_of("NFR")
    if not items:
        return Metric("nfr_quantified", 0.0, ["no NFR items"])
    scores, findings = [], []
    for item in items:
        text = _statement(item.text)
        threshold = bool(lx.numbers(text)) and bool(UNIT_RE.search(text) or COMPARATOR_RE.search(text))
        method = bool(METHOD_RE.search(text))
        scores.append(0.6 * threshold + 0.4 * method)
        missing = [name for name, ok in (("threshold", threshold), ("measurement", method)) if not ok]
        if missing:
            findings.append(f"{item.id} needs {' and '.join(missing)}")
    return Metric("nfr_quantified", sum(scores) / len(scores), findings)


def m_length_budget(ctx: Context) -> Metric:
    budget = ctx.config["word_budgets"].get(ctx.kind)
    if not budget:
        return Metric("length_budget", None)
    count = len(lx.words(strip_comments(ctx.doc.body)))
    if count <= budget:
        return Metric("length_budget", 1.0)
    return Metric("length_budget", max(0.0, 1 - (count - budget) / budget), [f"{count} words > budget {budget}; cut"])


def m_item_length(ctx: Context) -> Metric:
    items = ctx.doc.items_of("IN") if ctx.kind == "inputs" else _requirements(ctx)
    if not items:
        return Metric("item_length", None)
    limit = ctx.thresholds["item_words"]
    long_items = [i.id for i in items if len(lx.words(i.text)) > limit]
    findings = [f"over {limit} words: {', '.join(long_items[:6])}"] if long_items else []
    return Metric("item_length", 1 - len(long_items) / len(items), findings)


def m_sentences(ctx: Context) -> Metric:
    sents = lx.sentences(ctx.prose_text())
    if not sents:
        return Metric("sentences", None)
    limit = ctx.thresholds["sentence_words"]
    long_count = sum(1 for s in sents if len(lx.words(s)) > limit)
    ratio = long_count / len(sents)
    findings = [f"{long_count} sentence(s) over {limit} words"] if long_count else []
    return Metric("sentences", max(0.0, 1 - 2 * ratio), findings)


def m_readability(ctx: Context) -> Metric:
    text = ctx.prose_text()
    if len(lx.words(text)) < 30:
        return Metric("readability", None)
    score = lx.flesch(text)
    findings = [f"Flesch {score:.0f}; shorter sentences and words help"] if score < 30 else []
    return Metric("readability", min(1.0, max(0.0, (score - 10) / 40)), findings)


def m_attribution(ctx: Context) -> Metric:
    items = ctx.doc.items_of("IN")
    if not items:
        return Metric("attribution", 0.0, ["no IN items"])
    missing = [i.id for i in items if not any(r.startswith("SRC-") and r in ctx.spec.index for r in i.refs)]
    findings = [f"cite a SRC: {', '.join(missing[:8])}"] if missing else []
    return Metric("attribution", 1 - len(missing) / len(items), findings)


def m_confidence(ctx: Context) -> Metric:
    items = ctx.doc.items_of("IN")
    if not items:
        return Metric("confidence", 0.0, ["no IN items"])
    missing = [i.id for i in items if not CONFIDENCE_RE.search(i.text)]
    findings = [f"add [validated|assumed|unknown]: {', '.join(missing[:8])}"] if missing else []
    return Metric("confidence", 1 - len(missing) / len(items), findings)


def _normalize_quote(text: str) -> str:
    text = text.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", text).strip().lower()


def m_quotes_verified(ctx: Context) -> Metric:
    root = ctx.spec.root.resolve()
    checkable, verified, findings = 0, 0, []
    for item in ctx.doc.items_of("IN"):
        quotes = [a or b for a, b in QUOTE_SPAN_RE.findall(item.text)]
        quotes = [q for q in quotes if len(lx.words(q)) >= 4]
        if not quotes:
            continue
        files: List[Path] = []
        for ref in item.refs:
            source = ctx.spec.item(ref)
            if source is None or source.family != "SRC":
                continue
            for token in PATH_TOKEN_RE.findall(source.text):
                for base in (ctx.spec.path, ctx.spec.root):
                    candidate = (base / token).resolve()
                    try:
                        candidate.relative_to(root)
                    except ValueError:
                        continue
                    if candidate.is_file():
                        files.append(candidate)
                        break
        if not files:
            continue
        corpus = " ".join(_normalize_quote(f.read_text(encoding="utf-8", errors="replace")) for f in files)
        for quote in quotes:
            checkable += 1
            if _normalize_quote(quote) in corpus:
                verified += 1
            else:
                findings.append(f"{item.id} quote not found in source file")
    if checkable == 0:
        return Metric("quotes_verified", None)
    return Metric("quotes_verified", verified / checkable, findings)


REGISTRY: Dict[str, Callable[[Context], Metric]] = {
    "sections": m_sections,
    "ids": m_ids,
    "placeholders": m_placeholders,
    "citation_coverage": m_citation_coverage,
    "citation_precision": m_citation_precision,
    "input_coverage": m_input_coverage,
    "upstream_coverage": m_upstream_coverage,
    "numbers_grounded": m_numbers_grounded,
    "evidence_strength": m_evidence_strength,
    "link_validity": m_link_validity,
    "ambiguity": m_ambiguity,
    "atomicity": m_atomicity,
    "modality": m_modality,
    "alignment": m_alignment,
    "smart": m_smart,
    "ac_coverage": m_ac_coverage,
    "ac_form": m_ac_form,
    "nfr_quantified": m_nfr_quantified,
    "length_budget": m_length_budget,
    "item_length": m_item_length,
    "sentences": m_sentences,
    "readability": m_readability,
    "attribution": m_attribution,
    "confidence": m_confidence,
    "quotes_verified": m_quotes_verified,
}


def compute(ctx: Context) -> Dict[str, Metric]:
    """Compute every metric weighted for this document kind, plus link validity."""
    names: List[str] = []
    for metric_weights in ctx.config["weights"].get(ctx.kind, {}).values():
        names.extend(metric_weights)
    names.append("link_validity")
    results: Dict[str, Metric] = {}
    for name in names:
        function = REGISTRY.get(name)
        results[name] = function(ctx) if function else Metric(name, None, ["unknown metric"])
    return results


def gates(ctx: Context) -> List[Gate]:
    """Gates that apply at every status, plus status-specific gates."""
    doc, spec = ctx.doc, ctx.spec
    status = doc.meta.get("status", "draft").strip().lower()
    duplicates = sorted({i.id for i in doc.items if i.id in spec.duplicates})
    dangling = dangling_refs(ctx)
    core = ctx.config["core_families"].get(ctx.kind, [])
    result = [
        Gate("duplicate_ids", not duplicates, ", ".join(duplicates)),
        Gate("dangling_refs", not dangling, ", ".join(dangling[:8])),
    ]
    if core:
        result.append(Gate("core_items", bool(doc.items_of(*core)), "no " + "/".join(core) + " items"))
    family = OBJECTIVE_FAMILY.get(ctx.kind)
    if family:
        lacking = []
        for item in doc.items_of(family):
            gaps = objective_gaps(_statement(item.text))
            if gaps:
                lacking.append(f"{item.id} " + ", ".join(f"no {gap}" for gap in gaps))
        result.append(Gate("targets", not lacking, "; ".join(lacking)))
    if status in ("review", "approved"):
        hits = placeholder_hits(doc)
        result.append(Gate("placeholders", not hits, f"{len(hits)} at status {status}"))
        numbers = m_numbers_grounded(ctx)
        detail = numbers.findings[0] if numbers.findings else ""
        result.append(Gate("numbers", numbers.score is None or numbers.score >= 0.999, detail))
    if status == "approved":
        by, sha = doc.meta.get("approved_by", ""), doc.meta.get("approved_sha", "")
        if not by or not sha:
            result.append(Gate("approval", False, "approved without approved_by and approved_sha"))
        elif sha != doc.body_sha:
            result.append(Gate("approval", False, "stale approval: content changed after approval"))
        else:
            result.append(Gate("approval", True))
    return result
