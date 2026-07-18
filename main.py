from __future__ import annotations

import sys

from dotenv import load_dotenv

from pipeline.generate import generate
from pipeline.retrieve import retrieve

load_dotenv()  # pulls OPENAI_API_KEY out of a local .env file, if present


def ask(question: str, k: int = 4, show_sources: bool = True) -> str:
    #Retrieve the top-k chunks for the question, then generate a grounded answer.
    chunks = retrieve(question, k=k)

    if show_sources:
        print("\n--- Retrieved passages (closest first) ---")
        for c in chunks:
            print(f"[{c.source}] distance={c.distance:.3f}")

    return generate(question, chunks)


def main() -> None:
    # Single-question mode: everything after the script name is the question.
    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:])
        print(f"\nQ: {question}")
        print(f"\nA: {ask(question)}")
        return

    # Interactive mode.
    print("Mini-RAG ready. Ask a question, or type 'quit' to exit.")
    while True:
        try:
            question = input("\nQ: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if question.lower() in {"quit", "exit", ""}:
            break
        print(f"\nA: {ask(question)}")


if __name__ == "__main__":
    main()
