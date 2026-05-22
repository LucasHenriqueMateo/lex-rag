"""Endpoints da API Lex RAG."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

from lex_rag.api.schemas import Citation, HealthResponse, QueryRequest, QueryResponse, WebCitation
from lex_rag.config import Settings
from lex_rag.generation.chain import answer

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health(request: Request) -> HealthResponse:
    """Verifica o status da API e conta os vetores indexados."""
    settings = Settings()
    client = request.app.state.qdrant_client
    try:
        info = client.get_collection(settings.qdrant_collection)
        points = info.points_count
    except Exception:
        points = 0

    return HealthResponse(
        status="ok",
        collection_points=points,
        llm_provider=settings.llm_provider,
    )


@router.get("/sources")
async def sources(request: Request) -> list[str]:
    """Lista os source_ids distintos indexados na coleção."""
    settings = Settings()
    client = request.app.state.qdrant_client

    # Percorre a coleção coletando source_ids únicos
    seen = set()
    offset = None
    while True:
        result = client.scroll(
            settings.qdrant_collection,
            limit=1000,
            offset=offset,
            with_payload=["source_id"],
        )
        points, next_offset = result
        for p in points:
            if sid := p.payload.get("source_id"):
                seen.add(sid)
        if next_offset is None:
            break
        offset = next_offset

    return sorted(seen)


@router.post("/query", response_model=QueryResponse)
async def query(request: Request, body: QueryRequest) -> QueryResponse:
    """Executa uma consulta RAG e retorna resposta com citações."""
    try:
        result = answer(
            question=body.question,
            k=body.k,
            source_ids=body.source_ids,
            provider=body.provider,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e

    citations = [Citation(**c) for c in result["citations"]]
    web_citations = [WebCitation(**c) for c in result["web_citations"]]
    return QueryResponse(
        answer=result["answer"],
        citations=citations,
        web_citations=web_citations,
        answer_source=result["answer_source"],
    )
