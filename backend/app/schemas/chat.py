from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    document_ids: list[str] = Field(default_factory=list)
    session_id: str | None = None
    history: list[dict[str, str]] = Field(default_factory=list, max_length=12)


class Source(BaseModel):
    document_id: str
    filename: str
    page: int | None = None
    excerpt: str
    score: float | None = None


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]
    retrieval_metadata: dict[str, float | int]
