from .preprocessing import clean_text


def chunk_pages(pages: list[dict], document_id: str, filename: str,
                size: int = 1000, overlap: int = 200) -> list[dict]:
    """Split page content into overlapping chunks, preserving source page."""
    if size <= 0 or overlap < 0 or overlap >= size:
        raise ValueError("Chunk overlap must be non-negative and smaller than chunk size")
    chunks = []
    for page in pages:
        text = clean_text(page.get("text", ""))
        start = 0
        while start < len(text):
            part = text[start:start + size].strip()
            if part:
                chunks.append({"document_id": document_id, "filename": filename,
                               "chunk_id": len(chunks), "page": page.get("page"), "text": part})
            if start + size >= len(text):
                break
            start += size - overlap
    return chunks
