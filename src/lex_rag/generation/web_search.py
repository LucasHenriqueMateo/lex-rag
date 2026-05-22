"""Busca web via Tavily para o fallback do pipeline RAG."""

from __future__ import annotations

from loguru import logger

from lex_rag.config import Settings


def web_search(query: str, max_results: int = 5) -> list[dict]:
    """Executa uma busca web e retorna os resultados formatados.

    Args:
        query: Pergunta do usuário.
        max_results: Número máximo de resultados a retornar.

    Returns:
        Lista de dicts com 'title', 'url', 'content' e 'score'.
        Retorna lista vazia se a chave Tavily não estiver configurada.
    """
    # Import local para não quebrar o módulo quando a lib não está instalada
    from tavily import TavilyClient  # noqa: PLC0415

    settings = Settings()

    if not settings.tavily_api_key:
        logger.warning("TAVILY_API_KEY não configurada — fallback web desabilitado.")
        return []

    client = TavilyClient(api_key=settings.tavily_api_key)

    try:
        response = client.search(
            query=query,
            max_results=max_results,
            search_depth="basic",
        )
        results = response.get("results", [])
        logger.info(f"Busca web retornou {len(results)} resultados para: {query!r}")
        return results
    except Exception as exc:
        logger.error(f"Erro na busca web Tavily: {exc}")
        return []
