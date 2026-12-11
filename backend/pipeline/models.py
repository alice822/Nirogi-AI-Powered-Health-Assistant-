"""Data shapes for extraction output."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

Status = Literal["low", "high", "in_range", "unknown"]


class Source(BaseModel):
    """Where a result came from, so the app can show 'read from your report'."""

    page: int  # 1-based
    text: str  # the text line the result was read from
    bbox: tuple[float, float, float, float] | None = None


class LabResult(BaseModel):
    name: str
    value: float
    unit: str
    ref_low: float | None = None
    ref_high: float | None = None
    ref_low_strict: bool = False  # printed as '>' (bound itself is out of range)
    ref_high_strict: bool = False  # printed as '<'
    ref_text: str | None = None  # the range exactly as printed
    status: Status = "unknown"  # computed by code, never by a model
    source: Source | None = None


class Extraction(BaseModel):
    results: list[LabResult] = Field(default_factory=list)
    # Lines that looked like results but could not be read safely. The app must
    # ask the user to check these instead of guessing.
    needs_review: list[str] = Field(default_factory=list)
    # True when the file has no usable text layer and needs OCR.
    needs_ocr: bool = False
