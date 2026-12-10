from __future__ import annotations

import uuid
from typing import Literal

from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from pipeline.glossary import explain
from pipeline.pdf_extract import extract_pdf_bytes

from .auth import current_user
from .config import MAX_UPLOAD_BYTES
from .db import get_db
from .models import ReportRow, User
from .security import decrypt_json, encrypt_json

router = APIRouter(tags=["reports"])


# ---------- analysing an upload (nothing is stored) ----------

@router.post("/reports/analyze")
def analyze_report(file: UploadFile = File(...), user: User = Depends(current_user)) -> dict:
    """Read lab results from an uploaded report. The file is processed in memory and not stored."""
    return analyze_upload(file)


def analyze_upload(file: UploadFile) -> dict:
    """Read an uploaded file into an analysis dict. Raises HTTPException for bad files."""
    data = file.file.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "That file is too large. The limit is 10 MB.")
    if not data:
        raise HTTPException(422, "That file is empty.")

    filename = (file.filename or "report")[:200]

    if not data.startswith(b"%PDF"):
        if (file.content_type or "").startswith("image/"):
            return {"filename": filename, "needs_ocr": True, "needs_review": [], "results": []}
        raise HTTPException(415, "Please upload a PDF or a photo of your report.")

    try:
        extraction = extract_pdf_bytes(data)
    except ValueError:
        raise HTTPException(422, "We could not open that PDF. It may be damaged or password protected.")

    results = []
    for r in extraction.results:
        item = r.model_dump(exclude={"source": {"bbox"}})
        item["about"] = explain(r.name)
        results.append(item)
    return {
        "filename": filename,
        "needs_ocr": extraction.needs_ocr,
        "needs_review": extraction.needs_review,
        "results": results,
    }


# ---------- saving, listing, deleting ----------

class SourceIn(BaseModel):
    page: int
    text: str = Field(max_length=500)


class ResultIn(BaseModel):
    name: str = Field(max_length=200)
    value: float
    unit: str = Field(max_length=40)
    ref_low: float | None = None
    ref_high: float | None = None
    ref_text: str | None = Field(default=None, max_length=60)
    status: Literal["low", "high", "in_range", "unknown"]
    about: str | None = Field(default=None, max_length=1000)
    source: SourceIn | None = None


class SaveIn(BaseModel):
    filename: str = Field(max_length=200)
    needs_ocr: bool = False
    needs_review: list[str] = Field(default_factory=list, max_length=100)
    results: list[ResultIn] = Field(max_length=300)


def _summary(payload: dict) -> dict:
    results = payload["results"]
    return {
        "total": len(results),
        "outside": sum(1 for r in results if r["status"] in ("low", "high")),
    }


def _item(row: ReportRow, full: bool) -> dict:
    payload = decrypt_json(row.payload)
    out = {
        "id": row.id,
        "savedAt": row.created_at.isoformat() + "Z",
        "filename": payload["filename"],
        **_summary(payload),
    }
    if full:
        out.update(payload)
    return out


def _get_owned(db: Session, user: User, report_id: str) -> ReportRow:
    row = db.get(ReportRow, report_id)
    if not row or row.user_id != user.id:
        raise HTTPException(404, "Report not found.")
    return row


@router.post("/reports")
def save_report(body: SaveIn, user: User = Depends(current_user), db: Session = Depends(get_db)) -> dict:
    row = ReportRow(id=str(uuid.uuid4()), user_id=user.id, payload=encrypt_json(body.model_dump()))
    db.add(row)
    db.commit()
    return _item(row, full=True)


@router.get("/reports")
def list_reports(user: User = Depends(current_user), db: Session = Depends(get_db)) -> list[dict]:
    rows = db.scalars(
        select(ReportRow).where(ReportRow.user_id == user.id).order_by(ReportRow.created_at.desc())
    ).all()
    return [_item(r, full=False) for r in rows]


@router.get("/reports/{report_id}")
def get_report(report_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)) -> dict:
    return _item(_get_owned(db, user, report_id), full=True)


@router.delete("/reports/{report_id}", status_code=204)
def delete_report(report_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)) -> Response:
    db.delete(_get_owned(db, user, report_id))
    db.commit()
    return Response(status_code=204)


# ---------- the user's own data ----------

account = APIRouter(prefix="/account", tags=["account"])


@account.get("/export")
def export_data(user: User = Depends(current_user), db: Session = Depends(get_db)) -> dict:
    from .models import ConversationRow

    rows = db.scalars(select(ReportRow).where(ReportRow.user_id == user.id)).all()
    chats = db.scalars(select(ConversationRow).where(ConversationRow.user_id == user.id)).all()
    return {
        "account": {"email": user.email, "name": user.name, "created_at": user.created_at.isoformat() + "Z"},
        "reports": [_item(r, full=True) for r in rows],
        "chats": [{"id": c.id, **decrypt_json(c.payload)} for c in chats],
    }


@account.delete("", status_code=204)
def delete_account(user: User = Depends(current_user), db: Session = Depends(get_db)) -> Response:
    """Permanently delete the account, its sessions and every saved report."""
    from .models import ConversationRow, SessionRow

    for model in (ReportRow, ConversationRow, SessionRow):
        for row in db.scalars(select(model).where(model.user_id == user.id)).all():
            db.delete(row)
    db.delete(user)
    db.commit()
    response = Response(status_code=204)
    response.delete_cookie("nirogi_session", path="/")
    return response
