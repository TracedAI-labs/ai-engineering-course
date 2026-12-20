"""Which tools each agent role may hold. A tool a role does not hold cannot be called by it."""
from app.baggage import lookup_bag
from app.tools import get_booking, rebook, search_flights

ROLE_TOOLS = {
    "rebooking_agent": [get_booking, search_flights, rebook],
    "baggage_specialist": [lookup_bag, get_booking],  # read-only: no rebook
}


def tools_for(role: str) -> list:
    return list(ROLE_TOOLS[role])
