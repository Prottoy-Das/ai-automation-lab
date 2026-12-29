# Project 3: Business Knowledge Assistant (RAG Pipeline)

A grounded Retrieval-Augmented Generation (RAG) assistant that answers internal business questions directly from PDF SOPs and policies—with exact `[filename, Page X]` citations, hallucination refusal guardrails, and an automated evaluation scorecard.

## Key Features
- **Local Vector Index (SQLite):** Chunks PDF documents with page-level metadata and stores `gemini-embedding-001` embeddings locally in `knowledge_base.db`.
- **Grounded Q&A with Citations:** Retrieves top matching chunks via cosine similarity and enforces inline `[filename.pdf, Page X]` citations using `gemini-3.5-flash-lite`.
- **Hallucination Refusal:** Strictly refuses out-of-scope questions with a standardized fallback message when the context does not contain the answer.
- **Automated Retry & Evaluation Scorecard:** Includes retry handling for transient API `503` spikes and an automated test harness (`eval_scorecard.py`) that outputs `eval_report.json`.

## Tech Stack
- Python, Google GenAI SDK (`gemini-embedding-001`, `gemini-3.5-flash-lite`)
- `pypdf`, `fpdf2`, `numpy`, `sqlite3`, `python-dotenv`

## Quick Start
```powershell
python generate_sample_docs.py   # Generates 3 sample business PDFs
python build_index.py            # Builds SQLite vector index (knowledge_base.db)
python ask_assistant.py          # Interactive Q&A CLI
python eval_scorecard.py         # Runs automated accuracy & refusal eval