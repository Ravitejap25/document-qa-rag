"""
Ingestion pipeline: loads markdown docs from data/knowledge_base, splits
them into overlapping chunks, embeds them, and persists a Chroma vector
store to disk so the RAG agent can query it without re-embedding every run.
"""

import os
import glob
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

KNOWLEDGE_BASE_DIR = "data/knowledge_base"
PERSIST_DIR = "data/chroma_store"


def load_documents() -> list[Document]:
    docs = []
    for path in glob.glob(os.path.join(KNOWLEDGE_BASE_DIR, "*.md")):
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        docs.append(Document(page_content=text, metadata={"source": os.path.basename(path)}))
    return docs


def build_vector_store() -> Chroma:
    docs = load_documents()
    if not docs:
        raise FileNotFoundError(
            f"No .md files found in {KNOWLEDGE_BASE_DIR}. Add documents before ingesting."
        )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=120,
        separators=["\n## ", "\n### ", "\n\n", "\n", " "],
    )
    chunks = splitter.split_documents(docs)

    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

    vectordb = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=PERSIST_DIR,
    )
    return vectordb


def get_vector_store() -> Chroma:
    """Loads the existing persisted store, or builds it if it doesn't exist yet."""
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    if os.path.exists(PERSIST_DIR) and os.listdir(PERSIST_DIR):
        return Chroma(persist_directory=PERSIST_DIR, embedding_function=embeddings)
    return build_vector_store()


if __name__ == "__main__":
    print("Building vector store from knowledge base...")
    vectordb = build_vector_store()
    print(f"Done. Persisted to {PERSIST_DIR}")
