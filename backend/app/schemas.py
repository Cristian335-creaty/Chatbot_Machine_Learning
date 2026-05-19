from __future__ import annotations

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1200)
    top_k: int | None = Field(default=None, ge=1, le=10)


class SourceChunk(BaseModel):
    rank: int
    score: float
    id: int
    seccion: str
    fuente: str
    texto: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceChunk]
    retrieval_backend: str
    weak_match: bool


class HealthResponse(BaseModel):
    status: str
    model_name: str
    chunks_loaded: int
    retrieval_backend: str
    artifacts_ready: bool
