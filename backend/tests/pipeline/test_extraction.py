import random
import sys
from pathlib import Path

import pymupdf

from pipeline.analysis import compute_status
from pipeline.parse_rows import find_range, parse_rows
from pipeline.pdf_extract import extract_pdf

REPO = Path(__file__).resolve().parents[3]


def rows(*lines):
    return [(line, None) for line in lines]


# ---------- ranges ----------

def test_range_formats():
    r = find_range("Hemoglobin 11.2 g/dL 12.0 - 15.5")
    assert (r.low, r.high) == (12.0, 15.5)
    assert (find_range("4.0-11.0").low, find_range("4.0 to 11.0").high) == (4.0, 11.0)


def test_strictness_follows_wording():
    lt = find_range("< 200")
    assert lt.high == 200 and lt.high_strict
    upto = find_range("up to 200")
    assert upto.high == 200 and not upto.high_strict
    gt = find_range("> 40")
    assert gt.low == 40 and gt.low_strict
    assert not find_range(">= 40").low_strict


def test_not_a_range():
    assert find_range("Tel 000-000-0000") is None  # low is not below high
    assert find_range("Report ID: SYN-002") is None
    assert find_range("Collected: 05 Nov 2026") is None


# ---------- status ----------

def test_status_edges():
    assert compute_status(12.0, 12.0, 15.5) == "in_range"
    assert compute_status(200, None, 200, high_strict=True) == "high"
    assert compute_status(200, None, 200, high_strict=False) == "in_range"
    assert compute_status(40, 40, None, low_strict=True) == "low"
    assert compute_status(5, None, None) == "unknown"


def test_status_matches_eval_oracle():
    sys.path.insert(0, str(REPO / "eval"))
    from common import status as oracle

    rng = random.Random(1)
    for _ in range(2000):
        lo = rng.choice([None, round(rng.uniform(1, 50), 1)])
        hi = rng.choice([None, round((lo or 0) + rng.uniform(1, 80), 1)])
        v = round(rng.uniform(0, 150), 1)
        ls, hs = rng.random() < 0.5, rng.random() < 0.5
        assert compute_status(v, lo, hi, ls, hs) == oracle(v, lo, hi, ls, hs)


# ---------- rows ----------

def test_table_row_with_flag():
    res, review = parse_rows(rows("Hemoglobin 11.2 g/dL 12.0 - 15.5 L"))
    assert review == []
    r = res[0]
    assert (r.name, r.value, r.unit, r.status) == ("Hemoglobin", 11.2, "g/dL", "low")
    assert r.ref_text == "12.0 - 15.5"


def test_range_before_value():
    res, _ = parse_rows(rows("Platelets 150-400 512 10^9/L"))
    assert (res[0].value, res[0].unit, res[0].status) == (512, "10^9/L", "high")


def test_two_line_result_with_digits_in_name():
    res, review = parse_rows(rows("Free T4", "Result: 2.28 ng/dL * Normal: 0.80 - 1.80 ng/dL"))
    assert review == []
    assert (res[0].name, res[0].value, res[0].status) == ("Free T4", 2.28, "high")


def test_unit_with_digits():
    res, _ = parse_rows(rows("WBC Count 10.1 10^9/L 4.0 to 11.0"))
    assert (res[0].value, res[0].unit) == (10.1, "10^9/L")


def test_header_and_footer_lines_are_ignored():
    res, review = parse_rows(
        rows(
            "Sample Diagnostics Lab",
            "12 Example Road, Sampletown | Tel 000-000-0000",
            "Patient: SAMPLE PATIENT 002",
            "Collected: 05 Nov 2026 Report ID: SYN-002",
            "Reference ranges are those printed by the laboratory",
        )
    )
    assert res == [] and review == []


def test_unreadable_row_goes_to_review_not_guessed():
    # Range present but no value/unit can be read.
    res, review = parse_rows(rows("Hemoglobin ?? g/dL 12.0 - 15.5"))
    assert res == [] and len(review) == 1
    # Value but no unit.
    res, review = parse_rows(rows("Hemoglobin 11.2 12.0 - 15.5"))
    assert res == [] and len(review) == 1


def test_row_without_a_range_is_not_reported_as_a_result():
    # No printed range means nothing to compare with. We do not invent one.
    res, review = parse_rows(rows("Hemoglobin 11.2 g/dL"))
    assert res == []


# ---------- PDFs ----------

def test_scanned_pdf_needs_ocr(tmp_path):
    doc = pymupdf.open()
    page = doc.new_page()
    page.draw_rect(pymupdf.Rect(50, 50, 300, 300), fill=(0.8, 0.8, 0.8))  # an "image", no text
    p = tmp_path / "scan.pdf"
    doc.save(p)
    ex = extract_pdf(p)
    assert ex.needs_ocr and ex.results == []


def test_real_eval_pdf_end_to_end():
    ex = extract_pdf(REPO / "eval" / "samples" / "pdf" / "r01_cbc_table.pdf")
    names = [r.name for r in ex.results]
    assert "Hemoglobin" in names and len(names) == 7
    assert all(r.source and r.source.page == 1 for r in ex.results)
