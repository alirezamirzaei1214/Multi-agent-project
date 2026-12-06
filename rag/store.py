"""RAG store: keyword-inverted-index store (no external vector DB needed).
Lightweight, pure Python, works everywhere — good enough for a local KB."""
import json
import math
import os
import re
from collections import Counter, defaultdict

import config

STORE_PATH = os.path.join(config.DATA_DIR, "rag_store.json")
STOPWORDS = set("""the a an and or of to in on for with is are was were be been it its this that
از به با که در این است بود برای و یا تا هم می شود های را اینجا آنچه""".split())

_store = {"chunks": [], "index": defaultdict(list)}


def build_store(chunks: list[dict]) -> int:
    """(Re)build the store from chunks. Returns number of chunks stored."""
    _store["chunks"] = chunks
    index = defaultdict(list)
    for i, ch in enumerate(chunks):
        words = re.findall(r"[\w\u0600-\u06FF]+", ch["text"].lower())
        for w in set(words) - STOPWORDS:
            index[w].append(i)
    _store["index"] = index

    os.makedirs(config.DATA_DIR, exist_ok=True)
    with open(STORE_PATH, "w", encoding="utf-8") as f:
        json.dump({"chunks": chunks,
                   "index": {k: v for k, v in index.items()}},
                  f, ensure_ascii=False)
    return len(chunks)


def _load() -> None:
    if _store["chunks"]:
        return
    if not os.path.exists(STORE_PATH):
        return
    with open(STORE_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    _store["chunks"] = data["chunks"]
    _store["index"] = defaultdict(list, data["index"])


def search(query: str, top_k: int = 3) -> list[dict]:
    """Score chunks by keyword overlap (TF-IDF-lite) and return the best ones."""
    _load()
    if not _store["chunks"]:
        return []
    words = [w for w in re.findall(r"[\w\u0600-\u06FF]+", query.lower())
             if w not in STOPWORDS]
    if not words:
        return []

    n = len(_store["chunks"])
    scores = Counter()
    for w in set(words):
        postings = _store["index"].get(w, [])
        if not postings:
            continue
        idf = math.log(1 + n / len(postings))
        for i in postings:
            scores[i] += idf

    results = []
    for i, _s in scores.most_common(top_k):
        ch = _store["chunks"][i]
        results.append({"doc": ch["doc"], "chunk_id": ch["chunk_id"],
                        "text": ch["text"], "score": round(_s, 3)})
    return results
