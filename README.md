# DocuMind

DocuMind is a document intelligence and RAG chat application. Upload PDF or DOCX files, ask questions across selected documents, and get answers with source excerpts and page references where available.

## Architecture

- **Frontend:** React, Vite, Axios, and Lucide React
- **API:** FastAPI with document upload, listing, deletion, chat, and health endpoints
- **Ingestion:** PyMuPDF and python-docx extraction, whitespace cleanup, 1,000 character chunks with 200 character overlap
- **Retrieval:** normalized MiniLM embeddings with FAISS `IndexFlatIP`, BM25 sparse search, and RRF fusion (up to 100 candidates)
- **Ranking and generation:** MiniLM CrossEncoder selects up to five chunks; Groq generates cited answers grounded in the selected documents
- **Persistence:** document/chunk metadata and FAISS index are stored under `backend/indexes/`; uploaded originals are stored under `backend/uploads/`

## Requirements

- Python 3.10+
- Node.js 18+
- A Groq API key for answer generation
- Internet access for the initial embedding and reranker model downloads

## Setup

From the repository root:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item backend\.env.example backend\.env
# Edit backend\.env and set GROQ_API_KEY
uvicorn backend.app.main:app --reload
```

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL printed in the terminal, usually http://localhost:5173. The backend API defaults to http://127.0.0.1:8000/api. Set `VITE_API_URL` in `frontend/.env` if the API uses a different address.

## API

- `GET /api/health` — backend status
- `POST /api/documents/upload` — multipart `file`; accepts PDF and DOCX, up to 25 MB
- `GET /api/documents` — list uploaded documents
- `DELETE /api/documents/{document_id}` — delete a document and rebuild indexes
- `POST /api/chat` — JSON with `question`, selected `document_ids`, optional `session_id`, and recent `history`

Chat responses include the answer, source filenames, page numbers when available, excerpts, and retrieval/reranking/total latency metadata. Without `GROQ_API_KEY`, chat returns a configuration error instead of fabricating an answer.

## Storage

Uploads and indexes persist across restarts and are git-ignored. BM25 is rebuilt from saved chunks at startup. FAISS is rebuilt from saved chunks if its index is missing or inconsistent. Set `DOCUMIND_DATA_DIR` to change the storage root.

PDF page numbers are preserved. DOCX page numbers are unavailable because the format does not encode stable pagination. Chat history is kept in the current browser session and recent turns are passed for follow-up questions.

## Tests

```powershell
python -m pytest
```

The CrossEncoder integration test is opt-in because it downloads model weights:

```powershell
$env:RUN_MODEL_TESTS = "1"
python -m pytest tests/test_reranker.py
```
