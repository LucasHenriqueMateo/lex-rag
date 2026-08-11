# Lex RAG

![Python](https://img.shields.io/badge/python-3.11%2B-blue) ![Qdrant](https://img.shields.io/badge/vector%20store-Qdrant-DC244C) ![Gemini](https://img.shields.io/badge/LLM-Gemini%202.5%20Flash-4285F4) ![Fallback](https://img.shields.io/badge/fallback-web%20search-orange)

**A RAG system for querying Brazilian legislation — every answer is traceable to the exact source article. When a question falls outside the indexed legal corpus, the system detects it automatically and falls back to live web search, citing its sources.**

## Table of Contents

- [Why this project](#why-this-project)
- [Demo](#demo)
- [How it works](#how-it-works)
- [Indexed corpus](#indexed-corpus)
- [Tech stack](#tech-stack)
- [Getting started](#getting-started)
- [Example questions](#example-questions)
- [Testing](#testing)

## Why this project

Generic LLMs hallucinate legal citations. This system constrains every answer to a locally-indexed corpus of actual Brazilian statutes and forces the model to cite the specific article it drew from — and, critically, it knows when it *doesn't* know: if the retrieved context is insufficient, it says so and automatically falls back to a live web search instead of guessing, clearly labeling those answers as coming from an external source rather than the legal corpus.

## Demo

![Out-of-corpus question ("Is 2026 an election year in Brazil?") — the system detects the corpus has no answer and falls back to Tavily web search, citing web sources with relevance scores](./screenshots/screenshot-1.png)

![In-corpus question about the LGPD's rules for processing sensitive data without consent — answered with a direct citation to Article 11 of Law 13.709/2018](./screenshots/screenshot-2.png)

## How it works

```mermaid
flowchart TD
    Q[User question] --> EMB["Embed with BGE-M3"]
    EMB --> QD[("Qdrant vector index<br/>8 Brazilian laws, embedded/local")]
    QD --> CTX[Top-k relevant articles]
    CTX --> LLM["Gemini 2.5 Flash<br/>generates answer, cites articles"]
    LLM --> CHECK{Context sufficient?}
    CHECK -->|Yes| ANS1[Answer with legislation citations]
    CHECK -->|"No — LLM flags insufficient context"| WEB["Tavily web search fallback"]
    WEB --> ANS2["Answer with online sources<br/>(visually flagged as non-corpus in the UI)"]
```

The question is embedded with **BGE-M3** and searched against a local, embedded **Qdrant** vector index (no Docker required). The most relevant excerpts are sent to **Gemini 2.5 Flash** with instructions to cite the specific articles used. If the model signals the retrieved context is insufficient, the pipeline detects that signal and triggers a **Tavily** web search instead, returning an answer with online sources visually distinguished in the UI from corpus-backed ones.

Full architecture decisions: [`docs/arquitetura.md`](./docs/arquitetura.md).

## Indexed corpus

8 statutes, sourced directly from the official [Planalto](https://www.planalto.gov.br) government portal:

| Code | Law |
|---|---|
| CF88 | Federal Constitution of 1988 |
| CC | Civil Code (Law 10.406/2002) |
| CDC | Consumer Protection Code (Law 8.078/1990) |
| CLT | Consolidated Labor Laws (Decree-Law 5.452/1943) |
| LGPD | General Data Protection Law (Law 13.709/2018) |
| MCI | Brazilian Internet Civil Framework (Law 12.965/2014) |
| LL | Public Procurement Law (Law 14.133/2021) |
| CP | Penal Code (Decree-Law 2.848/1940) |

## Tech stack

| Concern | Choice |
|---|---|
| Language | Python 3.11 |
| Vector store | Qdrant (embedded, local — no Docker) |
| Embeddings | BGE-M3 via `sentence-transformers` |
| LLM (primary) | Gemini 2.5 Flash |
| LLM (alternative) | Groq Llama 3.3 70B (selectable) |
| Web fallback | Tavily |
| Orchestration | LangChain LCEL |
| API | FastAPI + Uvicorn |
| UI | Streamlit |
| Config / logging | pydantic-settings, loguru |
| Tooling | uv |

## Getting started

**Prerequisites**: Python 3.11+ and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/LucasHenriqueMateo/lex-rag.git
cd lex-rag
uv sync
cp .env.example .env
```

Fill in the keys in `.env`:

| Variable | Get it at | Required |
|---|---|---|
| `GOOGLE_API_KEY` | Google AI Studio — free tier, 1,500 req/day | Yes (or Groq) |
| `GROQ_API_KEY` | console.groq.com — free tier, 30 req/min | Only if `LLM_PROVIDER=groq` |
| `TAVILY_API_KEY` | app.tavily.com — free tier, 1,000 searches/month | For the web fallback |

```bash
uv run python scripts/download_data.py    # downloads the corpus from Planalto
uv run python scripts/ingest.py           # indexes into local Qdrant (~10 min, CPU)
uv run python scripts/start_api.py &      # API on :8000
uv run streamlit run src/lex_rag/ui/app.py
```

## Example questions

> The system answers in Portuguese, the language of the source legislation. Questions below are translated to English for readability.

- "What are consumers' basic rights under the CDC?"
- "What does the LGPD say about consent for minors' data?"
- "Which conditions constitute 'just cause' termination under the CLT?"
- "What is *habeas corpus* and when can it be used?"
- "What procurement modalities does Law 14.133/2021 provide for?"

## Testing

```bash
uv run pytest -v
uv run ruff check .
```
