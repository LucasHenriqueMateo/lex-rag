"""Orquestra o pipeline completo de ingestão: load → chunk → embed → upsert."""

from __future__ import annotations

import hashlib
from pathlib import Path

from loguru import logger
from qdrant_client.models import FieldCondition, Filter, MatchValue

from lex_rag.config import Settings
from lex_rag.ingestion.chunker import chunk_document
from lex_rag.ingestion.loader import load_documents
from lex_rag.retrieval.embeddings import get_embedder
from lex_rag.retrieval.vectorstore import ensure_collection, get_client, upsert_documents


def _file_hash(path: Path) -> str:
    return hashlib.sha1(path.read_bytes()).hexdigest()


def run_ingestion(raw_dir: Path, recreate: bool = False) -> None:
    """Executa o pipeline de ingestão completo.

    Se recreate=False e todos os hashes de arquivo baterem com os payloads
    existentes, a ingestão é pulada (idempotência).
    """
    settings = Settings()
    client = get_client()

    ensure_collection(client, settings.qdrant_collection, recreate=recreate)

    documents = load_documents(raw_dir)
    if not documents:
        logger.error(
            "Nenhum documento encontrado em {dir}. Rode download_data.py primeiro.", dir=raw_dir
        )
        return

    if not recreate and _all_hashes_match(client, settings.qdrant_collection, raw_dir, documents):
        logger.info("Todos os hashes conferem — ingestão já está atualizada, pulando.")
        return

    chunks = []
    for doc in documents:
        md_path = raw_dir / f"{doc.metadata['source_id']}.md"
        file_hash = _file_hash(md_path)
        doc_chunks = chunk_document(doc)
        for chunk in doc_chunks:
            chunk.metadata["file_hash"] = file_hash
        chunks.extend(doc_chunks)
        logger.info(
            "{law_id}: {n} chunks gerados",
            law_id=doc.metadata["source_id"],
            n=len(doc_chunks),
        )

    logger.info("Total: {n} chunks para indexar", n=len(chunks))

    embedder = get_embedder()
    total = upsert_documents(client, settings.qdrant_collection, chunks, embedder)
    logger.info("Ingestão concluída: {n} pontos indexados", n=total)


def _all_hashes_match(client, collection_name: str, raw_dir: Path, documents) -> bool:
    """Verifica se os hashes de todos os arquivos já estão no Qdrant."""
    try:
        info = client.get_collection(collection_name)
        if info.points_count == 0:
            return False
    except Exception:
        return False

    for doc in documents:
        source_id = doc.metadata["source_id"]
        md_path = raw_dir / f"{source_id}.md"
        if not md_path.exists():
            return False
        current_hash = _file_hash(md_path)

        # Busca um ponto desta fonte para comparar o hash
        results = client.scroll(
            collection_name,
            scroll_filter=Filter(
                must=[FieldCondition(key="source_id", match=MatchValue(value=source_id))]
            ),
            limit=1,
            with_payload=True,
        )
        points = results[0]
        if not points:
            return False
        stored_hash = points[0].payload.get("file_hash", "")
        if stored_hash != current_hash:
            return False

    return True
