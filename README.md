# Mini-RAG

**A minimal, readable Retrieval-Augmented Generation pipeline in plain Python — no framework, no magic.**

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![ChromaDB](https://img.shields.io/badge/Vector%20DB-ChromaDB-FF6B6B)](https://www.trychroma.com/)
[![Sentence Transformers](https://img.shields.io/badge/Embeddings-all--MiniLM--L6--v2-FFB300)](https://www.sbert.net/)
[![OpenAI](https://img.shields.io/badge/LLM-GPT--4o-412991?logo=openai&logoColor=white)](https://platform.openai.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Code style: no framework](https://img.shields.io/badge/dependencies-4%20only-informational)](requirements.txt)

Mini-RAG answers questions from *your* documents instead of from a language model's
memory. It retrieves the most relevant passages from a vector store and instructs
GPT-4o to answer **strictly from those passages — or refuse**.

Built deliberately without LangChain or LlamaIndex so that every stage of the pipeline
is visible, debuggable, and defensible. The entire system is four short modules plus
~40 lines of orchestration.

---

## Why this exists

Language models answer confidently from memory, and that is a problem the moment the
answer needs to be traceable to a source. RAG fixes it by looking something up first.

This repository is the smallest honest implementation of that idea — small enough to
read in one sitting, complete enough to extend into a production system.

## It works — and it refuses

The clearest demonstration of grounding is what happens when the corpus *cannot*
answer. Both runs below are real output from this repository.

**Question the corpus can answer:**

```
$ python main.py "How fast is binary search?"

--- Retrieved passages (closest first) ---
  [binary_search.md]   distance=0.497
  [binary_search.md]   distance=0.727
  [big_o_notation.md]  distance=1.201
  [hash_tables.md]     distance=1.215

A: Binary search runs in O(log n) time. [binary_search.md]
```

**Question the corpus cannot answer:**

```
$ python main.py "What is the capital of France?"

--- Retrieved passages (closest first) ---
  [recursion.md]       distance=1.852
  [recursion.md]       distance=1.865
  [hash_tables.md]     distance=1.919
  [big_o_notation.md]  distance=1.924

A: I don't have enough information to answer that.
```

GPT-4o knows the capital of France perfectly well. It declined because the retrieved
evidence did not support an answer. **That refusal is the entire point of the system.**

Note the retrieval distances, too. The answerable question produced a sharp gap
(`0.727 → 1.201`) separating relevant chunks from noise. The unanswerable one produced
four nearly identical high distances — no signal at all. Retrieval quality is
measurable *before* the language model is ever called.

## Architecture

The pipeline splits into two phases that run on completely different schedules.

```
BUILD TIME — once, via build_index.py
  ┌──────────────┐    ┌──────────┐    ┌──────────┐    ┌─────────────┐
  │ data/raw/*.md│ -> │  chunk   │ -> │  embed   │ -> │  vectordb/  │
  │  5 documents │    │10 chunks │    │  vectors │    │  persisted  │
  └──────────────┘    └──────────┘    └──────────┘    └─────────────┘

QUERY TIME — per question, via main.py
  ┌──────────────┐    ┌──────────┐    ┌──────────┐    ┌─────────────┐
  │   question   │ -> │  embed   │ -> │ retrieve │ -> │   GPT-4o    │
  │              │    │ 1 vector │    │ top-k=4  │    │  grounded   │
  └──────────────┘    └──────────┘    └──────────┘    └─────────────┘
                                            ^
                                       vectordb/
```

Embedding the whole corpus is slow and deterministic, so it happens once and persists
to disk. Embedding a single question is fast, so it happens per query. Re-indexing on
every question would recompute identical vectors — roughly 175 seconds per question on
a 5,000-chunk corpus, for zero new information.

| Module | Stage | Responsibility |
|--------|-------|----------------|
| `pipeline/ingest.py`   | Ingest   | Load `.md` files, split into overlapping word windows |
| `pipeline/embed.py`    | Embed    | Encode chunks to vectors, persist to ChromaDB |
| `pipeline/retrieve.py` | Retrieve | Encode the question, return nearest chunks with distances |
| `pipeline/generate.py` | Generate | Prompt GPT-4o to answer from retrieved context only |
| `build_index.py`       | Setup    | Runs ingest → embed → store (once) |
| `main.py`              | Orchestrate | Wires retrieve → generate into a single `ask()` call |

## Design decisions

**No orchestration framework.** LangChain and LlamaIndex hide the prompt, the chunking
strategy, and the retrieval call behind abstractions. Every one of those is a variable
worth controlling and explaining. Plain Python keeps them visible.

**Chunking with overlap.** Documents are split into 120-word windows advancing 100
words at a time, giving a 20-word overlap. Without overlap, a sentence straddling a
boundary is split across two chunks and fully present in neither. The cost is ~17%
storage duplication; the benefit is that complete thoughts survive the cut.

**Chunks, not whole documents.** An embedding is one vector per input. Embedding a
whole document averages every topic in it into one blurry vector. Smaller chunks
produce sharper vectors, so retrieval finds the right *paragraph*, not just the right
*file*.

**Distances are always printed.** Every query shows its retrieved passages and their
distances before the answer. If the right passage is not near the top, the problem is
retrieval — not the language model. This one habit removes most of the guesswork from
debugging a RAG system.

**Temperature 0.** Factual retrieval should be reproducible, not creative.

## Quickstart

```bash
# 1. Environment
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. Credentials
cp .env.example .env        # then edit .env and add your OpenAI API key

# 3. Build the vector store (once; re-run after changing data/raw/)
python build_index.py

# 4. Ask
python main.py "How fast is binary search?"
python main.py              # interactive mode
```

First run downloads the ~90 MB embedding model and caches it locally. Subsequent runs
are fast. The system runs CPU-only; no GPU required.

## Using your own documents

The corpus is just a folder of Markdown files:

1. Drop your `.md` files into `data/raw/`
2. Re-run `python build_index.py`

No code changes. To use a domain-specific embedding model, change `EMBED_MODEL_NAME` in
`pipeline/embed.py` — a single line.

## Tuning

| Parameter | Location | Effect |
|-----------|----------|--------|
| `words_per_chunk` | `pipeline/ingest.py` | Smaller = more precise retrieval, less context per chunk |
| `overlap` | `pipeline/ingest.py` | Larger = safer boundaries, more storage duplication |
| `k` | `main.py` (`ask()`) | More chunks = better recall, more tokens, more noise |
| `EMBED_MODEL_NAME` | `pipeline/embed.py` | Swap in a domain-specific embedding model |

Changing `words_per_chunk` to 40 and then 300, and watching the distances shift, is the
fastest way to build intuition for the precision/context trade-off.

## Roadmap

The natural extensions, each a self-contained addition on top of this spine:

- [ ] **Faithfulness evaluator** — a second model scoring each answer against the retrieved chunks
- [ ] **Confidence gate** — accept, retry, or escalate based on that score
- [ ] **Distance thresholding** — refuse before calling the LLM when retrieval is weak
- [ ] **Multimodal input** — enrich the query with an image before retrieval
- [ ] **Evaluation harness** — RAGAS metrics over a labelled question set

Retrieval distance measures whether the *retrieved chunks* look relevant. It cannot
measure whether the *generated answer* is faithful to them. Closing that gap is what
the evaluator and gate are for.

## Tech stack

| Component | Choice |
|-----------|--------|
| Language | Python 3.11 |
| Embeddings | `sentence-transformers` — `all-MiniLM-L6-v2` |
| Vector store | ChromaDB (persistent, local) |
| Generation | OpenAI GPT-4o |
| Config | `python-dotenv` |

## License

MIT — see [LICENSE](LICENSE).