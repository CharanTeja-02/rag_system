import re
from rank_bm25 import BM25Okapi


def tokenize(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


class SparseRetriever:
    def __init__(self, chunks: list[dict]):
        self.chunks = chunks
        self.index = BM25Okapi([tokenize(chunk["text"]) for chunk in chunks]) if chunks else None

    def search(self, query: str, k: int, document_ids: set[str] | None = None):
        if self.index is None:
            return []
        scores = self.index.get_scores(tokenize(query))
        order = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        return [{**self.chunks[i], "score": float(scores[i])} for i in order
                if (document_ids is None or self.chunks[i]["document_id"] in document_ids)][:k]
