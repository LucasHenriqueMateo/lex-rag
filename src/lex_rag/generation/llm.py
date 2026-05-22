"""Factory de LLM configurável via Settings."""

from __future__ import annotations

from langchain_core.language_models import BaseChatModel

from lex_rag.config import Settings


def get_llm(provider: str | None = None) -> BaseChatModel:
    """Retorna a instância do LLM configurada.

    Args:
        provider: "gemini" ou "groq". Se None, usa o valor de LLM_PROVIDER no .env.

    Raises:
        ValueError: Se o provider for inválido.
        ValueError: Se a chave de API necessária não estiver configurada.
    """
    settings = Settings()
    resolved = provider or settings.llm_provider

    if resolved == "gemini":
        if not settings.google_api_key:
            raise ValueError(
                "GOOGLE_API_KEY não configurada. Defina no .env ou variável de ambiente."
            )
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            temperature=0.3,
            google_api_key=settings.google_api_key,
        )

    if resolved == "groq":
        if not settings.groq_api_key:
            raise ValueError(
                "GROQ_API_KEY não configurada. Defina no .env ou variável de ambiente."
            )
        from langchain_groq import ChatGroq

        return ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0.3,
            groq_api_key=settings.groq_api_key,
        )

    raise ValueError(f"Provider '{resolved}' inválido. Use 'gemini' ou 'groq'.")
