"""Wrapper para Qdrant em modo embedded local."""

from __future__ import annotations

import hashlib
from functools import lru_cache

from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from loguru import logger
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

from lex_rag.config import Settings


@lru_cache(maxsize=1)
def get_client() -> QdrantClient:
    """Retorna o cliente Qdrant embedded cacheado."""
    settings = Settings()
    return QdrantClient(path=settings.qdrant_path)


def ensure_collection(
    client: QdrantClient,
    collection_name: str,
    vector_size: int = 1024,
    recreate: bool = False,
) -> None:
    """Cria a coleção se não existir; recria se recreate=True."""
    existing = {c.name for c in client.get_collections().collections}
    if collection_name in existing:
        if recreate:
            client.delete_collection(collection_name)
            logger.info("Coleção '{name}' removida para recriação", name=collection_name)
        else:
            return

    client.create_collection(
        collection_name=collection_name,
        vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
    )
    logger.info("Coleção '{name}' criada ({size}d COSINE)", name=collection_name, size=vector_size)


def upsert_documents(
    client: QdrantClient,
    collection_name: str,
    documents: list[Document],
    embedder: HuggingFaceEmbeddings,
    batch_size: int = 64,
) -> int:
    """Embeda e faz upsert de documents na coleção em batches.

    Retorna o total de pontos inseridos.
    """
    total = 0
    for i in range(0, len(documents), batch_size):
        batch = documents[i : i + batch_size]
        texts = [doc.page_content for doc in batch]
        vectors = embedder.embed_documents(texts)

        points = []
        for doc, vector in zip(batch, vectors, strict=True):
            point_id = _stable_id(doc.metadata["source_id"], doc.metadata["chunk_index"])
            payload = {
                "text": doc.page_content,
                **{k: v for k, v in doc.metadata.items()},
            }
            points.append(PointStruct(id=point_id, vector=vector, payload=payload))

        client.upsert(collection_name=collection_name, points=points)
        total += len(points)
        logger.debug(
            "Batch {batch}/{total_batches} inserido ({n} pontos)",
            batch=i // batch_size + 1,
            total_batches=(len(documents) + batch_size - 1) // batch_size,
            n=len(points),
        )

    return total


def _stable_id(source_id: str, chunk_index: int) -> int:
    """Gera um ID numérico estável e único para um chunk."""
    raw = f"{source_id}:{chunk_index}".encode()
    # Usar os primeiros 8 bytes do MD5 como int unsigned
    return int(hashlib.md5(raw).hexdigest()[:16], 16) % (2**63)
