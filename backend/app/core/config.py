import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = Path(os.getenv("DOCUMIND_DATA_DIR", ROOT / "backend"))
UPLOAD_DIR = DATA_DIR / "uploads"
INDEX_DIR = DATA_DIR / "indexes"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
MAX_UPLOAD_BYTES = 25 * 1024 * 1024
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"
