from pathlib import Path


def extract_document(path: Path, extension: str) -> list[dict]:
    """Extract non-empty text blocks, retaining PDF page numbers."""
    if extension == ".pdf":
        import pymupdf
        with pymupdf.open(path) as pdf:
            return [{"text": page.get_text(), "page": number}
                    for number, page in enumerate(pdf, start=1) if page.get_text().strip()]
    if extension == ".docx":
        from docx import Document
        paragraphs = [p.text.strip() for p in Document(path).paragraphs if p.text.strip()]
        return [{"text": "\n".join(paragraphs), "page": None}] if paragraphs else []
    raise ValueError("Only PDF and DOCX files are supported")
