"""Testes do módulo de retrieval com Qdrant sintético."""

from __future__ import annotations

from langchain_core.documents import Document
from qdrant_client import QdrantClient

from lex_rag.retrieval.vectorstore import ensure_collection, upsert_documents


def _make_chunks(n: int = 3) -> list[Document]:
    """Gera chunks sintéticos com vetores e textos distintos."""
    return [
        Document(
            page_content=f"Art. {i} Texto do artigo {i} para teste de retrieval.",
            metadata={
                "source_id": "CF88",
                "source_name": "Constituição Federal",
                "source_url": "https://example.com",
                "chunk_index": i,
                "article": f"Art. {i}",
                "section": None,
                "file_hash": "abc123",
            },
        )
        for i in range(1, n + 1)
    ]


def test_ensure_collection_cria_colecao(tmp_qdrant: QdrantClient):
    # tmp_qdrant já criou "test_collection" — garante que não dá erro em colecao existente
    ensure_collection(tmp_qdrant, "test_collection", vector_size=4)


def test_ensure_collection_recria_quando_solicitado(tmp_qdrant: QdrantClient):
    # Verifica que a coleção existe antes
    collections_before = {c.name for c in tmp_qdrant.get_collections().collections}
    assert "test_collection" in collections_before

    # Chama recreate=True — não deve lançar exceção
    ensure_collection(tmp_qdrant, "test_collection", vector_size=4, recreate=True)

    # Coleção deve continuar acessível após a recriação
    collections_after = {c.name for c in tmp_qdrant.get_collections().collections}
    assert "test_collection" in collections_after


class _FakeEmbedder:
    """Embedder stub que retorna vetores de dimensão 4."""

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [[float(i % 4 == j) for j in range(4)] for i, _ in enumerate(texts)]

    def embed_query(self, text: str) -> list[float]:
        return [1.0, 0.0, 0.0, 0.0]


def test_upsert_documents_insere_pontos(tmp_qdrant: QdrantClient):
    chunks = _make_chunks(3)
    embedder = _FakeEmbedder()
    total = upsert_documents(tmp_qdrant, "test_collection", chunks, embedder, batch_size=2)
    assert total == 3

    info = tmp_qdrant.get_collection("test_collection")
    assert info.points_count == 3


def test_upsert_documents_payload_correto(tmp_qdrant: QdrantClient):
    chunks = _make_chunks(1)
    embedder = _FakeEmbedder()
    upsert_documents(tmp_qdrant, "test_collection", chunks, embedder)

    result = tmp_qdrant.scroll("test_collection", limit=1, with_payload=True)
    payload = result[0][0].payload
    assert payload["source_id"] == "CF88"
    assert payload["article"] == "Art. 1"
    assert "text" in payload
