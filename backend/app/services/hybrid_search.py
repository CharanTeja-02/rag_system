def reciprocal_rank_fusion(dense: list[dict], sparse: list[dict], k: int = 60,
                           limit: int = 100) -> list[dict]:
    """Fuse ranked lists by stable document/chunk identity using RRF."""
    merged: dict[tuple[str, int], dict] = {}
    for results in (dense, sparse):
        for rank, item in enumerate(results, 1):
            key = (item["document_id"], item["chunk_id"])
            if key not in merged:
                merged[key] = {**item, "rrf_score": 0.0}
            merged[key]["rrf_score"] += 1.0 / (k + rank)
    return sorted(merged.values(), key=lambda item: item["rrf_score"], reverse=True)[:limit]


class HybridSearch:
    def __init__(self, dense_retriever, sparse_retriever):
        self.dense = dense_retriever
        self.sparse = sparse_retriever

    def search(self, query: str, document_ids: set[str] | None = None, limit: int = 100):
        return reciprocal_rank_fusion(self.dense(query, 100, document_ids),
                                      self.sparse.search(query, 100, document_ids), limit=limit)
