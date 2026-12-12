from pathlib import Path
import numpy as np


class VectorStore:
    def __init__(self, dimension: int = 384):
        import faiss
        self.faiss = faiss
        self.dimension = dimension
        self.index = faiss.IndexFlatIP(dimension)

    def build(self, vectors: np.ndarray):
        vectors = np.asarray(vectors, dtype=np.float32).reshape(-1, self.dimension)
        self.index = self.faiss.IndexFlatIP(self.dimension)
        if len(vectors):
            self.index.add(vectors)

    def search(self, vector: np.ndarray, k: int):
        if not self.index.ntotal or k <= 0:
            return [], []
        scores, ids = self.index.search(np.asarray(vector, dtype=np.float32).reshape(1, -1), min(k, self.index.ntotal))
        return scores[0].tolist(), ids[0].tolist()

    def save(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.faiss.write_index(self.index, str(path))

    def load(self, path: Path):
        self.index = self.faiss.read_index(str(path))
