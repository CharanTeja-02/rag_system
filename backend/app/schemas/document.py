from pydantic import BaseModel


class DocumentInfo(BaseModel):
    document_id: str
    filename: str
    content_type: str
    size_bytes: int
    chunk_count: int
    created_at: str
