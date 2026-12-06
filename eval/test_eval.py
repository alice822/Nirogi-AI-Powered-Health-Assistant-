import json
from pathlib import Path

from common import status
from score import GT_DIR, score_report


def test_status_inclusive_range():
    assert status(12.0, 12.0, 15.5) == "in_range"
    assert status(15.5, 12.0, 15.5) == "in_range"
    assert status(11.9, 12.0, 15.5) == "low"
    assert status(15.6, 12.0, 15.5) == "high"


def test_status_strict_bounds():
    # "< 200": 200 itself is high. "> 40": 40 itself is low.
    assert status(200, None, 200, high_strict=True) == "high"
    assert status(199, None, 200, high_strict=True) == "in_range"
    assert status(40, 40, None, low_strict=True) == "low"
    assert status(41, 40, None, low_strict=True) == "in_range"


def test_status_unknown_without_range():
    assert status(5, None, None) == "unknown"


def test_ground_truth_is_self_consistent():
    files = sorted(GT_DIR.glob("*.json"))
    assert len(files) >= 24
    for p in files:
        gt = json.loads(p.read_text())
        assert (p.parent.parent / gt["pdf"]).exists()
        assert (p.parent.parent / gt["image"]).exists()
        for r in gt["results"]:
            expected = status(r["value"], r["ref_low"], r["ref_high"], r["ref_low_strict"], r["ref_high_strict"])
            assert r["status"] == expected, (gt["id"], r["name"])


def test_oracle_scores_perfectly():
    for p in GT_DIR.glob("*.json"):
        gt = json.loads(p.read_text())
        s = score_report(gt, gt)
        assert all(v == s["n"] for v in s["hits"].values())
        assert s["misses"] == [] and s["extra"] == 0


def test_scorer_catches_errors():
    gt = {
        "results": [
            {"name": "Hemoglobin", "value": 11.2, "unit": "g/dL", "ref_low": 12.0, "ref_high": 15.5, "status": "low"},
            {"name": "WBC", "value": 6.8, "unit": "10^9/L", "ref_low": 4.0, "ref_high": 11.0, "status": "in_range"},
        ]
    }
    pred = {
        "results": [
            # Misread decimal: 11.2 read as 112 -> wrong value and wrong status.
            {"name": "hemoglobin", "value": 112, "unit": "g/dL", "ref_low": 12.0, "ref_high": 15.5},
            # An invented extra result.
            {"name": "Imaginary", "value": 1, "unit": "x", "ref_low": 0, "ref_high": 2},
        ]
    }
    s = score_report(gt, pred)
    assert s["hits"]["found"] == 1  # WBC missing
    assert s["hits"]["value"] == 0
    assert s["hits"]["status"] == 0
    assert s["extra"] == 1
