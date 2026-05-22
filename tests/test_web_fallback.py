"""Testes do mecanismo de fallback para busca web."""

from __future__ import annotations

from unittest.mock import MagicMock, patch


def _make_retrieved(score: float) -> list[dict]:
    """Cria lista simulada de chunks com score fixo."""
    return [
        {
            "source_id": "CF88",
            "source_name": "Constituição Federal",
            "source_url": "https://example.com",
            "article": "Art. 1",
            "section": None,
            "text": "Texto de teste.",
            "score": score,
        }
    ]


def _make_web_results() -> list[dict]:
    return [
        {
            "title": "Eleições 2026",
            "url": "https://example.com/eleicoes",
            "content": "2026 é ano de eleições presidenciais no Brasil.",
            "score": 0.9,
        }
    ]


@patch("lex_rag.generation.chain.search")
@patch("lex_rag.generation.chain.build_chain")
def test_answer_uses_documents_when_score_is_high(mock_build_chain, mock_search):
    """Quando score >= threshold, a resposta vem dos documentos."""
    mock_search.return_value = _make_retrieved(score=0.8)
    mock_chain = MagicMock()
    mock_chain.invoke.return_value = "Resposta dos docs."
    mock_build_chain.return_value = mock_chain

    from lex_rag.generation.chain import answer

    result = answer("Qual o Art 1 da CF?")

    assert result["answer_source"] == "documents"
    assert result["citations"] != []
    assert result["web_citations"] == []


@patch("lex_rag.generation.chain.web_search")
@patch("lex_rag.generation.chain.search")
@patch("lex_rag.generation.chain.build_chain")
def test_answer_falls_back_to_web_when_score_is_low(mock_build_chain, mock_search, mock_web_search):
    """Quando score < threshold, o sistema recai para busca web."""
    mock_search.return_value = _make_retrieved(score=0.1)
    mock_web_search.return_value = _make_web_results()
    mock_chain = MagicMock()
    mock_chain.invoke.return_value = "Informacao nao encontrada nos documentos. Resposta obtida via busca web: 2026 é ano eleitoral."
    mock_build_chain.return_value = mock_chain

    from lex_rag.generation.chain import answer

    result = answer("Esse ano é ano de eleição?")

    assert result["answer_source"] == "web"
    assert result["web_citations"] != []
    assert result["citations"] == []
    mock_web_search.assert_called_once()


@patch("lex_rag.generation.chain.web_search")
@patch("lex_rag.generation.chain.search")
@patch("lex_rag.generation.chain.build_chain")
def test_answer_handles_empty_web_results(mock_build_chain, mock_search, mock_web_search):
    """Quando a busca web retorna vazio, o sistema responde sem travar."""
    mock_search.return_value = _make_retrieved(score=0.1)
    mock_web_search.return_value = []
    mock_chain = MagicMock()
    mock_chain.invoke.return_value = "Não encontrei informação."
    mock_build_chain.return_value = mock_chain

    from lex_rag.generation.chain import answer

    result = answer("Pergunta obscura sem resposta.")

    assert result["answer"] == "Não encontrei informação."
    assert result["web_citations"] == []
