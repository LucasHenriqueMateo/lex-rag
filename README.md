# Lex RAG

Sistema de consulta a legislação brasileira (Constituição, CDC, LGPD, CLT, entre outras)
com respostas baseadas em recuperação aumentada por geração (RAG).

> Em desenvolvimento.

## Como rodar localmente

Requer Python 3.11+ e `uv`. Obtenha uma chave em [Google AI Studio](https://aistudio.google.com) (free tier).

```bash
uv sync
cp .env.example .env  # preencher GOOGLE_API_KEY
uv run python scripts/download_data.py
uv run python scripts/ingest.py
uv run python scripts/start_api.py &
uv run streamlit run src/lex_rag/ui/app.py
```
