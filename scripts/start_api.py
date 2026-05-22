"""Inicia o servidor FastAPI com Uvicorn."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import uvicorn

from lex_rag.config import Settings

if __name__ == "__main__":
    s = Settings()
    uvicorn.run(
        "lex_rag.api.main:app",
        host=s.api_host,
        port=s.api_port,
        workers=1,
    )
