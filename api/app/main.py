import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Make the repo root importable so the API can use the pipeline package.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from . import auth, chats, guest, reports  # noqa: E402
from .db import load_models  # noqa: E402

load_models()


app = FastAPI(title="Nirogi API", version="0.2.0")

# Local development only. The web app normally calls through its own proxy, so
# cross-origin calls are rarely needed. Tighten before any public deployment.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(reports.router)
app.include_router(reports.account)
app.include_router(chats.router)
app.include_router(guest.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "nirogi-api"}
