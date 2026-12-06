"""RAG ingest: read .txt/.md files from data/kb_docs/, split into chunks."""
import os

import config


def ingest_documents(docs_dir: str | None = None) -> list[dict]:
    """Read every .txt/.md file and split it into overlapping chunks.

    Each chunk: {"doc": filename, "chunk_id": i, "text": ...}
    """
    docs_dir = docs_dir or os.path.join(config.DATA_DIR, "kb_docs")
    chunks = []
    if not os.path.isdir(docs_dir):
        return chunks

    CHUNK_SIZE = 900
    OVERLAP = 150

    for fname in sorted(os.listdir(docs_dir)):
        if not fname.lower().endswith((".txt", ".md")):
            continue
        path = os.path.join(docs_dir, fname)
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
        except Exception:
            continue
        text = " ".join(text.split())
        if len(text) < 50:
            continue
        start = 0
        cid = 0
        while start < len(text):
            chunk = text[start:start + CHUNK_SIZE]
            chunks.append({"doc": fname, "chunk_id": cid, "text": chunk})
            cid += 1
            start += CHUNK_SIZE - OVERLAP
    return chunks
