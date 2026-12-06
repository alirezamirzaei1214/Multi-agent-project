"""RAG retriever: question -> most relevant local KB chunks."""
from rag import store
from rag.ingest import ingest_documents


def rebuild_index() -> int:
    """Ingest docs from data/kb_docs/ and (re)build the search index."""
    chunks = ingest_documents()
    if not chunks:
        return 0
    return store.build_store(chunks)


def retrieve(query: str, top_k: int = 3) -> list[dict]:
    """Return relevant chunks from the local KB (empty list if no KB built)."""
    if not store._store["chunks"]:
        rebuild_index()
    return store.search(query, top_k=top_k)
