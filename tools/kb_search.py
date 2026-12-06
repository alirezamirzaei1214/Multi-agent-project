"""KB search tool — search the local knowledge base (RAG) as a registered tool."""
from rag.retriever import retrieve
from tools.registry import register_tool


def kb_search(query: str, top_k: int = 3) -> list[dict]:
    """Search local documents in data/kb_docs/. Returns relevant chunks."""
    return retrieve(query, top_k=top_k)


register_tool(
    "kb_search",
    "search local knowledge base documents; input: query, output: relevant text chunks",
    kb_search,
)
