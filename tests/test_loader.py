"""Testes do módulo de carregamento de documentos."""

from __future__ import annotations

from pathlib import Path

from lex_rag.ingestion.loader import load_documents


def test_load_documents_retorna_lista_vazia_para_diretorio_vazio(tmp_path: Path):
    docs = load_documents(tmp_path)
    assert docs == []


def test_load_documents_carrega_md_existente(tmp_path: Path):
    # Cria um .md de exemplo no registro de leis (CF88)
    md = tmp_path / "CF88.md"
    md.write_text("Art. 1º A República Federativa do Brasil.", encoding="utf-8")

    docs = load_documents(tmp_path)

    assert len(docs) == 1
    assert docs[0].metadata["source_id"] == "CF88"
    assert docs[0].metadata["source_name"] == "Constituição Federal de 1988"
    assert "Art. 1" in docs[0].page_content


def test_load_documents_ignora_leis_ausentes(tmp_path: Path):
    # Cria apenas o LGPD, os outros 7 são ignorados sem erro
    (tmp_path / "LGPD.md").write_text("Art. 1º proteção de dados.", encoding="utf-8")
    docs = load_documents(tmp_path)
    assert len(docs) == 1
    assert docs[0].metadata["source_id"] == "LGPD"


def test_load_documents_metadata_tem_url(tmp_path: Path):
    (tmp_path / "CDC.md").write_text("Art. 2º consumidor.", encoding="utf-8")
    docs = load_documents(tmp_path)
    assert docs[0].metadata["source_url"].startswith("https://")
