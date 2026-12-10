from pathlib import Path

from sqlalchemy import func, select

SAMPLE = Path(__file__).resolve().parents[2] / "eval" / "samples" / "pdf" / "r01_cbc_table.pdf"


def test_guest_can_ask_without_account(client):
    r = client.post("/guest/messages", json={"text": "what is hemoglobin"})
    assert r.status_code == 200
    user, bot = r.json()["messages"]
    assert user["text"] == "what is hemoglobin" and "oxygen" in bot["text"].lower()


def test_guest_safety_applies(client):
    bot = client.post("/guest/messages", json={"text": "can I double my insulin dose"}).json()["messages"][1]
    assert bot["kind"] == "medication"


def test_guest_attach_then_ask_with_report(client):
    r = client.post("/guest/attach", files={"file": ("cbc.pdf", SAMPLE.read_bytes(), "application/pdf")})
    assert r.status_code == 200
    report = r.json()["messages"][1]["report"]
    assert len(report["results"]) == 7

    bot = client.post("/guest/messages", json={"text": "what is my hemoglobin", "report": report}).json()["messages"][1]
    assert "12.5" in bot["text"] and bot["sources"]


def test_guest_stores_nothing(client):
    from app.db import SessionLocal
    from app.models import ConversationRow, ReportRow

    def counts():
        with SessionLocal() as db:
            return [db.scalar(select(func.count()).select_from(m)) for m in (ConversationRow, ReportRow)]

    before = counts()
    client.post("/guest/messages", json={"text": "hello"})
    client.post("/guest/attach", files={"file": ("cbc.pdf", SAMPLE.read_bytes(), "application/pdf")})
    assert counts() == before


def test_guest_bad_input(client):
    assert client.post("/guest/messages", json={"text": ""}).status_code == 422
    assert client.post("/guest/messages", json={"text": "hi", "report": {"filename": "x", "results": [{"name": "A"}]}}).status_code == 422
    assert client.post("/guest/attach", files={"file": ("x.txt", b"hello", "text/plain")}).status_code == 415


def test_guest_rate_limit(client, monkeypatch):
    from app import guest

    monkeypatch.setitem(guest.LIMITS, "message", (3, 600))
    guest._hits.clear()
    codes = [client.post("/guest/messages", json={"text": "hi"}).status_code for _ in range(4)]
    assert codes == [200, 200, 200, 429]
    guest._hits.clear()
