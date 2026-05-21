"""Carrega arquivos .md do corpus e produz Documents com metadados."""

from __future__ import annotations

from pathlib import Path

from langchain_core.documents import Document
from loguru import logger

from lex_rag.ingestion.downloader import LAWS_REGISTRY


def load_documents(raw_dir: Path) -> list[Document]:
    """Lê os arquivos .md em raw_dir e retorna uma lista de Documents.

    Cada Document carrega o texto completo de uma lei e metadados de fonte.
    Leis ausentes do diretório são ignoradas com aviso.
    """
    documents = []
    for law_id, meta in LAWS_REGISTRY.items():
        md_path = raw_dir / f"{law_id}.md"
        if not md_path.exists():
            logger.warning("Arquivo não encontrado, pulando: {path}", path=md_path)
            continue

        text = md_path.read_text(encoding="utf-8")
        doc = Document(
            page_content=text,
            metadata={
                "source_id": law_id,
                "source_name": meta["name"],
                "source_url": meta["url"],
            },
        )
        documents.append(doc)
        logger.debug("Carregado {law_id} ({kb:.0f} KB)", law_id=law_id, kb=len(text) / 1024)

    logger.info("Corpus carregado: {n} documentos", n=len(documents))
    return documents
