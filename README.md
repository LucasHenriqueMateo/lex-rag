# Lex RAG

Sistema de consulta a legislação brasileira (Constituição Federal, Códigos Civil, Penal e do Consumidor, CLT, LGPD, Marco Civil e Lei de Licitações) com respostas baseadas em recuperação aumentada por geração (RAG).

## Como funciona

A pergunta é convertida em embeddings com BGE-M3 e buscada num índice vetorial local (Qdrant embedded). Os trechos mais relevantes são enviados para o Gemini 2.5 Flash junto com instruções para citar os artigos usados na resposta. Cada resposta inclui referências rastreáveis ao portal do Planalto.

Arquitetura detalhada e decisões técnicas: [docs/arquitetura.md](docs/arquitetura.md).

## Rodar localmente

Requer Python 3.11+ e `uv`. Obtenha uma chave em [Google AI Studio](https://aistudio.google.com) (free tier, sem cartão).

```bash
uv sync
cp .env.example .env   # preencher GOOGLE_API_KEY
uv run python scripts/download_data.py
uv run python scripts/ingest.py         # ~10 min na primeira vez (CPU)
uv run python scripts/start_api.py &    # API em :8000
uv run streamlit run src/lex_rag/ui/app.py
```

Para usar Groq em vez do Gemini, defina `LLM_PROVIDER=groq` e `GROQ_API_KEY` no `.env`.

## Exemplos de pergunta

- Quais são os direitos básicos do consumidor segundo o CDC?
- O que a LGPD diz sobre consentimento de dados de menores?
- Quais hipóteses caracterizam justa causa pela CLT?
- O que é habeas corpus e quando pode ser utilizado?
- Quais são as modalidades de licitação previstas na Lei 14.133/2021?

## Stack

Python 3.11, Qdrant (embedded local), BGE-M3 para embeddings (via sentence-transformers), Gemini 2.5 Flash como LLM (Groq Llama 3.3 como alternativa), LangChain LCEL para orquestração, FastAPI + Uvicorn, Streamlit, pydantic-settings, loguru, uv.

## Rodar os testes

```bash
uv run pytest -v
uv run ruff check .
```
