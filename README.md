# Nirogi

An AI personal health companion that helps ordinary people understand their medical reports in plain language.

**Nirogi explains medical information. It does not diagnose, prescribe, or replace a doctor.**

## Layout

| Folder | Purpose |
|---|---|
| `eval/` | Sample reports, hand-checked correct answers, and the scoring script. Everything is measured against this. |
| `pipeline/` | Extraction, analysis, explanation, and safety checks. |
| `api/` | FastAPI backend. |
| `web/` | React + TypeScript web app (mobile-first). |
| `glossary/` | Reviewed plain-language explanations for common lab tests. |

## Run the API

```bash
cd api
source .venv/bin/activate
uvicorn app.main:app --reload
```

Health check: http://127.0.0.1:8000/health

## Run the web app

Start the API first (above), then:

```bash
cd web
npm run dev
```

Open http://localhost:5173. The web app calls the API through a dev proxy (`/api` forwards to port 8000), so both must be running.

What works now: upload a digital lab PDF, see each result with the lab's own range, a plain-language "what is this test" line, the source line it was read from, questions to ask your doctor, and a slow read-aloud. Reports can be saved on the device (browser storage only) and deleted. Photos and voice questions are not built yet.

The "what is this test" text comes from `glossary/tests.json`. It is a **draft that needs clinician review** before any public release.

## Run tests

```bash
cd api && source .venv/bin/activate && pytest
```

## Extraction pipeline

```bash
# extract one digital PDF to JSON
api/.venv/bin/python -m pipeline eval/samples/pdf/r01_cbc_table.pdf

# score the extractor on the evaluation set
api/.venv/bin/python -m pipeline.run_eval --show-misses

# pipeline tests
api/.venv/bin/python -m pytest pipeline -q
```

Status: reads digital PDFs (text layer). Photos and scans return `needs_ocr` until the OCR step is built.

## Rules for this repo

- Never commit real patient documents. Use public samples or documents you have consent to use. `eval/private/` is git-ignored for those.
- The in-range / out-of-range flag always comes from code, using the lab's own printed range, never from the language model.
