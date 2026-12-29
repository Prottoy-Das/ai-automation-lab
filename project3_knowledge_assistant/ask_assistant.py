import json
import os
import sqlite3
import time
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from google import genai

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

DB_PATH = Path("knowledge_base.db")
EMBED_MODEL = "gemini-embedding-001"
GEN_MODEL = "gemini-3.5-flash-lite"
TOP_K = 3
MIN_SIMILARITY = 0.35

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)


def retrieve_top_chunks(query: str, top_k: int = TOP_K) -> list[dict]:
    q_resp = client.models.embed_content(model=EMBED_MODEL, contents=query)
    q_vec = np.array(q_resp.embeddings[0].values, dtype=np.float32)

    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        "SELECT source_file, page_num, text, embedding FROM chunks"
    ).fetchall()
    conn.close()

    scored = []
    for source_file, page_num, text, emb_json in rows:
        vec = np.array(json.loads(emb_json), dtype=np.float32)
        score = cosine_similarity(q_vec, vec)
        scored.append(
            {
                "source_file": source_file,
                "page_num": page_num,
                "text": text,
                "score": score,
            }
        )

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_k]


def ask_question(question: str) -> dict:
    matches = retrieve_top_chunks(question)
    if not matches or matches[0]["score"] < MIN_SIMILARITY:
        return {
            "question": question,
            "answer": "I could not find this information in the provided business documents.",
            "sources": [],
            "top_score": matches[0]["score"] if matches else 0.0,
        }

    context_blocks = []
    for m in matches:
        source_file = m["source_file"]
        page_num = m["page_num"]
        text = m["text"]
        context_blocks.append(f"[Source: {source_file}, Page {page_num}]\n{text}")
    context_str = "\n\n".join(context_blocks)

    prompt = f"""You are a precise Business Knowledge Assistant.
Answer the user's question using ONLY the context below.
Rules:
1. If the answer is not explicitly in the context, reply exactly: "I could not find this information in the provided business documents."
2. Cite the exact source filename and page number inline like [filename.pdf, Page 1].
3. Keep the answer concise and factual.

Context:
{context_str}

Question: {question}
Answer:"""

    for attempt in range(4):
        try:
            resp = client.models.generate_content(model=GEN_MODEL, contents=prompt)
            break
        except Exception as e:
            if "503" in str(e) and attempt < 3:
                time.sleep(3 * (attempt + 1))
                continue
            raise

    return {
        "question": question,
        "answer": resp.text.strip(),
        "sources": [
            f"{m['source_file']} (Page {m['page_num']}, score={m['score']:.2f})"
            for m in matches
        ],
        "top_score": matches[0]["score"],
    }


if __name__ == "__main__":
    print("=== Business Knowledge Assistant (type 'exit' to quit) ===")
    while True:
        q = input("\nAsk a question: ").strip()
        if not q or q.lower() in {"exit", "quit"}:
            break
        result = ask_question(q)
        print("\nAnswer:", result["answer"])
        if result["sources"]:
            print("Retrieved:", " | ".join(result["sources"]))