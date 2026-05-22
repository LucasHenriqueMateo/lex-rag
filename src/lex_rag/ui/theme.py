"""Constantes de tema e CSS customizado para a UI Streamlit."""

from __future__ import annotations

PRIMARY = "#1e3a5f"
BACKGROUND = "#fafaf7"
SECONDARY_BG = "#f0ede4"
TEXT = "#1a1a1a"

CUSTOM_CSS = """
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 900px;
    }

    h1, h2, h3 {
        font-family: 'Source Serif Pro', Georgia, serif;
        letter-spacing: -0.01em;
    }

    [data-testid="stChatMessage"] {
        padding: 1rem 1.25rem;
        border-radius: 8px;
        margin-bottom: 0.75rem;
        background-color: rgba(0, 0, 0, 0.02);
    }

    .citation-card {
        border-left: 3px solid #1e3a5f;
        padding: 0.75rem 1rem;
        margin: 0.5rem 0;
        background-color: #f8f6f0;
        border-radius: 0 4px 4px 0;
    }
    .citation-meta {
        font-size: 0.85rem;
        color: #555;
        margin-bottom: 0.5rem;
    }
    .citation-text {
        font-size: 0.92rem;
        line-height: 1.5;
        color: #2a2a2a;
    }
    .citation-url {
        font-size: 0.8rem;
        color: #1e3a5f;
        text-decoration: none;
    }

    [data-testid="stToolbar"] { visibility: hidden; }
    footer { visibility: hidden; }
</style>
"""


def inject_css() -> None:
    """Injeta o CSS customizado. Chamar uma vez no topo do app."""
    import streamlit as st

    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
