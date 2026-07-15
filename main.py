"""
Enterprise Document Q&A Bot
----------------------------
RAG over company policy documents with source citations.

Run with:
    python main.py

First run will build the vector store (embeds all docs in
data/knowledge_base/); subsequent runs reuse the persisted store.
"""

from dotenv import load_dotenv
from src.rag_agent import answer_question

load_dotenv()

SAMPLE_QUESTIONS = [
    "Can I expense alcohol when meeting a client?",
    "How many days a week do hybrid employees need to be in office?",
    "What approval do I need for a $50,000 vendor contract?",
]


def main():
    print("Enterprise Document Q&A Bot")
    print("Ask questions about company policy. Type 'exit' to quit.")
    print(f"Try one of these to start: {SAMPLE_QUESTIONS[0]!r}\n")

    while True:
        question = input("Q: ").strip()
        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue

        result = answer_question(question)
        print(f"\nA: {result['answer']}")
        print(f"Sources: {', '.join(result['sources'])}\n")


if __name__ == "__main__":
    main()
