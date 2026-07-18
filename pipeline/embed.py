from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

from .ingest import Chunk, build_chunks

VECTORDB_DIR = Path(__file__).resolve().parent.parent / "vectordb"
COLLECTION_NAME = "docs"
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_model(name: str = EMBED_MODEL_NAME) -> SentenceTransformer:
    # Load the embedding model once and reuse it (loading is slow)
    return SentenceTransformer(name)


def get_collection():
   # Open (or create) the ChromaDB collection that holds the vectors.
    client = chromadb.PersistentClient(path=str(VECTORDB_DIR))
    return client.get_or_create_collection(name=COLLECTION_NAME)


def build_index() -> int:
    # Embed every chunk and (re)load them all into ChromaDB. Returns the chunk count.
    chunks: list[Chunk] = build_chunks()
    if not chunks:
        raise SystemExit("No chunks found. Add .md files to data/raw/ first.")

    model = get_model()
    texts = [c.text for c in chunks]
    # encode() returns a NumPy array; ChromaDB wants plain Python lists.
    embeddings = model.encode(texts, show_progress_bar=True).tolist()

    client = chromadb.PersistentClient(path=str(VECTORDB_DIR))
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass  # first run: nothing to delete yet
    collection = client.get_or_create_collection(name=COLLECTION_NAME)

    collection.add(
        ids=[c.id for c in chunks],
        documents=texts,
        embeddings=embeddings,
        metadatas=[{"source": c.source} for c in chunks],
    )
    return len(chunks)
