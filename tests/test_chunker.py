"""Testes do módulo de chunking e extração de metadata."""

from __future__ import annotations

from lex_rag.ingestion.chunker import chunk_document, extract_article, extract_section


def test_extract_article_detecta_artigo_numerico():
    text = "Art. 5º Todos são iguais perante a lei."
    result = extract_article(text)
    # A regex preserva o indicador ordinal (º) quando presente
    assert result is not None
    assert result.startswith("Art. 5")


def test_extract_article_detecta_variante_sem_ponto():
    text = "Art 10 O contrato deve ser celebrado por escrito."
    assert extract_article(text) == "Art. 10"


def test_extract_article_retorna_none_quando_ausente():
    text = "Considerando que a Constituição Federal estabelece os princípios."
    assert extract_article(text) is None


def test_extract_section_detecta_capitulo():
    text = "CAPÍTULO I\nDos Direitos Fundamentais"
    result = extract_section(text)
    assert result is not None
    assert "CAPÍTULO" in result.upper()


def test_extract_section_detecta_titulo():
    text = "TÍTULO II\nDos Direitos e Garantias Fundamentais"
    result = extract_section(text)
    assert result is not None


def test_extract_section_retorna_none_quando_ausente():
    text = "Art. 5º Todos são iguais perante a lei."
    assert extract_section(text) is None


def test_chunk_document_divide_texto_longo(sample_document):
    chunks = chunk_document(sample_document)
    assert len(chunks) >= 1
    for chunk in chunks:
        assert len(chunk.page_content) <= 1024  # margem para overlap


def test_chunk_document_preserva_metadata_de_fonte(sample_document):
    chunks = chunk_document(sample_document)
    for chunk in chunks:
        assert chunk.metadata["source_id"] == "CF88"
        assert chunk.metadata["source_name"] == "Constituição Federal de 1988"


def test_chunk_document_adiciona_chunk_index(sample_document):
    chunks = chunk_document(sample_document)
    indices = [c.metadata["chunk_index"] for c in chunks]
    assert indices == list(range(len(chunks)))


def test_chunk_document_detecta_artigo_no_chunk(sample_document):
    chunks = chunk_document(sample_document)
    # Pelo menos um chunk deve detectar o Art. 5
    articles = [c.metadata.get("article") for c in chunks]
    assert any(a is not None for a in articles)
