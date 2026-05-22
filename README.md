# Lex RAG

Sistema de consulta a legislação brasileira (Constituição Federal, CDC, CLT, LGPD, entre outras) com respostas geradas por LLM e rastreáveis até o artigo de origem. Quando a pergunta está fora do corpus jurídico indexado, o sistema detecta automaticamente e recai para busca web via Tavily, citando as fontes encontradas.

## Demonstração

Pergunta fora do corpus — resposta via busca web:

![Fallback para busca web](screenshots/screenshot-1.png)

Pergunta sobre o corpus — resposta com citações da legislação:

![Resposta via documentos indexados](screenshots/screenshot-2.png)

## Como funciona

A pergunta é convertida em embeddings com BGE-M3 e buscada no índice vetorial local (Qdrant embedded). Os trechos mais relevantes são enviados para o Gemini 2.5 Flash com instruções para citar os artigos usados. Se o LLM indicar que o contexto é insuficiente, o pipeline detecta essa sinalização e aciona busca web via Tavily, retornando a resposta com fontes online diferenciadas na UI.

Decisões de arquitetura e fluxo completo: [docs/arquitetura.md](docs/arquitetura.md).

## Corpus

8 leis indexadas, obtidas diretamente do portal oficial do Planalto:

| ID | Lei |
|---|---|
| CF88 | Constituição Federal de 1988 |
| CC | Código Civil (Lei 10.406/2002) |
| CDC | Código de Defesa do Consumidor (Lei 8.078/1990) |
| CLT | Consolidação das Leis do Trabalho (Decreto-Lei 5.452/1943) |
| LGPD | Lei Geral de Proteção de Dados (Lei 13.709/2018) |
| MCI | Marco Civil da Internet (Lei 12.965/2014) |
| LL | Lei de Licitações (Lei 14.133/2021) |
| CP | Código Penal (Decreto-Lei 2.848/1940) |

## Rodar localmente

Requer Python 3.11+ e [`uv`](https://docs.astral.sh/uv/).

```bash
uv sync
cp .env.example .env
```

Preencha as chaves no `.env`:

| Variável | Onde obter | Obrigatório |
|---|---|---|
| `GOOGLE_API_KEY` | [Google AI Studio](https://aistudio.google.com) — free tier, 1500 req/dia | Sim (ou Groq) |
| `GROQ_API_KEY` | [console.groq.com](https://console.groq.com) — free tier, 30 req/min | Só se `LLM_PROVIDER=groq` |
| `TAVILY_API_KEY` | [app.tavily.com](https://app.tavily.com) — free tier, 1000 buscas/mês | Para o fallback web |

```bash
uv run python scripts/download_data.py    # baixa o corpus do Planalto
uv run python scripts/ingest.py           # indexa no Qdrant local (~10 min, CPU)
uv run python scripts/start_api.py &      # API em :8000
uv run streamlit run src/lex_rag/ui/app.py
```

## Exemplos de pergunta

- Quais são os direitos básicos do consumidor segundo o CDC?
- O que a LGPD diz sobre consentimento de dados de menores?
- Quais hipóteses caracterizam justa causa pela CLT?
- O que é habeas corpus e quando pode ser utilizado?
- Quais são as modalidades de licitação previstas na Lei 14.133/2021?

## Stack

Python 3.11, Qdrant (embedded local, sem Docker), BGE-M3 para embeddings via `sentence-transformers`, Gemini 2.5 Flash como LLM principal (Groq Llama 3.3 70B como alternativa selecionável), Tavily para fallback de busca web, LangChain LCEL para orquestração, FastAPI + Uvicorn para a camada de API, Streamlit para a UI, `pydantic-settings`, `loguru`, `uv`.

## Testes

```bash
uv run pytest -v
uv run ruff check .
```
