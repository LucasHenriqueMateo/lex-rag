"""Chain LCEL para o pipeline RAG completo."""

from __future__ import annotations

from langchain_core.output_parsers import StrOutputParser

from lex_rag.config import Settings
from lex_rag.generation.llm import get_llm
from lex_rag.generation.prompts import (
    PROMPT,
    WEB_PROMPT,
    format_context,
    format_web_context,
)
from lex_rag.generation.web_search import web_search
from lex_rag.retrieval.retriever import search


def build_chain(provider: str | None = None, mode: str = "documents"):
    """Constrói e retorna a chain LCEL adequada ao modo de operação.

    Args:
        provider: Provider LLM ('gemini' ou 'groq'). None usa o padrão do .env.
        mode: 'documents' para RAG normal, 'web' para fallback web.
    """
    llm = get_llm(provider)
    prompt = WEB_PROMPT if mode == "web" else PROMPT
    return prompt | llm | StrOutputParser()


def answer(
    question: str,
    k: int = 8,
    source_ids: list[str] | None = None,
    provider: str | None = None,
) -> dict:
    """Executa o pipeline RAG completo para uma pergunta.

    Tenta responder com base nos documentos indexados. Se o score máximo dos
    chunks recuperados estiver abaixo de similarity_threshold, recai para
    busca web via Tavily.

    Returns:
        Dict com 'answer', 'citations', 'web_citations' e 'answer_source'.
    """
    settings = Settings()
    retrieved = search(question, k=k, source_ids=source_ids)

    max_score = max((d["score"] for d in retrieved), default=0.0)

    # Fallback para busca web quando o retriever não encontra contexto relevante
    if max_score < settings.similarity_threshold:
        web_results = web_search(question)

        if web_results:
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

        # Tavily desabilitado ou sem resultados: responde com conhecimento do LLM
        chain = build_chain(provider)
        context = format_context(retrieved) if retrieved else "Nenhum trecho encontrado."
        response = chain.invoke({"context": context, "question": question})
        return {
            "answer": response,
            "citations": [],
            "web_citations": [],
            "answer_source": "documents",
        }

    # Fluxo normal: documentos com score suficiente
    context = format_context(retrieved)
    chain = build_chain(provider)
    response = chain.invoke({"context": context, "question": question})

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
