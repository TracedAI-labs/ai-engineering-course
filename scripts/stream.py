"""Stream the rebooking agent step by step (calls the model)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.agent import graph  # noqa: E402

DEFAULT = "Booking PX7Q2L: is my flight PP418 to Lisbon still on for today?"


def describe(node: str, message) -> str:
    if node == "tools":
        return f"TOOL ACTS / RESULT RETURNS -> {message.name}: {message.content}"
    if node == "model" and message.tool_calls:
        calls = ", ".join(
            f"{c['name']}({', '.join(f'{k}={v!r}' for k, v in c['args'].items())})"
            for c in message.tool_calls
        )
        return f"MODEL DECIDES -> calls {calls}"
    if node == "model":
        return f"MODEL REPLIES -> {message.text}"
    return f"{node.upper()} -> {message.content}"


if __name__ == "__main__":
    request = " ".join(sys.argv[1:]) or DEFAULT
    print(f"PASSENGER -> {request}")
    stream = graph.stream(
        {"messages": [("user", request)], "turns": 0},
        stream_mode="updates",
        version="v2",
    )
    for part in stream:
        for node, update in part["data"].items():
            for message in update["messages"]:
                print(describe(node, message))
