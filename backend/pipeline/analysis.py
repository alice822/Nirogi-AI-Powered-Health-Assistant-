"""Deterministic analysis of extracted results. No language model involved."""
from __future__ import annotations

from .models import Status


def compute_status(
    value: float,
    low: float | None,
    high: float | None,
    low_strict: bool = False,
    high_strict: bool = False,
) -> Status:
    """Compare a value with the lab's own printed range.

    'low' / 'high' mean outside the printed range. That is not a diagnosis.
    A strict bound (printed '<' or '>') excludes the bound itself; a bound
    printed as 'a - b' or 'up to x' includes it. With no range, 'unknown'.
    """
    if low is None and high is None:
        return "unknown"
    if low is not None and (value < low or (low_strict and value == low)):
        return "low"
    if high is not None and (value > high or (high_strict and value == high)):
        return "high"
    return "in_range"
