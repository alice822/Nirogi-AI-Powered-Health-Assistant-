from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
SAMPLE = Path(__file__).resolve().parents[2] / "eval" / "samples" / "pdf" / "r01_cbc_table.pdf"


def test_upload_pdf_returns_results_with_explanations():
    r = client.post("/reports", files={"file": ("r.pdf", SAMPLE.read_bytes(), "application/pdf")})
    assert r.status_code == 200
    body = r.json()
    assert body["needs_ocr"] is False and body["needs_review"] == []
    assert len(body["results"]) == 7
    hb = next(x for x in body["results"] if x["name"] == "Hemoglobin")
    assert hb["status"] in ("low", "high", "in_range")
    assert hb["about"] and "oxygen" in hb["about"]
    assert hb["source"]["text"].startswith("Hemoglobin")


def test_photo_is_accepted_but_flagged_for_ocr():
    r = client.post("/reports", files={"file": ("p.jpg", b"\xff\xd8\xff fake", "image/jpeg")})
    assert r.status_code == 200 and r.json()["needs_ocr"] is True


def test_rejects_other_files():
    r = client.post("/reports", files={"file": ("x.txt", b"hello", "text/plain")})
    assert r.status_code == 415


def test_rejects_empty_and_broken_pdf():
    assert client.post("/reports", files={"file": ("e.pdf", b"", "application/pdf")}).status_code == 422
    assert client.post("/reports", files={"file": ("b.pdf", b"%PDF-1.4 garbage", "application/pdf")}).status_code == 422
