from time import perf_counter
import logging
from fastapi import APIRouter, HTTPException, Request
from ..schemas.chat import ChatRequest

router = APIRouter(prefix="/api/chat", tags=["chat"])
logger = logging.getLogger(__name__)


@router.post("")
def chat(body: ChatRequest, request: Request):
    state = request.app.state.rag
    if not body.document_ids:
        raise HTTPException(400, "Select at least one document")
    unknown = set(body.document_ids) - state.store.documents.keys()
    if unknown:
        raise HTTPException(404, "One or more selected documents were not found")
    started = perf_counter()
    try:
        candidates, retrieval_ms = state.retrieve(body.question, set(body.document_ids))
        rerank_started = perf_counter()
        top = state.reranker.rerank(body.question, candidates, 5)
        reranking_ms = (perf_counter() - rerank_started) * 1000
        answer = state.answer(body.question, top, body.history)
    except RuntimeError as exc:
        raise HTTPException(503, str(exc)) from exc
    except Exception as exc:
        logger.exception("Chat request failed")
        status = getattr(exc, "status_code", None)
        if status == 404:
            detail = "The configured Groq model was not found or is retired. Set GROQ_MODEL to an active model and restart the API."
        elif status in {401, 403}:
            detail = "Groq rejected the API key or its project permissions. Check backend/.env and restart the API."
        elif status == 429:
            detail = "Groq rate limit reached. Wait briefly and retry."
        else:
            detail = "Chat request failed. Check the backend terminal for details."
        raise HTTPException(status_code=502, detail=detail) from exc
    sources = [{"document_id": c["document_id"], "filename": c["filename"],
                "page": c.get("page"), "excerpt": c["text"],
                "score": c.get("rerank_score")} for c in top]
    return {"answer": answer, "sources": sources, "retrieval_metadata": {
        "candidate_count": len(candidates), "retrieval_latency_ms": retrieval_ms,
        "reranking_latency_ms": reranking_ms,
        "total_latency_ms": (perf_counter() - started) * 1000}}
