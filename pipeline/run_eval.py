"""Run the extractor over the evaluation PDFs and score it.

    api/.venv/bin/python -m pipeline.run_eval [--show-misses]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from .pdf_extract import extract_pdf

REPO = Path(__file__).resolve().parent.parent
EVAL = REPO / "eval"
PRED_DIR = EVAL / "predictions" / "pdf"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--show-misses", action="store_true")
    args = ap.parse_args()

    PRED_DIR.mkdir(parents=True, exist_ok=True)
    for old in PRED_DIR.glob("*.json"):
        old.unlink()

    review_total = 0
    for gt_path in sorted((EVAL / "ground_truth").glob("*.json")):
        gt = json.loads(gt_path.read_text())
        ex = extract_pdf(EVAL / gt["pdf"])
        review_total += len(ex.needs_review)
        (PRED_DIR / f"{gt['id']}.json").write_text(ex.model_dump_json(indent=1))

    cmd = [sys.executable, str(EVAL / "score.py"), "--pred", str(PRED_DIR)]
    if args.show_misses:
        cmd.append("--show-misses")
    code = subprocess.call(cmd)
    print(f"\nLines flagged needs_review across all reports: {review_total}")
    return code


if __name__ == "__main__":
    sys.exit(main())
