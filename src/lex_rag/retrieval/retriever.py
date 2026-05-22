"""Busca semântica no Qdrant usando embeddings BGE-M3."""

from __future__ import annotations

from qdrant_client.models import FieldCondition, Filter, MatchValue

from lex_rag.config import Settings
from lex_rag.retrieval.embeddings import get_embedder
from lex_rag.retrieval.vectorstore import get_client


def search(
    query: str,
    k: int = 8,
    source_ids: list[str] | None = None,
) -> list[dict]:
    """Busca os k chunks mais relevantes para query.

    Args:
        query: Pergunta do usuário em linguagem natural.
        k: Número de chunks a retornar.
        source_ids: Lista de IDs de fontes para filtrar (ex: ["LGPD", "CDC"]).
            None significa busca em todas as fontes indexadas.

    Returns:
        Lista de dicts com todos os campos do payload + score.
    """
    settings = Settings()
    client = get_client()
    embedder = get_embedder()

    query_vector = embedder.embed_query(query)

    scroll_filter = None
    if source_ids:
        scroll_filter = Filter(
            should=[
                FieldCondition(key="source_id", match=MatchValue(value=sid)) for sid in source_ids
            ]
        )

    # query_points substituiu client.search no Qdrant 1.14+
    result = client.query_points(
        collection_name=settings.qdrant_collection,
        query=query_vector,
        limit=k,
        query_filter=scroll_filter,
        with_payload=True,
    )

    return [{**hit.payload, "score": hit.score} for hit in result.points]
