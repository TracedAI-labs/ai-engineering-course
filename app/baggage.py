"""Baggage specialist: a small agent the rebooking agent can ask."""
from langchain.agents import create_agent
from langchain.tools import tool

from app.llm import get_model

BAGS = {
    "PP418-77": {"booking": "PX7Q2L", "status": "in Madrid, arriving tomorrow"},
}
SYSTEM_PROMPT = (
    "You are the Paperplane Air baggage desk. Look the bag up with lookup_bag "
    "and report only what lookup_bag returned, in one sentence."
)


@tool
def lookup_bag(tag: str) -> str:
    """Return where the bag with this tag is, e.g. tag PP418-77."""
    bag = BAGS.get(tag)
    if bag is None:
        return f"No bag found with tag {tag}."
    return f"Bag {tag} (booking {bag['booking']}): {bag['status']}."


def build_baggage_agent():
    from app.roles import tools_for  # imported here: app.roles imports lookup_bag from this module

    return create_agent(get_model(), tools_for("baggage_specialist"), system_prompt=SYSTEM_PROMPT)


@tool
def baggage_desk(question: str) -> str:
    """Ask the baggage desk where a bag is. Include the bag tag in the question."""
    result = build_baggage_agent().invoke({"messages": [("user", question)]})
    return str(result["messages"][-1].text)
