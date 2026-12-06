"""Shared helpers for the evaluation set.

The in-range / out-of-range status is always computed here, from the value and
the lab's own printed range. It is never decided by a language model.
"""
from __future__ import annotations

import re


def status(
    value: float,
    low: float | None,
    high: float | None,
    low_strict: bool = False,
    high_strict: bool = False,
) -> str:
    """Return 'low', 'high', 'in_range' or 'unknown' for a value and range.

    A strict bound (printed as '<' or '>') excludes the bound itself, so with
    '< 200' a value of 200 is 'high'. A bound printed as 'a - b' is inclusive.
    """
    if low is None and high is None:
        return "unknown"
    if low is not None:
        if value < low or (low_strict and value == low):
            return "low"
    if high is not None:
        if value > high or (high_strict and value == high):
            return "high"
    return "in_range"


def norm_name(name: str) -> str:
    """Normalise a test name for matching: lower case, letters and digits only."""
    return re.sub(r"[^a-z0-9]", "", name.lower())
