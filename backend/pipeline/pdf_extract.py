"""Read a digital PDF (one with a text layer) into structured lab results."""
from __future__ import annotations

from pathlib import Path

import pymupdf

from .models import Extraction
from .parse_rows import parse_rows

MIN_WORDS_FOR_TEXT_LAYER = 15  # fewer than this on every page: treat as a scan
ROW_TOLERANCE = 3.0  # points; words whose vertical centres are this close share a row


def page_rows(page: pymupdf.Page) -> list[tuple[str, tuple[float, float, float, float]]]:
    """Group a page's words into visual rows, top to bottom, left to right."""
    words = page.get_text("words")  # x0, y0, x1, y1, word, block, line, wordno
    words.sort(key=lambda w: ((w[1] + w[3]) / 2, w[0]))
    rows: list[list[tuple]] = []
    for w in words:
        yc = (w[1] + w[3]) / 2
        if rows and abs(yc - rows[-1][0][-1]) <= ROW_TOLERANCE:
            rows[-1].append((*w[:5], yc))
        else:
            rows.append([(*w[:5], yc)])
    out = []
    for row in rows:
        row.sort(key=lambda w: w[0])
        text = " ".join(w[4] for w in row)
        bbox = (min(w[0] for w in row), min(w[1] for w in row), max(w[2] for w in row), max(w[3] for w in row))
        out.append((text, bbox))
    return out


def extract_pdf(path: str | Path) -> Extraction:
    return extract_pdf_bytes(Path(path).read_bytes())


def extract_pdf_bytes(data: bytes) -> Extraction:
    """Extract from PDF bytes. Raises ValueError if the file cannot be opened."""
    try:
        doc = pymupdf.open(stream=data, filetype="pdf")
    except Exception as exc:  # PyMuPDF raises several error types
        raise ValueError("could not open PDF") from exc
    try:
        pages = [page_rows(p) for p in doc]
    finally:
        doc.close()

    word_count = sum(len(t.split()) for rows in pages for t, _ in rows)
    if word_count < MIN_WORDS_FOR_TEXT_LAYER:
        return Extraction(needs_ocr=True)

    extraction = Extraction()
    for i, rows in enumerate(pages, start=1):
        results, review = parse_rows(rows, page=i)
        extraction.results += results
        extraction.needs_review += review
    return extraction
