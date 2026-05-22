"""Chain LCEL para o pipeline RAG completo."""

from __future__ import annotations

from langchain_core.output_parsers import StrOutputParser

from lex_rag.generation.llm import get_llm
from lex_rag.generation.prompts import (
    PROMPT,
    WEB_PROMPT,
    format_context,
    format_web_context,
)
from lex_rag.generation.web_search import web_search
from lex_rag.retrieval.retriever import search

# Frases que o LLM emite quando o contexto dos documentos é insuficiente.
# O prompt instrui explicitamente o modelo a dizer isso quando não encontrar
# informação — usamos o próprio output como sinal confiável de fallback.
_NO_ANSWER_PHRASES = [
    "não há informação suficiente",
    "não contém informação",
    "não há informações",
    "não encontrei informação",
    "não foi possível encontrar",
    "os trechos fornecidos não",
    "os trechos não",
    "o contexto fornecido não",
    "o contexto não",
    "com base exclusivamente nos trechos",
    "não abordam",
    "não contempla",
    "não posso responder",
    "não tenho informação",
    "não está presente",
    "não consta",
]


def _context_insufficient(response: str) -> bool:
    """Retorna True se o LLM indicou que o contexto não foi suficiente."""
    lower = response.lower()
    return any(phrase in lower for phrase in _NO_ANSWER_PHRASES)


def build_chain(provider: str | None = None, mode: str = "documents"):
    """Constrói e retorna a chain LCEL adequada ao modo de operação.

    Args:
        provider: Provider LLM ('gemini' ou 'groq'). None usa o padrão do .env.
        mode: 'documents' para RAG normal, 'web' para fallback web.
    """
    llm = get_llm(provider)
    prompt = WEB_PROMPT if mode == "web" else PROMPT
    return prompt | llm | StrOutputParser()


def _run_web_fallback(question: str, provider: str | None) -> dict:
    """Executa busca web e gera resposta. Retorna None em web_citations se Tavily não responder."""
    web_results = web_search(question)

    if not web_results:
        return None

    context = format_web_context(web_results)
    chain = build_chain(provider, mode="web")
    response = chain.invoke({"context": context, "question": question})

    web_citations = [
        {
            "id": i,
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "snippet": r.get("content", "")[:400],
            "score": r.get("score", 0.0),
        }
        for i, r in enumerate(web_results)
    ]

    return {
        "answer": response,
        "citations": [],
        "web_citations": web_citations,
        "answer_source": "web",
    }


def answer(
    question: str,
    k: int = 8,
    source_ids: list[str] | None = None,
    provider: str | None = None,
) -> dict:
    """Executa o pipeline RAG completo para uma pergunta.

    Tenta responder com base nos documentos indexados. Se o LLM indicar que
    o contexto não foi suficiente, aciona busca web via Tavily como fallback.

    Returns:
        Dict com 'answer', 'citations', 'web_citations' e 'answer_source'.
    """
    retrieved = search(question, k=k, source_ids=source_ids)
    context = format_context(retrieved) if retrieved else "Nenhum trecho encontrado."

    chain = build_chain(provider)
    response = chain.invoke({"context": context, "question": question})

    # Se o LLM sinalizou que o contexto foi insuficiente, dispara fallback web
    if _context_insufficient(response):
        web_result = _run_web_fallback(question, provider)
        if web_result:
            return web_result

        # Tavily indisponível: retorna a resposta original dos documentos
        return {
            "answer": response,
            "citations": [],
            "web_citations": [],
            "answer_source": "documents",
        }

    citations = [
        {
            "id": i,
            "source_id": doc.get("source_id", ""),
            "source_name": doc.get("source_name", ""),
            "source_url": doc.get("source_url", ""),
            "article": doc.get("article"),
            "section": doc.get("section"),
            "text": doc.get("text", ""),
            "score": doc.get("score", 0.0),
        }
        for i, doc in enumerate(retrieved)
    ]

    return {
        "answer": response,
        "citations": citations,
        "web_citations": [],
        "answer_source": "documents",
    }
