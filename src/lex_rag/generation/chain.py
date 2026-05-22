"""Chain LCEL para o pipeline RAG completo."""

from __future__ import annotations

from langchain_core.output_parsers import StrOutputParser

from lex_rag.generation.llm import get_llm
from lex_rag.generation.prompts import PROMPT, format_context
from lex_rag.retrieval.retriever import search


def build_chain(provider: str | None = None):
    """Constrói e retorna a chain LCEL (retriever → prompt → llm → parser)."""
    llm = get_llm(provider)
    return PROMPT | llm | StrOutputParser()


def answer(
    question: str,
    k: int = 8,
    source_ids: list[str] | None = None,
    provider: str | None = None,
) -> dict:
    """Executa o pipeline RAG completo para uma pergunta.

    Returns:
        Dict com 'answer' (str) e 'citations' (list[dict]).
    """
    retrieved = search(question, k=k, source_ids=source_ids)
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

    return {"answer": response, "citations": citations}
