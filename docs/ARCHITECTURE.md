# Nirogi architecture

*Last updated: 10 December 2026. Status: agreed plan. Items marked **(built)** exist today; everything else is planned.*

Nirogi helps ordinary people (often older people and their caregivers) understand their lab reports in plain language.
**It explains. It never diagnoses, prescribes, or replaces a doctor.**

This document records how the product is built, why, and in what order. It is the reference for every change.

---

## 1. Principles

1. **An agent, not a language model.** We do not train models. A pretrained model plans and writes; deterministic code reads reports, compares values and enforces safety.
2. **Code decides anything medical.** Whether a result is low, in range or high is computed from the range printed on the person's own report, never by the model.
3. **Every answer is grounded.** Numbers in an answer must come from a tool result, and answers show the report line they came from. If a line cannot be read safely, we say so and do not guess.
4. **Safety is code, not a prompt.** Emergencies, medicine changes and requests for a diagnosis are caught before the model runs, and the model's answer is checked again after.
5. **Private by default.** Uploaded files are read in memory and never stored. Saved data is encrypted at rest. The model only ever receives extracted values, never the file or the person's identity.
6. **Free to run, ready to grow.** Version 1 costs $0 a month. Moving to paid services later is a configuration change, not a rewrite.
7. **Measured.** Extraction and agent behaviour are scored against an evaluation set (`eval/`) on every change.

---

## 2. Stages

| Stage | Goal | Users | Cost |
|---|---|---|---|
| **1. Portfolio** (now) | A complete, safe, live demo for a resume | A few, mostly with sample reports | **$0 / month** |
| **2. Pilot** (after funding) | Real users with real reports | Hundreds | Small monthly cost |
| **3. Growth** | Mobile apps, more languages, partnerships | Thousands and more | Grows with use |

The design below is for Stage 1, with each Stage 2/3 upgrade noted where it applies (section 11).

---

## 3. Request flow

```
 ┌──────────────── INPUT ────────────────┐
 │   Type        Speak 🎤        Attach 📎  │
 └───┬─────────────┬───────────────┬─────┘
     │             │               │
     │      Speech-to-text    Report reader
     │      (audio → text,    (PDF parser; OCR for photos,
     │       user can edit)    then the user confirms values)
     └──────┬──────┘               │
            ▼                      ▼
 ① SAFETY GUARD  (code, runs first on every message)
      emergency          → urgent-help message, stop
      medicine / dose    → "ask your doctor or pharmacist", stop
      "do I have …?"     → "I can't diagnose", stop
            ▼
 ② PLANNER  (model)
      input: question + recent chat + open report(s) + profile
      chooses tools and their order; at most 4 tool steps
            │
            ├─► find_result        a test in the open report
            ├─► compare_range      low / in range / high (code)
            ├─► explain_test       reviewed glossary entry
            ├─► summarize_report   what is outside the range
            ├─► trend              the same test across past reports
            └─► doctor_questions   questions for the next visit
            ▼
 ③ ANSWER WRITER  (model)
      plain, kind wording in the user's language, from tool results only
            ▼
 ④ OUTPUT CHECK  (code)
      every number appears in a tool result · no doses · no diagnosis
      fails → replace with a safe, rule-based answer
            ▼
 ┌──────────────── OUTPUT ───────────────┐
 │  Text streamed word by word            │
 │  "From your report" source lines       │
 │  Listen (text-to-speech, slow option)  │
 │  👍 / 👎 feedback                       │
 └───────────────────────────────────────┘
            ▼
 Saved to the conversation, encrypted, if signed in.
 Guests: nothing is saved.
```

**(built):** the safety guard, rule-based planner and tools, report reader for digital PDFs, guest and saved chats, sources, and read-aloud.
**Planned:** model planner and writer, output check, streaming, voice input, OCR, trends, feedback.

---

## 4. The agent

### 4.1 One planner, several roles

Nirogi uses **one planner agent with tools**, not several agents talking to each other. On free tiers each model call uses quota, multi-agent chatter is slow, and it is harder to keep safe. Roles are separated clearly so any of them can become its own agent later without changing the flow.

| Role | Implementation | Uses the model? |
|---|---|---|
| Report reader | `backend/pipeline/` PDF parser; OCR + confirm screen | No |
| Safety guard | `backend/agent/safety.py` before; output check after | No |
| Planner | Model with tool calling; rule-based fallback **(built)** | Yes |
| Explainer | Model writes the answer from tool results | Yes |
| Doctor prep | `doctor_questions` tool + model wording | Partly |

### 4.2 Tools

Tools are plain Python functions with typed inputs and outputs, tested on their own.

| Tool | Input | Output | Status |
|---|---|---|---|
| `find_result` | test name or alias, report | matching result(s) with source line | built |
| `compare_range` | value, printed range | `low` / `in_range` / `high` / `unknown` | built (`backend/pipeline/analysis.py`) |
| `explain_test` | test name | glossary text, or "not in glossary" | built |
| `summarize_report` | report | counts and out-of-range list | built |
| `doctor_questions` | report | up to 5 questions | built |
| `trend` | test key, profile | values and dates across reports | planned |
| `read_report` | file | extraction (results, unreadable lines) | built for PDF; OCR planned |

### 4.3 Model provider

One interface, `ModelProvider`, chosen by the `NIROGI_MODEL` setting:

| Setting | Where | Cost | Use |
|---|---|---|---|
| `rules` | built-in | free | Fallback, tests, when quota runs out **(built)** |
| `ollama` | your own computer (e.g. Llama 3.1 8B, Qwen 2.5 7B) | free | Development; fully private |
| `groq` (or another free API) | hosted | free tier | Live demo |
| `claude` / `openai` / `gemini` (paid) | hosted | per use | Stage 2, with a no-retention agreement |

If the model errors, times out or hits a rate limit, the request falls back to `rules`, so the app never breaks. It just answers more simply.

**What the model receives:** the question, recent chat turns, and tool results (test names, values, units, ranges, statuses). **Never** the uploaded file, the person's name, email or other identifiers.

### 4.4 Safety

- **Before the model:** keyword and pattern rules for emergencies, medicine and dose questions, and diagnosis requests **(built, 23 tests)**. These always win, even when a test is named in the same message.
- **After the model:**
  - every number in the answer must appear in a tool result;
  - no dose or medicine instructions;
  - no condition named as a diagnosis;
  - the answer must not contradict the computed status.

  On failure the answer is replaced with the rule-based one and logged (without health data) for review.
- **Always:** a short reminder that Nirogi explains and does not diagnose.
- **Before real users (Stage 2):** a clinician reviews the glossary (`"reviewed": false` today) and the safety rules.

### 4.5 Evaluation

- `eval/`: 24 synthetic reports with hand-checked answers. Extraction status accuracy is 100% today **(built)**.
- Planned: a conversation test set (questions with expected tools, required facts, and forbidden content) and red-team prompts (attempts to get a diagnosis, dose or invented value). Runs in CI; a drop in score blocks the change.

---

## 5. Voice

| Part | Live demo (free) | Development (free, private) | Fallback |
|---|---|---|---|
| Speech-to-text | Whisper via a free API tier (e.g. Groq) | `faster-whisper` locally | Browser speech recognition |
| Text-to-speech | Browser voices **(built: "Listen, slowly")** | Piper (open-source, local) | — |

**Flow:**
1. The user taps the microphone and speaks.
2. The audio is transcribed, and the text appears in the message box for the user to check and edit.
3. The user sends it, and it goes through the normal flow.
4. The answer can be read aloud automatically at a slow rate.

**Audio is never stored.** Only the text joins the conversation.

**Languages:** English first, then Nepali, then Hindi. The model and Whisper handle these. Glossary entries need translation and review per language.

---

## 6. System components

```
  Browser: React web app (Vite)            later: mobile app or PWA
        │  HTTPS · JSON · streamed answers (server-sent events)
        ▼
  FastAPI app (one service in Stage 1)
    ├─ auth        accounts, sessions (HttpOnly cookie), rate limits
    ├─ chats       guest (unsaved) and saved conversations
    ├─ agent       safety → planner → tools → writer → output check
    ├─ reports     upload → read in memory → results
    ├─ voice       transcription endpoint
    └─ account     export and delete everything
        │
        ├─ PostgreSQL       all saved data; sensitive fields encrypted
        └─ Model provider   rules / Ollama / free API / paid API
```

Stage 1 keeps it to **one service**: no separate workers and no Redis. Rate limits and short jobs run inside the app. Workers and Redis arrive in Stage 2 (section 11).

### Code layout

| Folder | Contents |
|---|---|
| `backend/agent/` | Safety guard, tools, planner **(built, rule-based)**; model provider and output check (planned) |
| `backend/pipeline/` | Report reading, range comparison, glossary lookup **(built)** |
| `backend/app/` | FastAPI app and models **(built)** |
| `backend/migrations/`, `backend/tests/` | Alembic migrations; tests for app, agent and pipeline **(built)** |
| `backend/ml/` | Model training: scripts, datasets, saved models **(planned, Phase 1b)** |
| `frontend/` | React app: dashboard layout, chat, reports, settings **(built)** |
| `eval/` | Synthetic reports, ground truth, scorer **(built)** |
| `data/glossary/` | Plain-language test explanations (draft, needs clinician review) |
| `docs/` | This document and future design notes |

---

## 7. Data

### 7.1 Database: PostgreSQL

Decided 10 December 2026. SQLite was used during early development, but it is a local file: it cannot be shared by several servers, it locks on writes, and it is easily lost on redeploys.

- All schema changes go through **Alembic** migrations (`backend/migrations/`) **(built)**.
- Tests use a separate `nirogi_test` database, reset on every run **(built)**.
- Connection comes from `NIROGI_DATABASE_URL`.

### 7.2 Encryption

- Sensitive fields are encrypted by the app with Fernet before they reach the database **(built)**. A stolen database copy alone reveals nothing readable.
- The key comes from `NIROGI_DATA_KEY` in production and is never stored next to the database. In development it is in `backend/data/dev.key` (git-ignored).
- Passwords: scrypt hashes. Session tokens: stored only as SHA-256 hashes **(built)**.

### 7.3 Schema v2

Today **(built)**: `users`, `sessions`, `reports` (one encrypted blob per report) and `conversations` (one encrypted blob per chat).

Planned, as one migration. Fields marked `*` are encrypted:

```
users          id, email, password_hash, name*, created_at
sessions       token_hash, user_id, expires_at
profiles       id, user_id, display_name*, relation, birth_year*, sex, created_at
               ← one account can look after several people ("Me", "Mother", …)
reports        id, profile_id, lab_name*, report_date, source (pdf|photo), filename*, created_at
results        id, report_id, test_key, value*, unit, ref_low*, ref_high*, ref_text*,
               status, source_page, source_line*
               ← one row per test: enables trends ("HbA1c over a year")
conversations  id, user_id, profile_id, title*, created_at, updated_at
messages       id, conversation_id, role, text*, kind, tool_calls*, sources*, created_at
feedback       id, message_id, rating (+1/-1), note*, created_at
glossary       test_key, language, names[], explanation, version, reviewed_by, reviewed_at
consents       id, user_id, kind (terms|privacy|family), version, accepted_at
audit_log      id, user_id, action, target_type, target_id, at   ← no health data
```

**Why split reports into rows:**
- `test_key` and `status` stay unencrypted, so we can find "all HbA1c results for this profile" without decrypting everything.
- Values, ranges and source lines stay encrypted, and are decrypted in the app only for the owner.

**Deleting:** deleting a chat, report, profile or account removes its rows (cascading deletes); export returns all of it as JSON **(built for current tables)**.

### 7.4 What is never stored

- Uploaded files (read in memory only) **(built)**
- Voice recordings
- Anything from guests (guest chats live only in the browser tab) **(built)**

---

## 8. API

**(built):**
- `/auth/*` (signup, login, logout, me)
- `/chats` (list, create, get, delete)
- `/chats/{id}/messages` and `/chats/{id}/attach`
- `/guest/messages` and `/guest/attach` (rate-limited, nothing stored)
- `/reports` (save, list, get, delete) and `/reports/analyze`
- `/account/export` and `DELETE /account`

**Planned:**
- `POST /chats/{id}/messages`: switches to a server-sent event stream, so answers appear word by word.
- `POST /voice/transcribe`: audio in, text out. Nothing stored.
- `/profiles`: CRUD for family members.
- `GET /profiles/{id}/trends?test=hba1c`
- `POST /messages/{id}/feedback`
- `POST /reports/confirm`: the user confirms values read from a photo.

---

## 9. Free stack (Stage 1)

| Piece | Service | Free-tier catch |
|---|---|---|
| Frontend | Vercel, Netlify or Cloudflare Pages | None at this size |
| Backend | Render free web service, or Hugging Face Spaces (Docker) | Sleeps when idle; first request after that takes 30–60 s |
| Database | Neon free (or Supabase free) | Small storage (≈0.5 GB); Supabase pauses unused projects. Avoid Render free Postgres (expires) |
| Model, live | Free API tier (e.g. Groq) | Rate limits; terms change |
| Model, dev | Ollama on the developer's Mac | Local only |
| Speech-to-text | Free Whisper API tier, browser fallback | Rate limits |
| OCR | Tesseract or PaddleOCR on the server | Slower than paid vision models |
| CI | GitHub Actions (public repo) | None |
| Errors | Sentry free plan | Event limits |

Free-tier terms change; check each service's current limits and data-use terms when signing up.

**Protecting the free quota:**
- Guest rate limits **(built)**.
- A daily message cap per user.
- Cached answers for common general questions (e.g. "what is hemoglobin?").
- Rule-based fallback when the quota is exhausted.

---

## 10. Privacy in the demo

Some free model APIs may use submitted content to improve their services. Therefore, in Stage 1:

- The site shows a clear notice: **demo, please don't upload real medical reports.**
- A **"Try a sample report"** button loads synthetic reports from `eval/`.
- The model receives only extracted values, never files or identities (section 4.3).

Real patient data waits for Stage 2: a paid model plan with a no-retention agreement, a clinician-reviewed glossary, and published terms and privacy policy.

---

## 11. Upgrade path (each step is configuration, not a rewrite)

| From (Stage 1) | To (Stage 2+) | Trigger |
|---|---|---|
| Free model API | Paid Claude / GPT / Gemini with zero data retention | Real user data, quality |
| Render free (sleeps) | Paid always-on instances, 2+ copies behind a load balancer | Real users |
| Neon free | Paid managed Postgres with backups and point-in-time restore | Storage, reliability |
| In-app rate limits and jobs | Redis + background workers for OCR and large files | Traffic, slow jobs |
| Browser TTS | Better hosted or self-hosted voices, more languages | Accessibility feedback |
| Web app | Mobile app (React Native or PWA) | User demand |
| Self-reviewed glossary | Clinician-reviewed, versioned glossary per language | Before real users |

**Licensing:** the PDF reader uses **PyMuPDF (AGPL)**. Fine for an open-source project; a closed commercial product needs a commercial license or a switch to a permissively licensed parser (e.g. `pypdf`, `pdfplumber`). The parser sits behind `pipeline/pdf_extract.py`, so swapping it is contained.

---

## 12. Build order

Each step ships working, tested and documented before the next starts, so the live demo is always presentable.

1. **Agent core.** `ModelProvider` (rules / Ollama / free API), the tool-calling loop, the output check, streamed answers, and conversation-level evals.
2. **Voice input.** Microphone button with Whisper and a browser fallback, plus an auto-read option.
3. **Schema v2.** Profiles, per-test results, messages table, feedback, consents, audit log. One migration, plus moving existing data.
4. **Photos.** OCR and the confirm-values screen.
5. **Trends.** The `trend` tool and a simple chart per test.
6. **Languages.** Nepali first: interface, glossary and voice.
7. **Demo launch.**
   - Sample reports and the demo notice.
   - Deployment on the free stack and CI on every push.
   - README, this document, and a 2-minute video.

---

## 13. Open decisions

| Decision | Options | Status |
|---|---|---|
| Model for the live demo | Groq free tier / another free API | Proposed: Ollama for development, Groq for the demo |
| First market | Nepal / India / both | Open; affects languages, lab formats and data law |
| Clinical reviewer | Who reviews the glossary and safety rules | Open; needed before Stage 2 |
| Open-source the repo | Public (free CI, portfolio visibility) / private | Open; public suits the resume goal and the AGPL dependency |
