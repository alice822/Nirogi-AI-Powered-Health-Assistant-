# Nirogi

An AI personal health companion that helps ordinary people understand their medical reports in plain language.

**Nirogi explains medical information. It does not diagnose, prescribe, or replace a doctor.**

How it is built, why, and what comes next: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Layout

| Folder | Purpose |
|---|---|
| `eval/` | Sample reports, hand-checked correct answers, and the scoring script. Everything is measured against this. |
| `backend/` | Everything Python (see below). Has its own `.venv`, `requirements.txt`, `pytest.ini` and `alembic.ini`. |
| `backend/app/` | FastAPI app: routes, models, security, config. |
| `backend/agent/` | The agent: safety guard, tools and planner. |
| `backend/pipeline/` | Report reading, range comparison and glossary lookup. |
| `backend/migrations/` | Alembic database migrations. |
| `backend/tests/` | Tests for `app`, `agent` and `pipeline`. |
| `frontend/` | React + TypeScript web app (mobile-first). |
| `data/glossary/` | Plain-language explanations for common lab tests (draft, needs clinician review). |
| `docs/` | Architecture and design notes. |

## Run the API

The API uses PostgreSQL. Locally it expects a database called `nirogi` on this machine
(override with `NIROGI_DATABASE_URL`, e.g. `postgresql+psycopg://user:pass@host/nirogi`).

```bash
createdb nirogi            # once
createdb nirogi_test       # once, used by the tests
cd backend
source .venv/bin/activate
alembic upgrade head       # create or update the tables; run after every pull
uvicorn app.main:app --reload
```

Changing a model in `app/models.py`? Create a migration with
`alembic revision --autogenerate -m "what changed"`, check the generated file in `migrations/versions/`, then `alembic upgrade head`.

Health check: http://127.0.0.1:8000/health

## Run the web app

Start the API first (above), then:

```bash
cd frontend
npm run dev
```

Open http://localhost:5173. The web app calls the API through a dev proxy (`/api` forwards to port 8000), so both must be running.

What works now:

- **Accounts** (`/signup`, `/login`): email and password. Passwords are stored as scrypt hashes; the session is an HttpOnly cookie.
- **Chat** at `/`, laid out like ChatGPT. Anyone can ask questions or attach a report without an account; those guest chats are not saved. After logging in, chats appear in the sidebar and are saved to the account, encrypted. Also: my reports, report detail, settings (sign-in required).
- **The agent** (`backend/agent/`): a safety check runs first on every message (emergencies, medicine changes and diagnosis requests get a fixed safe reply), then a rule-based planner picks a tool (find a result, summarise, glossary, doctor questions). No language model yet; `backend/agent/core.py:respond` is where one plugs in.
- **Reading a report:** upload a digital lab PDF and see each result with the lab's own range, a plain-language "what is this test" line, the source line it was read from, questions to ask your doctor, and a slow read-aloud.
- **Saving:** only if the user chooses. Saved reports are encrypted at rest (Fernet) and tied to the account. Settings can export or permanently delete everything. The uploaded file itself is never stored.
- Not built yet: photos and scans (OCR), voice questions, trends, family sharing, Google sign-in.

The local dev key (`backend/data/dev.key`) is git-ignored. In production set `NIROGI_ENV=production` and `NIROGI_DATA_KEY` (a Fernet key); the dev key file is only for local use.

The "what is this test" text comes from `data/glossary/tests.json`. It is a **draft that needs clinician review** before any public release.

## Run tests

```bash
cd backend && source .venv/bin/activate && pytest
```

## Extraction pipeline

```bash
# extract one digital PDF to JSON
cd backend && .venv/bin/python -m pipeline ../eval/samples/pdf/r01_cbc_table.pdf

# score the extractor on the evaluation set
cd backend && .venv/bin/python -m pipeline.run_eval --show-misses

# pipeline tests
cd backend && .venv/bin/python -m pytest tests/pipeline -q
```

Status: reads digital PDFs (text layer). Photos and scans return `needs_ocr` until the OCR step is built.

## Rules for this repo

- Never commit real patient documents. Use public samples or documents you have consent to use. `eval/private/` is git-ignored for those.
- The in-range / out-of-range flag always comes from code, using the lab's own printed range, never from the language model.
