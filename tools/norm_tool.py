"""
NormTool — Layer 3 / Paper Table 2.

RAG (retrieval-augmented generation) tool over institutional planning documents.
Uses ChromaDB with OpenAI embeddings to search the sample master plan and
zoning law excerpts stored in data/docs/.
"""

from datetime import datetime
from pathlib import Path
import os

_DOCS_DIR = Path(__file__).parent.parent / "data" / "docs"

# ChromaDB collection is initialised lazily and cached
_chroma_client = None
_collection = None


def _get_collection():
    """Return (or create and populate) the ChromaDB collection."""
    global _chroma_client, _collection
    if _collection is not None:
        return _collection

    import chromadb
    from chromadb.utils import embedding_functions

    _chroma_client = chromadb.Client()  # in-memory

    oai_ef = embedding_functions.OpenAIEmbeddingFunction(
        api_key=os.environ.get("OPENAI_API_KEY", ""),
        model_name="text-embedding-3-small",
    )
    _collection = _chroma_client.get_or_create_collection(
        name="planning_docs",
        embedding_function=oai_ef,
    )

    if _collection.count() == 0:
        _index_documents()

    return _collection


def _chunk_text(text: str, chunk_size: int = 400, overlap: int = 80) -> list[str]:
    """Split text into overlapping character-level chunks."""
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks


def _index_documents() -> None:
    """Read docs from disk and add them to the ChromaDB collection."""
    collection = _collection
    doc_files = {
        "master_plan": _DOCS_DIR / "master_plan_excerpt.txt",
        "zoning_law": _DOCS_DIR / "zoning_law_excerpt.txt",
    }

    ids, documents, metadatas = [], [], []
    for doc_id, path in doc_files.items():
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        chunks = _chunk_text(text)
        for i, chunk in enumerate(chunks):
            chunk_id = f"{doc_id}_chunk_{i:03d}"
            ids.append(chunk_id)
            documents.append(chunk)
            metadatas.append({
                "source": doc_id,
                "filename": path.name,
                "chunk_index": i,
            })

    if ids:
        collection.add(ids=ids, documents=documents, metadatas=metadatas)


def run(input: dict) -> dict:
    """
    Searches planning documents for normative provisions relevant to a query.

    Args:
        input: {
            "query": str   -- natural language question or topic
            "n_results": int  -- number of passages to retrieve (default 4)
            "source_filter": str | None  -- "master_plan" | "zoning_law" | None (both)
        }
    Returns:
        Standard tool contract: result, metadata, confidence, data_gaps.
    """
    query: str = input.get("query", "")
    n_results: int = int(input.get("n_results", 4))
    source_filter: str | None = input.get("source_filter")

    if not query:
        return {
            "result": {"passages": [], "summary": "No query provided."},
            "metadata": {},
            "confidence": 0.0,
            "data_gaps": ["Query string was empty"],
        }

    try:
        collection = _get_collection()
    except Exception as e:
        return {
            "result": {"passages": [], "error": str(e)},
            "metadata": {},
            "confidence": 0.0,
            "data_gaps": [f"ChromaDB initialisation failed: {e}"],
        }

    where = {"source": source_filter} if source_filter else None

    try:
        query_result = collection.query(
            query_texts=[query],
            n_results=min(n_results, collection.count()),
            where=where,
            include=["documents", "metadatas", "distances"],
        )
    except Exception as e:
        return {
            "result": {"passages": [], "error": str(e)},
            "metadata": {},
            "confidence": 0.0,
            "data_gaps": [f"ChromaDB query failed: {e}"],
        }

    passages = []
    for doc, meta, dist in zip(
        query_result["documents"][0],
        query_result["metadatas"][0],
        query_result["distances"][0],
    ):
        passages.append({
            "text": doc,
            "source": meta.get("source"),
            "filename": meta.get("filename"),
            "relevance_score": round(1 - dist, 3),  # convert distance to similarity
        })

    # Sort by relevance descending
    passages.sort(key=lambda p: p["relevance_score"], reverse=True)

    return {
        "result": {
            "query": query,
            "passages": passages,
            "sources_searched": ["master_plan_excerpt.txt", "zoning_law_excerpt.txt"],
        },
        "metadata": {
            "source": "ChromaDB in-memory vector store over sample planning documents",
            "embedding_model": "text-embedding-3-small",
            "timestamp": datetime.now().isoformat(),
            "documents_indexed": collection.count(),
        },
        "confidence": 0.70,
        "data_gaps": [
            "Only two document excerpts available (not the full municipal code)",
            "Documents are synthetic and do not represent any real municipality",
            "Legal interpretation requires human expert validation",
        ],
    }
