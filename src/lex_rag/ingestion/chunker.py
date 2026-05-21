"""Divide Documents em chunks preservando fronteiras de artigo."""

from __future__ import annotations

import re

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Separadores ordenados do mais semântico ao mais genérico
_SEPARATORS = [
    "\nArt. ",
    "\nCAPÍTULO ",
    "\nTÍTULO ",
    "\nSeção ",
    "\nSEÇÃO ",
    "\nSubseção ",
    "\n\n",
    "\n",
    ". ",
    " ",
]

_CHUNK_SIZE = 512
_CHUNK_OVERLAP = 64

# Regex para capturar referência ao artigo mais próximo antes do chunk
_RE_ARTICLE = re.compile(
    r"Art\.?\s+(\d+[\wºª°]*)(?:-[A-Z])?",
    re.IGNORECASE,
)
_RE_SECTION = re.compile(
    r"(CAPÍTULO|TÍTULO|Seção|SEÇÃO|Subseção)\s+[IVXLCDM\d]+(?:\s*[-–—]\s*[^\n]+)?",
    re.IGNORECASE,
)


def extract_article(text: str) -> str | None:
    """Retorna a primeira referência de artigo encontrada no texto, ou None."""
    match = _RE_ARTICLE.search(text)
    if match:
        return f"Art. {match.group(1)}"
    return None


def extract_section(text: str) -> str | None:
    """Retorna a primeira referência de seção/capítulo/título encontrada, ou None."""
    match = _RE_SECTION.search(text)
    if match:
        return match.group(0).strip()[:80]
    return None


def chunk_document(document: Document) -> list[Document]:
    """Divide um Document em chunks preservando fronteiras de artigo quando possível.

    O splitter prioriza separar em fronteiras `Art. N`, depois `Capítulo`,
    depois quebras de parágrafo. Apenas como último recurso quebra dentro
    de uma sentença.
    """
    splitter = RecursiveCharacterTextSplitter(
        separators=_SEPARATORS,
        chunk_size=_CHUNK_SIZE,
        chunk_overlap=_CHUNK_OVERLAP,
        length_function=len,
        is_separator_regex=False,
    )

    base_meta = document.metadata.copy()
    raw_chunks = splitter.split_text(document.page_content)

    chunks = []
    for idx, text in enumerate(raw_chunks):
        meta = {
            **base_meta,
            "chunk_index": idx,
            "article": extract_article(text),
            "section": extract_section(text),
        }
        chunks.append(Document(page_content=text, metadata=meta))

    return chunks
