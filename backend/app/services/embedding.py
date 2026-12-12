import numpy as np


class EmbeddingModel:
    def __init__(self):
        from sentence_transformers import SentenceTransformer
        from ..core.config import EMBEDDING_MODEL
        self.model = SentenceTransformer(EMBEDDING_MODEL)

    def encode(self, texts: list[str]) -> np.ndarray:
        return np.asarray(self.model.encode(texts, convert_to_numpy=True,
                            normalize_embeddings=True, show_progress_bar=False), dtype=np.float32)
