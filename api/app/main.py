import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Make the repo root importable so the API can use the pipeline package.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from . import auth, reports  # noqa: E402
from .db import init_db  # noqa: E402


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="Nirogi API", version="0.2.0", lifespan=lifespan)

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


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "nirogi-api"}
