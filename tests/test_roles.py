"""Tests for role-based tool access; no model involved."""
import copy

from app import flights
from app.roles import tools_for
from app.tools import make_rebook


def test_baggage_specialist_has_no_rebook_tool():
    names = [t.name for t in tools_for("baggage_specialist")]
    assert names == ["lookup_bag", "get_booking"]
    assert "rebook" in [t.name for t in tools_for("rebooking_agent")]


def test_rebook_bound_to_baggage_specialist_refuses():
    before = copy.deepcopy((flights.BOOKINGS, flights.FLIGHTS))
    args = {"booking_ref": "PPX7Q2", "flight": "PP226", "seat": "9A"}
    result = make_rebook("baggage_specialist").invoke(args)
    assert result == "Refused: only rebooking_agent may change a booking."
    assert (flights.BOOKINGS, flights.FLIGHTS) == before
    assert flights.BOOKINGS["PPX7Q2"]["flight"] == "PP214"
