"""Fixtures compartilhadas para os testes."""

from __future__ import annotations

from pathlib import Path

import pytest
from langchain_core.documents import Document
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams


@pytest.fixture
def sample_document() -> Document:
    """Documento de exemplo com artigo detectável."""
    return Document(
        page_content=(
            "Art. 5º Todos são iguais perante a lei, sem distinção de qualquer natureza, "
            "garantindo-se aos brasileiros e aos estrangeiros residentes no País a "
            "inviolabilidade do direito à vida, à liberdade, à igualdade, à segurança "
            "e à propriedade, nos termos seguintes:\n\n"
            "CAPÍTULO I\nDos Direitos e Deveres Individuais e Coletivos\n\n"
            "I - homens e mulheres são iguais em direitos e obrigações, nos termos desta Constituição;\n"
            "II - ninguém será obrigado a fazer ou deixar de fazer alguma coisa senão em virtude de lei;"
        ),
        metadata={
            "source_id": "CF88",
            "source_name": "Constituição Federal de 1988",
            "source_url": "https://www.planalto.gov.br/ccivil_03/constituicao/constituicao.htm",
        },
    )


@pytest.fixture
def tmp_qdrant(tmp_path: Path) -> QdrantClient:
    """Cliente Qdrant em diretório temporário para testes isolados."""
    client = QdrantClient(path=str(tmp_path / "qdrant_test"))
    client.create_collection(
        collection_name="test_collection",
        vectors_config=VectorParams(size=4, distance=Distance.COSINE),
    )
    return client
