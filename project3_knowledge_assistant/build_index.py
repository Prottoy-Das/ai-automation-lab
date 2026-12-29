import json
import os
import sqlite3
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from pypdf import PdfReader

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

DOCS_DIR = Path("sample_docs")
DB_PATH = Path("knowledge_base.db")
EMBED_MODEL = "gemini-embedding-001"
CHUNK_SIZE = 450
CHUNK_OVERLAP = 80

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def init_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_file TEXT NOT NULL,
            page_num INTEGER NOT NULL,
            chunk_index INTEGER NOT NULL,
            text TEXT NOT NULL,
            embedding TEXT NOT NULL
        )
        """
    )
    conn.execute("DELETE FROM chunks")
    conn.commit()
    return conn


def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    clean = " ".join(text.split())
    if not clean:
        return []
    chunks = []
    start = 0
    while start < len(clean):
        end = start + size
        chunks.append(clean[start:end])
        if end >= len(clean):
            break
        start += size - overlap
    return chunks


def embed_text(text: str) -> list[float]:
    response = client.models.embed_content(model=EMBED_MODEL, contents=text)
    return list(response.embeddings[0].values)


def main() -> None:
    pdf_files = sorted(DOCS_DIR.glob("*.pdf"))
    if not pdf_files:
        print("No PDF files found in sample_docs/")
        return

    conn = init_db()
    total_chunks = 0

    for pdf_path in pdf_files:
        reader = PdfReader(str(pdf_path))
        for page_idx, page in enumerate(reader.pages, start=1):
            page_text = page.extract_text() or ""
            for c_idx, chunk in enumerate(chunk_text(page_text)):
                vector = embed_text(chunk)
                conn.execute(
                    """
                    INSERT INTO chunks (source_file, page_num, chunk_index, text, embedding)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (pdf_path.name, page_idx, c_idx, chunk, json.dumps(vector)),
                )
                total_chunks += 1
        print(f"Indexed: {pdf_path.name}")

    conn.commit()
    conn.close()
    print(f"Done! Stored {total_chunks} chunks in {DB_PATH}")


if __name__ == "__main__":
    main()