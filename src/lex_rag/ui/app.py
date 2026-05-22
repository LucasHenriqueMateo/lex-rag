"""Entrypoint da interface Streamlit do Lex RAG."""

from __future__ import annotations

import httpx
import streamlit as st

from lex_rag.ui.components import render_citation_card, render_message, render_web_citation_card
from lex_rag.ui.theme import inject_css

st.set_page_config(
    page_title="Lex RAG",
    page_icon="⚖",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": "Sistema de consulta a legislação brasileira com RAG.",
    },
)

inject_css()


@st.cache_resource
def get_http_client() -> httpx.Client:
    """Retorna cliente HTTP cacheado para toda a sessão."""
    return httpx.Client(base_url="http://localhost:8000", timeout=60.0)


@st.cache_data(ttl=60)
def get_available_sources() -> list[dict]:
    """Busca as fontes disponíveis na API (cache de 60s)."""
    client = get_http_client()
    try:
        resp = client.get("/sources")
        resp.raise_for_status()
        ids = resp.json()
        # Mapeamento de IDs para nomes legíveis
        names = {
            "CF88": "Constituição Federal",
            "CC": "Código Civil",
            "CDC": "Código de Defesa do Consumidor",
            "CLT": "CLT",
            "LGPD": "LGPD",
            "MCI": "Marco Civil da Internet",
            "LL": "Lei de Licitações",
            "CP": "Código Penal",
        }
        return [{"id": i, "name": names.get(i, i)} for i in ids]
    except httpx.ConnectError:
        return []


def query_api(
    question: str,
    k: int,
    sources: list[str] | None,
    provider: str,
) -> dict:
    """Envia uma pergunta para a API e retorna a resposta."""
    client = get_http_client()
    try:
        resp = client.post(
            "/query",
            json={
                "question": question,
                "k": k,
                "source_ids": sources or None,
                "provider": provider,
            },
        )
        resp.raise_for_status()
        return resp.json()
    except httpx.ConnectError:
        st.error(
            "Não foi possível conectar à API. "
            "Em outro terminal, rode `uv run python scripts/start_api.py`."
        )
        st.stop()
    except httpx.HTTPStatusError as e:
        st.error(f"Erro da API ({e.response.status_code}): {e.response.text}")
        st.stop()


# --- Header ---
st.title("Lex RAG")
st.markdown(
    "Consulta à legislação brasileira com geração aumentada por recuperação.",
    help="Constituição Federal, Código Civil, CDC, CLT, LGPD, Marco Civil, "
    "Lei de Licitações e Código Penal.",
)
st.divider()

# --- Sidebar ---
with st.sidebar:
    st.markdown("### Filtros")

    available = get_available_sources()
    if available:
        selected_sources = st.multiselect(
            "Restringir busca a:",
            options=[s["id"] for s in available],
            format_func=lambda x: next((s["name"] for s in available if s["id"] == x), x),
            default=None,
            help="Vazio significa busca em todas as leis indexadas.",
        )
    else:
        selected_sources = []
        st.warning("API offline — filtros indisponíveis.")

    top_k = st.slider("Trechos recuperados", min_value=3, max_value=15, value=8)

    st.markdown("### Modelo")
    provider = st.selectbox(
        "Provider",
        options=["gemini", "groq"],
        format_func=lambda x: {
            "gemini": "Gemini 2.5 Flash",
            "groq": "Groq Llama 3.3 70B",
        }[x],
    )

    st.divider()
    if st.button("Limpar conversa", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# --- Histórico ---
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    render_message(msg["role"], msg["content"], msg.get("citations"))

# --- Input ---
if question := st.chat_input("Digite sua pergunta sobre a legislação..."):
    st.session_state.messages.append({"role": "user", "content": question})
    render_message("user", question)

    with st.chat_message("assistant"):
        with st.spinner("Buscando trechos relevantes..."):
            response = query_api(question, top_k, selected_sources, provider)

        st.markdown(response["answer"])

        if response.get("citations"):
            st.markdown("##### Fontes na legislacao")
            for cit in response["citations"]:
                render_citation_card(cit)

        if response.get("web_citations"):
            st.markdown("##### Fontes web")
            for cit in response["web_citations"]:
                render_web_citation_card(cit)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": response["answer"],
            "citations": response.get("citations", []),
            "web_citations": response.get("web_citations", []),
            "answer_source": response.get("answer_source", "documents"),
        }
    )
