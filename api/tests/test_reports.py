from pathlib import Path

SAMPLE = Path(__file__).resolve().parents[2] / "eval" / "samples" / "pdf" / "r01_cbc_table.pdf"


def analyze(c, name="r.pdf", data=None, ctype="application/pdf"):
    return c.post("/reports/analyze", files={"file": (name, SAMPLE.read_bytes() if data is None else data, ctype)})


def test_analyze_requires_sign_in(client):
    assert analyze(client).status_code == 401


def test_analyze_returns_results_with_explanations(user_client):
    r = analyze(user_client)
    assert r.status_code == 200
    body = r.json()
    assert body["needs_ocr"] is False and body["needs_review"] == []
    assert len(body["results"]) == 7
    hb = next(x for x in body["results"] if x["name"] == "Hemoglobin")
    assert hb["about"] and "oxygen" in hb["about"]
    assert hb["source"]["text"].startswith("Hemoglobin")


def test_photo_is_flagged_for_ocr(user_client):
    r = analyze(user_client, "p.jpg", b"\xff\xd8\xff fake", "image/jpeg")
    assert r.status_code == 200 and r.json()["needs_ocr"] is True


def test_rejects_other_empty_and_broken_files(user_client):
    assert analyze(user_client, "x.txt", b"hello", "text/plain").status_code == 415
    assert analyze(user_client, "e.pdf", b"", "application/pdf").status_code == 422
    assert analyze(user_client, "b.pdf", b"%PDF-1.4 garbage", "application/pdf").status_code == 422


def test_save_list_open_delete_roundtrip(user_client):
    analysis = analyze(user_client, "my-report.pdf").json()
    saved = user_client.post("/reports", json=analysis)
    assert saved.status_code == 200
    rid = saved.json()["id"]

    listing = user_client.get("/reports").json()
    assert [r["id"] for r in listing] == [rid]
    assert listing[0]["filename"] == "my-report.pdf" and listing[0]["total"] == 7 and listing[0]["outside"] == 5

    full = user_client.get(f"/reports/{rid}").json()
    assert len(full["results"]) == 7

    assert user_client.delete(f"/reports/{rid}").status_code == 204
    assert user_client.get("/reports").json() == []
    assert user_client.get(f"/reports/{rid}").status_code == 404


def test_reports_are_encrypted_at_rest(user_client):
    from sqlalchemy import select

    from app.db import SessionLocal
    from app.models import ReportRow

    analysis = analyze(user_client, "secret-patient-name.pdf").json()
    rid = user_client.post("/reports", json=analysis).json()["id"]
    with SessionLocal() as db:
        blob = db.scalar(select(ReportRow).where(ReportRow.id == rid)).payload
    assert b"secret-patient-name" not in blob and b"Hemoglobin" not in blob


def test_users_cannot_see_each_others_reports(client):
    def signup(email):
        r = client.post("/auth/signup", json={"email": email, "name": "U", "password": "a long password 1"})
        assert r.status_code == 200

    signup("alice.iso@example.com")
    rid = client.post("/reports", json=analyze(client).json()).json()["id"]
    client.post("/auth/logout")

    signup("bob.iso@example.com")
    assert client.get("/reports").json() == []
    assert client.get(f"/reports/{rid}").status_code == 404
    assert client.delete(f"/reports/{rid}").status_code == 404


def test_save_rejects_bad_status(user_client):
    bad = {"filename": "x", "results": [{"name": "A", "value": 1, "unit": "u", "status": "scary"}]}
    assert user_client.post("/reports", json=bad).status_code == 422


def test_export_and_delete_account(user_client):
    user_client.post("/reports", json=analyze(user_client).json())
    exported = user_client.get("/account/export").json()
    assert len(exported["reports"]) == 1 and exported["account"]["email"].endswith("@example.com")

    assert user_client.delete("/account").status_code == 204
    assert user_client.get("/auth/me").status_code == 401
