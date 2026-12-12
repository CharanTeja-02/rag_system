from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from .api.documents import router as documents_router
from .api.chat import router as chat_router
from .core.config import INDEX_DIR, UPLOAD_DIR
from .database.document_store import DocumentStore
from .database.vector_store import VectorStore
from .services.embedding import EmbeddingModel
from .services.sparse_retriever import SparseRetriever
from .services.reranker import Reranker
from .services.llm import generate_answer
from time import perf_counter

load_dotenv(Path(__file__).resolve().parents[1] / ".env")


class RagService:
    def __init__(self):
        self.store = DocumentStore(INDEX_DIR / "documents.json")
        self.embedding = self.reranker = self.vectors = self.sparse = None
        self.ensure_indexes()

    def ensure_indexes(self):
        if self.store.chunks and self.embedding is None:
            self.embedding = EmbeddingModel()
            self.reranker = Reranker()
        if self.store.chunks:
            self.vectors = VectorStore()
            index_path = INDEX_DIR / "faiss.index"
            if index_path.exists():
                try:
                    self.vectors.load(index_path)
                    if self.vectors.index.ntotal == len(self.store.chunks):
                        self.sparse = SparseRetriever(self.store.chunks)
                        return
                except Exception:
                    pass
            self.rebuild()
        else:
            self.sparse = SparseRetriever([])

    def rebuild(self):
        if self.store.chunks:
            if self.embedding is None:
                self.embedding = EmbeddingModel()
            self.vectors = VectorStore()
            self.vectors.build(self.embedding.encode([c["text"] for c in self.store.chunks]))
            self.vectors.save(INDEX_DIR / "faiss.index")
        else:
            self.vectors = None
            (INDEX_DIR / "faiss.index").unlink(missing_ok=True)
        self.sparse = SparseRetriever(self.store.chunks)
        self.store.save()

    def add_document(self, info, chunks):
        old_documents, old_chunks = self.store.documents.copy(), list(self.store.chunks)
        try:
            if self.embedding is None:
                self.embedding = EmbeddingModel()
            if self.reranker is None:
                self.reranker = Reranker()
            self.store.documents[info["document_id"]] = info
            self.store.chunks.extend(chunks)
            self.rebuild()
        except Exception:
            self.store.documents, self.store.chunks = old_documents, old_chunks
            self.store.save()
            raise

    def retrieve(self, question, selected):
        started = perf_counter()
        if not self.store.chunks:
            return [], 0.0
        if self.embedding is None:
            self.embedding = EmbeddingModel()
        vector = self.embedding.encode([question])[0]
        scores, ids = self.vectors.search(vector, len(self.store.chunks))
        dense = [{**self.store.chunks[i], "score": score} for score, i in zip(scores, ids)
                 if i >= 0 and self.store.chunks[i]["document_id"] in selected][:100]
        sparse = self.sparse.search(question, 100, selected)
        from .services.hybrid_search import reciprocal_rank_fusion
        result = reciprocal_rank_fusion(dense, sparse, limit=100)
        return result, (perf_counter() - started) * 1000

    def answer(self, question, chunks, history):
        return generate_answer(question, chunks, history)


@asynccontextmanager
async def lifespan(app: FastAPI):
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    app.state.rag = RagService()
    yield


app = FastAPI(title="DocuMind API", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
                   allow_credentials=True, allow_methods=["GET", "POST", "DELETE"], allow_headers=["*"])
app.include_router(documents_router)
app.include_router(chat_router)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "documind"}
