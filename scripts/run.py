"""Run the rebooking agent once on a sample request (calls the model)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.agent import graph  # noqa: E402

REQUEST = (
    "My flight PP418 from Paris to Lisbon was cancelled, booking PX7Q2L. "
    "Please put me on a flight tomorrow."
)

if __name__ == "__main__":
    result = graph.invoke({"messages": [("user", REQUEST)], "turns": 0})
    for message in result["messages"]:
        message.pretty_print()
