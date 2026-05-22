"""Templates de prompt para o pipeline RAG jurídico."""

from __future__ import annotations

from langchain_core.prompts import ChatPromptTemplate

SYSTEM_PROMPT_TEMPLATE = """\
Você é um assistente especializado em legislação brasileira. Responda à pergunta \
do usuário usando exclusivamente os trechos de lei fornecidos no contexto abaixo.

Regras:
- Cite os trechos usados referenciando o ID entre colchetes, ex: [0], [3].
- Quando um trecho mencionar um artigo específico, inclua a referência completa \
na resposta, ex: "Art. 5º, inciso X da CF/88".
- Se o contexto não contiver informação suficiente, diga isso explicitamente. \
Não invente.
- Use linguagem clara e acessível. Evite juridiquês quando puder.

Contexto:
{context}

Pergunta: {question}"""

PROMPT = ChatPromptTemplate.from_template(SYSTEM_PROMPT_TEMPLATE)


def format_context(retrieved_docs: list[dict]) -> str:
    """Formata os chunks recuperados em texto enumerado para o prompt."""
    parts = []
    for i, doc in enumerate(retrieved_docs):
        ref_parts = [doc.get("source_name", "")]
        if doc.get("article"):
            ref_parts.append(doc["article"])
        if doc.get("section"):
            ref_parts.append(doc["section"])
        ref = " | ".join(p for p in ref_parts if p)

        parts.append(f"[{i}] ({ref})\n{doc['text']}")
    return "\n\n".join(parts)
