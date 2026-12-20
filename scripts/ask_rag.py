"""Print the top policy chunks for a question. No model call.

Run from the project root: python -m scripts.ask_rag "What are the rules for fare code FLX2?"
"""
import sys

from app.retrieval import retrieve


def main() -> None:
    question = " ".join(sys.argv[1:])
    if not question:
        sys.exit('Usage: python -m scripts.ask_rag "your question"')
    results = retrieve(question)
    if not results:
        print("No matching chunks.")
    for r in results:
        print(f"{r['chunk_id']}  score={r['score']}\n  {r['text']}\n")


if __name__ == "__main__":
    main()
