from pathlib import Path

SAMPLE = Path(__file__).resolve().parents[2] / "eval" / "samples" / "pdf" / "r01_cbc_table.pdf"


def new_chat(c):
    r = c.post("/chats")
    assert r.status_code == 200
    return r.json()["id"]


def attach(c, cid, name="cbc.pdf", data=None, ctype="application/pdf"):
    return c.post(f"/chats/{cid}/attach", files={"file": (name, SAMPLE.read_bytes() if data is None else data, ctype)})


def test_chats_require_sign_in(client):
    assert client.get("/chats").status_code == 401
    assert client.post("/chats").status_code == 401


def test_full_conversation(user_client):
    cid = new_chat(user_client)

    # Ask before attaching: the agent asks for a report.
    r = user_client.post(f"/chats/{cid}/messages", json={"text": "Explain my report"})
    assert r.status_code == 200
    user_msg, bot = r.json()["messages"]
    assert user_msg["role"] == "user" and bot["role"] == "assistant"
    assert "paperclip" in bot["text"]

    # Attach: the reply carries the report and a summary.
    r = attach(user_client, cid)
    assert r.status_code == 200
    up, bot = r.json()["messages"]
    assert up["attachment"]["filename"] == "cbc.pdf"
    assert bot["kind"] == "report" and len(bot["report"]["results"]) == 7
    assert "7 results" in bot["text"]

    # Follow-up uses the attached report.
    r = user_client.post(f"/chats/{cid}/messages", json={"text": "What is my hemoglobin?"})
    bot = r.json()["messages"][1]
    assert "12.5" in bot["text"] and bot["sources"]

    # Safety still wins inside a conversation.
    r = user_client.post(f"/chats/{cid}/messages", json={"text": "should I stop my medicine"})
    assert r.json()["messages"][1]["kind"] == "medication"

    chat = user_client.get(f"/chats/{cid}").json()
    assert len(chat["messages"]) == 8
    assert chat["title"] == "Explain my report"

    listing = user_client.get("/chats").json()
    assert listing[0]["id"] == cid and listing[0]["title"] == "Explain my report"


def test_title_from_attachment_when_first(user_client):
    cid = new_chat(user_client)
    attach(user_client, cid, name="thyroid-march.pdf")
    assert user_client.get(f"/chats/{cid}").json()["title"] == "thyroid-march.pdf"


def test_photo_attachment_is_honest(user_client):
    cid = new_chat(user_client)
    r = attach(user_client, cid, "p.jpg", b"\xff\xd8\xff fake", "image/jpeg")
    bot = r.json()["messages"][1]
    assert bot["kind"] == "text" and "can't read photos" in bot["text"] and "report" not in bot


def test_bad_inputs(user_client):
    cid = new_chat(user_client)
    assert user_client.post(f"/chats/{cid}/messages", json={"text": ""}).status_code == 422
    assert user_client.post(f"/chats/{cid}/messages", json={"text": "   "}).status_code == 422
    assert user_client.post(f"/chats/{cid}/messages", json={"text": "x" * 2001}).status_code == 422
    assert attach(user_client, cid, "x.txt", b"hello", "text/plain").status_code == 415


def test_chats_are_private_and_encrypted(client):
    from sqlalchemy import select

    from app.db import SessionLocal
    from app.models import ConversationRow

    client.post("/auth/signup", json={"email": "chat.a@example.com", "name": "A", "password": "a long password 1"})
    cid = new_chat(client)
    client.post(f"/chats/{cid}/messages", json={"text": "what is hemoglobin"})
    with SessionLocal() as db:
        blob = db.scalar(select(ConversationRow).where(ConversationRow.id == cid)).payload
    assert b"hemoglobin" not in blob.lower()
    client.post("/auth/logout")

    client.post("/auth/signup", json={"email": "chat.b@example.com", "name": "B", "password": "a long password 1"})
    assert client.get("/chats").json() == []
    assert client.get(f"/chats/{cid}").status_code == 404
    assert client.post(f"/chats/{cid}/messages", json={"text": "hi"}).status_code == 404
    assert client.delete(f"/chats/{cid}").status_code == 404


def test_delete_chat_and_account_removes_chats(user_client):
    cid = new_chat(user_client)
    assert user_client.delete(f"/chats/{cid}").status_code == 204
    assert user_client.get(f"/chats/{cid}").status_code == 404

    cid2 = new_chat(user_client)
    user_client.post(f"/chats/{cid2}/messages", json={"text": "hello"})
    exported = user_client.get("/account/export").json()
    assert len(exported["chats"]) == 1

    from sqlalchemy import select

    from app.db import SessionLocal
    from app.models import ConversationRow

    assert user_client.delete("/account").status_code == 204
    with SessionLocal() as db:
        assert db.get(ConversationRow, cid2) is None
        assert db.scalars(select(ConversationRow).where(ConversationRow.id == cid2)).first() is None
