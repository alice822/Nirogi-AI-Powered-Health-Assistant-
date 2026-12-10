"""Chat without an account. Nothing is stored: the browser keeps the conversation
and sends back the report (if any) with each question."""
from __future__ import annotations

import time
import uuid
from collections import defaultdict, deque

from fastapi import APIRouter, File, HTTPException, Request, UploadFile
from pydantic import BaseModel, Field

from agent.core import describe_report, respond

from .models import utcnow
from .reports import SaveIn, analyze_upload

router = APIRouter(prefix="/guest", tags=["guest"])

# Per-process limits (replace with a shared store when deployed).
LIMITS = {"message": (40, 10 * 60), "attach": (10, 60 * 60)}
_hits: dict[str, deque[float]] = defaultdict(deque)


def _limit(request: Request, kind: str) -> None:
    max_hits, window = LIMITS[kind]
    key = f"{kind}|{request.client.host if request.client else '?'}"
    now = time.monotonic()
    q = _hits[key]
    while q and now - q[0] > window:
        q.popleft()
    if len(q) >= max_hits:
        raise HTTPException(429, "You've sent a lot of messages. Please wait a little, or sign in to keep going.")
    q.append(now)


def _msg(role: str, text: str, **extra) -> dict:
    return {"id": str(uuid.uuid4()), "role": role, "text": text, "createdAt": utcnow().isoformat() + "Z", **extra}


class GuestMessageIn(BaseModel):
    text: str = Field(min_length=1, max_length=2000)
    report: SaveIn | None = None


@router.post("/messages")
def guest_message(body: GuestMessageIn, request: Request) -> dict:
    _limit(request, "message")
    text = body.text.strip()
    if not text:
        raise HTTPException(422, "Please type a message.")
    reply = respond(text, body.report.model_dump() if body.report else None)
    return {"messages": [_msg("user", text), _msg("assistant", reply.text, kind=reply.kind, sources=reply.sources)]}


@router.post("/attach")
def guest_attach(request: Request, file: UploadFile = File(...)) -> dict:
    """Read a report in memory. Neither the file nor its results are stored."""
    _limit(request, "attach")
    analysis = analyze_upload(file)
    has_results = bool(analysis["results"])
    return {"messages": [
        _msg("user", "", attachment={"filename": analysis["filename"]}),
        _msg("assistant", describe_report(analysis), kind="report" if has_results else "text",
             **({"report": analysis} if has_results else {})),
    ]}
