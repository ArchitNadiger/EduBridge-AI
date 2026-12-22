"""One place that turns messy text ('ReactJS', 'postgres', 'REST APIs', 'ML') into canonical skill names.

Used by resume parsing, manual skill entry, and job-posting analysis so all three agree - before this,
a resume saying 'ReactJS' never matched a job asking for 'React'.
"""
from __future__ import annotations

import re
from typing import Dict, Iterable, List, Sequence, Tuple

from ..data.catalog import SKILL_TAXONOMY
from ..data.skills_extra import SKILL_ALIASES

# Words that are also ordinary English: only match them with exact capitalisation.
CASE_SENSITIVE_TERMS = {"C", "Excel", "Swift", "Rust", "Dart", "Julia", "Scala", "Perl", "Lua", "Cursor", "Looker", "Jupyter"}
_LEFT, _RIGHT = r"(?<![A-Za-z0-9+#.])", r"(?![A-Za-z0-9+#])"

_PATTERNS: List[Tuple[re.Pattern, str]] = []
_CANON_BY_LOWER: Dict[str, str] = {}


def _build() -> None:
    _PATTERNS.clear()
    _CANON_BY_LOWER.clear()
    for term in SKILL_TAXONOMY:
        _CANON_BY_LOWER[term.lower()] = term
        flags = 0 if term in CASE_SENSITIVE_TERMS else re.I
        _PATTERNS.append((re.compile(_LEFT + re.escape(term).replace(r"\ ", r"\s+") + _RIGHT, flags), term))
    for pattern, canon, case_sensitive in SKILL_ALIASES:
        _PATTERNS.append((re.compile(_LEFT + "(?:" + pattern + ")" + _RIGHT, 0 if case_sensitive else re.I), canon))


_build()


def canonicalize(skill: str) -> str:
    """Return the canonical taxonomy name for a user-typed skill, or a tidy version if unknown."""
    raw = (skill or "").strip()
    if not raw:
        return ""
    low = raw.lower()
    if low in _CANON_BY_LOWER:
        return _CANON_BY_LOWER[low]
    for pat, canon in _PATTERNS:
        m = pat.fullmatch(raw)
        if m:
            return canon
    return raw[:100]


def find_skills(text: str, extra_tags: Iterable[str] = (), limit: int | None = None) -> List[str]:
    """All canonical skills mentioned in `text`, ordered by first appearance."""
    if not text and not extra_tags:
        return []
    haystack = f"{text}\n{' '.join(extra_tags)}"
    found: Dict[str, int] = {}
    for pat, canon in _PATTERNS:
        m = pat.search(haystack)
        if m and (canon not in found or m.start() < found[canon]):
            found[canon] = m.start()
    ordered = [k for k, _ in sorted(found.items(), key=lambda kv: kv[1])]
    return ordered[:limit] if limit else ordered


def dedupe_canonical(skills: Sequence[str]) -> List[str]:
    seen, out = set(), []
    for s in skills:
        c = canonicalize(s)
        if c and c.lower() not in seen:
            seen.add(c.lower())
            out.append(c)
    return out
