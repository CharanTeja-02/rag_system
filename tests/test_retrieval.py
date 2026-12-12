from backend.app.services.chunking import chunk_pages
from backend.app.services.hybrid_search import reciprocal_rank_fusion
from backend.app.services.evaluation import precision_at_k, recall_at_k, mean_reciprocal_rank
from backend.app.services.sparse_retriever import SparseRetriever
from backend.app.database.vector_store import VectorStore
import numpy as np


def test_chunking_preserves_page_and_overlap():
    chunks = chunk_pages([{"text": "abcdefghij", "page": 3}], "doc", "a.pdf", 6, 2)
    assert [chunk["text"] for chunk in chunks] == ["abcdef", "efghij"]
    assert all(chunk["page"] == 3 for chunk in chunks)


def test_chunking_skips_empty_pages():
    assert chunk_pages([{"text": "  ", "page": 1}], "doc", "a.pdf") == []


def test_rrf_deduplicates_and_combines_ranked_results():
    first = {"document_id": "a", "chunk_id": 0, "text": "one"}
    second = {"document_id": "b", "chunk_id": 0, "text": "two"}
    results = reciprocal_rank_fusion([first, second], [second, first], limit=100)
    assert len(results) == 2
    assert results[0]["rrf_score"] == results[1]["rrf_score"]
    assert {item["document_id"] for item in results} == {"a", "b"}


def test_rrf_respects_limit_and_preserves_metadata():
    chunks = [{"document_id": str(i), "chunk_id": i, "page": i + 1} for i in range(4)]
    fused = reciprocal_rank_fusion(chunks, [], limit=2)
    assert len(fused) == 2
    assert fused[0]["page"] == 1


def test_retrieval_metrics():
    results = [{"document_id": "a", "chunk_id": 1}, {"document_id": "b", "chunk_id": 2}]
    relevant = {("a", 1), ("a", 3)}
    assert precision_at_k(results, relevant, 2) == 0.5
    assert recall_at_k(results, relevant, 2) == 0.5
    assert mean_reciprocal_rank(results, relevant) == 1.0


def test_bm25_retrieval_filters_by_document():
    chunks = [
        {"document_id": "a", "chunk_id": 0, "text": "apples and oranges fruit"},
        {"document_id": "b", "chunk_id": 0, "text": "apples make a sweet fruit"},
    ]
    results = SparseRetriever(chunks).search("apples", 10, {"b"})
    assert len(results) == 1
    assert results[0]["document_id"] == "b"


def test_faiss_flat_ip_search():
    store = VectorStore(dimension=3)
    store.build(np.array([[1, 0, 0], [0, 1, 0]], dtype=np.float32))
    scores, indices = store.search(np.array([0, 1, 0], dtype=np.float32), 1)
    assert indices == [1]
    assert scores[0] == 1.0
