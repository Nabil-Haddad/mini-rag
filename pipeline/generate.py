from __future__ import annotations

from openai import OpenAI

from .retrieve import RetrievedChunk

MODEL = "gpt-4o"

SYSTEM_PROMPT = (
    "You are a factual assistant. Answer the user's question using ONLY the provided "
    "context passages. If the answer is not contained in the context, reply exactly: "
    "\"I don't have enough information to answer that.\" Do not use outside knowledge. "
    "After your answer, cite the source filename(s) you used in square brackets."
)


def format_context(chunks: list[RetrievedChunk]) -> str:
    #Lay the retrieved chunks out as numbered, labelled passages for the prompt.
    blocks = []
    for i, c in enumerate(chunks, start=1):
        blocks.append(f"[Passage {i} -- source: {c.source}]\n{c.text}")
    return "\n\n".join(blocks)


def generate(question: str, chunks: list[RetrievedChunk]) -> str:
    #Call GPT-4o with the question grounded in the retrieved chunks.
    client = OpenAI()  # reads OPENAI_API_KEY from the environment

    user_message = (
        f"Context:\n{format_context(chunks)}\n\n"
        f"Question: {question}"
    )

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        temperature=0.0,  # deterministic, factual answers -- no creative drift
    )
    return response.choices[0].message.content.strip()
