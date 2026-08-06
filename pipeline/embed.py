from __future__ import annotations

from functools import lru_cache

from sentence_transformers import SentenceTransformer

EMBED_MODEL_NAME = "all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_model(name: str = EMBED_MODEL_NAME) -> SentenceTransformer:
    # Load the embedding model once and reuse it (loading is slow)
    return SentenceTransformer(name)


def embed_texts(texts: list[str], show_progress: bool = False) -> list[list[float]]:
    # Encode texts into vectors. Returns plain Python lists (ChromaDB-friendly).
    model = get_model()
    return model.encode(texts, show_progress_bar=show_progress).tolist()


if __name__ == "__main__":
    # Quick manual test: `python -m pipeline.embed`
    vec = embed_texts(["binary search runs in O(log n) time"])[0]
    print(f"Embedded 1 text -> vector of length {len(vec)}")
