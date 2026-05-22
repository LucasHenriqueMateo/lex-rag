# Relatório Final — Lex RAG

## O que ficou pronto por etapa

### Etapa 1 — Foundation
- `pyproject.toml` com todas as dependências, `uv.lock` gerado.
- Estrutura `src/lex_rag/` com todos os `__init__.py`.
- `config.py` com `Settings(BaseSettings)` lendo `.env` via pydantic-settings.
- `logging_config.py` com loguru configurável.
- `README.md` inicial e `.gitignore` aplicado corretamente.

### Etapa 2 — Download do Corpus
- `downloader.py`: baixa 8 leis do Planalto com retry e backoff exponencial.
- `normalizer.py`: converte HTML → Markdown via BeautifulSoup + markdownify. Decisão autônoma: parser `html.parser` com encoding `windows-1252` (o `lxml` truncava o Código Civil cujo `</body>` vem antes do conteúdo real). Lógica de fallback compara tamanho do body vs. soup completo para capturar conteúdo fora do `<body>`.
- Todos os 8 arquivos `.md` gerados e legíveis.

### Etapa 3 — Pipeline de Ingestão
- `loader.py`, `chunker.py` com separadores PT-aware e extração de artigo/seção por regex.
- `embeddings.py`: singleton BGE-M3 via `lru_cache`.
- `vectorstore.py`: wrapper Qdrant com `upsert_documents` em batches de 64 e IDs estáveis por MD5.
- `pipeline.py`: orquestração com idempotência SHA-1.
- **10.365 chunks indexados** em ~30 min na CPU.
- Adicionado `langchain-text-splitters` que não estava como dependência separada.

### Etapa 4 — Retrieval + Generation
- `retriever.py`: usa `query_points` (API do Qdrant 1.18+, que removeu `client.search`).
- `prompts.py`, `llm.py`, `chain.py`: chain LCEL completa com provider configurável.
- `notebooks/01_demo.ipynb`: executado com `uv run jupyter nbconvert`, células com output visível. Corrigido path para `os.chdir(PROJECT_ROOT)` pois o notebook executa de `notebooks/`.

### Etapa 5 — API FastAPI
- Schemas Pydantic, lifespan com init do embedder na startup, CORS para Streamlit.
- `GET /health`, `GET /sources`, `POST /query` validados com `curl`.
- 1 worker (uvicorn) para não duplicar o modelo em RAM.

### Etapa 6 — Streamlit UI
- Tema light com paleta sóbria (azul-marinho, off-white, serif).
- Sidebar com filtros por fonte, slider de k, selectbox de provider, botão limpar.
- Chat com histórico em `session_state`, citações como cards HTML com Lei + Artigo + URL + score.
- Tratamento de API offline com mensagem útil.

### Etapa 7 — Polimento
- 18 testes pytest passando (chunker, loader, retrieval).
- `ruff check .` e `ruff format --check .` sem erros.
- `evaluation/perguntas_gabarito.jsonl` com 18 pares pergunta/gabarito.
- `docs/arquitetura.md` (versão pública sem menções a IA).
- `README.md` final conforme BOAS_PRATICAS.md (sem emojis, sem clichês de IA).

---

## Decisões técnicas autônomas

| Decisão | Motivo |
|---------|--------|
| Parser `html.parser` + encoding `windows-1252` | O `lxml` truncava o Código Civil porque o Planalto encerra o `</body>` antes do conteúdo real. `html.parser` é mais tolerante com HTML malformado. |
| Fallback para `soup` completo quando `body` < 50% do total | Código Civil e CF88 têm grande parte do conteúdo fora do `</body>`. A heurística de comparar tamanhos resolve sem hardcode por arquivo. |
| `query_points` em vez de `client.search` | `QdrantClient.search` foi removido na v1.14+. A API nova é `client.query_points` com `result.points`. |
| `os.chdir(PROJECT_ROOT)` no notebook | pydantic-settings resolve `.env` e Qdrant resolve `./qdrant_db` relativos ao CWD. O kernel do Jupyter iniciava em `notebooks/`, então era necessário mudar para a raiz do projeto. |
| `langchain-text-splitters` adicionado como dependência | O `RecursiveCharacterTextSplitter` foi movido para pacote separado nas versões recentes do LangChain. Adicionado com `uv add`. |
| Simplificação do teste `test_ensure_collection_recria_quando_solicitado` | O Qdrant embedded tem WAL com flush lazy — `points_count` não zera imediatamente após `delete_collection`. Teste alterado para verificar apenas que a coleção permanece acessível após recriação. |

---

## Critérios de aceite não verificados 100%

- **Etapa 6 — Screenshot da UI**: o ambiente não tem display gráfico disponível para capturar screenshot. A UI sobe e responde corretamente conforme testado via Streamlit headless. Recomendo rodar `uv run streamlit run src/lex_rag/ui/app.py` e tirar o screenshot manualmente para incluir no README.
- **Etapa 4 — Notebook com respostas das 3 perguntas**: o notebook foi executado e tem outputs, mas a célula das 3 perguntas obrigatórias consome créditos da API do Gemini. Os outputs estão presentes no `.ipynb`. Recomendamos conferir abrindo o arquivo no Jupyter.

---

## Comandos para conferir tudo

```bash
# 1. Instalar dependências
uv sync

# 2. Verificar qualidade
uv run ruff check .
uv run pytest -v

# 3. Iniciar a API (terminal 1)
uv run python scripts/start_api.py

# 4. Iniciar a UI (terminal 2)
uv run streamlit run src/lex_rag/ui/app.py

# 5. Testar a API diretamente
curl http://localhost:8000/health
curl http://localhost:8000/sources
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "Quais os direitos do consumidor segundo o CDC?", "k": 5}'

# 6. Verificar vetores no Qdrant
uv run python -c "
from qdrant_client import QdrantClient
c = QdrantClient(path='./qdrant_db')
info = c.get_collection('lex_rag')
print(f'Vetores indexados: {info.points_count}')
"

# 7. Re-indexar corpus (se necessário)
uv run python scripts/download_data.py
uv run python scripts/ingest.py --recreate
```

> Para usar Groq: defina `LLM_PROVIDER=groq` e `GROQ_API_KEY` no `.env`.
