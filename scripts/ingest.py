"""Executa o pipeline de ingestão no Qdrant local."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from lex_rag.config import Settings
from lex_rag.ingestion.pipeline import run_ingestion
from lex_rag.logging_config import setup_logging

if __name__ == "__main__":
    setup_logging()
    settings = Settings()
    recreate = "--recreate" in sys.argv
    run_ingestion(settings.data_raw_dir, recreate=recreate)
