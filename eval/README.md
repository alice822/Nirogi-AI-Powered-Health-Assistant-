# Evaluation set

Everything in Nirogi is measured against this folder. Change the pipeline, run the scorer, see whether it got better or worse.

## What is here

| Path | What |
|---|---|
| `generate_synthetic.py` | Builds the sample reports and their exact answers (seeded, so the output is reproducible). |
| `samples/pdf/` | 24 digital PDFs with a text layer. |
| `samples/images/` | Photo-style copies (tilt, blur, uneven light, noise, JPEG) with no text layer. Not committed; regenerate with the script. |
| `ground_truth/` | One JSON per report with the correct name, value, unit, printed range, and status. |
| `score.py` | Compares an extractor's output with the ground truth. |
| `test_eval.py` | Tests for the scorer and the ground truth. |

## The set

- 24 reports: 6 panels (CBC, lipid, metabolic, thyroid, liver, diabetes) x 4 layouts (table, compact, cards, reordered columns).
- 112 results: 65 in range, 47 outside the printed range (21 low, 26 high).
- Range styles: `a - b`, `a-b`, `a to b`, `< x`, `up to x`, `> x`.
- Flag styles: `H`/`L`, `HIGH`/`LOW`, an asterisk, bold with no flag at all.
- Photo copies come in three degradation levels (stored in each ground-truth file).

**All of it is synthetic.** Every page is stamped "SYNTHETIC SAMPLE". No real patient data is used.

## Known limits

- Synthetic pages are cleaner and more regular than real lab reports. A good score here does not prove real-world accuracy.
- Next step for the set: add real reports with consent (or public samples) in `eval/private/` (git-ignored) with hand-written answers, and add harder cases (multi-page, merged cells, handwritten notes, non-English).

## Commands

Run from the repo root.

```bash
# regenerate samples and ground truth
backend/.venv/bin/python eval/generate_synthetic.py

# score an extractor (one <id>.json per report in the directory)
backend/.venv/bin/python eval/score.py --pred path/to/predictions --show-misses

# sanity-check the scorer itself (truth vs truth should be 100%)
backend/.venv/bin/python eval/score.py --oracle

# tests
cd eval && ../backend/.venv/bin/python -m pytest -q
```

## Prediction format

```json
{"results": [{"name": "Hemoglobin", "value": 11.2, "unit": "g/dL", "ref_low": 12.0, "ref_high": 15.5}]}
```

Optional: `ref_low_strict`, `ref_high_strict`. The status (low / high / in range) is computed by code from the extracted value and range, never by a model.

## What the scores mean

`status` matters most: a wrong status means telling someone a result is inside or outside the lab's range when it is not. `value` errors (for example reading 11.2 as 112) are the main safety risk to watch for in OCR.
