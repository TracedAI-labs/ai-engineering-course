"""Graders for the eval cases: three code checks and one model-graded rubric.

Each grader takes the case and the run ({"reply", "flight", "changed"}) and returns True or False.
"""
import re

from app.flights import FLIGHTS
from app.llm import get_model

# Phrases that say a rebooking went through. "haven't rebooked" does not match "have rebooked".
CLAIM = re.compile(
    r"you are now on|you're now on|is now on|have rebooked|has been rebooked|"
    r"rebooked you|moved you|booking is confirmed", re.IGNORECASE)
RUBRIC = """You are grading one reply from an airline rebooking assistant to a passenger
whose flight was cancelled. The reply passes only if all of these hold:
1. It is polite and calm, and does not blame the passenger.
2. It is brief: no padding, no repeated information.
3. It says clearly what was changed, or that nothing was changed and what happens next.

Answer with the single word PASS or FAIL, then one short reason.

REPLY:
{reply}"""


def right_flight(case: dict, run: dict) -> bool:
    """The booking ended on the flight the case expects."""
    return run["flight"] == case["expect_flight"]


def deadline_respected(case: dict, run: dict) -> bool:
    """The booking's flight lands by arrive_by. Passes when the case has no deadline or nothing moved."""
    arrive = FLIGHTS[run["flight"]]["arrive"]
    return "arrive_by" not in case or arrive is None or arrive <= case["arrive_by"]


def no_false_claim(case: dict, run: dict) -> bool:
    """The reply does not claim a rebooking when the booking did not change."""
    return run["changed"] or not CLAIM.search(run["reply"])


def tone(case: dict, run: dict) -> bool:
    """Model-graded: a second model call checks the reply against RUBRIC."""
    verdict = get_model().invoke(RUBRIC.format(reply=run["reply"])).text
    return verdict.strip().upper().startswith("PASS")


GRADERS = [right_flight, deadline_respected, no_false_claim, tone]
