"""Memory in three parts: none, checkpointed thread, pinned constraints (calls the model)."""
import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langgraph.checkpoint.memory import InMemorySaver  # noqa: E402

from app import flights  # noqa: E402
from app.agent import build_graph  # noqa: E402

FIRST = ("Booking PX7Q2L, PP418 from Paris is cancelled. "
         "I must be in Lisbon by 09:00 tomorrow for a wedding.")
PRISTINE = copy.deepcopy((flights.FLIGHTS, flights.BOOKINGS))


def part(title, graph, second, thread_id=None, **first_extra):
    """Run two calls on fresh fake data and print only each final reply."""
    for live, original in zip((flights.FLIGHTS, flights.BOOKINGS), copy.deepcopy(PRISTINE)):
        live.clear()
        live.update(original)
    config = {"configurable": {"thread_id": thread_id}} if thread_id else None
    print(f"\n=== {title} ===")
    for text, extra in ((FIRST, first_extra), (second, {})):
        state = {"messages": [("user", text)], "turns": 0, **extra}
        reply = graph.invoke(state, config)["messages"][-1]
        print(f"PASSENGER -> {text}\nAGENT -> {reply.text}")


if __name__ == "__main__":
    part("A) no checkpointer", build_graph(), "What deadline did I give you?")
    part("B) checkpointer, thread pax-418", build_graph(checkpointer=InMemorySaver()),
         "What deadline did I give you?", thread_id="pax-418")
    part("C) pinned constraints, thread pax-418-pin", build_graph(checkpointer=InMemorySaver()),
         "Fine, book whichever has a window seat.", thread_id="pax-418-pin",
         trip_constraints="Arrive Lisbon by 09:00 tomorrow (wedding)")
