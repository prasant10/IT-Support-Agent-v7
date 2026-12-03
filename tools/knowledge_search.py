from langchain_core.tools import tool
from rag.service import get_retriever

@tool
def knowledge_search(query: str) -> str:
    """Search local IT support articles using OpenAI embeddings, FAISS and BM25."""
    try:
        results = get_retriever().search(query)
        if not results:
            return "No matching article found in the local knowledge base."
        return "\n\n---\n\n".join(
            f"SOURCE: {r['source']} (chunk {r['chunk'] + 1})\n{r['text']}" for r in results
        )
    except Exception:
        return "Knowledge search is temporarily unavailable. Please try again later."
