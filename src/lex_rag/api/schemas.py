"""Modelos Pydantic para request/response da API."""

from __future__ import annotations

from pydantic import BaseModel


class QueryRequest(BaseModel):
    question: str
    k: int = 8
    source_ids: list[str] | None = None
    provider: str | None = None


class Citation(BaseModel):
    id: int
    source_id: str
    source_name: str
    source_url: str
    article: str | None
    section: str | None
    text: str
    score: float


class QueryResponse(BaseModel):
    answer: str
    citations: list[Citation]


class HealthResponse(BaseModel):
    status: str
    collection_points: int
    llm_provider: str
