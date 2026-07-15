"""
Core RAG logic: given a question, retrieve the most relevant document
chunks and ask the LLM to answer using ONLY that context, with citations
back to the source file. This grounding is what separates RAG from a
plain LLM call — it prevents the model from answering from parametric
memory when it should defer to the actual policy documents.
"""

import os
from langchain_openai import ChatOpenAI
from src.ingest import get_vector_store

SYSTEM_PROMPT = """You are a corporate policy assistant. Answer the user's \
question using ONLY the provided context from company policy documents. \

Rules:
- If the answer is not in the context, say so explicitly. Do not guess or \
use outside knowledge.
- Always cite the source document for each claim, using the format \
[source: filename.md].
- Be concise and direct. Use bullet points for multi-part answers.
- If policies from multiple documents are relevant, cite each separately.
"""


def answer_question(question: str, k: int = 4) -> dict:
    vectordb = get_vector_store()
    retrieved_docs = vectordb.similarity_search(question, k=k)

    context_blocks = []
    for doc in retrieved_docs:
        source = doc.metadata.get("source", "unknown")
        context_blocks.append(f"[source: {source}]\n{doc.page_content}")
    context = "\n\n---\n\n".join(context_blocks)

    llm = ChatOpenAI(model=os.getenv("MODEL_NAME", "gpt-4o-mini"), temperature=0)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
    ]
    response = llm.invoke(messages)

    return {
        "answer": response.content,
        "sources": sorted(set(doc.metadata.get("source", "unknown") for doc in retrieved_docs)),
    }
