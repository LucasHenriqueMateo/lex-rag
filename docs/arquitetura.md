# Arquitetura do Lex RAG

## Visão Geral

Sistema de RAG (Retrieval-Augmented Generation) sobre corpus jurídico brasileiro público.
Pipeline offline de ingestão e pipeline online de consulta. Qdrant roda em modo embedded local, sem servidor externo. LLM via API externa.

## Diagrama de Fluxo

```mermaid
flowchart LR
    subgraph Offline["Pipeline de Ingestão (offline)"]
        D1[download_data.py] --> D2[data/raw/*.md]
        D2 --> D3[Loader + Chunker]
        D3 --> D4[BGE-M3 encoder]
        D4 --> D5[(Qdrant local)]
    end

    subgraph Online["Pipeline de Consulta (online)"]
        U[Usuário] -->|pergunta| ST[Streamlit UI]
        ST -->|POST /query| API[FastAPI :8000]
        API --> EMB[BGE-M3 encode query]
        EMB --> RET[Retriever top-k]
        RET --> D5
        D5 -->|chunks + metadata| RET
        RET --> P[Prompt com citação]
        P --> LLM{{Gemini 2.5 Flash / Groq}}
        LLM -->|resposta + citações| API
        API --> ST
        ST -->|markdown + cards| U
    end
```

## Componentes Principais

### Ingestão

- **Download**: `httpx` busca HTML do `planalto.gov.br`, persistido em `data/raw/`.
- **Normalização**: `BeautifulSoup` + `markdownify` converte HTML → Markdown limpo.
- **Chunking**: `RecursiveCharacterTextSplitter` com separadores específicos para legislação brasileira (`\nArt. `, `\nCAPÍTULO `, etc.), chunk_size=512 chars, overlap=64.
- **Metadata**: regex extrai `article` e `section` de cada chunk para citações precisas.
- **Idempotência**: SHA-1 do arquivo comparado com o payload indexado; skip se igual.

### Vetor Store

Qdrant em modo embedded (sem Docker). Coleção com 1024 dimensões, distância COSINE.
Limitação conhecida: não suporta múltiplos processos no mesmo path — ingestão e API não podem rodar simultaneamente.

### Retrieval

BGE-M3 (BAAI/bge-m3) encoda a query; `query_points` do Qdrant busca os k chunks mais próximos. Filtro opcional por `source_id`.

### Geração

Prompt instrui o modelo a citar os trechos pelo índice `[N]` e mencionar artigos por extenso. Provider configurável via `LLM_PROVIDER` no `.env`:
- **Gemini 2.5 Flash** (default): free tier 1500 req/dia.
- **Groq Llama 3.3 70B**: alternativa para demos ao vivo (~300 tok/s).

### API

FastAPI com `lifespan` que inicializa embedder e cliente Qdrant na startup (uma única vez). 1 worker (uvicorn) para não duplicar o modelo em RAM. Endpoints: `GET /health`, `GET /sources`, `POST /query`.

### UI

Streamlit com tema sóbrio (serif, azul-marinho). Chat com histórico em `st.session_state`, citações renderizadas como cards HTML com lei, artigo, trecho e link para o Planalto.

## Stack

Python 3.11+, Qdrant embedded, BGE-M3 (sentence-transformers), LangChain LCEL, FastAPI, Streamlit, pydantic-settings, loguru, uv.

## Decisões Técnicas

| Decisão | Justificativa |
|---------|---------------|
| Qdrant embedded | Sem Docker, persistência em arquivos locais, ideal para portfólio |
| BGE-M3 | Top tier multilíngue PT-BR no MTEB, Apache 2.0 |
| Gemini 2.5 Flash | Free tier mais generoso do mercado (1500 req/dia, sem cartão) |
| RecursiveCharacterTextSplitter PT-aware | Preserva fronteiras de artigo melhor que splitter genérico |
| FastAPI 1 worker | Embedder em memória uma única vez; demo single-user |
| Corpus do Planalto | Público, estruturado, citações verificáveis |

## Corpus Indexado

| Lei | Sigla | Fonte |
|-----|-------|-------|
| Constituição Federal de 1988 | CF88 | planalto.gov.br |
| Código Civil (Lei 10.406/2002) | CC | planalto.gov.br |
| Código de Defesa do Consumidor | CDC | planalto.gov.br |
| Consolidação das Leis do Trabalho | CLT | planalto.gov.br |
| Lei Geral de Proteção de Dados | LGPD | planalto.gov.br |
| Marco Civil da Internet | MCI | planalto.gov.br |
| Lei de Licitações (Lei 14.133/2021) | LL | planalto.gov.br |
| Código Penal | CP | planalto.gov.br |
