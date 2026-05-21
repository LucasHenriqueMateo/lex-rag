"""Download de leis do portal Planalto e persistência local."""

from __future__ import annotations

import time
from pathlib import Path

import httpx
from loguru import logger

LAWS_REGISTRY: dict[str, dict] = {
    "CF88": {
        "name": "Constituição Federal de 1988",
        "url": "https://www.planalto.gov.br/ccivil_03/constituicao/constituicao.htm",
    },
    "CC": {
        "name": "Código Civil (Lei 10.406/2002)",
        "url": "https://www.planalto.gov.br/ccivil_03/leis/2002/L10406compilada.htm",
    },
    "CDC": {
        "name": "Código de Defesa do Consumidor (Lei 8.078/1990)",
        "url": "https://www.planalto.gov.br/ccivil_03/leis/L8078compilado.htm",
    },
    "CLT": {
        "name": "Consolidação das Leis do Trabalho",
        "url": "https://www.planalto.gov.br/ccivil_03/decreto-lei/del5452.htm",
    },
    "LGPD": {
        "name": "Lei Geral de Proteção de Dados (Lei 13.709/2018)",
        "url": "https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/L13709.htm",
    },
    "MCI": {
        "name": "Marco Civil da Internet (Lei 12.965/2014)",
        "url": "https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2014/lei/l12965.htm",
    },
    "LL": {
        "name": "Lei de Licitações (Lei 14.133/2021)",
        "url": "https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/L14133.htm",
    },
    "CP": {
        "name": "Código Penal (Decreto-Lei 2.848/1940)",
        "url": "https://www.planalto.gov.br/ccivil_03/decreto-lei/del2848compilado.htm",
    },
}

_MAX_RETRIES = 3
_BACKOFF_BASE = 2.0


def download_law(law_id: str, url: str, output_dir: Path) -> Path:
    """Baixa o HTML de uma lei do Planalto e salva em output_dir/{law_id}.html.

    Tenta até _MAX_RETRIES vezes com backoff exponencial em caso de falha de rede.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    dest = output_dir / f"{law_id}.html"

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.5",
    }

    for attempt in range(1, _MAX_RETRIES + 1):
        try:
            with httpx.Client(follow_redirects=True, timeout=60.0, headers=headers) as client:
                response = client.get(url)
                response.raise_for_status()
            dest.write_bytes(response.content)
            logger.info(
                "Baixado {law_id} ({size} bytes)", law_id=law_id, size=len(response.content)
            )
            return dest
        except httpx.HTTPStatusError as e:
            logger.error(
                "HTTP {status} ao baixar {law_id} (tentativa {attempt}/{max})",
                status=e.response.status_code,
                law_id=law_id,
                attempt=attempt,
                max=_MAX_RETRIES,
            )
            if attempt == _MAX_RETRIES:
                raise
        except httpx.RequestError as e:
            logger.warning(
                "Falha de rede ao baixar {law_id} (tentativa {attempt}/{max}): {err}",
                law_id=law_id,
                attempt=attempt,
                max=_MAX_RETRIES,
                err=e,
            )
            if attempt == _MAX_RETRIES:
                raise
            time.sleep(_BACKOFF_BASE**attempt)

    raise RuntimeError(f"Não foi possível baixar {law_id} após {_MAX_RETRIES} tentativas.")
