"""Baixa e normaliza o corpus jurídico do portal Planalto."""

from __future__ import annotations

import sys
from pathlib import Path

# Permite rodar como script sem instalar o pacote em modo de desenvolvimento
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from loguru import logger

from lex_rag.config import Settings
from lex_rag.ingestion.downloader import LAWS_REGISTRY, download_law
from lex_rag.ingestion.normalizer import html_to_markdown

if __name__ == "__main__":
    settings = Settings()
    force = "--force" in sys.argv
    raw_dir = settings.data_raw_dir

    logger.info("Corpus destino: {dir}", dir=raw_dir)

    successes = 0
    failures = []

    for law_id, meta in LAWS_REGISTRY.items():
        html_path = raw_dir / f"{law_id}.html"
        md_path = raw_dir / f"{law_id}.md"

        if md_path.exists() and not force:
            logger.info("Pulando {law_id} (já existe, use --force para re-baixar)", law_id=law_id)
            successes += 1
            continue

        logger.info("Baixando {name} ({law_id})...", name=meta["name"], law_id=law_id)
        try:
            download_law(law_id, meta["url"], raw_dir)
            html_to_markdown(html_path, md_path)
            successes += 1
        except Exception as e:
            logger.error("Falha em {law_id}: {err}", law_id=law_id, err=e)
            failures.append(law_id)

    logger.info(
        "Concluído: {ok} leis baixadas, {fail} falhas",
        ok=successes,
        fail=len(failures),
    )
    if failures:
        logger.warning("Leis com falha: {laws}", laws=", ".join(failures))
        sys.exit(1)
