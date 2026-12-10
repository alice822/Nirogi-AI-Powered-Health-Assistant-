"""Conversations with the Nirogi agent, saved per user and encrypted at rest."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from agent.core import describe_report, respond

from .auth import current_user
from .db import get_db
from .models import ConversationRow, User, utcnow
from .reports import analyze_upload
from .security import decrypt_json, encrypt_json

router = APIRouter(prefix="/chats", tags=["chats"])

MAX_MESSAGES = 200


class MessageIn(BaseModel):
    text: str = Field(min_length=1, max_length=2000)


def _iso(dt) -> str:
    return dt.isoformat() + "Z"


def _msg(role: str, text: str, **extra) -> dict:
    return {"id": str(uuid.uuid4()), "role": role, "text": text, "createdAt": _iso(utcnow()), **extra}


def _owned(db: Session, user: User, chat_id: str) -> ConversationRow:
    row = db.get(ConversationRow, chat_id)
    if not row or row.user_id != user.id:
        raise HTTPException(404, "Chat not found.")
    return row


def _latest_report(messages: list[dict]) -> dict | None:
    for m in reversed(messages):
        if m.get("report"):
            return m["report"]
    return None


def _append(db: Session, row: ConversationRow, new: list[dict], title_hint: str) -> list[dict]:
    payload = decrypt_json(row.payload)
    if len(payload["messages"]) + len(new) > MAX_MESSAGES:
        raise HTTPException(409, "This chat is full. Please start a new chat.")
    if not payload["title"]:
        payload["title"] = title_hint[:60].strip() or "New chat"
    payload["messages"].extend(new)
    row.payload = encrypt_json(payload)
    row.updated_at = utcnow()
    db.commit()
    return new


@router.get("")
def list_chats(user: User = Depends(current_user), db: Session = Depends(get_db)) -> list[dict]:
    rows = db.scalars(
        select(ConversationRow).where(ConversationRow.user_id == user.id).order_by(ConversationRow.updated_at.desc())
    ).all()
    out = []
    for r in rows:
        p = decrypt_json(r.payload)
        out.append({"id": r.id, "title": p["title"] or "New chat", "updatedAt": _iso(r.updated_at)})
    return out


@router.post("")
def create_chat(user: User = Depends(current_user), db: Session = Depends(get_db)) -> dict:
    row = ConversationRow(id=str(uuid.uuid4()), user_id=user.id, payload=encrypt_json({"title": "", "messages": []}))
    db.add(row)
    db.commit()
    return {"id": row.id, "title": "New chat", "messages": []}


@router.get("/{chat_id}")
def get_chat(chat_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)) -> dict:
    p = decrypt_json(_owned(db, user, chat_id).payload)
    return {"id": chat_id, "title": p["title"] or "New chat", "messages": p["messages"]}


@router.delete("/{chat_id}", status_code=204)
def delete_chat(chat_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)) -> Response:
    db.delete(_owned(db, user, chat_id))
    db.commit()
    return Response(status_code=204)


@router.post("/{chat_id}/messages")
def send_message(chat_id: str, body: MessageIn, user: User = Depends(current_user), db: Session = Depends(get_db)) -> dict:
    row = _owned(db, user, chat_id)
    messages = decrypt_json(row.payload)["messages"]
    text = body.text.strip()
    if not text:
        raise HTTPException(422, "Please type a message.")
    reply = respond(text, _latest_report(messages))
    new = [
        _msg("user", text),
        _msg("assistant", reply.text, kind=reply.kind, sources=reply.sources),
    ]
    return {"messages": _append(db, row, new, text)}


@router.post("/{chat_id}/attach")
def attach_report(chat_id: str, file: UploadFile = File(...), user: User = Depends(current_user),
                  db: Session = Depends(get_db)) -> dict:
    """Read an attached report into the chat. The file itself is not stored; its extracted results are."""
    row = _owned(db, user, chat_id)
    analysis = analyze_upload(file)
    user_msg = _msg("user", "", attachment={"filename": analysis["filename"]})
    has_results = bool(analysis["results"])
    bot_msg = _msg(
        "assistant", describe_report(analysis), kind="report" if has_results else "text",
        **({"report": analysis} if has_results else {}),
    )
    return {"messages": _append(db, row, [user_msg, bot_msg], analysis["filename"])}
