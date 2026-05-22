"""FastAPI app com lifespan que inicializa embedder e cliente Qdrant na startup."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from lex_rag.api.routes import router
from lex_rag.logging_config import setup_logging
from lex_rag.retrieval.embeddings import get_embedder
from lex_rag.retrieval.vectorstore import get_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    # Inicializa embedder e cliente uma única vez na startup
    app.state.qdrant_client = get_client()
    app.state.embedder = get_embedder()
    yield
    # Teardown — Qdrant embedded fecha o lock ao sair
    app.state.qdrant_client.close()


app = FastAPI(
    title="Lex RAG",
    description="API de consulta a legislação brasileira com RAG",
    version="0.1.0",
    lifespan=lifespan,
)

# Permite requisições do Streamlit em localhost
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(router)
