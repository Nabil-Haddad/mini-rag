from __future__ import annotations

from pathlib import Path

import chromadb

from .embed import embed_texts
from .ingest import Chunk, build_chunks

VECTORDB_DIR = Path(__file__).resolve().parent.parent / "vectordb"
COLLECTION_NAME = "docs"


def get_collection():
    # Open (or create) the ChromaDB collection that holds the vectors.
    client = chromadb.PersistentClient(path=str(VECTORDB_DIR))
    return client.get_or_create_collection(name=COLLECTION_NAME)


def build_index() -> int:
    # Embed every chunk and (re)load them all into ChromaDB. Returns the chunk count.
    chunks: list[Chunk] = build_chunks()
    if not chunks:
        raise SystemExit("No chunks found. Add .md files to data/raw/ first.")

    texts = [c.text for c in chunks]
    embeddings = embed_texts(texts, show_progress=True)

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
