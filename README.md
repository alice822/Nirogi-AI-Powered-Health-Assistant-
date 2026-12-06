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

What works now:

- **Public website** at `/`: product story, how it works, features, safety and privacy, FAQ.
- **Accounts** (`/signup`, `/login`): email and password. Passwords are stored as scrypt hashes; the session is an HttpOnly cookie.
- **Workspace** at `/app` (sign-in required): dashboard, add a report, my reports, report detail, settings.
- **Reading a report:** upload a digital lab PDF and see each result with the lab's own range, a plain-language "what is this test" line, the source line it was read from, questions to ask your doctor, and a slow read-aloud.
- **Saving:** only if the user chooses. Saved reports are encrypted at rest (Fernet) and tied to the account. Settings can export or permanently delete everything. The uploaded file itself is never stored.
- Not built yet: photos and scans (OCR), voice questions, trends, family sharing, Google sign-in.

Local data (`api/data/nirogi.db`, `api/data/dev.key`) is git-ignored. In production set `NIROGI_ENV=production` and `NIROGI_DATA_KEY` (a Fernet key); the dev key file is only for local use.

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
