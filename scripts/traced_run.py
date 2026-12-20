"""Run the agent under tracing, then print each request's trace as a tree (calls the model).

Usage: .venv/bin/python scripts/traced_run.py ["passenger message" ...]
Each message gets its own root span, so its own trace.
"""
import json
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from opentelemetry.trace import format_trace_id  # noqa: E402

from app.agent import graph  # noqa: E402
from app.settings import TRACE_FILE  # noqa: E402
from app.tracing import setup_tracing, tracer  # noqa: E402

REQUEST = (
    "My flight PP214 from Lisbon to Amsterdam was cancelled, booking PPX7Q2. "
    "Please rebook me on the next available flight."
)


def run(text: str) -> tuple[str, str]:
    """Handle one passenger message inside a root span; return the trace id (as the file writes it) and the reply."""
    with tracer.start_as_current_span("rebooking_request") as root:  # no message text on the span
        reply = graph.invoke({"messages": [("user", text)], "turns": 0})["messages"][-1].text
        return "0x" + format_trace_id(root.get_span_context().trace_id), reply


def millis(span: dict) -> float:
    start, end = (datetime.fromisoformat(span[key].replace("Z", "+00:00"))
                  for key in ("start_time", "end_time"))
    return (end - start).total_seconds() * 1000


def print_trace(trace_id: str) -> None:
    """Read the file back, keep one trace's spans, and print them parent-first."""
    lines = TRACE_FILE.read_text(encoding="utf-8").splitlines()
    spans = [span for span in map(json.loads, filter(None, lines))
             if span["context"]["trace_id"] == trace_id]
    children = defaultdict(list)  # parent span id -> its spans, in start order
    for span in sorted(spans, key=lambda s: s["start_time"]):
        children[span["parent_id"]].append(span)

    def show(span: dict, depth: int) -> None:
        attrs = span["attributes"]
        note = ""
        if "gen_ai.usage.input_tokens" in attrs:
            note = f"  in={attrs['gen_ai.usage.input_tokens']} out={attrs['gen_ai.usage.output_tokens']}"
        if "error.type" in attrs:
            note += f"  ERROR {attrs['error.type']}"
        label = "  " * depth + span["name"]
        print(f"{label:<44}{millis(span):>8.0f} ms{note}")
        for child in children[span["context"]["span_id"]]:
            show(child, depth + 1)

    print(f"trace {trace_id}  ({len(spans)} spans)")
    for root in children[None]:
        show(root, 0)
    tokens_in = sum(s["attributes"].get("gen_ai.usage.input_tokens", 0) for s in spans)
    tokens_out = sum(s["attributes"].get("gen_ai.usage.output_tokens", 0) for s in spans)
    print(f"{'total tokens':<44}{'':>11}  in={tokens_in} out={tokens_out}\n")


if __name__ == "__main__":
    setup_tracing(TRACE_FILE)
    for trace_id, reply in [run(text) for text in sys.argv[1:] or [REQUEST]]:
        print(f"reply: {reply}")
        print_trace(trace_id)
