"""Original weak-language lexicon and text utilities.

The categories follow published requirements-quality research (NASA SATC quality
indicators, Requirements Smells by Femmer et al. 2017, the Quality User Story
framework) but every word list here was written for this project; no list was
copied. Extend or suppress terms with ``lexicon.add`` and ``lexicon.ignore`` in
``dah.json``.
"""
from __future__ import annotations

import re
from typing import Dict, Iterable, List, Set

CATEGORIES: Dict[str, List[str]] = {
    "vague quality": [
        "user-friendly", "user friendly", "easy", "easily", "simple", "simply", "intuitive",
        "seamless", "seamlessly", "fast", "quick", "quickly", "rapid", "rapidly", "efficient",
        "efficiently", "effective", "effectively", "robust", "flexible", "scalable", "reliable",
        "modern", "clean", "nice", "good", "optimal", "high-quality", "high quality",
        "state-of-the-art", "cutting-edge", "best-in-class", "world-class", "powerful", "smooth",
        "smoothly", "elegant", "appropriate", "appropriately", "adequate", "adequately",
        "sufficient", "sufficiently", "reasonable", "reasonably", "convenient", "significant",
        "significantly", "substantial", "substantially", "enhanced", "improved", "seamless experience",
    ],
    "vague quantity": [
        "some", "several", "many", "few", "various", "numerous", "a lot", "lots of", "most",
        "a number of", "huge", "enormous", "plenty", "a majority", "minimal", "a bit",
    ],
    "vague time": [
        "soon", "later", "eventually", "regularly", "periodically", "frequently", "often",
        "occasionally", "sometimes", "timely", "in a timely manner", "promptly",
        "as soon as possible", "asap", "near real-time", "near real time", "in due course",
    ],
    "open-ended": [
        "etc", "and so on", "and so forth", "including but not limited to", "as applicable",
        "if possible", "where possible", "where appropriate", "as required", "as needed",
        "if necessary", "to the extent possible", "and/or", "any other", "or similar",
        "as much as possible", "best effort", "ideally",
    ],
    "weak modal": [
        "should", "could", "may", "might", "would", "ought to", "is expected to", "try to",
        "attempt to", "aim to", "strive to", "possibly", "perhaps", "probably",
    ],
    "unanchored comparative": [
        "better", "faster", "easier", "quicker", "cheaper", "higher", "lower", "greater",
        "more efficient", "more reliable", "more secure", "superior", "improve", "improves",
        "maximize", "minimize", "optimize", "optimise", "increase", "reduce",
    ],
    "vague reference": [
        "the above", "as above", "as mentioned", "aforementioned", "the former", "the latter",
        "see above", "as discussed",
    ],
}

WAIVED_WITH_NUMBER = {"vague quality", "unanchored comparative", "vague quantity"}

PLACEHOLDER_RE = re.compile(
    r"\b(?:TBD|TBC|TODO|FIXME|XXX)\b|\?\?\?|lorem ipsum|\{\{[^}]*\}\}|<placeholder>|\[insert[^\]]*\]"
    r"|\bto be (?:determined|confirmed)\b",
    re.I,
)

STOPWORDS: Set[str] = set(
    """a about above after again against all also am an and any are as at be because been before
    being below between both but by can cannot could did do does doing down during each either
    every few for from further had has have having he her here hers him his how i if in into is it
    its itself just me more most my no nor not now of off on once only or other our ours out over
    own per same she should so some such than that the their theirs them then there these they
    this those through to too under until up upon us very via was we were what when where which
    while who whom why will with within without would you your yours shall must may might need
    needs want wants given""".split()
)

GENERIC_TERMS: Set[str] = set(
    """system systems user users app apps application applications service services solution
    product feature features able allow allows support supports supported provide provides ensure
    ensures enable enables require requires required requirement requirements business process
    processes use used using make makes get gets new way ways thing things item items""".split()
)

NUMBER_RE = re.compile(r"(?<![\w.\-/])(\d+(?:[.,]\d+)*)(?:\s?%)?(?![\w\-/]|\.\d)")
WORD_RE = re.compile(r"[A-Za-z][A-Za-z'-]*")
QUOTE_RE = re.compile(r"\"[^\"]*\"|\u201c[^\u201d]*\u201d|`[^`]*`")
ID_TOKEN_RE = re.compile(r"\b[A-Z]{1,4}-\d{1,}\b")


def build_lexicon(add: Dict[str, List[str]], ignore: Iterable[str]) -> Dict[str, List[re.Pattern]]:
    """Compile category patterns with configured additions and suppressions."""
    ignored = {term.lower() for term in ignore}
    compiled: Dict[str, List[re.Pattern]] = {}
    categories = {name: list(terms) for name, terms in CATEGORIES.items()}
    for name, terms in (add or {}).items():
        categories.setdefault(name, []).extend(terms)
    for name, terms in categories.items():
        patterns = []
        for term in terms:
            if term.lower() in ignored:
                continue
            escaped = re.escape(term.lower()).replace(r"\ ", r"\s+")
            patterns.append(re.compile(r"(?<![\w-])" + escaped + r"(?![\w-])"))
        compiled[name] = patterns
    return compiled


def without_quotes(text: str) -> str:
    """Remove quoted and backticked spans so verbatim quotes are not judged."""
    return QUOTE_RE.sub(" ", text)


def weak_terms(text: str, lexicon: Dict[str, List[re.Pattern]]) -> List[str]:
    """Return ``category: term`` hits, waiving quality and comparative terms when a number is present."""
    clean = without_quotes(text).lower()
    has_number = bool(numbers(text))
    hits: List[str] = []
    for category, patterns in lexicon.items():
        if has_number and category in WAIVED_WITH_NUMBER:
            continue
        for pattern in patterns:
            match = pattern.search(clean)
            if match:
                hits.append(match.group(0))
    return hits


def numbers(text: str) -> List[str]:
    """Extract normalized numeric claims, ignoring IDs, ISO dates, and tokens such as p95 or 4G."""
    clean = ID_TOKEN_RE.sub(" ", text)
    found = []
    for match in NUMBER_RE.finditer(clean):
        found.append(normalize_number(match.group(1)))
    return found


def normalize_number(raw: str) -> str:
    """Normalize ``1,000`` to ``1000`` and ``2.50`` to ``2.5``."""
    value = raw.replace(",", "")
    try:
        number = float(value)
    except ValueError:
        return value
    if number.is_integer():
        return str(int(number))
    return ("%f" % number).rstrip("0").rstrip(".")


def stem(word: str) -> str:
    """Light, deterministic suffix stripping used for lexical overlap."""
    word = word.lower().strip("'-")
    if len(word) <= 3:
        return word
    for suffix, replacement in (
        ("izations", "ize"), ("ization", "ize"), ("ations", "ate"), ("ation", "ate"),
        ("ments", ""), ("ment", ""), ("ness", ""), ("ings", ""), ("ing", ""),
        ("ies", "y"), ("ied", "y"), ("edly", ""), ("ed", ""), ("ly", ""), ("es", ""), ("s", ""),
    ):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            word = word[: len(word) - len(suffix)] + replacement
            break
    if len(word) > 3 and word[-1] == word[-2] and word[-1] not in "lsz":
        word = word[:-1]
    if len(word) > 4 and word.endswith("e"):
        word = word[:-1]
    return word


def content_stems(text: str) -> Set[str]:
    """Stems of content words, excluding IDs, stopwords, generic terms, and numbers."""
    clean = ID_TOKEN_RE.sub(" ", text)
    stems = set()
    for token in WORD_RE.findall(clean):
        lower = token.lower()
        if lower in STOPWORDS or lower in GENERIC_TERMS or len(lower) < 3:
            continue
        stems.add(stem(lower))
    return stems


def words(text: str) -> List[str]:
    """Word tokens."""
    return WORD_RE.findall(ID_TOKEN_RE.sub(" ", text))


def syllables(word: str) -> int:
    """Heuristic syllable count."""
    word = word.lower()
    groups = re.findall(r"[aeiouy]+", word)
    count = len(groups)
    if word.endswith("e") and not word.endswith(("le", "ee")) and count > 1:
        count -= 1
    return max(1, count)


def sentences(text: str) -> List[str]:
    """Split prose into sentences."""
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])", text.strip())
    return [part for part in parts if words(part)]


def flesch(text: str) -> float:
    """Flesch Reading Ease (Flesch, 1948)."""
    sents = sentences(text) or [text]
    tokens = words(text)
    if not tokens:
        return 100.0
    syll = sum(syllables(token) for token in tokens)
    return 206.835 - 1.015 * (len(tokens) / len(sents)) - 84.6 * (syll / len(tokens))
