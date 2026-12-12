class Reranker:
    def __init__(self):
        from sentence_transformers import CrossEncoder
        from ..core.config import RERANKER_MODEL
        self.model = CrossEncoder(RERANKER_MODEL)

    def rerank(self, query: str, candidates: list[dict], top_k: int = 5) -> list[dict]:
        if not candidates:
            return []
        scores = self.model.predict([(query, item["text"]) for item in candidates])
        ranked = [{**item, "rerank_score": float(score)} for item, score in zip(candidates, scores)]
        return sorted(ranked, key=lambda item: item["rerank_score"], reverse=True)[:top_k]
