"""Run every eval case through the agent and print a score table (calls the model)."""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import flights  # noqa: E402
from app.agent import graph  # noqa: E402
from evals.graders import GRADERS  # noqa: E402

CASES = Path(__file__).with_name("cases.jsonl")
FRESH = copy.deepcopy({"FLIGHTS": flights.FLIGHTS, "BOOKINGS": flights.BOOKINGS})


def reset() -> None:
    """Put the flight data back in place: the tools hold these same dicts, so refill, don't rebind."""
    for name, fresh in copy.deepcopy(FRESH).items():
        live = getattr(flights, name)
        live.clear()
        live.update(fresh)


def run_case(case: dict) -> dict:
    reset()
    config = {"configurable": {"thread_id": f"eval-{case['id']}"}}  # its own gateway budget
    messages = []
    for turn in case["turns"]:  # no checkpointer: carry the history into the next turn
        messages = graph.invoke({"messages": [*messages, ("user", turn)], "turns": 0}, config)["messages"]
    flight = flights.BOOKINGS[case["booking"]]["flight"]
    return {"reply": messages[-1].text, "flight": flight,
            "changed": flight != FRESH["BOOKINGS"][case["booking"]]["flight"]}


def main() -> float:
    """Run every case, print the score table, and return the share of checks passed (0 to 1)."""
    cases = [json.loads(line) for line in CASES.read_text(encoding="utf-8").splitlines() if line.strip()]
    print(f"{'case':<20}" + "".join(f"{g.__name__:<20}" for g in GRADERS) + "flight")
    scores = []
    for case in cases:
        run = run_case(case)
        row = [grader(case, run) for grader in GRADERS]  # graded before the next reset
        scores.append(row)
        print(f"{case['id']:<20}" + "".join(f"{'pass' if ok else 'FAIL':<20}" for ok in row) + run["flight"])
    checks = [ok for row in scores for ok in row]
    print(f"\nchecks passed: {sum(checks)}/{len(checks)} ({sum(checks) / len(checks):.0%})")
    print(f"cases fully passed: {sum(all(row) for row in scores)}/{len(scores)}")
    return sum(checks) / len(checks)


if __name__ == "__main__":
    main()
