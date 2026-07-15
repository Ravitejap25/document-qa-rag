import os
from src.ingest import load_documents


def test_knowledge_base_exists():
    assert os.path.isdir("data/knowledge_base")
    md_files = [f for f in os.listdir("data/knowledge_base") if f.endswith(".md")]
    assert len(md_files) >= 1


def test_documents_load():
    docs = load_documents()
    assert len(docs) >= 1
    for doc in docs:
        assert doc.page_content.strip() != ""
        assert "source" in doc.metadata


def test_project_structure():
    assert os.path.exists("src/ingest.py")
    assert os.path.exists("src/rag_agent.py")
    assert os.path.exists("main.py")
