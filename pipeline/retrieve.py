from __future__ import annotations

from dataclasses import dataclass

from .embed import get_collection, get_model


@dataclass
class RetrievedChunk:
    text: str
    source: str
    distance: float


def retrieve(query: str, k: int = 4) -> list[RetrievedChunk]:
    """Return the top-k chunks most relevant to `query`, closest first."""
    model = get_model()
    query_vec = model.encode([query]).tolist()

    collection = get_collection()
    results = collection.query(query_embeddings=query_vec, n_results=k)

    # ChromaDB returns a list-of-lists (one inner list per query). We sent one
    # query, so we take index [0] of each field.
    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    return [
        RetrievedChunk(text=doc, source=meta.get("source", "unknown"), distance=dist)
        for doc, meta, dist in zip(documents, metadatas, distances)
    ]


if __name__ == "__main__":
    # Quick manual test: `python -m pipeline.retrieve` (after building the index).
    for hit in retrieve("how do I find an item in a sorted list?"):
        print(f"[{hit.source}] distance={hit.distance:.3f}\n  {hit.text[:120]}...\n")
