"""Turn rows of report text into structured lab results.

Layout-agnostic: it looks for a printed reference range in a row, takes it out,
and reads 'name  value  unit' from what is left. If a row has a range but cannot
be read safely, it goes to needs_review instead of being guessed.

Handles layouts where the range comes before or after the value, results split
over two lines (name on one line, 'Result: ...' on the next), and flag marks
(H, L, HIGH, LOW, *).
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .analysis import compute_status
from .models import LabResult, Source

NUM = r"\d+(?:\.\d+)?"

# 'a - b', 'a-b', 'a to b'. Not preceded by a digit or hyphen, so phone numbers
# and codes do not match as often. Validity (low < high) is checked after.
RE_BETWEEN = re.compile(rf"(?<![\d.\-])({NUM})\s*(?:-|–|to)\s*({NUM})(?![\d.])")
RE_UPTO = re.compile(rf"\bup\s+to\s+({NUM})", re.I)
RE_UPPER = re.compile(rf"(<=|≤|<)\s*({NUM})")
RE_LOWER = re.compile(rf"(>=|≥|>)\s*({NUM})")

LABELS = re.compile(r"\b(Result|Normal|Ref|Reference|Range|Observed|Value)s?\s*:?", re.I)
FLAGS = {"H", "L", "HIGH", "LOW", "*", "HH", "LL", "CRITICAL"}
RE_LONE_NUMBER = re.compile(rf"(?<!\S){NUM}(?!\S)")
RE_VALUE_UNIT =re.compile(rf"^(?:(?P<name>.*?)\s+)?(?P<value>{NUM})\s+(?P<unit>\S+)(?:\s|$)")


@dataclass
class Range:
    low: float | None
    high: float | None
    low_strict: bool
    high_strict: bool
    text: str
    start: int
    end: int


def find_range(line: str) -> Range | None:
    """Find the printed reference range in a line, if there is exactly one."""
    m = RE_UPTO.search(line)
    if m:
        return Range(None, float(m.group(1)), False, False, m.group(0), m.start(), m.end())
    m = RE_BETWEEN.search(line)
    if m:
        lo, hi = float(m.group(1)), float(m.group(2))
        if lo < hi:
            return Range(lo, hi, False, False, m.group(0), m.start(), m.end())
        return None  # e.g. 000-000: not a range
    m = RE_UPPER.search(line)
    if m:
        strict = m.group(1) == "<"
        return Range(None, float(m.group(2)), False, strict, m.group(0), m.start(), m.end())
    m = RE_LOWER.search(line)
    if m:
        strict = m.group(1) == ">"
        return Range(float(m.group(2)), None, strict, False, m.group(0), m.start(), m.end())
    return None


def _clean_name(name: str | None) -> str:
    name = LABELS.sub(" ", name or "")
    return re.sub(r"\s+", " ", name).strip(" :-")


def parse_rows(rows: list[tuple[str, tuple | None]], page: int = 1) -> tuple[list[LabResult], list[str]]:
    """Parse text rows into results.

    rows: list of (text, bbox) for one page, top to bottom.
    Returns (results, needs_review).
    """
    results: list[LabResult] = []
    review: list[str] = []
    pending_name: str | None = None  # a name-only line waiting for its 'Result: ...' line

    for text, bbox in rows:
        line = re.sub(r"\s+", " ", text).strip()
        if not line:
            continue

        rng = find_range(line)
        if rng is None:
            # A line with no stand-alone number could be the name of a two-line
            # result. Names may contain digits ("Free T4", "HbA1c"), so look for
            # a number that is a word on its own.
            pending_name = None if RE_LONE_NUMBER.search(line) else line
            continue

        rest = (line[: rng.start] + " " + line[rng.end :]).strip()
        rest = LABELS.sub(" ", rest)
        tokens = [t for t in rest.split() if t.upper() not in FLAGS]
        rest = " ".join(tokens)

        m = RE_VALUE_UNIT.match(rest)
        if not m:
            review.append(line)
            pending_name = None
            continue

        name = _clean_name(m.group("name")) or (_clean_name(pending_name) if pending_name else "")
        unit = m.group("unit")
        if not name or not re.search(r"[A-Za-z%µ]", unit):
            review.append(line)
            pending_name = None
            continue

        value = float(m.group("value"))
        results.append(
            LabResult(
                name=name,
                value=value,
                unit=unit,
                ref_low=rng.low,
                ref_high=rng.high,
                ref_low_strict=rng.low_strict,
                ref_high_strict=rng.high_strict,
                ref_text=rng.text,
                status=compute_status(value, rng.low, rng.high, rng.low_strict, rng.high_strict),
                source=Source(page=page, text=line, bbox=bbox),
            )
        )
        pending_name = None

    return results, review
