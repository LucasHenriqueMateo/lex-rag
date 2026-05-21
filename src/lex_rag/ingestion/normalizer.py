"""Converte HTML do Planalto para Markdown limpo."""

from __future__ import annotations

from pathlib import Path

import markdownify
from bs4 import BeautifulSoup
from loguru import logger

# Tags de navegação e lixo que o Planalto inclui no HTML
_TAGS_TO_REMOVE = [
    "script",
    "style",
    "nav",
    "header",
    "footer",
    "noscript",
    "iframe",
    "form",
    "button",
    "input",
]

# Seletores CSS de blocos de navegação comuns no Planalto
_SELECTORS_TO_REMOVE = [
    "div#header",
    "div#footer",
    "div.nav",
    "div.rodape",
    "table.nav",
    "div#topo",
    "div#menu",
    "div#sidebar",
    "div.print-only",
    "div.not-print",
]


def html_to_markdown(html_path: Path, output_path: Path) -> Path:
    """Converte HTML do Planalto para Markdown, removendo navegação e artefatos.

    O resultado é escrito em output_path e o Path é retornado.
    """
    # html.parser é mais tolerante com HTML malformado que o Planalto produz
    html = html_path.read_text(encoding="windows-1252", errors="replace")
    soup = BeautifulSoup(html, "html.parser")

    for tag_name in _TAGS_TO_REMOVE:
        for tag in soup.find_all(tag_name):
            tag.decompose()

    for selector in _SELECTORS_TO_REMOVE:
        for tag in soup.select(selector):
            tag.decompose()

    # Tentar pegar o conteúdo principal; o Planalto usa <div class="textoNorma"> ou similar.
    # Alguns HTMLs do Planalto (ex: Código Civil) têm o conteúdo fora do </body>,
    # então comparamos o tamanho do body com o soup completo antes de decidir.
    body = soup.find("body")
    body_text_len = len(body.get_text()) if body else 0
    full_text_len = len(soup.get_text())

    main = (
        soup.find("div", class_="textoNorma")
        or soup.find("div", id="conteudo")
        or (body if body and body_text_len > full_text_len * 0.5 else soup)
    )

    md = markdownify.markdownify(
        str(main),
        heading_style="ATX",
        bullets="-",
        strip=["a"],  # remove links — não há URLs úteis no corpo da lei
    )

    # Colapsa 3+ linhas em branco consecutivas para no máximo 2
    import re

    md = re.sub(r"\n{3,}", "\n\n", md)
    md = md.strip()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(md, encoding="utf-8")
    logger.info(
        "Normalizado {src} -> {dest} ({kb:.1f} KB)",
        src=html_path.name,
        dest=output_path.name,
        kb=len(md) / 1024,
    )
    return output_path
