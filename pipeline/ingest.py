from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

# data/raw/ lives one level up from this file (in the project root).
RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"


@dataclass
class Chunk:
    id: str        # unique id, e.g. "recursion.md::chunk_0"
    text: str      # the chunk's text
    source: str    # the filename it came from


def load_documents(raw_dir: Path = RAW_DIR) -> list[tuple[str, str]]:
    docs: list[tuple[str, str]] = []
    for path in sorted(raw_dir.glob("*.md")):
        text = path.read_text(encoding="utf-8").strip()
        if text:
            docs.append((path.name, text))
    return docs


def chunk_text(text: str, words_per_chunk: int = 120, overlap: int = 20) -> list[str]:
    words = text.split()
    if not words:
        return []

    step = max(1, words_per_chunk - overlap)
    chunks: list[str] = []
    for start in range(0, len(words), step):
        window = words[start:start + words_per_chunk]
        chunks.append(" ".join(window))
        if start + words_per_chunk >= len(words):
            break  # we've reached the end; stop before adding an empty tail chunk
    return chunks


def build_chunks(raw_dir: Path = RAW_DIR) -> list[Chunk]:
    chunks: list[Chunk] = []
    for filename, text in load_documents(raw_dir):
        for i, piece in enumerate(chunk_text(text)):
            chunks.append(Chunk(id=f"{filename}::chunk_{i}", text=piece, source=filename))
    return chunks


if __name__ == "__main__":
    # Run `python -m pipeline.ingest` from the project root to eyeball the chunks.
    all_chunks = build_chunks()
    print(f"Loaded {len(all_chunks)} chunks from {RAW_DIR}\n")
    for c in all_chunks[:3]:
        preview = c.text[:160].replace("\n", " ")
        print(f"[{c.id}]  (source: {c.source})\n  {preview}...\n")
