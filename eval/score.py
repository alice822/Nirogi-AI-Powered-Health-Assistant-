"""Score an extractor's output against the ground truth.

An extractor writes one JSON file per report, named <id>.json, in a predictions
directory:

    {"results": [{"name": "Hemoglobin", "value": 11.2, "unit": "g/dL",
                  "ref_low": 12.0, "ref_high": 15.5}, ...]}

Optional keys: "ref_low_strict", "ref_high_strict" (default false).

Run:
    api/.venv/bin/python eval/score.py --pred path/to/predictions
    api/.venv/bin/python eval/score.py --oracle      # self-test: truth vs truth

What is measured, per expected result (matched by normalised test name):
    found   the test appears in the output at all
    value   the numeric value is exactly right
    unit    the unit matches
    range   both ends of the printed reference range match
    status  low / high / in_range, computed by code from the extracted value and
            range, matches the truth. This is the number that matters most:
            a wrong status is a wrong "outside the lab's range" message.
Precision counts extra results the extractor invented.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

from common import norm_name, status

ROOT = Path(__file__).parent
GT_DIR = ROOT / "ground_truth"
FIELDS = ["found", "value", "unit", "range", "status"]


def _norm_unit(u: str | None) -> str:
    return (u or "").strip().lower().replace(" ", "")


def _close(a, b) -> bool:
    if a is None or b is None:
        return a is None and b is None
    return abs(float(a) - float(b)) < 1e-9


def score_report(truth: dict, pred: dict | None) -> dict:
    """Score one report. Returns per-field hit counts and a list of misses."""
    pred_results = {}
    for r in (pred or {}).get("results", []):
        pred_results.setdefault(norm_name(r.get("name", "")), r)

    hits = {f: 0 for f in FIELDS}
    misses: list[str] = []
    for t in truth["results"]:
        p = pred_results.get(norm_name(t["name"]))
        if p is None:
            misses.append(f"{t['name']}: not found")
            continue
        hits["found"] += 1
        if _close(p.get("value"), t["value"]):
            hits["value"] += 1
        else:
            misses.append(f"{t['name']}: value {p.get('value')} != {t['value']}")
        if _norm_unit(p.get("unit")) == _norm_unit(t["unit"]):
            hits["unit"] += 1
        else:
            misses.append(f"{t['name']}: unit {p.get('unit')!r} != {t['unit']!r}")
        if _close(p.get("ref_low"), t["ref_low"]) and _close(p.get("ref_high"), t["ref_high"]):
            hits["range"] += 1
        else:
            misses.append(
                f"{t['name']}: range {p.get('ref_low')}-{p.get('ref_high')} != {t['ref_low']}-{t['ref_high']}"
            )
        # Use the extractor's own status if it reports one, so the production
        # status code is what gets tested. Otherwise compute it here.
        if p.get("status"):
            ps = p["status"]
        else:
            try:
                ps = status(
                    float(p["value"]),
                    p.get("ref_low"),
                    p.get("ref_high"),
                    bool(p.get("ref_low_strict", False)),
                    bool(p.get("ref_high_strict", False)),
                )
            except (KeyError, TypeError, ValueError):
                ps = "unknown"
        if ps == t["status"]:
            hits["status"] += 1
        else:
            misses.append(f"{t['name']}: status {ps} != {t['status']}")

    expected = {norm_name(t["name"]) for t in truth["results"]}
    extra = [k for k in pred_results if k not in expected]
    return {"n": len(truth["results"]), "hits": hits, "misses": misses, "extra": len(extra), "n_pred": len(pred_results)}


def pct(a: int, b: int) -> str:
    return f"{100 * a / b:5.1f}%" if b else "  n/a"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pred", type=Path, help="directory of <id>.json predictions")
    ap.add_argument("--oracle", action="store_true", help="score the ground truth against itself")
    ap.add_argument("--show-misses", action="store_true", help="list every miss")
    args = ap.parse_args()
    if not args.oracle and not args.pred:
        ap.error("give --pred DIR or --oracle")

    totals: dict[str, dict] = defaultdict(lambda: {"n": 0, "n_pred": 0, "extra": 0, **{f: 0 for f in FIELDS}})
    all_misses: list[str] = []
    for gt_path in sorted(GT_DIR.glob("*.json")):
        truth = json.loads(gt_path.read_text())
        if args.oracle:
            pred = truth
        else:
            pp = args.pred / f"{truth['id']}.json"
            pred = json.loads(pp.read_text()) if pp.exists() else None
        s = score_report(truth, pred)
        for key in ("ALL", truth["template"]):
            t = totals[key]
            t["n"] += s["n"]
            t["n_pred"] += s["n_pred"]
            t["extra"] += s["extra"]
            for f in FIELDS:
                t[f] += s["hits"][f]
        all_misses += [f"{truth['id']}  {m}" for m in s["misses"]]

    print(f"{'group':10} {'results':>7} " + " ".join(f"{f:>7}" for f in FIELDS) + f" {'precision':>9}")
    for key in ["ALL"] + sorted(k for k in totals if k != "ALL"):
        t = totals[key]
        prec = pct(t["n_pred"] - t["extra"], t["n_pred"])
        print(f"{key:10} {t['n']:7d} " + " ".join(f"{pct(t[f], t['n']):>7}" for f in FIELDS) + f" {prec:>9}")
    if args.show_misses and all_misses:
        print("\nMisses:")
        print("\n".join(all_misses))
    elif all_misses:
        print(f"\n{len(all_misses)} misses (use --show-misses to list)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
