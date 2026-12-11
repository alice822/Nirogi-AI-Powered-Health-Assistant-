from __future__ import annotations

import re
import time
from collections import defaultdict, deque
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import IS_PRODUCTION, SESSION_COOKIE, SESSION_DAYS
from .db import get_db
from .models import SessionRow, User, utcnow
from .security import DUMMY_HASH, hash_password, new_session_token, token_digest, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class SignupIn(BaseModel):
    email: str = Field(max_length=254)
    name: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=8, max_length=200)


class LoginIn(BaseModel):
    email: str = Field(max_length=254)
    password: str = Field(max_length=200)


def user_json(u: User) -> dict:
    return {"id": u.id, "email": u.email, "name": u.name}


# --- very small login rate limit (per process; replace with a shared store when deployed) ---
_attempts: dict[str, deque[float]] = defaultdict(deque)
_WINDOW, _MAX = 15 * 60, 8


def _check_rate(key: str) -> None:
    now = time.monotonic()
    q = _attempts[key]
    while q and now - q[0] > _WINDOW:
        q.popleft()
    if len(q) >= _MAX:
        raise HTTPException(429, "Too many attempts. Please wait a few minutes and try again.")


def _record_failure(key: str) -> None:
    _attempts[key].append(time.monotonic())


def _start_session(db: Session, user: User, response: Response) -> None:
    token = new_session_token()
    db.add(SessionRow(token_hash=token_digest(token), user_id=user.id,
                      expires_at=utcnow() + timedelta(days=SESSION_DAYS)))
    db.commit()
    response.set_cookie(
        SESSION_COOKIE, token, max_age=SESSION_DAYS * 86400,
        httponly=True, samesite="lax", secure=IS_PRODUCTION, path="/",
    )


def current_user(request: Request, db: Session = Depends(get_db)) -> User:
    token = request.cookies.get(SESSION_COOKIE)
    if token:
        row = db.get(SessionRow, token_digest(token))
        if row and row.expires_at > utcnow():
            user = db.get(User, row.user_id)
            if user:
                return user
    raise HTTPException(401, "Please sign in.")


@router.post("/signup")
def signup(body: SignupIn, response: Response, db: Session = Depends(get_db)) -> dict:
    email = body.email.strip().lower()
    if not EMAIL_RE.match(email):
        raise HTTPException(422, "Please enter a valid email address.")
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "An account with that email already exists. Try signing in.")
    user = User(email=email, name=body.name.strip(), password_hash=hash_password(body.password))
    db.add(user)
    db.commit()
    _start_session(db, user, response)
    return user_json(user)


@router.post("/login")
def login(body: LoginIn, request: Request, response: Response, db: Session = Depends(get_db)) -> dict:
    email = body.email.strip().lower()
    key = f"{request.client.host if request.client else '?'}|{email}"
    _check_rate(key)
    user = db.scalar(select(User).where(User.email == email))
    ok = verify_password(body.password, user.password_hash if user else DUMMY_HASH)
    if not user or not ok:
        _record_failure(key)
        raise HTTPException(401, "That email and password do not match.")
    _attempts.pop(key, None)
    _start_session(db, user, response)
    return user_json(user)


@router.post("/logout")
def logout(request: Request, response: Response, db: Session = Depends(get_db)) -> dict:
    token = request.cookies.get(SESSION_COOKIE)
    if token:
        row = db.get(SessionRow, token_digest(token))
        if row:
            db.delete(row)
            db.commit()
    response.delete_cookie(SESSION_COOKIE, path="/")
    return {"ok": True}


@router.get("/me")
def me(user: User = Depends(current_user)) -> dict:
    return user_json(user)
