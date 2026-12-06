import sys
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

# Make the repo root importable so the API can use the pipeline package.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from pipeline.glossary import explain  # noqa: E402
from pipeline.pdf_extract import extract_pdf_bytes  # noqa: E402

MAX_UPLOAD_BYTES = 10 * 1024 * 1024

app = FastAPI(title="Nirogi API", version="0.1.0")

# Local development only. Tighten before any public deployment.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "nirogi-api"}


@app.post("/reports")
def analyze_report(file: UploadFile = File(...)) -> dict:
    """Read lab results from an uploaded report.

    The file is processed in memory and is not stored.
    PDFs with a text layer are read now. Photos and scans return needs_ocr
    until OCR is built.
    """
    data = file.file.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "That file is too large. The limit is 10 MB.")
    if not data:
        raise HTTPException(422, "That file is empty.")

    filename = file.filename or "report"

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
