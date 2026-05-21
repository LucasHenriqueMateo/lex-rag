"""Configuração centralizada do loguru para toda a aplicação."""

from __future__ import annotations

import sys

from loguru import logger

from lex_rag.config import Settings


def setup_logging() -> None:
    """Configura handlers e formato do loguru conforme Settings."""
    settings = Settings()
    logger.remove()
    logger.add(
        sys.stderr,
        level=settings.log_level,
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <7}</level> | <cyan>{name}</cyan> - {message}",
        colorize=True,
    )
