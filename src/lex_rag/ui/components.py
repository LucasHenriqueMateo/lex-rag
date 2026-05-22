"""Componentes reutilizáveis da UI Streamlit."""

from __future__ import annotations

import streamlit as st


def render_citation_card(citation: dict) -> None:
    """Card visual para uma citação. Exibe lei, artigo, trecho e link."""
    article = citation.get("article") or ""
    section = citation.get("section") or ""
    meta_parts = [citation["source_name"]]
    if article:
        meta_parts.append(article)
    if section:
        meta_parts.append(section)
    meta_line = " · ".join(meta_parts)

    score_badge = (
        f"<span style='float:right;color:#888;font-size:0.8rem;'>"
        f"score {citation['score']:.2f}</span>"
    )
    text_preview = citation["text"][:400]
    if len(citation["text"]) > 400:
        text_preview += "..."

    html = f"""
    <div class="citation-card">
        <div class="citation-meta">[{citation["id"]}] {meta_line} {score_badge}</div>
        <div class="citation-text">{text_preview}</div>
        <a class="citation-url" href="{citation["source_url"]}" target="_blank">Fonte original →</a>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def render_web_citation_card(citation: dict) -> None:
    """Card visual para uma citação de fonte web."""
    score_badge = (
        f"<span style='float:right;color:#888;font-size:0.8rem;'>"
        f"score {citation['score']:.2f}</span>"
    )
    snippet = citation["snippet"][:400]
    if len(citation["snippet"]) > 400:
        snippet += "..."

    html = f"""
    <div class="citation-card" style="border-left: 3px solid #4a9eff;">
        <div class="citation-meta">[{citation["id"]}] {citation["title"]} {score_badge}</div>
        <div class="citation-text">{snippet}</div>
        <a class="citation-url" href="{citation["url"]}" target="_blank">Fonte web →</a>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def render_message(role: str, content: str, citations: list | None = None) -> None:
    """Renderiza uma mensagem do histórico com citações se houver."""
    with st.chat_message(role):
        st.markdown(content)
        if citations:
            with st.expander(f"Ver {len(citations)} fontes citadas"):
                for cit in citations:
                    render_citation_card(cit)
