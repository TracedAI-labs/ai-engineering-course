"""Stream the self-correcting RAG graph node by node (calls the model).

Run from the project root:
    python -m scripts.ask_crag "My flight was cancelled, can I switch to another day on my flexible ticket?"
"""
import sys

from app.crag import build_graph


def describe(node: str, update: dict) -> str:
    if node == "retrieve":
        ids = ", ".join(c["chunk_id"] for c in update["chunks"]) or "nothing"
        return f"attempt {update['attempts']} found {ids}"
    if node == "grade":
        return "relevant" if update["relevant"] else "not relevant"
    if node == "rewrite":
        return f"new query: {update['query']}"
    cited = f" [cited: {', '.join(update['cited'])}]" if update["cited"] else ""
    return update["answer"] + cited


def main() -> None:
    question = " ".join(sys.argv[1:])
    if not question:
        sys.exit('Usage: python -m scripts.ask_crag "your question"')
    stream = build_graph().stream({"question": question}, stream_mode="updates", version="v2")
    for part in stream:
        for node, update in part["data"].items():
            print(f"{node.upper()} -> {describe(node, update)}")


if __name__ == "__main__":
    main()
