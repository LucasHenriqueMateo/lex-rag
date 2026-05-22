"""Configurações da aplicação via pydantic-settings."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    qdrant_path: str = "./qdrant_db"
    qdrant_collection: str = "lex_rag"
    embedding_model: str = "BAAI/bge-m3"
    embedding_device: str = "cpu"
    llm_provider: Literal["gemini", "groq"] = "gemini"
    google_api_key: str = ""
    groq_api_key: str = ""
    tavily_api_key: str = ""
    similarity_threshold: float = 0.45
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    data_raw_dir: Path = Path("data/raw")
    log_level: str = "INFO"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
