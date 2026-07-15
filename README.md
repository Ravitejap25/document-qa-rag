# Enterprise Document Q&A Bot

[![CI](https://github.com/Ravitejap25/document-qa-rag/actions/workflows/ci.yml/badge.svg)](https://github.com/Ravitejap25/document-qa-rag/actions)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/)
[![LangChain](https://img.shields.io/badge/framework-LangChain-1C3C3C)](https://www.langchain.com/)
[![Chroma](https://img.shields.io/badge/vector%20store-Chroma-orange)](https://www.trychroma.com/)

> **Part of the Business Ops Agent Suite** — Knowledge Layer.
> Related: [multi-agent-data-pipeline](https://github.com/Ravitejap25/multi-agent-data-pipeline) · [ticket-triage-agent](https://github.com/Ravitejap25/ticket-triage-agent)

A **RAG (Retrieval-Augmented Generation) system** that answers questions about company policy documents with source citations — and refuses to answer when the policy doesn't cover the question, instead of guessing.

## Why this project

Business Systems Analysts field constant policy questions — expense rules, remote work eligibility, vendor approval thresholds. This bot demonstrates a grounded Q&A system that cites its sources, which is the difference between a useful internal tool and a hallucination liability.

## How it fits the suite

This repo is not a sequential pipeline stage — it's a **shared knowledge service** that any stage in the pipeline can query for grounded, cited lookups (e.g. "does this issue violate policy X?" before routing, or checking generated requirements against existing policy instead of inventing constraints).

```mermaid
flowchart LR
    A[1. Intake<br/>data-pipeline] --> B[2. Triage<br/>ticket-triage-agent]
    B --> C[3. Analyze<br/>requirements-analyzer-agent]
    C --> D[4. Resolve<br/>self-healing-pipeline-agent]
    D -.fixes loop back to.-> A

    K[(Knowledge Layer<br/>document-qa-rag<br/>this repo)]
    K -.policy lookups.-> B
    K -.policy lookups.-> C
    K -.policy lookups.-> D

    style K fill:#4f8ef7,color:#fff
```

| # | Repo | Role | Type |
|---|---|---|---|
| 1 | [multi-agent-data-pipeline](https://github.com/Ravitejap25/multi-agent-data-pipeline) | Extract, validate, and report on raw business data | Pipeline stage |
| 2 | [ticket-triage-agent](https://github.com/Ravitejap25/ticket-triage-agent) | Classify and route flagged issues | Pipeline stage |
| 3 | `requirements-analyzer-agent` *(coming soon)* | Turn triaged issues into structured requirements | Pipeline stage |
| 4 | `self-healing-pipeline-agent` *(coming soon)* | Diagnose and fix root causes, closing the loop | Pipeline stage |
| — | `document-qa-rag` (this repo) | Answers policy questions with citations; grounds decisions in stages 2–4 | Shared service |

## Architecture

```mermaid
flowchart LR
    A[Markdown policy docs] --> B[Chunk + Embed]
    B --> C[(Chroma Vector Store)]
    D[User question] --> E[Similarity Search]
    C --> E
    E --> F[LLM with retrieved context]
    F --> G[Answer + Citations]
```

1. **Ingest** — policy docs in `data/knowledge_base/` are split into overlapping chunks and embedded with OpenAI's `text-embedding-3-small`
2. **Store** — chunks + embeddings persist in a local Chroma vector store
3. **Retrieve** — on each question, the top-k most relevant chunks are pulled via similarity search
4. **Generate** — the LLM answers using *only* the retrieved context, citing the source file for every claim, and explicitly says "not covered" if the docs don't address the question

## Getting Started

```bash
git clone https://github.com/Ravitejap25/document-qa-rag.git
cd document-qa-rag
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env          # add your OPENAI_API_KEY
python main.py
```

First run builds the vector store (a few cents in embedding costs for the sample docs); subsequent runs reuse it.

### Try asking:
- *"Can I expense alcohol when meeting a client?"*
- *"How many days a week do hybrid employees need to be in office?"*
- *"What approval do I need for a $50,000 vendor contract?"*
- *"Can I get a company car?"* — this isn't covered by any policy, so watch it correctly say so instead of guessing

### Run tests
```bash
pytest tests/ -v
```

## Sample Interaction

```
Q: Can I expense alcohol when meeting a client?

A: Yes, but with conditions:
- Alcohol is reimbursable only when entertaining clients [source: expense_policy.md]
- Capped at $50 per event [source: expense_policy.md]
- You must include the client's name and company on the expense report [source: expense_policy.md]

Sources: expense_policy.md
```

## Extending This Project

- Swap markdown docs for real PDFs/Confluence exports (add a PDF loader)
- Add a re-ranking step (e.g. Cohere Rerank) for higher precision on ambiguous questions
- Expose as a FastAPI endpoint so other agents in the suite can query it directly
- Add a RAGAS evaluation harness to score faithfulness and answer relevance

## Tech Stack

- **LangChain** — orchestration
- **Chroma** — local vector store
- **OpenAI** — embeddings (`text-embedding-3-small`) + generation (`gpt-4o-mini`, configurable)

## License

MIT
