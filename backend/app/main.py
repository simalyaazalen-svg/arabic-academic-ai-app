import os
import time
import uuid
from dataclasses import dataclass

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, Response

from app.schemas import ProcessRequest, ProcessResponse
from app.services.ai import process_with_ai
from app.services.documents import generate_outputs

load_dotenv()

app = FastAPI(
    title="Arabic Academic AI Document Formatter",
    description="API pour corriger, structurer et exporter des textes arabes en PDF/DOCX.",
    version="1.0.0",
)

origins_raw = os.getenv("BACKEND_CORS_ORIGINS", "http://localhost:3000")
origins = [origin.strip() for origin in origins_raw.split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@dataclass
class GeneratedFile:
    created_at: float
    title: str
    html: str
    pdf: bytes
    docx: bytes


STORE: dict[str, GeneratedFile] = {}
TTL_SECONDS = int(os.getenv("FILE_TTL_SECONDS", "3600"))


def _cleanup_expired() -> None:
    now = time.time()
    expired_ids = [job_id for job_id, item in STORE.items() if now - item.created_at > TTL_SECONDS]
    for job_id in expired_ids:
        STORE.pop(job_id, None)


def _filename(title: str, extension: str) -> str:
    safe_title = "".join(ch for ch in title if ch.isalnum() or ch in (" ", "-", "_"))
    safe_title = "_".join(safe_title.split())[:80] or "arabic_document"
    return f"{safe_title}.{extension}"


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/process", response_model=ProcessResponse)
def process_document(payload: ProcessRequest) -> ProcessResponse:
    _cleanup_expired()
    try:
        processed = process_with_ai(payload.text)
        html, pdf, docx = generate_outputs(processed)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Erreur de traitement: {exc}") from exc

    job_id = str(uuid.uuid4())
    STORE[job_id] = GeneratedFile(
        created_at=time.time(),
        title=processed.title,
        html=html,
        pdf=pdf,
        docx=docx,
    )

    return ProcessResponse(
        job_id=job_id,
        title=processed.title,
        html=html,
        pdf_url=f"/api/download/{job_id}/pdf",
        docx_url=f"/api/download/{job_id}/docx",
    )


@app.get("/api/preview/{job_id}")
def preview(job_id: str) -> HTMLResponse:
    _cleanup_expired()
    item = STORE.get(job_id)
    if not item:
        raise HTTPException(status_code=404, detail="Document introuvable ou expiré.")
    return HTMLResponse(item.html)


@app.get("/api/download/{job_id}/pdf")
def download_pdf(job_id: str) -> Response:
    _cleanup_expired()
    item = STORE.get(job_id)
    if not item:
        raise HTTPException(status_code=404, detail="Document introuvable ou expiré.")
    headers = {"Content-Disposition": f'attachment; filename="{_filename(item.title, "pdf")}"'}
    return Response(item.pdf, media_type="application/pdf", headers=headers)


@app.get("/api/download/{job_id}/docx")
def download_docx(job_id: str) -> Response:
    _cleanup_expired()
    item = STORE.get(job_id)
    if not item:
        raise HTTPException(status_code=404, detail="Document introuvable ou expiré.")
    headers = {"Content-Disposition": f'attachment; filename="{_filename(item.title, "docx")}"'}
    return Response(
        item.docx,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers=headers,
    )
