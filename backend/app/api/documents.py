from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone
import shutil
from fastapi import APIRouter, File, HTTPException, UploadFile, Request
from ..core.config import UPLOAD_DIR, MAX_UPLOAD_BYTES
from ..services.document_loader import extract_document
from ..services.chunking import chunk_pages

router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.post("/upload")
async def upload_document(request: Request, file: UploadFile = File(...)):
    filename = Path(file.filename or "").name
    extension = Path(filename).suffix.lower()
    if extension not in {".pdf", ".docx"}:
        raise HTTPException(400, "Only PDF and DOCX files are supported")
    document_id = str(uuid4())
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    destination = UPLOAD_DIR / f"{document_id}{extension}"
    total = 0
    try:
        with destination.open("wb") as output:
            while data := await file.read(1024 * 1024):
                total += len(data)
                if total > MAX_UPLOAD_BYTES:
                    raise HTTPException(413, "File exceeds the 25 MB limit")
                output.write(data)
        if not total:
            raise HTTPException(400, "Uploaded file is empty")
        pages = extract_document(destination, extension)
        chunks = chunk_pages(pages, document_id, filename)
        if not chunks:
            raise HTTPException(422, "No readable text found in this document")
        state = request.app.state.rag
        state.add_document({"document_id": document_id, "filename": filename,
                            "content_type": file.content_type or "application/octet-stream",
                            "size_bytes": total, "chunk_count": len(chunks),
                            "created_at": datetime.now(timezone.utc).isoformat()}, chunks)
        return state.store.documents[document_id]
    except HTTPException:
        destination.unlink(missing_ok=True)
        raise
    except Exception as exc:
        destination.unlink(missing_ok=True)
        raise HTTPException(422, f"Could not process document: {exc}") from exc


@router.get("")
def list_documents(request: Request):
    return list(request.app.state.rag.store.documents.values())


@router.delete("/{document_id}")
def delete_document(document_id: str, request: Request):
    state = request.app.state.rag
    if document_id not in state.store.documents:
        raise HTTPException(404, "Document not found")
    info = state.store.documents.pop(document_id)
    state.store.chunks = [c for c in state.store.chunks if c["document_id"] != document_id]
    (UPLOAD_DIR / f"{document_id}{Path(info['filename']).suffix.lower()}").unlink(missing_ok=True)
    state.rebuild()
    return {"deleted": document_id}
