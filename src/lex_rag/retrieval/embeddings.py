"""Singleton do embedder BGE-M3 via HuggingFace."""

from __future__ import annotations

from functools import lru_cache

from langchain_huggingface import HuggingFaceEmbeddings

from lex_rag.config import Settings


@lru_cache(maxsize=1)
def get_embedder() -> HuggingFaceEmbeddings:
    """Retorna o embedder BGE-M3 cacheado em memória.

    normalize_embeddings=True é crítico para que distância COSINE funcione
    corretamente com vetores de norma variável.
    """
    settings = Settings()
    return HuggingFaceEmbeddings(
        model_name=settings.embedding_model,
        model_kwargs={"device": settings.embedding_device},
        encode_kwargs={"normalize_embeddings": True},
    )
